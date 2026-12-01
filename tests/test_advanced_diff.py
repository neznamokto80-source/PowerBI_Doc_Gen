"""Новые возможности сравнения: снапшоты, семантика, переименования,
влияние, карта макета и Markdown-выгрузка."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from openpyxl import load_workbook

from core.diff import CHANGED, RENAMED, build_diff_html, compare
from core.diff_map import MAP_NAME, render_html
from core.export_excel import export_diff_excel
from core.export_markdown import (build_markdown, default_markdown_name,
                                  export_markdown)
from core.html_diff import compare_sources
from core.impact import IMPACT_NAME
from core.snapshot import (default_snapshot_name, is_snapshot, load_snapshot,
                           save_snapshot, to_dict)
from core.textdiff import diff_fragments, highlight_html, semantic_changed


def rows_of(diff, section_name):
    section = next(item for item in diff.sections if item.name == section_name)
    return [row for block in section.blocks for row in block.rows]


# --------------------------------------------------------------------------- #
#  Снапшоты
# --------------------------------------------------------------------------- #

def test_snapshot_roundtrip_keeps_document_unchanged(sample_result, tmp_path):
    path = str(tmp_path / "snapshot.json")
    save_snapshot(sample_result, path)
    assert is_snapshot(path)
    assert Path(path).read_text(encoding="utf-8").startswith("{\n")

    loaded = load_snapshot(path)
    assert loaded.file_kind == sample_result.file_kind
    assert loaded.counters() == sample_result.counters()
    assert loaded.lineage is not None
    assert not compare(sample_result, loaded).has_changes
    assert default_snapshot_name(sample_result) == "snapshot_sample.json"
    data = to_dict(sample_result)
    assert data["format"] == "powerbi-docgen-snapshot"


def test_snapshot_is_a_comparison_source(sample_result, tmp_path):
    old_path = save_snapshot(sample_result, str(tmp_path / "old.json"))
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) + 10"
    new_path = save_snapshot(new, str(tmp_path / "new.json"))

    diff = compare_sources(old_path, new_path)
    rows = rows_of(diff, "Меры")
    assert any(row[1] == CHANGED and row[2] == "Формула (DAX)"
               and "+ 10" in row[4] for row in rows)


# --------------------------------------------------------------------------- #
#  Семантический diff DAX/M
# --------------------------------------------------------------------------- #

def test_token_diff_ignores_whitespace_and_highlights_changes():
    assert not semantic_changed("SUM( Продажи[Сумма] )",
                                "SUM(Продажи[Сумма])")
    assert diff_fragments("SUM(Продажи[Сумма])",
                          "SUM(Продажи[Сумма]) * 2")
    was, now = highlight_html("[Сумма] * 0.2", "[Сумма] * 0.3")
    assert "<del>" in was and "<ins>" in now


def test_measure_change_reports_fragment_and_dependencies(sample_result):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) + SUM(Продажи[Маржа])"

    diff = compare(sample_result, new)
    rows = rows_of(diff, "Меры")
    assert any(str(row[2]).startswith("Фрагмент") for row in rows)
    added = [row for row in rows if row[2] == "Зависимость добавлена"]
    assert added and any("Маржа" in str(row[4]) for row in added)


def test_renamed_measure_is_not_added_and_removed(sample_result):
    new = deepcopy(sample_result)
    new.model.measure("Маржа %").name = "Рентабельность"

    diff = compare(sample_result, new)
    rows = rows_of(diff, "Меры")
    renamed = [row for row in rows if row[1] == RENAMED]
    assert len(renamed) == 1
    assert renamed[0][3] == "Маржа %" and renamed[0][4] == "Рентабельность"
    assert not any(row[1] == "Добавлено" and "Рентабельность" in str(row[0])
                   for row in rows)
    assert not any(row[1] == "Удалено" and "Маржа %" in str(row[0])
                   for row in rows)
    assert diff.totals[RENAMED] == 1


# --------------------------------------------------------------------------- #
#  Влияние и карта изменений
# --------------------------------------------------------------------------- #

def test_impact_section_lists_dependents_of_removed_column(sample_result):
    new = deepcopy(sample_result)
    new.model.table("Продажи").columns.pop()  # «Маржа»

    diff = compare(sample_result, new)
    rows = rows_of(diff, IMPACT_NAME)
    assert rows
    assert any("Маржа %" in str(row[1]) for row in rows)


def test_change_map_marks_moved_visual(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.report.pages[0].visuals[0].x += 100

    diff = compare(sample_result, new)
    html = render_html(diff)
    assert "mockup-canvas" in html
    assert "Изменено" in html
    assert "Карта изменений на макете" in build_diff_html(diff)

    path = export_diff_excel(diff, str(tmp_path / "map.xlsx"))
    workbook = load_workbook(path)
    assert MAP_NAME in workbook.sheetnames


# --------------------------------------------------------------------------- #
#  Документация как код
# --------------------------------------------------------------------------- #

def test_markdown_documentation_export(sample_result, tmp_path):
    markdown = build_markdown(sample_result)
    assert markdown.startswith("# Документация по отчёту sample")
    assert "## Источники" in markdown
    assert "| Таблица | Описание | Тип источника | Как создается |" in markdown
    assert "## Меры" in markdown
    # В HTML и Excel визуалы перечислены в структуре листа, а в Markdown
    # макетов нет — поэтому здесь остаётся отдельный раздел.
    assert "## Визуальные элементы" in markdown

    path = export_markdown(sample_result,
                           str(tmp_path / default_markdown_name(sample_result)))
    assert Path(path).read_text(encoding="utf-8") == markdown
    assert default_markdown_name(sample_result) == "docs_sample.md"
