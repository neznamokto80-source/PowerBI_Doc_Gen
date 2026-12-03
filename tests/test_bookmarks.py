"""Закладки отчёта: разбор ``config.bookmarks`` и раздел документа."""
from __future__ import annotations

from core.document import build_sections
from core.mockup_positional import _apply_alternative_groups, render_html
from core.schema import BookmarkDoc, PageDoc, VisualDoc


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
    assert section.headers == ["Закладка", "Группа", "Лист", "Что меняет",
                               "Скрывает", "Показывает"]
    row = section.rows[0]
    assert row[0] == "Только таблица"
    assert row[1] == "—"
    assert row[2] == "Основная"
    assert "скрывает: 1" in row[3]
    assert "показывает: 1" in row[3]
    assert "фильтров: 1" in row[3]


def test_no_bookmark_section_without_bookmarks(sample_result):
    """У отчёта без закладок раздела нет."""
    names = [section.name for section in build_sections(sample_result)]
    assert "Закладки" not in names


def test_bookmark_group_and_children_are_parsed(grouped_bookmark_result):
    """Группа без своего состояния не теряется, а получает детей."""
    bookmarks = grouped_bookmark_result.report.bookmarks
    assert [item.display_name for item in bookmarks] == [
        "График или таблица", "Таблица", "Диаграмма"]
    group = bookmarks[0]
    assert group.is_group
    assert len(group.children) == 2
    assert group.page_name == "Основная"
    assert group.hidden_visuals == ["v2"]
    assert group.shown_visuals == ["v1"]
    assert [child.group_name for child in group.children] == [
        "График или таблица", "График или таблица"]


def test_mockup_shows_only_group_control(grouped_bookmark_result):
    """На макете один переключатель группы, без дочерних кнопок."""
    page = grouped_bookmark_result.report.pages[0]
    assert [item.display_name for item in page.bookmark_controls] == [
        "График или таблица"]
    html = render_html(page)
    assert html.count('class="mockup-bookmark"') == 1
    assert "data-states=" in html
    assert "data-cycle=\"-1\"" in html
    assert "data-targets=" in html
    assert ">График или таблица</button>" in html
    assert "Таблица" in html and "Диаграмма" in html


def test_alternative_groups_switch_by_layer():
    """Закладка с несколькими группами переключает их, не трогая остальное."""
    page = PageDoc(page_id="p", display_name="Лист")
    page.visuals = [
        VisualDoc(visual_id="g1", internal_id="g1", visual_type="group",
                  is_group=True, z=1),
        VisualDoc(visual_id="g2", internal_id="g2", visual_type="group",
                  is_group=True, z=2),
        VisualDoc(visual_id="v1", internal_id="v1", visual_type="chart",
                  parent_group_id="g1"),
        VisualDoc(visual_id="v2", internal_id="v2", visual_type="table",
                  parent_group_id="g2"),
    ]
    bookmark = BookmarkDoc(name="bm", display_name="Группы",
                           targets=["g1", "g2", "v1", "v2"])
    states = [{"h": [], "s": []}, {"h": [], "s": []}]
    _apply_alternative_groups(page, bookmark, states)
    assert states[0]["s"] == ["v1"]
    assert states[0]["h"] == ["v2"]
    assert states[1]["s"] == ["v2"]
    assert states[1]["h"] == ["v1"]


def test_bookmark_group_in_document_has_children(grouped_bookmark_result):
    """В разделе документа группа стоит над своими составляющими."""
    section = {item.name: item for item in
               build_sections(grouped_bookmark_result)}["Закладки"]
    assert section.headers[1] == "Группа"
    assert section.rows[0][0] == "▾ График или таблица"
    assert section.rows[0][1] == "—"
    assert "группа: 2 закладки" in section.rows[0][3]
    assert section.rows[1][0] == "↳ Таблица"
    assert section.rows[1][1] == "График или таблица"
    assert section.rows[2][0] == "↳ Диаграмма"
