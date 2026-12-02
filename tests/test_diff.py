"""Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка."""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from openpyxl import load_workbook

from core.diff import (ADDED, CHANGED, REMOVED, build_diff_html, compare,
                       default_diff_excel_name, default_diff_name,
                       export_diff_html)
from core.document import cell_text
from core.export_excel import export_diff_excel
from core.schema import ColumnDoc, stable_id


def block_rows(diff, section_name):
    section = next(item for item in diff.sections if item.name == section_name)
    return [row for block in section.blocks for row in block.rows]


def test_identical_versions_have_no_changes(sample_result):
    diff = compare(sample_result, deepcopy(sample_result))
    assert not diff.has_changes
    assert diff.total == 0
    assert diff.summary_line() == "Изменений нет"
    assert [section.name for section in diff.sections] == ["Сводка изменений"]


def test_measure_and_description_changes(sample_result):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) * 2"
    new.model.table("Продажи").columns[0].description = "Дата заказа"

    diff = compare(sample_result, new)
    assert diff.has_changes

    rows = block_rows(diff, "Меры")
    assert rows[0][0] == "Итог"
    assert rows[0][1] == CHANGED
    assert rows[0][2] == "Формула"
    assert "* 2" in rows[0][4]

    column_rows = block_rows(diff, "Столбцы таблиц")
    assert any(row[1] == CHANGED and row[2] == "Описание"
               and row[4] == "Дата заказа" for row in column_rows)
    # Изменённая формула дополнительно раскрывается фрагментом.
    assert any(row[2].startswith("Фрагмент") for row in rows)
    assert diff.totals[CHANGED] >= 2


def test_added_and_removed_objects(sample_result):
    new = deepcopy(sample_result)
    table = new.model.table("Продажи")
    table.columns.append(ColumnDoc(
        name="Скидка", table="Продажи",
        column_id=stable_id("column", "Продажи", "Скидка"),
        table_id=stable_id("table", "Продажи")))
    table.measures.pop()  # «Маржа %»

    diff = compare(sample_result, new)
    column_rows = block_rows(diff, "Столбцы таблиц")
    assert any(row[1] == ADDED and "Скидка" in cell_text(row[0])
               for row in column_rows)

    measure_rows = block_rows(diff, "Меры")
    assert any(row[1] == REMOVED and "Маржа %" in cell_text(row[0])
               for row in measure_rows)
    assert diff.totals == {ADDED: 1, REMOVED: 1, CHANGED: 0, "Переименовано": 0}


def test_new_page_is_reported(sample_result):
    new = deepcopy(sample_result)
    page = deepcopy(new.report.pages[0])
    page.display_name = "Детали"
    page.internal_name = "ReportSection2"
    page.page_id = "ReportSection2"
    new.report.pages.append(page)

    diff = compare(sample_result, new)
    rows = block_rows(diff, "Листы")
    assert any(row[1] == ADDED and row[0] == "Детали" for row in rows)


def test_untitled_visuals_are_matched_without_loss(tmp_path):
    """Лист из безымянных визуалов: ключ по месту, ни одно изменение не теряется."""
    from core.analyzer import analyze
    from tests.conftest import model_schema, write_pbit

    def config(refs):
        return {"singleVisual": {
            "visualType": "tableEx",
            "projections": {"Values": [{"queryRef": ref} for ref in refs]},
        }}

    def layout(visuals):
        return {"id": 0, "sections": [{
            "id": 0, "name": "ReportSection1", "displayName": "Основная",
            "ordinal": 0, "width": 1280, "height": 720,
            "config": json.dumps({"visibility": 0}),
            "visualContainers": [
                {"id": "", "x": x, "y": y, "z": index, "width": 300,
                 "height": 200, "config": json.dumps(config(refs))}
                for index, (x, y, refs) in enumerate(visuals)
            ],
        }]}

    old_visuals = [(10, 10, ["Продажи.Сумма"]),
                   (320, 10, ["Продажи.Сумма"]),
                   (630, 10, ["Продажи.Сумма"]),
                   (940, 10, ["Продажи.Сумма"])]
    new_visuals = [(10, 10, ["Продажи.Сумма"]),
                   (320, 10, ["measure: Продажи.Итог"]),
                   (630, 420, ["Продажи.Сумма"]),
                   (940, 10, ["Продажи.Сумма"])]
    old = analyze(str(write_pbit(tmp_path / "old.pbit", model_schema(),
                                 layout(old_visuals))))
    new = analyze(str(write_pbit(tmp_path / "new.pbit", model_schema(),
                                 layout(new_visuals))))

    diff = compare(old, new)
    rows = block_rows(diff, "Визуалы")
    changed = [row for row in rows if row[1] == CHANGED]
    added = [row for row in rows if row[1] == ADDED]
    removed = [row for row in rows if row[1] == REMOVED]
    assert len(changed) == 1 and changed[0][2] == "Поля"
    assert len(added) == 1 and "x:630 y:420" in added[0][0]
    assert len(removed) == 1 and "x:630 y:10" in removed[0][0]
    assert all(row[0].startswith("Основная · ") for row in rows)


def test_diff_html_export(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) + 1"
    diff = compare(sample_result, new)

    html = build_diff_html(diff)
    assert "Что изменилось" in html
    assert 'id="changes-sec-svodka-izmeneniy"' in html
    assert 'id="changes-sec-mery"' in html
    assert "Сводка изменений" in html
    assert 'id="pbi-filter"' not in html
    assert "hashchange" in html
    # В выгрузке есть и полное «Содержание» версии «стало».
    assert 'id="sec-mery"' in html
    assert "<h3>Содержание</h3>" in html
    assert "Документация «стало»" not in html
    assert "Формула (DAX)" in html
    # Сначала содержание, затем блок изменений.
    assert html.index("<h3>Содержание</h3>") < html.index("<h3>Изменения</h3>")
    # Строки изменений подсвечены и в HTML.
    assert "background:#fff8e1" in html

    path = export_diff_html(diff, str(tmp_path / "diff.html"))
    content = Path(path).read_text(encoding="utf-8")
    assert content.startswith('<meta charset="utf-8">\n<style>')
    assert "Сравнение версий отчёта" in content
    assert default_diff_name(diff).startswith("FSD_sample_")


def test_diff_excel_contains_changes_and_new_document(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) + 2"
    diff = compare(sample_result, new)

    path = export_diff_excel(diff, str(tmp_path / "diff.xlsx"))
    workbook = load_workbook(path)
    names = workbook.sheetnames
    assert "Сводка изменений" in names
    assert "Изм. Меры" in names
    assert "Меры" in names  # полная документация «стало»

    sheet = workbook["Изм. Меры"]
    changed_rows = [row for row in sheet.iter_rows(min_row=2)
                    if len(row) > 2 and row[1].value == CHANGED
                    and row[2].value == "Формула"]
    assert changed_rows and changed_rows[0][0].fill.patternType == "solid"
    assert default_diff_excel_name(diff).startswith("FSD_sample_")
    assert default_diff_excel_name(diff).endswith(".xlsx")
