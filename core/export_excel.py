"""Выгрузка документации в Excel.

Одна книга: «Содержание отчета», разделы документации и по листу макета на
каждый лист отчёта. В листе макета сверху — структурная сетка блоков, ниже —
расположение элементов пропорционально координатам листа.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from openpyxl import Workbook
from openpyxl.cell.cell import Cell
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from core.diff_map import MAP_NAME as DIFF_MAP_NAME
from core.diff_map import build_section as build_diff_map_section
from core.document import Block, Link, RichText, Section, build_document, cell_text
from core.mockup_grid import (
    KIND_HEADER,
    KIND_NOTE,
    KIND_ROW,
    KIND_SECTION,
    KIND_ZONE,
    build_grid,
)
from core.mockup_positional import (excel_block, page_boxes,
                                    render_excel_blocks)
from core.schema import AnalysisResult, PageDoc, mockup_page_anchor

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

# Цвет из условного форматирования: ``#d64550`` или ``rgb(214, 69, 80)``.
_HEX_COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_RGB_COLOR = re.compile(r"^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")


def _color_value(value: Any) -> str:
    """Цвет правила в виде ``#RRGGBB`` или пустая строка."""
    text = str(value or "").strip()
    if _HEX_COLOR.match(text):
        if len(text) == 4:
            text = "#" + "".join(char * 2 for char in text[1:])
        return text.upper()
    match = _RGB_COLOR.match(text)
    if match:
        red, green, blue = (int(match.group(index)) for index in (1, 2, 3))
        return f"#{red:02X}{green:02X}{blue:02X}"
    return ""


def _fill_color(value: Any, default: str = "FFFFFFFF") -> str:
    """Цвет заливки для openpyxl: ``AARRGGBB`` из hex, rgb() или rgba()."""
    color = _color_value(value)
    return "FF" + color.lstrip("#") if color else default


def _contrast_text(color: str) -> str:
    """Цвет текста, отличный от заливки и читаемый на ней."""
    value = color.lstrip("#")
    try:
        red, green, blue = (int(value[index:index + 2], 16)
                            for index in (0, 2, 4))
    except ValueError:
        return "1F2937"
    return "1F2937" if (0.299 * red + 0.587 * green + 0.114 * blue) > 150 \
        else "FFFFFF"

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


def _ensure_styles(workbook: Any) -> None:
    """Зарегистрировать именованные стили книги.

    Именованные стили одинаково выглядят во всех листах и позволяют менять
    оформление в одном месте — и в обычной книге, и в сравнении.
    """
    if "PBI Header" in workbook.named_styles:
        return
    workbook.add_named_style(NamedStyle(
        name="PBI Header", font=HEADER_FONT, fill=HEADER_FILL,
        border=BORDER, alignment=CENTER))
    workbook.add_named_style(NamedStyle(
        name="PBI Group", font=Font(bold=True, color="0B3D66"),
        fill=PatternFill("solid", fgColor="E2EFDA"),
        border=BORDER, alignment=WRAP))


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


def _register(anchor: str, target: Tuple[str, int],
              id_cells: Dict[str, Tuple[str, int]],
              problems: Optional[List[str]] = None) -> None:
    """Зарегистрировать якорь; повтор (тот же id) — в список проблем."""
    if anchor in id_cells:
        if problems is not None:
            problems.append(
                f"Дубликат id «{anchor}»: переход откроет только первый.")
        return
    id_cells[anchor] = target


def _write_block(ws: Worksheet, section: Section, block: Block, row_index: int,
                 id_cells: Dict[str, Tuple[str, int]],
                 pending: List[Tuple[Cell, str]],
                 problems: Optional[List[str]] = None) -> int:
    """Записать группу строк с её заголовком; вернуть следующую свободную строку."""
    width = max(len(section.headers), 1)
    if block.title:
        if block.anchor:
            _register(block.anchor, (ws.title, row_index), id_cells, problems)
        fill = PatternFill("solid", fgColor="E2EFDA")
        for column_index in range(1, width + 1):
            cell = ws.cell(row=row_index, column=column_index)
            cell.fill = fill
            cell.border = BORDER
        title_cell = ws.cell(row=row_index, column=1, value=block.title)
        title_cell.font = Font(bold=True, color="0B3D66")
        if block.link:
            # Название визуала — переход к его блоку на макете листа.
            pending.append((title_cell, block.link))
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

    color_column = None
    if section.name == "Условное форматирование":
        color_column = next((index + 1
                             for index, header in enumerate(section.headers)
                             if header == "Цвет"), None)
    for offset, row in enumerate(block.rows):
        anchor = block.anchors[offset] if offset < len(block.anchors) else ""
        if anchor:
            _register(anchor, (ws.title, row_index), id_cells, problems)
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
            if color_column is not None and column_index == color_column:
                # Ячейка закрашена самим цветом правила; значение остаётся,
                # но пишется контрастным цветом.
                color = _color_value(cell_text(value))
                if color:
                    cell.fill = PatternFill("solid", fgColor=_fill_color(color))
                    cell.font = Font(bold=True,
                                     color="FF" + _contrast_text(color))
        row_index += 1

    for child in block.blocks:
        row_index = _write_block(ws, section, child, row_index, id_cells,
                                 pending, problems)
    return row_index


