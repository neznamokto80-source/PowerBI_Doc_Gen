# `core/export_excel.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.export_excel`

**Назначение:** Выгрузка документации в Excel.

## Описание

Выгрузка документации в Excel.

Одна книга: «Содержание отчета», разделы документации и по листу макета на
каждый лист отчёта. В листе макета сверху — структурная сетка блоков, ниже —
расположение элементов пропорционально координатам листа.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import re`
- `from typing import Any, Dict, List, Optional, Sequence, Tuple`

**Внешние пакеты:**

- `from openpyxl import Workbook`
- `from openpyxl.cell.cell import Cell`
- `from openpyxl.chart import BarChart, Reference`
- `from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side`
- `from openpyxl.utils import get_column_letter`
- `from openpyxl.worksheet.worksheet import Worksheet`

**Модули проекта:**

- from [`core.diff_map`](diff_map.md) import MAP_NAME as DIFF_MAP_NAME
- from [`core.diff_map`](diff_map.md) import build_section as build_diff_map_section
- from [`core.document`](document.md) import Block, Link, RichText, Section, build_document, cell_text
- from [`core.mockup_grid`](mockup_grid.md) import KIND_HEADER, KIND_NOTE, KIND_ROW, KIND_SECTION, KIND_ZONE, build_grid
- from [`core.mockup_positional`](mockup_positional.md) import excel_block, page_boxes, render_excel_blocks
- from [`core.schema`](schema.md) import AnalysisResult, PageDoc, mockup_page_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `HEADER_FILL` | `PatternFill('solid', fgColor='001A3D')` |
| `HEADER_FONT` | `Font(color='FFFFFF', bold=True, size=11)` |
| `ZEBRA_FILL` | `PatternFill('solid', fgColor='F5F8FC')` |
| `TITLE_FONT` | `Font(bold=True, size=12, color='00325F')` |
| `THIN` | `Side(style='thin', color='D9DEE7')` |
| `BORDER` | `Border(left=THIN, right=THIN, top=THIN, bottom=THIN)` |
| `WRAP` | `Alignment(wrap_text=True, vertical='top')` |
| `CENTER` | `Alignment(horizontal='center', vertical='center', wrap_text=True)` |
| `GRID_FILLS` | `{KIND_ZONE: PatternFill('solid', fgColor='BDD7EE'), KIND_SECTION: PatternFill('s` |
| `CODE_HEADERS` | `{'Формула (DAX)', 'Формула (если вычисляемый)', 'Как создается', 'DAX-выражение'` |
| `MAX_WIDTH` | `60` |
| `MAX_SHEET_TITLE` | `31` |
| `_HEX_COLOR` | `re.compile('^#(?:[0-9a-fA-F]{3}\|[0-9a-fA-F]{6})$')` |
| `_RGB_COLOR` | `re.compile('^rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)')` |
| `POSITIONAL_COLUMN` | `8` |
| `POSITIONAL_COLUMNS` | `40` |
| `POSITIONAL_ROWS` | `26` |
| `CHANGE_FILLS` | `{'Добавлено': PatternFill('solid', fgColor='D9EAD3'), 'Удалено': PatternFill('so` |
| `SEVERITY_FILLS` | `{'Ломающее': PatternFill('solid', fgColor='E06666'), 'Потенциально ломающее': Pa` |

## `_color_value()`

*Сигнатура:*

```python
def _color_value(value: Any) -> str
```

Цвет правила в виде ``#RRGGBB`` или пустая строка.

## `_fill_color()`

*Сигнатура:*

```python
def _fill_color(value: Any, default: str='FFFFFFFF') -> str
```

Цвет заливки для openpyxl: ``AARRGGBB`` из hex, rgb() или rgba().

## `_contrast_text()`

*Сигнатура:*

```python
def _contrast_text(color: str) -> str
```

Цвет текста, отличный от заливки и читаемый на ней.

## `sheet_title()`

*Сигнатура:*

```python
def sheet_title(name: str, used: set) -> str
```

Безопасное уникальное имя листа Excel.

## `_ensure_styles()`

*Сигнатура:*

```python
def _ensure_styles(workbook: Any) -> None
```

Зарегистрировать именованные стили книги.

Именованные стили одинаково выглядят во всех листах и позволяют менять
оформление в одном месте — и в обычной книге, и в сравнении.

## `_set_widths()`

*Сигнатура:*

```python
def _set_widths(ws: Worksheet, headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> None
```

Вспомогательная функция «set widths»: устанавливает. Принимает: `ws`, `headers`, `rows`. Возвращает `None`. Вызывает: `cell_text`. Вызывается из: `_write_section`. Структура: ветвлений: 2, циклов: 2, строк: 13.

## `_register()`

*Сигнатура:*

```python
def _register(anchor: str, target: Tuple[str, int], id_cells: Dict[str, Tuple[str, int]], problems: Optional[List[str]]=None) -> None
```

Зарегистрировать якорь; повтор (тот же id) — в список проблем.

## `_write_block()`

*Сигнатура:*

```python
def _write_block(ws: Worksheet, section: Section, block: Block, row_index: int, id_cells: Dict[str, Tuple[str, int]], pending: List[Tuple[Cell, str]], problems: Optional[List[str]]=None) -> int
```

Записать группу строк с её заголовком; вернуть следующую свободную строку.

## `_write_section()`

*Сигнатура:*

```python
def _write_section(ws: Worksheet, section: Section, id_cells: Dict[str, Tuple[str, int]], problems: Optional[List[str]]=None) -> List[Tuple[Cell, str]]
```

Записать раздел; вернуть ячейки-ссылки для второго прохода.

## `_write_grid()`

*Сигнатура:*

```python
def _write_grid(ws: Worksheet, start_row: int, page: PageDoc, pending: Optional[List[Tuple[Cell, str]]]=None, id_cells: Optional[Dict[str, Tuple[str, int]]]=None, problems: Optional[List[str]]=None) -> int
```

Структурная сетка листа; вернуть следующую свободную строку.

Якоря строк регистрируются: на них ведут ссылки из «Фильтров» — раздела
«Визуальные элементы» в документе со структурой больше нет.

## `_write_positional()`

*Сигнатура:*

```python
def _write_positional(ws: Worksheet, start_row: int, page: PageDoc, start_column: int=POSITIONAL_COLUMN, id_cells: Optional[Dict[str, Tuple[str, int]]]=None) -> int
```

Расположение элементов: заливка ячеек пропорционально координатам.

Макет рисуется правее структурной сетки: у сетки широкие колонки, у
«холста» — узкие, а ширина колонки в Excel задаётся на весь лист.

## `_resolve_links()`

*Сигнатура:*

```python
def _resolve_links(pending: Sequence[Tuple[Cell, str]], id_cells: Dict[str, Tuple[str, int]], section_sheets: Optional[Dict[str, str]]=None, problems: Optional[List[str]]=None) -> None
```

Вспомогательная функция «resolve links»: разрешает. Что делает: создаёт `Font`. Принимает: `pending`, `id_cells`, `section_sheets`, `problems`. Возвращает `None`. Вызывается из: `export_diff_excel`, `export_excel`. Структура: ветвлений: 4, циклов: 1, строк: 21.

## `export_excel()`

*Сигнатура:*

```python
def export_excel(result: AnalysisResult, path: str, focus: str='', mockup: bool=True, problems: Optional[List[str]]=None) -> str
```

Записать книгу документации и вернуть путь к файлу.

Если передан ``problems``, в него попадут найденные при самопроверке
дефекты ссылок: дубликат id и ссылка без цели.

## `default_excel_name()`

*Сигнатура:*

```python
def default_excel_name(result: AnalysisResult, title: str='') -> str
```

Имя файла по умолчанию: ``FSD_<отчёт>_<дата>.xlsx``.

## `_write_outline()`

*Сигнатура:*

```python
def _write_outline(workbook: Workbook, sections: Sequence[Any], titles: Dict[int, str]) -> None
```

Лист «Оглавление»: номер, раздел и переход на его лист.

## `_add_change_chart()`

*Сигнатура:*

```python
def _add_change_chart(ws: Worksheet, diff: Any) -> None
```

Диаграмма «Изменения по разделам» на листе сводки.

## `_severity_column()`

*Сигнатура:*

```python
def _severity_column(ws: Worksheet) -> Optional[int]
```

Номер колонки «Критичность» по заголовку листа.

## `_paint_changes()`

*Сигнатура:*

```python
def _paint_changes(ws: Worksheet) -> None
```

Подсветить строки по виду изменения, а ячейку — по критичности.

## `export_diff_excel()`

*Сигнатура:*

```python
def export_diff_excel(diff, path: str, mockup: bool=True, problems: Optional[List[str]]=None) -> str
```

Записать сравнение книгой: изменения, затем полная документация «стало».

Сначала идут листы изменений (``Сводка изменений`` и ``Изм. <раздел>``,
строки подсвечены по виду изменения), затем все разделы новой версии и
её макеты листов. Ссылки проверяются так же, как у документации.

## Кто использует

- [`gui.views.export`](../gui/views/export.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
- [`tests.test_diff`](../tests/test_diff.md)
- [`tests.test_exports`](../tests/test_exports.md)
- [`tests.test_linkcheck`](../tests/test_linkcheck.md)
- [`tests.test_sample_integration`](../tests/test_sample_integration.md)
