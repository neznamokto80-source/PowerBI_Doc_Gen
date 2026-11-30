"""Выгрузка документации в Excel.

Одна книга: «Содержание отчета», разделы документации и по листу макета на
каждый лист отчёта. В листе макета сверху — структурная сетка блоков, ниже —
расположение элементов пропорционально координатам листа.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from openpyxl import Workbook
from openpyxl.cell.cell import Cell
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from core.document import Block, Link, RichText, Section, build_document, cell_text
from core.mockup_grid import (
    KIND_HEADER,
    KIND_NOTE,
    KIND_ROW,
    KIND_SECTION,
    KIND_ZONE,
    build_grid,
)
from core.mockup_positional import render_excel_blocks
from core.schema import AnalysisResult, PageDoc

HEADER_FILL = PatternFill("solid", fgColor="001A3D")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
ZEBRA_FILL = PatternFill("solid", fgColor="F5F8FC")
TITLE_FONT = Font(bold=True, size=12, color="00325F")

THIN = Side(style="thin", color="D9DEE7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

# Заливки макета по виду строки
GRID_FILLS = {
    KIND_ZONE: PatternFill("solid", fgColor="BDD7EE"),
    KIND_SECTION: PatternFill("solid", fgColor="E2EFDA"),
    KIND_HEADER: PatternFill("solid", fgColor="D9E1F2"),
    KIND_ROW: PatternFill("solid", fgColor="FFFFFF"),
    KIND_NOTE: PatternFill("solid", fgColor="F2F2F2"),
}

# Колонки, в которых текст — код: их шире и с переносом.
CODE_HEADERS = {
    "Формула (DAX)",
    "Формула (если вычисляемый)",
    "Как создается",
    "DAX-выражение",
    "Выражение M",
    "Правило RLS",
}

MAX_WIDTH = 60
MAX_SHEET_TITLE = 31

# Геометрия листа макета: сетка слева (A–F), «холст» справа (от колонки H).
POSITIONAL_COLUMN = 8
POSITIONAL_COLUMNS = 40
POSITIONAL_ROWS = 26


def sheet_title(name: str, used: set) -> str:
    """Безопасное уникальное имя листа Excel."""
    base = "".join(ch for ch in str(name or "Раздел")
                   if ch.isprintable() and ch not in '\\/:*?"<>|[]')
    base = (base[:MAX_SHEET_TITLE].strip().strip("'") or "Раздел")
    title = base
    number = 2
    while title.casefold() in used:
        suffix = f" ({number})"
        title = base[:MAX_SHEET_TITLE - len(suffix)] + suffix
        number += 1
    used.add(title.casefold())
    return title


def _set_widths(ws: Worksheet, headers: Sequence[str],
                rows: Sequence[Sequence[Any]]) -> None:
    for column_index, header in enumerate(headers, start=1):
        width = len(str(header)) + 2
        for row in rows:
            if column_index - 1 >= len(row):
                continue
            text = cell_text(row[column_index - 1])
            longest = max((len(line) for line in text.splitlines()), default=0)
            width = max(width, longest + 2)
        if header in CODE_HEADERS:
            width = max(width, 60)
        ws.column_dimensions[get_column_letter(column_index)].width = min(width, MAX_WIDTH)


def _write_block(ws: Worksheet, section: Section, block: Block, row_index: int,
                 id_cells: Dict[str, Tuple[str, int]],
                 pending: List[Tuple[Cell, str]]) -> int:
    """Записать группу строк с её заголовком; вернуть следующую свободную строку."""
    width = max(len(section.headers), 1)
    if block.title:
        if block.anchor:
            id_cells.setdefault(block.anchor, (ws.title, row_index))
        fill = PatternFill("solid", fgColor="E2EFDA")
        for column_index in range(1, width + 1):
            cell = ws.cell(row=row_index, column=column_index)
            cell.fill = fill
            cell.border = BORDER
        title_cell = ws.cell(row=row_index, column=1, value=block.title)
        title_cell.font = Font(bold=True, color="0B3D66")
        if block.subtitle and width > 1:
            # Описание — отдельной ячейкой и серым, чтобы не путать с названием.
            subtitle_cell = ws.cell(row=row_index, column=2,
                                    value=f"({block.subtitle})")
            subtitle_cell.font = Font(italic=True, color="6B7280")
        row_index += 1
    if block.note:
        note_cell = ws.cell(row=row_index, column=1, value=block.note)
        note_cell.font = Font(italic=True, color="6B7280")
        row_index += 1

    for offset, row in enumerate(block.rows):
        anchor = block.anchors[offset] if offset < len(block.anchors) else ""
        if anchor:
            id_cells.setdefault(anchor, (ws.title, row_index))
        for column_index, value in enumerate(row, start=1):
            cell = ws.cell(row=row_index, column=column_index)
            if isinstance(value, Link):
                cell.value = cell_text(value)
                pending.append((cell, value.href))
            else:
                cell.value = cell_text(value)
                # Несколько ссылок в одну ячейку Excel не развести: остаётся
                # текст, а в HTML все переходы сохраняются.
                if isinstance(value, RichText):
                    links = [part for part in value.parts if isinstance(part, Link)]
                    if len(links) == 1:
                        pending.append((cell, links[0].href))
            cell.alignment = WRAP
            cell.border = BORDER
            if row_index % 2 == 0:
                cell.fill = ZEBRA_FILL
        row_index += 1

    for child in block.blocks:
        row_index = _write_block(ws, section, child, row_index, id_cells, pending)
    return row_index


def _write_section(ws: Worksheet, section: Section,
                   id_cells: Dict[str, Tuple[str, int]]) -> List[Tuple[Cell, str]]:
    """Записать раздел; вернуть ячейки-ссылки для второго прохода."""
    pending: List[Tuple[Cell, str]] = []
    for column_index, header in enumerate(section.headers, start=1):
        cell = ws.cell(row=1, column=column_index, value=str(header))
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = CENTER
        cell.border = BORDER

    row_index = 2
    for block in section.blocks:
        row_index = _write_block(ws, section, block, row_index, id_cells, pending)

    ws.freeze_panes = "A2"
    if section.count and not any(block.title for block in section.blocks):
        ws.auto_filter.ref = (f"A1:{get_column_letter(len(section.headers))}"
                              f"{section.count + 1}")
    _set_widths(ws, section.headers, section.rows)
    return pending


def _write_grid(ws: Worksheet, start_row: int, page: PageDoc,
                pending: Optional[List[Tuple[Cell, str]]] = None) -> int:
    """Структурная сетка листа; вернуть следующую свободную строку."""
    row = start_row
    title = ws.cell(row=row, column=1, value="Структура")
    title.font = TITLE_FONT
    row += 1

    for grid_row in build_grid(page):
        fill = GRID_FILLS.get(grid_row.kind)
        if grid_row.kind == KIND_ZONE:
            cell = ws.cell(row=row, column=1, value=" · ".join(grid_row.cells))
            if fill is not None:
                cell.fill = fill
            cell.font = Font(bold=True, color="0B3D66")
            cell.alignment = WRAP
            row += 1
            continue
        for column_index, value in enumerate(grid_row.cells, start=1):
            cell = ws.cell(row=row, column=column_index, value=value)
            if fill is not None:
                cell.fill = fill
            cell.alignment = WRAP
            cell.border = BORDER
            if grid_row.kind in (KIND_SECTION, KIND_HEADER):
                cell.font = Font(bold=True)
            href = (grid_row.links[column_index - 1]
                    if column_index - 1 < len(grid_row.links) else "")
            if href and pending is not None:
                pending.append((cell, href))
        row += 1
    return row + 1


def _write_positional(ws: Worksheet, start_row: int, page: PageDoc,
                      start_column: int = POSITIONAL_COLUMN) -> int:
    """Расположение элементов: заливка ячеек пропорционально координатам.

    Макет рисуется правее структурной сетки: у сетки широкие колонки, у
    «холста» — узкие, а ширина колонки в Excel задаётся на весь лист.
    """
    row = start_row
    title = ws.cell(row=row, column=start_column,
                    value=f"Расположение ({page.size})")
    title.font = TITLE_FONT
    row += 1

    for column_index in range(start_column, start_column + POSITIONAL_COLUMNS):
        ws.column_dimensions[get_column_letter(column_index)].width = 3.2
    for offset in range(POSITIONAL_ROWS):
        ws.row_dimensions[row + offset].height = 15

    for block_row, block_column, height, width, label, color in render_excel_blocks(page):
        fill = PatternFill("solid", fgColor=(color or "#FFFFFF").lstrip("#").upper())
        for row_offset in range(height):
            for column_offset in range(width):
                cell = ws.cell(
                    row=row + block_row - 1 + row_offset,
                    column=start_column + block_column - 1 + column_offset)
                cell.fill = fill
                cell.border = BORDER
                cell.alignment = Alignment(vertical="center", wrap_text=True)
        first_cell = ws.cell(row=row + block_row - 1,
                             column=start_column + block_column - 1,
                             value=label)
        first_cell.font = Font(size=8, bold=True, color="1F2430")
        first_cell.alignment = Alignment(wrap_text=True, vertical="top")
    return row + POSITIONAL_ROWS


def _resolve_links(pending: Sequence[Tuple[Cell, str]],
                   id_cells: Dict[str, Tuple[str, int]],
                   section_sheets: Optional[Dict[str, str]] = None) -> None:
    for cell, href in pending:
        anchor = str(href or "").lstrip("#")
        if section_sheets and anchor in section_sheets:
            cell.hyperlink = f"#'{section_sheets[anchor]}'!A1"
            cell.font = Font(color="0078D4", underline="single")
            continue
        target = id_cells.get(anchor)
        if target is None:
            continue
        sheet, row = target
        cell.hyperlink = f"#'{sheet}'!A{row}"
        cell.font = Font(color="0078D4", underline="single")


def export_excel(result: AnalysisResult, path: str, focus: str = "",
                 mockup: bool = True) -> str:
    """Записать книгу документации и вернуть путь к файлу."""
    sections = build_document(result, focus)
    workbook = Workbook()
    workbook.remove(workbook.active)
    used_titles: set = set()
    titles = {id(section): sheet_title(section.name, used_titles)
              for section in sections}
    section_sheets = {section.anchor: titles[id(section)]
                      for section in sections if section.anchor}
    id_cells: Dict[str, Tuple[str, int]] = {}
    pending: List[Tuple[Cell, str]] = []

    for section in sections:
        ws = workbook.create_sheet(titles[id(section)])
        pending.extend(_write_section(ws, section, id_cells))

    if mockup and result.report.has_report_layer:
        for page in result.report.pages:
            ws = workbook.create_sheet(sheet_title(f"Макет {page.name}", used_titles))
            next_row = _write_grid(ws, 1, page, pending)
            _write_positional(ws, next_row, page)

    _resolve_links(pending, id_cells, section_sheets)

    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    workbook.save(path)
    return path


def default_excel_name(result: AnalysisResult) -> str:
    """Имя файла по умолчанию: ``pbi_report_<файл>_<дата>.xlsx``."""
    from datetime import datetime

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"pbi_report_{result.stem or 'report'}_{stamp}.xlsx"