def _write_section(ws: Worksheet, section: Section,
                   id_cells: Dict[str, Tuple[str, int]],
                   problems: Optional[List[str]] = None) -> List[Tuple[Cell, str]]:
    """Записать раздел; вернуть ячейки-ссылки для второго прохода."""
    pending: List[Tuple[Cell, str]] = []
    _ensure_styles(ws.parent)
    for column_index, header in enumerate(section.headers, start=1):
        cell = ws.cell(row=1, column=column_index, value=str(header))
        cell.style = "PBI Header"

    row_index = 2
    for block in section.blocks:
        row_index = _write_block(ws, section, block, row_index, id_cells,
                                 pending, problems)

    ws.freeze_panes = "A2"
    if section.count:
        # Автофильтр нужен и у разделов с группами (таблицы, меры, листы).
        ws.auto_filter.ref = (f"A1:{get_column_letter(len(section.headers))}"
                              f"{ws.max_row}")
    _set_widths(ws, section.headers, section.rows)
    return pending


def _write_grid(ws: Worksheet, start_row: int, page: PageDoc,
                pending: Optional[List[Tuple[Cell, str]]] = None,
                id_cells: Optional[Dict[str, Tuple[str, int]]] = None,
                problems: Optional[List[str]] = None) -> int:
    """Структурная сетка листа; вернуть следующую свободную строку.

    Якоря строк регистрируются: на них ведут ссылки из «Фильтров» — раздела
    «Визуальные элементы» в документе со структурой больше нет.
    """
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
        if grid_row.anchor and id_cells is not None:
            _register(grid_row.anchor, (ws.title, row), id_cells, problems)
        row += 1
    return row + 1


def _write_positional(ws: Worksheet, start_row: int, page: PageDoc,
                      start_column: int = POSITIONAL_COLUMN,
                      id_cells: Optional[Dict[str, Tuple[str, int]]] = None
                      ) -> int:
    """Расположение элементов: заливка ячеек пропорционально координатам.

    Макет рисуется правее структурной сетки: у сетки широкие колонки, у
    «холста» — узкие, а ширина колонки в Excel задаётся на весь лист.
    """
    from core.mockup_positional import page_visual_count

    row = start_row
    title = ws.cell(row=row, column=start_column,
                    value=(f"Расположение ({page.size}) · "
                           f"визуальных элементов: {page_visual_count(page)}"))
    title.font = TITLE_FONT
    row += 1

    for column_index in range(start_column, start_column + POSITIONAL_COLUMNS):
        ws.column_dimensions[get_column_letter(column_index)].width = 3.2
    for offset in range(POSITIONAL_ROWS):
        ws.row_dimensions[row + offset].height = 15

    for (block_row, block_column, height, width, label, color,
         box_id) in render_excel_blocks(page):
        fill = PatternFill("solid", fgColor=_fill_color(color))
        for row_offset in range(height):
            for column_offset in range(width):
                cell = ws.cell(
                    row=row + block_row - 1 + row_offset,
                    column=start_column + block_column - 1 + column_offset)
                cell.fill = fill
                cell.border = BORDER
                cell.alignment = Alignment(vertical="center", wrap_text=True)
        target_row = row + block_row - 1
        first_cell = ws.cell(row=target_row,
                             column=start_column + block_column - 1,
                             value=label)
        first_cell.font = Font(size=8, bold=True, color="1F2430")
        first_cell.alignment = Alignment(wrap_text=True, vertical="top")
        if id_cells is not None and box_id:
            _register(box_id, (ws.title, target_row), id_cells)
    # Скрытые визуалы на холсте не рисуются, но ссылки из структуры ведут
    # на их место: без регистрации переходы в Excel были бы битыми.
    if id_cells is not None:
        for box in page_boxes(page, include_hidden=True):
            if box.hidden and box.box_id:
                block_row, _column, _height, _width = excel_block(box)
                _register(box.box_id, (ws.title, row + block_row - 1),
                          id_cells)
    return row + POSITIONAL_ROWS


