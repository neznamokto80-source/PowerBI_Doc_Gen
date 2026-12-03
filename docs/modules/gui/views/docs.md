# `gui/views/docs.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.docs`

**Назначение:** Страница «Документация»: разделы, макет листов и lineage по фокусу.

## Описание

Страница «Документация»: разделы, макет листов и lineage по фокусу.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import base64`
- `from typing import Dict`

**Внешние пакеты:**

- `from PyQt5.QtCore import QRectF, Qt, pyqtSignal`
- `from PyQt5.QtGui import QColor, QImage, QPainter, QPen`
- `from PyQt5.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`core.document`](../../core/document.md) import Block, Link, RichText, Section, build_document
- from [`core.mockup_grid`](../../core/mockup_grid.md) import GRID_HEADERS, KIND_SECTION, build_grid
- from [`core.mockup_positional`](../../core/mockup_positional.md) import page_boxes
- from [`core.schema`](../../core/schema.md) import mockup_page_anchor
- from [`gui.views.base`](base.md) import EmptyState, fill_table

## Константы

| Имя | Значение |
| --- | --- |
| `MAX_ROWS` | `1200` |

## Класс `MockupCanvas`

*Базовые классы:* `QWidget`

Позиционный макет листа: блоки в масштабе координат.

Клик по блоку сообщает ID визуала, чтобы раздел мог открыть его строку
в структуре листа (там же перечислены поля визуала).

**Атрибуты класса:**

- `visualClicked = pyqtSignal(str)`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 9.

#### `set_page()`

*Сигнатура:*

```python
def set_page(self, page) -> None
```

Функция «set page»: устанавливает. Принимает: `page`. Возвращает `None`. Вызывает: `page_boxes`, `_layout_rects`. Вызывается из: `show_page`. Структура: ветвлений: 1, строк: 6.

#### `highlight()`

*Сигнатура:*

```python
def highlight(self, visual_id: str) -> None
```

Выделить блок элемента (переход из структуры на расположение).

#### `_layout_rects()`

*Сигнатура:*

```python
def _layout_rects(self) -> None
```

Пересчитать прямоугольники блоков под текущий размер виджета.

#### `resizeEvent()`

*Сигнатура:*

```python
def resizeEvent(self, event) -> None
```

Функция «resizeEvent». Принимает: `event`. Возвращает `None`. Вызывает: `_layout_rects`, `resizeEvent`. Структура: строк: 3.

#### `_effective_z()`

*Сигнатура:*

```python
def _effective_z(self, visual_id: str, box) -> float
```

Вспомогательная функция «effective z». Принимает: `visual_id`, `box`. Возвращает `float`. Вызывается из: `_ordered`, `mousePressEvent`. Структура: строк: 2.

#### `_ordered()`

*Сигнатура:*

```python
def _ordered(self)
```

Пары (прямоугольник, ID) снизу вверх с учётом кнопок слоя.

#### `_button_rects()`

`@staticmethod` — *Сигнатура:*

```python
def _button_rects(rect: QRectF)
```

Кнопки ⤒ и ⤓ в правом верхнем и нижнем углах блока.

#### `mousePressEvent()`

*Сигнатура:*

```python
def mousePressEvent(self, event) -> None
```

Функция «mousePressEvent». Принимает: `event`. Возвращает `None`. Вызывает: `_ordered`, `_button_rects`, `_effective_z`, `mousePressEvent`. Структура: ветвлений: 3, циклов: 1, строк: 20.

#### `_paint_page_background()`

*Сигнатура:*

```python
def _paint_page_background(self, painter: QPainter) -> None
```

Цвет и картинка фона листа из темы — как в HTML-макете.

#### `paintEvent()`

*Сигнатура:*

```python
def paintEvent(self, event) -> None
```

Функция «paintEvent». Что делает: создаёт `QPainter`, `QColor`, `QPen`. Принимает: `event`. Возвращает `None`. Вызывает: `_paint_page_background`, `_layout_rects`, `_ordered`, `_button_rects`, `save`. Структура: ветвлений: 4, циклов: 1, строк: 53.

## Класс `DocsPanel`

*Базовые классы:* `QWidget`

