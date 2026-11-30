"""Ссылки в «Технической документации»: относительные пути и папки."""
from __future__ import annotations

from pathlib import Path

from gui.views.help import resolve_doc_link

ROOT = Path(__file__).resolve().parents[1]


def test_module_link_from_technical_index():
    technical = ROOT / "docs" / "TECHNICAL.md"
    target = ROOT / "docs" / "modules" / "core" / "diff.md"
    resolved = resolve_doc_link(str(technical), "modules/core/diff.md", str(ROOT))
    assert Path(resolved).resolve() == target.resolve()


def test_back_link_from_module_page():
    module = ROOT / "docs" / "modules" / "core" / "diff.md"
    technical = ROOT / "docs" / "TECHNICAL.md"
    resolved = resolve_doc_link(str(module), "../../TECHNICAL.md", str(ROOT))
    assert Path(resolved).resolve() == technical.resolve()


def test_folder_link_opens_index():
    technical = ROOT / "docs" / "TECHNICAL.md"
    index = ROOT / "docs" / "modules" / "core" / "index.md"
    resolved = resolve_doc_link(str(technical), "modules/core/", str(ROOT))
    assert Path(resolved).resolve() == index.resolve()


def test_external_and_missing_links_are_not_files():
    technical = ROOT / "docs" / "TECHNICAL.md"
    assert resolve_doc_link(str(technical), "https://example.com", str(ROOT)) == ""
    assert resolve_doc_link(str(technical), "missing.md", str(ROOT)) == ""
    assert resolve_doc_link(str(technical), "", str(ROOT)) == ""
