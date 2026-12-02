"""Сравнение двух HTML-выгрузок документации (без .pbit)."""
from __future__ import annotations

from copy import deepcopy

import pytest

from core.diff import ADDED, CHANGED, REMOVED, build_diff_html
from core.export_html import export_html
from core.html_diff import compare_html, compare_sources


def rows_of(diff, section_name):
    section = next(item for item in diff.sections if item.name == section_name)
    return [row for block in section.blocks for row in block.rows]


def test_html_versions_compare_by_sections(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) * 3"
    old_path = export_html(sample_result, str(tmp_path / "old.html"))
    new_path = export_html(new, str(tmp_path / "new.html"))

    diff = compare_html(old_path, new_path)
    rows = rows_of(diff, "Меры")
    assert any(row[1] == CHANGED and row[2] == "Формула (DAX)"
               and "* 3" in row[4] for row in rows)
    assert diff.old_stem == "old" and diff.new_stem == "new"
    assert "Что изменилось: old → new" in build_diff_html(diff)


def test_identical_html_documents_have_no_changes(sample_result, tmp_path):
    path = export_html(sample_result, str(tmp_path / "doc.html"))
    diff = compare_html(path, path)
    assert not diff.has_changes
    assert [section.name for section in diff.sections] == ["Сводка изменений"]


def test_removed_column_is_reported_between_html(sample_result, tmp_path):
    new = deepcopy(sample_result)
    new.model.table("Продажи").columns.pop()  # «Маржа»
    old_path = export_html(sample_result, str(tmp_path / "old.html"))
    new_path = export_html(new, str(tmp_path / "new.html"))

    diff = compare_html(old_path, new_path)
    rows = rows_of(diff, "Столбцы таблиц")
    assert any(row[1] == REMOVED and "Маржа" in str(row[0]) for row in rows)
    assert diff.totals[ADDED] == 0


def test_html_is_a_source_on_either_side(sample_result, tmp_path):
    """HTML годится и в «Было», и в «Стало» — даже в паре с разбором .pbit."""
    new = deepcopy(sample_result)
    new.model.measure("Итог").expression = "SUM(Продажи[Сумма]) * 5"
    old_html = export_html(sample_result, str(tmp_path / "old.html"))
    new_html = export_html(new, str(tmp_path / "new.html"))

    # HTML «было» ↔ .pbit «стало» (уже разобранный отчёт).
    diff = compare_sources(old_html, new)
    rows = rows_of(diff, "Меры")
    assert any(row[1] == CHANGED and row[2] == "Формула (DAX)"
               and "* 5" in row[4] for row in rows)
    assert diff.new is new and diff.old is None

    # .pbit «было» ↔ HTML «стало».
    reverse = compare_sources(sample_result, new_html)
    rows = rows_of(reverse, "Меры")
    assert any(row[1] == CHANGED and row[2] == "Формула (DAX)"
               and "* 5" in row[4] for row in rows)
    assert reverse.old is sample_result and reverse.new is None
    assert reverse.old_stem == "sample" and reverse.new_stem == "new"


def test_not_a_documentation_file(tmp_path):
    path = tmp_path / "empty.html"
    path.write_text("<p>просто текст</p>", encoding="utf-8")
    with pytest.raises(ValueError, match="нет разделов"):
        compare_html(str(path), str(path))
