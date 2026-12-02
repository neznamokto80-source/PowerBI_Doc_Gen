"""Закладки отчёта: разбор ``config.bookmarks`` и раздел документа."""
from __future__ import annotations

from core.document import build_sections


def test_bookmark_parsed_with_page_visibility_and_filters(bookmark_result):
    """Закладка: лист, скрытые/показанные визуалы, фильтры и цели."""
    bookmarks = bookmark_result.report.bookmarks
    assert len(bookmarks) == 1
    bookmark = bookmarks[0]
    assert bookmark.display_name == "Только таблица"
    assert bookmark.page_id == "ReportSection1"
    assert bookmark.page_name == "Основная"
    assert bookmark.changes_page
    assert bookmark.hidden_visuals == ["v2"]
    assert bookmark.shown_visuals == ["v1"]
    assert bookmark.filter_count == 1
    assert bookmark.suppress_data
    assert bookmark.targets == ["v1", "v2"]


def test_bookmark_is_linked_to_page_and_visuals(bookmark_result):
    """Закладка видна у листа и у обоих визуалов, чью видимость меняет."""
    page = bookmark_result.report.pages[0]
    assert [item.display_name for item in page.bookmarks] == ["Только таблица"]
    visuals = {visual.visual_id: visual for visual in page.visuals}
    assert visuals["v1"].hidden
    assert "Только таблица" in visuals["v1"].bookmarks
    assert "Только таблица" in visuals["v2"].bookmarks


def test_bookmark_section_in_document(bookmark_result):
    """Раздел «Закладки» есть и перечисляет, что меняет закладка."""
    sections = {section.name: section for section in build_sections(bookmark_result)}
    assert "Закладки" in sections
    section = sections["Закладки"]
    assert section.headers == ["Закладка", "Лист", "Что меняет",
                               "Скрывает", "Показывает"]
    row = section.rows[0]
    assert row[0] == "Только таблица"
    assert row[1] == "Основная"
    assert "скрывает: 1" in row[2]
    assert "показывает: 1" in row[2]
    assert "фильтров: 1" in row[2]


def test_no_bookmark_section_without_bookmarks(sample_result):
    """У отчёта без закладок раздела нет."""
    names = [section.name for section in build_sections(sample_result)]
    assert "Закладки" not in names
