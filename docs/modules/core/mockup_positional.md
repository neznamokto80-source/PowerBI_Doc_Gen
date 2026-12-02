# `core/mockup_positional.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.mockup_positional`

**Назначение:** Позиционный макет листа: блоки пропорционально координатам Layout.

## Описание

Позиционный макет листа: блоки пропорционально координатам Layout.

Второй режим макета показывает, как элементы расположены на листе: позиция и
размер блока считаются в процентах от размеров листа, поэтому макет
масштабируется под любую ширину страницы.

Контейнер-группа на макете не рисуется: вместо неё выводятся все вложенные
визуалы по слоям. Координаты детей в Layout локальны внутри группы, поэтому
перед расчётом процентов они суммируются по цепочке родителей.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from dataclasses import dataclass`
- `from typing import Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import PageDoc, VisualDoc, grid_anchor, mockup_box_id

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

Функция «family label». Принимает: `family`. Возвращает `str`. Вызывается из: `test_families`. Структура: строк: 2.

## `visual_label()`

*Сигнатура:*

```python
def visual_label(visual: VisualDoc, index: int=0) -> str
```

Подпись блока: «Название (тип · №)», как в структуре листа.

## `visible_visuals()`

*Сигнатура:*

```python
def visible_visuals(page: PageDoc) -> List[VisualDoc]
```

Элементы, которые рисуются на макете.

Группа с детьми на макет не попадает — вместо неё рисуется каждый
вложенный элемент. Группа без детей остаётся рамкой.

## `page_visual_count()`

*Сигнатура:*

```python
def page_visual_count(page: PageDoc) -> int
```

Количество визуальных элементов на макете листа.

## Класс `Box`

*Декораторы:* `@dataclass`

Блок макета в процентах от размеров листа.

### Методы

#### `fill()`

`@property` — *Сигнатура:*

```python
def fill(self) -> str
```

Функция «fill»: заполняет. Возвращает `str`. Вызывается из: `_rounded_pixmap`, `render_png`. Структура: строк: 2.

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

Порядок блоков — по слою (``z``): сначала фоновые фигуры, затем
карточки и тексты поверх них; так же они рисуются в HTML и Excel.

## `render_html()`

*Сигнатура:*

```python
def render_html(page: PageDoc, grid: bool=True) -> str
```

HTML-контейнер позиционного макета листа.

``grid`` — есть ли в документе структура листа: без неё ссылки с блоков
на структуру вели бы в пустоту.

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

Блоки для Excel: (строка, колонка, строк, колонок, подпись, цвет, ID).

## Кто использует

- [`core.diff_map`](diff_map.md)
- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`core.mockup_grid`](mockup_grid.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_mockup`](../tests/test_mockup.md)
- [`tests.test_sections`](../tests/test_sections.md)
