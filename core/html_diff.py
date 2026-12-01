"""Сравнение двух HTML-выгрузок документации.

Раздел «Сравнение» умеет работать не только с ``.pbit``/``.pbix``: если
передать два HTML-файла, сделанных этим же приложением, документы
разбираются обратно в разделы, группы и строки и сравниваются по тем же
правилам — объект, изменение, поле, было/стало.

Формат фрагмента известен и стабилен: ``<section id=...><h2>Имя</h2>``,
внутри — раскрывающиеся группы ``<details><summary>Название</summary>``
с таблицами. Группа даёт контекст строки («Продажи · Сумма»), поэтому
одинаковые имена в разных таблицах не путаются.
"""
from __future__ import annotations

import os
import re
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple

from core.diff import (ADDED, CHANGED, HEADERS, REMOVED, DiffResult,
                       _summary_section)
from core.document import Section, build_document, cell_text
from core.schema import AnalysisResult, section_anchor
from core.severity import classify

CONTENTS_NAME = "Содержание отчета"
MOCKUP_PREFIX = "mockup-"
LINEAGE_NAMES = {"Линейдж", "Lineage_Upstream", "Lineage_Downstream"}
NO_SECTIONS = ("В файле нет разделов документации — это не HTML-выгрузка "
               "PowerBI DocGen.")

# Заголовки групп бывают с числом: «Столбцы · 3». Число меняется от версии
# к версии и не должно становиться частью ключа строки.
_GROUP_COUNT = re.compile(r"\s·\s\d+$")


def _clean(text: str) -> str:
    return " ".join(str(text or "").split())


