"""Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from core.diff import (ADDED, CHANGED, REMOVED, build_diff_html, compare,
                       default_diff_name, export_diff_html)
from core.document import cell_text
from core.schema import ColumnDoc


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

    column_rows = block_rows(diff, "Столбцы")
    assert any(row[1] == CHANGED and row[2] == "Описание"
               and row[4] == "Дата заказа" for row in column_rows)
    assert diff.totals[CHANGED] == 2


def test_added_and_removed_objects(sample_result):
    new = deepcopy(sample_result)
    table = new.model.table("Продажи")
    table.columns.append(ColumnDoc(name="Скидка", table="Продажи",
                                   column_id="A199", table_id="s1"))
    table.measures.pop()  # «Маржа %»

    diff = compare(sample_result, new)
    column_rows = block_rows(diff, "Столбцы")
    assert any(row[1] == ADDED and "Скидка" in cell_text(row[0])
               for row in column_rows)

    measure_rows = block_rows(diff, "Меры")
    assert any(row[1] == REMOVED and "Маржа %" in cell_text(row[0])
               for row in measure_rows)
    assert diff.totals == {ADDED: 1, REMOVED: 1, CHANGED: 0}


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


def test_diff_html_export(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) + 1"
    diff = compare(sample_result, new)

    html = build_diff_html(diff)
    assert "Что изменилось" in html
    assert 'id="sec-svodka-izmeneniy"' in html
    assert 'id="sec-mery"' in html
    assert "Сводка изменений" in html

    path = export_diff_html(diff, str(tmp_path / "diff.html"))
    content = Path(path).read_text(encoding="utf-8")
    assert content.startswith("<style>")
    assert "Сравнение версий отчёта" in content
    assert default_diff_name(diff).startswith("diff_sample_")
