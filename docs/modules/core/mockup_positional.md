# `core/mockup_positional.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.mockup_positional`

**Назначение:** Позиционный макет листа: блоки пропорционально координатам Layout.

## Описание

Позиционный макет листа: блоки пропорционально координатам Layout.

Второй режим макета показывает, как элементы расположены на листе. Помимо
позиции и размера (в процентах от листа) блок получает оформление из Layout:
фон, прозрачность, рамку, радиус, цвет и выравнивание заголовка. Содержимое
блока схематично повторяет визуал: карточка — крупное значение, диаграмма —
столбики/линию/пончик, таблица — шапку и строки, срез — список выбора.

Данные отчёта в ``.pbit`` не сохраняются, поэтому значения показываются
заглушкой «—»; задача макета — расположение, оформление и состав полей.

Контейнер-группа на макете не рисуется: вместо неё выводятся все вложенные
визуалы по слоям. Координаты детей в Layout локальны внутри группы, поэтому
перед расчётом процентов они суммируются по цепочке родителей.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
- `from dataclasses import dataclass, field`
- `from typing import Dict, List, Sequence, Tuple`

**Модули проекта:**

- from [`core.schema`](schema.md) import DEFAULT_PALETTE, PageDoc, VisualDoc, grid_anchor, mockup_box_id

## Константы

| Имя | Значение |
| --- | --- |
| `FAMILIES` | `{'chart': ('#e8f1fd', '#9dc3e6', 'Диаграмма'), 'table': ('#fff8e1', '#d6b656', '` |
| `CHART_TYPES` | `{'barchart', 'columnchart', 'clusteredbarchart', 'clusteredcolumnchart', 'stacke` |
| `TABLE_TYPES` | `{'tableex', 'pivottable', 'matrix', 'table'}` |
| `SLICER_TYPES` | `{'slicer', 'advancedslicer'}` |
| `TEXT_TYPES` | `{'textbox', 'shape', 'basicshape', 'actionbutton', 'button', 'image', 'picture',` |
| `FILTER_TYPES` | `{'filter', 'filtercard'}` |
| `CARD_TYPES` | `{'kpi', 'card', 'multirowcard', 'cardvisual'}` |
| `TABLE_ROLES` | `{'rows', 'row', 'columns', 'column', 'values', 'value', 'rowheaders', 'columnhea` |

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

Функция «family label». Принимает: `family`. Возвращает `str`. Вызывается из: `_render_box`, `test_families`. Структура: строк: 2.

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

Функция «fill»: заполняет. Возвращает `str`. Вызывается из: `_rounded_pixmap`, `render_png`. Структура: строк: 3.

#### `border()`

`@property` — *Сигнатура:*

```python
def border(self) -> str
```

Функция «border». Возвращает `str`. Структура: строк: 3.

## `_clamp()`

*Сигнатура:*

```python
def _clamp(value: float, low: float=0.0, high: float=100.0) -> float
```

Вспомогательная функция «clamp». Принимает: `value`, `low`, `high`. Возвращает `float`. Вызывается из: `page_boxes`. Структура: строк: 2.

## `_visual_roles()`

*Сигнатура:*

```python
def _visual_roles(visual: VisualDoc) -> List[Tuple[str, str]]
```

Роли визуала: (роль, подпись поля) без повторов подписей.

## `page_boxes()`

*Сигнатура:*

```python
def page_boxes(page: PageDoc) -> List[Box]
```

Блоки листа в процентах: позиция, размер, подписи и оформление.

Порядок блоков — по слою (``z``): сначала фоновые фигуры, затем
карточки и тексты поверх них; так же они рисуются в HTML и Excel.

## `_escape()`

*Сигнатура:*

```python
def _escape(text: object) -> str
```

Вспомогательная функция «escape». Принимает: `text`. Возвращает `str`. Вызывается из: `_block_html`, `_cell_html`, `_chart_body`, `_filter_body`, `_grid_html`. Структура: строк: 2.

## `_rgb()`

*Сигнатура:*

```python
def _rgb(color: str) -> Tuple[int, int, int]
```

Вспомогательная функция «rgb». Принимает: `color`. Возвращает `Tuple[int, int, int]`. Вызывается из: `_rgba`. Структура: ветвлений: 2, строк: 10.

## `_rgba()`

*Сигнатура:*

```python
def _rgba(color: str, alpha: float=1.0) -> str
```

Вспомогательная функция «rgba». Принимает: `color`, `alpha`. Возвращает `str`. Вызывает: `_rgb`. Вызывается из: `_line`, `_map`, `_render_box`, `_scatter`, `render_html`. Структура: строк: 4.

## `_palette()`

*Сигнатура:*

```python
def _palette(box: Box) -> List[str]
```

Вспомогательная функция «palette». Принимает: `box`. Возвращает `List[str]`. Вызывается из: `_bars`, `_donut`, `_gauge`, `_line`, `_map`. Структура: строк: 2.

## `_field_names()`

*Сигнатура:*

```python
def _field_names(box: Box, roles: Sequence[str]=()) -> List[str]
```