class _DocParser(HTMLParser):
    """Разбор собственного HTML-фрагмента: разделы → группы → строки."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.sections: List[Dict[str, Any]] = []
        self._section: Optional[Dict[str, Any]] = None
        self._groups: List[str] = []
        self._h2 = False
        self._name: List[str] = []
        self._summary = False
        self._summary_text: List[str] = []
        self._skip = 0
        self._table: Optional[Dict[str, Any]] = None
        self._row: Optional[List[str]] = None
        self._cell: Optional[List[str]] = None
        self._thead = False

    # -------------------------------------------------------------- #
    #  HTMLParser API
    # -------------------------------------------------------------- #

    def handle_starttag(self, tag: str, attrs) -> None:
        attributes = dict(attrs)
        if tag == "section":
            if self._section is None:
                self._section = {"id": attributes.get("id", ""),
                                 "name": "", "tables": []}
            return
        if self._section is None:
            return
        if tag == "details":
            self._groups.append("")
        elif tag == "summary":
            self._summary, self._summary_text = True, []
        elif tag == "span" and "pbi-group-desc" in (attributes.get("class") or ""):
            self._skip += 1
        elif tag == "h2":
            self._h2, self._name = True, []
        elif tag == "table":
            group = " · ".join(_GROUP_COUNT.sub("", part)
                               for part in self._groups if part)
            self._table = {"group": group, "headers": [], "rows": []}
        elif tag == "thead":
            self._thead = True
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag == "section" and self._section is not None:
            self.sections.append(self._section)
            self._section = None
            return
        if self._section is None:
            return
        if tag == "summary" and self._summary:
            self._summary = False
            text = _clean("".join(self._summary_text))
            if self._groups:
                self._groups[-1] = text
        elif tag == "span" and self._skip:
            self._skip -= 1
        elif tag == "details":
            if self._groups:
                self._groups.pop()
        elif tag == "h2" and self._h2:
            self._h2 = False
            self._section["name"] = _clean("".join(self._name))
        elif tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                # Без склейки через пробел: текст ячейки может состоять из
                # нескольких фрагментов (ссылка внутри формулы), и вставка
                # пробелов давала ложные различия.
                self._row.append(_clean("".join(self._cell)))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._table is not None and self._row:
                if self._thead and not self._table["headers"]:
                    self._table["headers"] = self._row
                else:
                    self._table["rows"].append(self._row)
            self._row = None
        elif tag == "thead":
            self._thead = False
        elif tag == "table" and self._table is not None:
            if self._table["headers"] or self._table["rows"]:
                self._section["tables"].append(self._table)
            self._table = None

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._summary:
            self._summary_text.append(data)
        elif self._h2:
            self._name.append(data)
        elif self._cell is not None:
            self._cell.append(data)


def parse_document(path: str) -> List[Dict[str, Any]]:
    """Разделы HTML-выгрузки: ``id``, имя и таблицы с группами."""
    parser = _DocParser()
    with open(path, encoding="utf-8", errors="replace") as handle:
        parser.feed(handle.read())
    parser.close()
    return parser.sections


def _section_tables(path: str) -> Dict[str, List[Dict[str, Any]]]:
    """Таблицы по разделам; макеты и «Содержание» не сравниваются."""
    found: Dict[str, List[Dict[str, Any]]] = {}
    for section in parse_document(path):
        name = section["name"]
        if (not name or name == CONTENTS_NAME
                or str(section["id"]).startswith(MOCKUP_PREFIX)):
            continue
        found.setdefault(name, []).extend(section["tables"])
    return found


def _rows(tables: List[Dict[str, Any]]) -> Dict[str, Tuple[List[str], List[str]]]:
    """Строки раздела по ключу «группа · объект» (повторы нумеруются)."""
    rows: Dict[str, Tuple[List[str], List[str]]] = {}
    counts: Dict[str, int] = {}
    for table in tables:
        headers = table["headers"]
        group = table.get("group", "")
        for cells in table["rows"]:
            text = next((cell for cell in cells if cell), "")
            if not text:
                continue
            base = f"{group} · {text}" if group else text
            counts[base] = counts.get(base, 0) + 1
            key = base if counts[base] == 1 else f"{base} #{counts[base]}"
            rows[key] = (headers, cells)
    return rows


def _compare_section(name: str, old_tables: List[Dict[str, Any]],
                     new_tables: List[Dict[str, Any]]) -> Optional[Section]:
    """Раздел «Что изменилось» по строкам одного раздела документа."""
    old_rows = _rows(old_tables)
    new_rows = _rows(new_tables)

    added = [[key, ADDED, "", "", ""]
             for key in sorted(set(new_rows) - set(old_rows))]
    removed = [[key, REMOVED, "", "", ""]
               for key in sorted(set(old_rows) - set(new_rows))]
    changed: List[List[Any]] = []
    for key in sorted(set(old_rows) & set(new_rows)):
        old_headers, old_cells = old_rows[key]
        headers, cells = new_rows[key]
        headers = headers or old_headers
        for index in range(max(len(old_cells), len(cells))):
            was = old_cells[index] if index < len(old_cells) else ""
            now = cells[index] if index < len(cells) else ""
            if was == now:
                continue
            field = (headers[index] if index < len(headers)
                     else f"Колонка {index + 1}")
            changed.append([key, CHANGED, field, was, now])

    if not (added or removed or changed):
        return None
    section = Section(name, HEADERS)
    section.anchor = section_anchor(name)
    block = section.add_block(
        title=f"{name} · +{len(added)} / ~{len(changed)} / −{len(removed)}")
    for row in added + removed + changed:
        block.add(row)
    for row in block.rows:
        field_name = str(row[2]) if len(row) > 2 else ""
        row.append(classify(str(row[1]), name, field_name, False, False))
    return section


def _result_tables(result: AnalysisResult) -> Dict[str, List[Dict[str, Any]]]:
    """Документ разбора .pbit/.pbix в том же виде, что и HTML-выгрузка.

    Нужен для сравнения HTML с файлом Power BI в любом направлении: обе
    стороны приводятся к «раздел → группы → строки» и сравниваются одинаково.
    """
    found: Dict[str, List[Dict[str, Any]]] = {}
    for section in build_document(result):
        if section.name in LINEAGE_NAMES or section.name == CONTENTS_NAME:
            continue
        tables: List[Dict[str, Any]] = []

        def walk(block, groups: List[str]) -> None:
            title = _GROUP_COUNT.sub("", block.title or "")
            own_groups = groups + ([title] if title else [])
            group = " · ".join(part for part in own_groups if part)
            if block.rows:
                tables.append({
                    "group": group,
                    "headers": list(section.headers),
                    "rows": [[_clean(cell_text(value)) for value in row]
                             for row in block.rows],
                })
            for child in block.blocks:
                walk(child, own_groups)

        for block in section.blocks:
            walk(block, [])
        found.setdefault(section.name, []).extend(tables)
    return found


def _source_tables(source: Any) -> Tuple[Dict[str, List[Dict[str, Any]]],
                                         Optional[AnalysisResult], str]:
    """Таблицы, разбор (если есть) и подпись источника.

    Источник — HTML-выгрузка, снапшот JSON, уже разобранный отчёт или путь
    к .pbit/.pbix.
    """
    if isinstance(source, AnalysisResult):
        return _result_tables(source), source, source.file_name
    path = str(source)
    if path.lower().endswith((".html", ".htm")):
        return _section_tables(path), None, os.path.basename(path)
    if path.lower().endswith(".json"):
        from core.snapshot import load_snapshot

        result = load_snapshot(path)
        return _result_tables(result), result, result.file_name
    from core.analyzer import analyze

    result = analyze(path)
    return _result_tables(result), result, result.file_name


def compare_sources(old: Any, new: Any) -> DiffResult:
    """Сравнить два источника: HTML-выгрузки и (или) отчёты Power BI.

    HTML допускается и в «было», и в «стало», в том числе в паре с .pbit:
    обе стороны приводятся к разделам документации.
    """
    old_sections, old_result, old_label = _source_tables(old)
    new_sections, new_result, new_label = _source_tables(new)
    if not old_sections and not new_sections:
        raise ValueError(NO_SECTIONS)

    names: List[str] = []
    for name in list(new_sections) + list(old_sections):
        if name not in names:
            names.append(name)

    sections: List[Section] = []
    for name in names:
        section = _compare_section(name, old_sections.get(name, []),
                                   new_sections.get(name, []))
        if section is not None:
            sections.append(section)

    diff = DiffResult(old=old_result, new=new_result, old_label=old_label,
                      new_label=new_label, sections=sections)
    diff.sections.insert(0, _summary_section(diff))
    return diff


def compare_html(old_path: str, new_path: str) -> DiffResult:
    """Сравнить две HTML-выгрузки документации (совместимая обёртка)."""
    return compare_sources(old_path, new_path)
