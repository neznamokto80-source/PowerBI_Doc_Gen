"""Самопроверка ссылок и якорей: дубликаты id и переходы без цели."""
from __future__ import annotations

import re
from pathlib import Path

from core.export_excel import export_excel
from core.export_html import build_html, export_html
from core.linkcheck import check_html, check_targets


def test_check_targets_finds_duplicate_and_dead_link():
    problems = check_targets(["a", "a", "b"], ["a", "c"])
    assert any("Дубликат" in item and "«a»" in item for item in problems)
    assert any("#c" in item for item in problems)
    assert not any("#a" in item for item in problems)


def test_check_targets_flags_empty_id():
    assert any("Пустой id" in item for item in check_targets([""], []))


def test_html_links_of_sample_document_are_intact(sample_result):
    assert check_html(build_html(sample_result)) == []


def test_duplicate_ids_and_dead_links_are_reported():
    html = '<i id="row-A1"></i><i id="row-A1"></i><a href="#row-A2">x</a>'
    assert check_html(html) == [
        "Дубликат id «row-A1»: встречается 2 раза — переход откроет только первый.",
        "Битая ссылка: #row-A2",
    ]


def test_quirk_template_exports_intact_links(quirk_result, tmp_path):
    """Пустые id листа и визуалов, служебный field_id — переходы целые."""
    problems: list = []
    path = export_html(quirk_result, str(tmp_path / "doc.html"),
                       problems=problems)
    assert problems == []

    html = Path(path).read_text(encoding="utf-8")
    assert check_html(html) == []
    ids = re.findall(r'\bid="([^"]*)"', html)
    assert len(ids) == len(set(ids))
    assert "#row-field" not in html

    excel_problems: list = []
    export_excel(quirk_result, str(tmp_path / "doc.xlsx"),
                 problems=excel_problems)
    assert excel_problems == []