def _resolve_links(pending: Sequence[Tuple[Cell, str]],
                   id_cells: Dict[str, Tuple[str, int]],
                   section_sheets: Optional[Dict[str, str]] = None,
                   problems: Optional[List[str]] = None) -> None:
    missing: List[str] = []
    for cell, href in pending:
        anchor = str(href or "").lstrip("#")
        if section_sheets and anchor in section_sheets:
            cell.hyperlink = f"#'{section_sheets[anchor]}'!A1"
            cell.font = Font(color="0078D4", underline="single")
            continue
        target = id_cells.get(anchor)
        if target is None:
            if anchor not in missing:
                missing.append(anchor)
            continue
        sheet, row = target
        cell.hyperlink = f"#'{sheet}'!A{row}"
        cell.font = Font(color="0078D4", underline="single")
    if problems is not None:
        problems.extend(f"Битая ссылка: #{anchor}" for anchor in missing)


def export_excel(result: AnalysisResult, path: str, focus: str = "",
                 mockup: bool = True,
                 problems: Optional[List[str]] = None) -> str:
    """Записать книгу документации и вернуть путь к файлу.

    Если передан ``problems``, в него попадут найденные при самопроверке
    дефекты ссылок: дубликат id и ссылка без цели.
    """
    sections = build_document(result, focus,
                              mockup="both" if mockup else "none")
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
        pending.extend(_write_section(ws, section, id_cells, problems))

    if mockup and result.report.has_report_layer:
        for page in result.report.pages:
            ws = workbook.create_sheet(sheet_title(f"Макет {page.name}", used_titles))
            # «Листы» ссылаются на макет листа: в Excel это отдельный лист.
            section_sheets[mockup_page_anchor(page)] = ws.title
            next_row = _write_grid(ws, 1, page, pending, id_cells,
                                   problems)
            _write_positional(ws, next_row, page, id_cells=id_cells)

    _write_outline(workbook, sections, titles)
    _resolve_links(pending, id_cells, section_sheets, problems)

    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    workbook.save(path)
    return path


def default_excel_name(result: AnalysisResult, title: str = "") -> str:
    """Имя файла по умолчанию: ``FSD_<отчёт>_<дата>.xlsx``."""
    from core.export_html import file_stem

    from datetime import datetime

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"FSD_{file_stem(result.stem, title)}_{stamp}.xlsx"


def _write_outline(workbook: Workbook, sections: Sequence[Any],
                   titles: Dict[int, str]) -> None:
    """Лист «Оглавление»: номер, раздел и переход на его лист."""
    ws = workbook.create_sheet("Оглавление", 0)
    ws.cell(row=1, column=1, value="№").font = Font(bold=True)
    ws.cell(row=1, column=2, value="Раздел").font = Font(bold=True)
    for index, section in enumerate(sections, start=1):
        ws.cell(row=index + 1, column=1, value=index)
        cell = ws.cell(row=index + 1, column=2, value=section.name)
        title = titles.get(id(section))
        if title:
            cell.hyperlink = f"#'{title}'!A1"
            cell.font = Font(color="0078D4", underline="single")
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 48
    ws.freeze_panes = "A2"


# Заливка строк «Что изменилось» по виду изменения.
CHANGE_FILLS = {
    "Добавлено": PatternFill("solid", fgColor="D9EAD3"),
    "Удалено": PatternFill("solid", fgColor="F4CCCC"),
    "Изменено": PatternFill("solid", fgColor="FFF2CC"),
    "Переименовано": PatternFill("solid", fgColor="DDEBF7"),
}

# Отдельная ячейка «Критичность»: уровень видно поверх заливки вида.
SEVERITY_FILLS = {
    "Ломающее": PatternFill("solid", fgColor="E06666"),
    "Потенциально ломающее": PatternFill("solid", fgColor="F6B26B"),
    "Безопасное": PatternFill("solid", fgColor="93C47D"),
}


