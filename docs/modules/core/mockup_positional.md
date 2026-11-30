# `core/mockup_positional.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.mockup_positional`

**Назначение:** Позиционный макет листа: блоки пропорционально координатам Layout.

## Описание

Позиционный макет листа: блоки пропорционально координатам Layout.

Второй режим макета показывает, как элементы расположены на листе: позиция и
размер блока считаются в процентах от размеров листа, поэтому макет
масштабируется под любую ширину страницы.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from dataclasses import dataclass`
- `from typing import Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import PageDoc, grid_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `FAMILIES` | `{'chart': ('#dbe8f7', '#9dc3e6', 'Диаграмма'), 'table': ('#fff2cc', '#d6b656', '` |
| `CHART_TYPES` | `{'barchart', 'columnchart', 'clusteredbarchart', 'clusteredcolumnchart', 'stacke` |
| `TABLE_TYPES` | `{'tableex', 'pivottable', 'matrix', 'table'}` |
| `SLICER_TYPES` | `{'slicer', 'advancedslicer'}` |
| `TEXT_TYPES` | `{'textbox', 'shape', 'basicshape', 'actionbutton', 'button', 'image', 'picture',` |
| `FILTER_TYPES` | `{'filter', 'filtercard'}` |

## `visual_family()`

*Сигнатура:*

```python
def visual_family(visual_type: str) -> str
```

Семейство визуала по типу.

## `family_label()`

*Сигнатура:*

```python
def family_label(family: str) -> str
```

Функция «family label». Принимает: `family`. Возвращает `str`. Вызывается из: `page_boxes`, `test_families`. Структура: строк: 2.

## Класс `Box`

*Декораторы:* `@dataclass`

Блок макета в процентах от размеров листа.

### Методы

#### `fill()`

`@property` — *Сигнатура:*

```python
def fill(self) -> str
```

Функция «fill»: заполняет. Возвращает `str`. Вызывается из: `_rounded_pixmap`. Структура: строк: 2.

#### `border()`

`@property` — *Сигнатура:*

```python
def border(self) -> str
```

Функция «border». Возвращает `str`. Структура: строк: 2.

## `_clamp()`

*Сигнатура:*

```python
def _clamp(value: float, low: float=0.0, high: float=100.0) -> float
```

Вспомогательная функция «clamp». Принимает: `value`, `low`, `high`. Возвращает `float`. Вызывается из: `page_boxes`. Структура: строк: 2.

## `page_boxes()`

*Сигнатура:*

```python
def page_boxes(page: PageDoc) -> List[Box]
```

Блоки листа в процентах: позиция, размер, подписи.

## `render_html()`

*Сигнатура:*

```python
def render_html(page: PageDoc) -> str
```

HTML-контейнер позиционного макета листа.

## `_escape()`

*Сигнатура:*

```python
def _escape(text: str) -> str
```

Вспомогательная функция «escape». Принимает: `text`. Возвращает `str`. Вызывается из: `_block_html`, `_cell_html`, `_grid_html`, `_highlight_code`, `_link_html`. Структура: строк: 4.

## `render_excel_blocks()`

*Сигнатура:*

```python
def render_excel_blocks(page: PageDoc) -> List[tuple]
```

Блоки для Excel: (строка, колонка, строк_объединения, колонок, подпись).

## Кто использует

- [`core.diff_map`](diff_map.md)
- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_mockup`](../tests/test_mockup.md)