Разделы документации, макет листов и фокус lineage одной лентой вкладок.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None, result=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`, `result`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`. Структура: строк: 15.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLineEdit`, `QTabWidget`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 14.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Что делает: создаёт `EmptyState`. Возвращает `None`. Вызывает: `build_document`, `_add_section_tab`, `_add_mockup_tab`, `_add_lineage_tab`. Действия: добавляет вкладку. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 2, циклов: 1, строк: 33.

#### `set_result()`

*Сигнатура:*

```python
def set_result(self, result) -> None
```

Показать документацию другого отчёта (версия «стало»).

#### `focus_text()`

*Сигнатура:*

```python
def focus_text(self, text: str) -> None
```

Перейти к строкам с указанным текстом (изменение → документация).

#### `_add_section_tab()`

*Сигнатура:*

```python
def _add_section_tab(self, section: Section) -> None
```

Вспомогательная функция «add section tab»: добавляет. Что делает: создаёт `QTableWidget`, `QWidget`, `QVBoxLayout`, `QLabel`. Принимает: `section`. Возвращает `None`. Вызывает: `fill_table`, `_block_rows`, `count`. Действия: добавляет вкладку. Вызывается из: `refresh`. Структура: ветвлений: 2, строк: 28.

#### `_block_rows()`

`@staticmethod` — *Сигнатура:*

```python
def _block_rows(section: Section) -> Dict[str, int]
```

Якорь блока → номер его первой строки в плоской таблице раздела.

#### `_add_mockup_tab()`

*Сигнатура:*

```python
def _add_mockup_tab(self, result) -> None
```

Вспомогательная функция «add mockup tab»: добавляет. Что делает: создаёт `EmptyState`, `QWidget`, `QVBoxLayout`, `QComboBox`. Принимает: `result`. Возвращает `None`. Вызывает: `show_page`. Действия: добавляет вкладку. Вызывается из: `refresh`. Структура: ветвлений: 1, циклов: 1, строк: 86.

#### `_add_lineage_tab()`

*Сигнатура:*

```python
def _add_lineage_tab(self, result) -> None
```

Вспомогательная функция «add lineage tab»: добавляет. Что делает: создаёт `QWidget`, `QVBoxLayout`, `QComboBox`, `QPushButton`. Принимает: `result`. Возвращает `None`. Вызывает: `focus_options`, `show`. Действия: добавляет вкладку. Вызывается из: `refresh`. Структура: ветвлений: 1, циклов: 1, строк: 54.

#### `_focus_row()`

*Сигнатура:*

```python
def _focus_row(self, tab_name: str, column: int, value: str) -> bool
```

Перейти на вкладку и выделить строку с указанным значением.

#### `_show_layout()`

*Сигнатура:*

```python
def _show_layout(self, visual_id: str) -> None
```

Клик по строке структуры: элемент на расположении и его подсветка.

#### `_show_structure()`

*Сигнатура:*

```python
def _show_structure(self, visual_id: str) -> None
```

Клик по блоку расположения: строка этого визуала в структуре листа.

#### `_open_visual()`

*Сигнатура:*

```python
def _open_visual(self, anchor: str) -> None
```

Клик по визуалу макета: его строка в структуре листа.

Отдельного раздела «Визуальные элементы» в документе больше нет:
визуалы перечислены в сетке «Структура», а раздел остался только в
режимах без структуры.

#### `_open_in_structure()`

*Сигнатура:*

```python
def _open_in_structure(self, anchor: str, target: str) -> None
```

Найти визуал по якорю строки сетки и открыть его в «Структуре».

#### `_goto_anchor()`

*Сигнатура:*

```python
def _goto_anchor(self, href: str) -> bool
```

Перейти к строке по якорю ссылки документа.

Ссылка листа ведёт на его макет («Расположение»), поэтому сначала
проверяются якоря листов, затем — якоря строк разделов.

#### `_goto_mockup_page()`

*Сигнатура:*

```python
def _goto_mockup_page(self, anchor: str) -> bool
```

Открыть макет листа по якорю «mockup-…» в режиме «Расположение».

#### `_on_cell_link()`

*Сигнатура:*

```python
def _on_cell_link(self, row: int, column: int) -> None
```

Клик по ячейке со ссылкой: переход к её якорю.

#### `_apply_filter()`

*Сигнатура:*

```python
def _apply_filter(self) -> None
```

Вспомогательная функция «apply filter»: применяет. Возвращает `None`. Структура: ветвлений: 4, циклов: 2, строк: 19.

#### Вложенные функции

*Вложена в:* `DocsPanel._block_rows`

#### `walk()`

*Сигнатура:*

```python
def walk(block: Block) -> None
```

Функция «walk». Принимает: `block`. Возвращает `None`. Вызывает: `walk`. Вызывается из: `_block_rows`, `_body_actions`, `_condition_field_ref`, `_result_tables`, `collect_nested`. Структура: ветвлений: 1, циклов: 1, строк: 7.

*Вложена в:* `DocsPanel._add_mockup_tab`

#### `show_page()`

*Сигнатура:*

```python
def show_page() -> None
```

Функция «show page»: показывает. Что делает: создаёт `QTableWidgetItem`. Возвращает `None`. Вызывает: `page`, `build_grid`, `set_page`. Вызывается из: `_add_mockup_tab`. Структура: ветвлений: 2, циклов: 2, строк: 17.

*Вложена в:* `DocsPanel._add_mockup_tab`

#### `open_from_grid()`

*Сигнатура:*

```python
def open_from_grid(row: int, column: int) -> None
```

Функция «open from grid»: открывает. Принимает: `row`, `column`. Возвращает `None`. Вызывает: `_show_layout`, `_goto_anchor`, `status`, `_open_visual`. Структура: ветвлений: 4, строк: 14.

*Вложена в:* `DocsPanel._add_lineage_tab`

#### `show()`

*Сигнатура:*

```python
def show() -> None
```

Функция «show»: показывает. Что делает: создаёт `QTableWidgetItem`. Возвращает `None`. Вызывает: `rows`, `log`, `describe`. Действия: пишет в лог. Вызывается из: `_add_lineage_tab`, `main`. Структура: ветвлений: 1, циклов: 2, строк: 20.

## Кто использует

- [`gui.views.diff`](diff.md)
- [`gui.views.work`](work.md)