def _add_change_chart(ws: Worksheet, diff: Any) -> None:
    """Диаграмма «Изменения по разделам» на листе сводки."""
    counts = [(section.name, section.count) for section in diff.sections
              if section.name != diff.sections[0].name]
    if not counts:
        return
    ws.cell(row=1, column=8, value="Раздел")
    ws.cell(row=1, column=9, value="Изменений")
    for index, (name, count) in enumerate(counts, start=2):
        ws.cell(row=index, column=8, value=name)
        ws.cell(row=index, column=9, value=count)
    chart = BarChart()
    chart.type = "bar"
    chart.title = "Изменения по разделам"
    data = Reference(ws, min_col=9, min_row=1, max_row=1 + len(counts))
    categories = Reference(ws, min_col=8, min_row=2, max_row=1 + len(counts))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(categories)
    chart.height = 7
    chart.width = 14
    ws.add_chart(chart, "H8")


def _severity_column(ws: Worksheet) -> Optional[int]:
    """Номер колонки «Критичность» по заголовку листа."""
    for cell in ws[1]:
        if str(cell.value or "").strip() == "Критичность":
            return cell.column
    return None


def _paint_changes(ws: Worksheet) -> None:
    """Подсветить строки по виду изменения, а ячейку — по критичности."""
    severity_column = _severity_column(ws)
    for row in ws.iter_rows(min_row=2):
        if len(row) < 2:
            continue
        fill = CHANGE_FILLS.get(row[1].value)
        if fill is None:
            continue
        for cell in row:
            cell.fill = fill
        if severity_column is None or severity_column > len(row):
            continue
        severity = row[severity_column - 1]
        severity_fill = SEVERITY_FILLS.get(str(severity.value or "").strip())
        if severity_fill is None:
            continue
        severity.fill = severity_fill
        severity.font = Font(bold=True, color="FFFFFF")


def export_diff_excel(diff, path: str, mockup: bool = True,
                      problems: Optional[List[str]] = None) -> str:
    """Записать сравнение книгой: изменения, затем полная документация «стало».

    Сначала идут листы изменений (``Сводка изменений`` и ``Изм. <раздел>``,
    строки подсвечены по виду изменения), затем все разделы новой версии и
    её макеты листов. Ссылки проверяются так же, как у документации.
    """
    changes = list(diff.sections)
    document_sections = (build_document(diff.new,
                                       mockup="both" if mockup else "none")
                         if diff.new is not None else [])

    workbook = Workbook()
    workbook.remove(workbook.active)
    used_titles: set = set()
    titles = {}
    for index, section in enumerate(changes):
        name = section.name if index == 0 else f"Изм. {section.name}"
        titles[id(section)] = sheet_title(name, used_titles)
    doc_titles = {id(section): sheet_title(section.name, used_titles)
                  for section in document_sections}
    section_sheets = {section.anchor: doc_titles[id(section)]
                      for section in document_sections if section.anchor}
    id_cells: Dict[str, Tuple[str, int]] = {}
    pending: List[Tuple[Cell, str]] = []

    summary_ws: Optional[Worksheet] = None
    for section in changes:
        ws = workbook.create_sheet(titles[id(section)])
        _write_section(ws, section, id_cells, problems)
        _paint_changes(ws)
        if summary_ws is None:
            summary_ws = ws

    map_section = build_diff_map_section(diff)
    if map_section is not None:
        ws = workbook.create_sheet(sheet_title(DIFF_MAP_NAME, used_titles))
        _write_section(ws, map_section, id_cells, problems)
        _paint_changes(ws)

    for section in document_sections:
        ws = workbook.create_sheet(doc_titles[id(section)])
        pending.extend(_write_section(ws, section, id_cells, problems))

    if mockup and diff.new is not None and diff.new.report.has_report_layer:
        for page in diff.new.report.pages:
            ws = workbook.create_sheet(sheet_title(f"Макет {page.name}",
                                                   used_titles))
            section_sheets[mockup_page_anchor(page)] = ws.title
            next_row = _write_grid(ws, 1, page, pending, id_cells,
                                   problems)
            _write_positional(ws, next_row, page, id_cells=id_cells)

    if summary_ws is not None:
        _add_change_chart(summary_ws, diff)
    _write_outline(workbook, changes + document_sections,
                   {**titles, **doc_titles})
    _resolve_links(pending, id_cells, section_sheets, problems)

    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    workbook.save(path)
    return path
