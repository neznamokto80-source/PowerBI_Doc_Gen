# `core/mockup_grid.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.mockup_grid`

**Назначение:** Макет листа отчёта: структурная сетка блоков.

## Описание

Макет листа отчёта: структурная сетка блоков.

Макет повторяет логику бумажного макета BO_API: полоса листа (зона), затем
блоки визуалов и строки их полей. Каждая строка помечена видом — от вида
зависит заливка в Excel и класс в HTML. Ячейка может нести ссылку: визуал
ведёт к своей группе в разделе «Визуальные элементы», поле — к столбцу или
мере документации.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from typing import List, Sequence`

**Модули проекта:**

- from [`core.mockup_positional`](mockup_positional.md) import page_visual_count
- from [`core.schema`](schema.md) import PageDoc, VisualDoc, field_anchor, grid_anchor, mockup_box_id, visual_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `KIND_ZONE` | `'zone'` |
| `KIND_SECTION` | `'section'` |
| `KIND_HEADER` | `'header'` |
| `KIND_ROW` | `'row'` |
| `KIND_NOTE` | `'note'` |
| `GRID_HEADERS` | `['№', 'Тип / Роль', 'Заголовок / Поле', 'Расположение', 'Роли', 'Слой', 'Группа'` |

## Класс `GridRow`

*Декораторы:* `@dataclass`

Строка макета.

## `_visual_roles()`

*Сигнатура:*

```python
def _visual_roles(visual: VisualDoc) -> str
```

Вспомогательная функция «visual roles». Принимает: `visual`. Возвращает `str`. Вызывается из: `build_grid`. Структура: ветвлений: 1, строк: 3.

## `_field_link()`

*Сигнатура:*

```python
def _field_link(item) -> str
```

Ссылка поля визуала на строку столбца или меры.

## `_placement()`

*Сигнатура:*

```python
def _placement(page: PageDoc, visual: VisualDoc) -> str
```

Координаты на листе (у вложенных в группу — абсолютные).

## `_filter_cell()`

*Сигнатура:*

```python
def _filter_cell(item) -> str
```

«Поле: условие» — без слоя и прочих свойств визуала.

## `_field_kind()`

*Сигнатура:*

```python
def _field_kind(item) -> str
```

Вид поля по его ID: мера, столбец или неразрешённое поле.

## `visual_row_label()`

*Сигнатура:*

```python
def visual_row_label(visual: VisualDoc, index: int) -> str
```

Подпись элемента в структуре: «Название (тип · №)».

Без названия остаются только тип и номер в скобках — так строка
структуры и блок на расположении читаются одинаково.

## `visual_link()`

*Сигнатура:*

```python
def visual_link(page: PageDoc, visual: VisualDoc, index: int, positional: bool=True) -> str
```

Куда ведёт строка структуры: на блок расположения или к визуалу.

## `build_grid()`

*Сигнатура:*

```python
def build_grid(page: PageDoc, positional: bool=True) -> List[GridRow]
```

Структурная сетка листа: зона → визуалы → поля → фильтры.

## `grid_columns()`

*Сигнатура:*

```python
def grid_columns(rows: Sequence[GridRow]) -> int
```

Максимальная ширина сетки.

## Кто использует

- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_mockup`](../tests/test_mockup.md)
- [`tests.test_sections`](../tests/test_sections.md)