Вспомогательная функция «field names». Принимает: `box`, `roles`. Возвращает `List[str]`. Вызывается из: `_chart_body`, `_kpi_body`, `_slicer_body`, `_table_body`. Структура: строк: 4.

## `_title_html()`

*Сигнатура:*

```python
def _title_html(box: Box) -> str
```

Вспомогательная функция «title html». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`. Вызывается из: `_render_box`. Структура: ветвлений: 5, строк: 18.

## `_bars()`

*Сигнатура:*

```python
def _bars(box: Box) -> str
```

Вспомогательная функция «bars». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`. Вызывается из: `_chart_body`. Структура: ветвлений: 1, циклов: 2, строк: 19.

## `_line()`

*Сигнатура:*

```python
def _line(box: Box) -> str
```

Вспомогательная функция «line». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_rgba`. Вызывается из: `_chart_body`. Структура: строк: 9.

## `_donut()`

*Сигнатура:*

```python
def _donut(box: Box) -> str
```

Вспомогательная функция «donut». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`. Вызывается из: `_chart_body`. Структура: ветвлений: 2, циклов: 1, строк: 14.

## `_treemap()`

*Сигнатура:*

```python
def _treemap(box: Box) -> str
```

Вспомогательная функция «treemap». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`. Вызывается из: `_chart_body`. Структура: циклов: 1, строк: 8.

## `_gauge()`

*Сигнатура:*

```python
def _gauge(box: Box) -> str
```

Вспомогательная функция «gauge». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`. Вызывается из: `_chart_body`. Структура: строк: 9.

## `_scatter()`

*Сигнатура:*

```python
def _scatter(box: Box) -> str
```

Вспомогательная функция «scatter». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_rgba`. Вызывается из: `_chart_body`. Структура: строк: 9.

## `_map()`

*Сигнатура:*

```python
def _map(box: Box) -> str
```

Вспомогательная функция «map»: сопоставляет. Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_rgba`. Вызывается из: `_chart_body`. Структура: строк: 10.

## `_chart_body()`

*Сигнатура:*

```python
def _chart_body(box: Box) -> str
```

Вспомогательная функция «chart body». Принимает: `box`. Возвращает `str`. Вызывает: `_donut`, `_line`, `_treemap`, `_gauge`, `_scatter`, `_map`. Вызывается из: `_body_html`. Структура: ветвлений: 8, строк: 22.

## `_kpi_body()`

*Сигнатура:*

```python
def _kpi_body(box: Box) -> str
```

Вспомогательная функция «kpi body». Принимает: `box`. Возвращает `str`. Вызывает: `_field_names`, `_escape`. Вызывается из: `_body_html`. Структура: ветвлений: 2, строк: 13.

## `_table_body()`

*Сигнатура:*

```python
def _table_body(box: Box) -> str
```

Вспомогательная функция «table body». Принимает: `box`. Возвращает `str`. Вызывает: `_field_names`, `_escape`. Вызывается из: `_body_html`. Структура: ветвлений: 1, строк: 12.

## `_slicer_body()`

*Сигнатура:*

```python
def _slicer_body(box: Box) -> str
```

Вспомогательная функция «slicer body». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`, `_field_names`. Вызывается из: `_body_html`. Структура: ветвлений: 2, циклов: 1, строк: 13.

## `_filter_body()`

*Сигнатура:*

```python
def _filter_body(box: Box) -> str
```

Вспомогательная функция «filter body». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`. Вызывается из: `_body_html`. Структура: ветвлений: 2, циклов: 1, строк: 10.

## `_text_body()`

*Сигнатура:*

```python
def _text_body(box: Box) -> str
```

Вспомогательная функция «text body». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`. Вызывается из: `_body_html`. Структура: ветвлений: 4, строк: 13.

## `_body_html()`

*Сигнатура:*

```python
def _body_html(box: Box) -> str
```

Вспомогательная функция «body html». Принимает: `box`. Возвращает `str`. Вызывает: `_text_body`, `_kpi_body`, `_table_body`, `_slicer_body`, `_chart_body`, `_filter_body`. Вызывается из: `_render_box`. Структура: ветвлений: 8, строк: 18.

## `_render_box()`

*Сигнатура:*

```python
def _render_box(box: Box, grid: bool) -> str
```

Вспомогательная функция «render box»: отрисовывает. Принимает: `box`, `grid`. Возвращает `str`. Вызывает: `_escape`, `_rgba`, `family_label`, `_title_html`, `_body_html`. Вызывается из: `render_html`. Структура: ветвлений: 6, строк: 30.

## `render_html()`

*Сигнатура:*

```python
def render_html(page: PageDoc, grid: bool=True) -> str
```

HTML-контейнер позиционного макета листа.

``grid`` — есть ли в документе структура листа: без неё ссылки с блоков
на структуру вели бы в пустоту.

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
- [`out.preview_only`](../out/preview_only.md)
- [`tests.test_mockup`](../tests/test_mockup.md)
- [`tests.test_sections`](../tests/test_sections.md)
