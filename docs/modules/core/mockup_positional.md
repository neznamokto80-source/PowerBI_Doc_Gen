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
- `import json`
- `from dataclasses import dataclass, field`
- `from typing import Dict, List, Sequence, Tuple`

**Модули проекта:**

- from [`core.schema`](schema.md) import DEFAULT_PALETTE, BookmarkDoc, PageDoc, VisualDoc, grid_anchor, mockup_box_id

## Константы

| Имя | Значение |
| --- | --- |
| `FAMILIES` | `{'chart': ('#e8f1fd', '#9dc3e6', 'Диаграмма'), 'table': ('#fff8e1', '#d6b656', '` |
| `CHART_TYPES` | `{'barchart', 'columnchart', 'clusteredbarchart', 'clusteredcolumnchart', 'stacke` |
| `COMBO_TYPES` | `{'combochart', 'lineclusteredcolumncombochart', 'clusteredcolumncombochart', 'li` |
| `TABLE_TYPES` | `{'tableex', 'pivottable', 'matrix', 'table'}` |
| `SLICER_TYPES` | `{'slicer', 'advancedslicer'}` |
| `TEXT_TYPES` | `{'textbox', 'shape', 'basicshape', 'actionbutton', 'button', 'pagenavigator', 'i` |
| `FILTER_TYPES` | `{'filter', 'filtercard'}` |
| `CARD_TYPES` | `{'kpi', 'card', 'multirowcard', 'cardvisual'}` |
| `TABLE_ROLES` | `{'rows', 'row', 'columns', 'column', 'values', 'value', 'rowheaders', 'columnhea` |
| `SERIES_ROLES` | `{'series', 'legend'}` |
| `CATEGORY_ROLES` | `{'category', 'axis', 'group', 'rows', 'columns'}` |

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

Скрытые (``isHidden`` или ``display.mode = hidden``) не рисуются: в
структуре и документе они остаются с пометкой «Скрыт». Дети скрытой
группы тоже не рисуются. Группа с детьми на макет не попадает — вместо
неё рисуется каждый вложенный элемент. Группа без детей остаётся рамкой.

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

Вспомогательная функция «clamp». Принимает: `value`, `low`, `high`. Возвращает `float`. Вызывается из: `_span`. Структура: строк: 2.

## `_visual_roles()`

*Сигнатура:*

```python
def _visual_roles(visual: VisualDoc) -> List[Tuple[str, str]]
```

Роли визуала: (роль, подпись поля) без повторов подписей.

## `_span()`

*Сигнатура:*

```python
def _span(page: PageDoc, visual: VisualDoc) -> tuple
```

Положение визуала в процентах листа: лево, верх, ширина, высота.

## `page_boxes()`

*Сигнатура:*

```python
def page_boxes(page: PageDoc, include_hidden: bool=False) -> List[Box]
```

Блоки листа в процентах: позиция, размер, подписи и оформление.

Порядок блоков — по слою (``z``): сначала фоновые фигуры, затем
карточки и тексты поверх них; так же они рисуются в HTML и Excel.
``include_hidden`` добавляет скрытые визуалы — они нужны только
переключателю закладок в HTML и по умолчанию остаются невидимыми.

## `_escape()`

*Сигнатура:*

```python
def _escape(text: object) -> str
```

Вспомогательная функция «escape». Принимает: `text`. Возвращает `str`. Вызывается из: `_block_html`, `_bookmark_badge`, `_bookmark_chips`, `_button_body`, `_cell_html`. Структура: строк: 2.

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

Вспомогательная функция «rgba». Принимает: `color`, `alpha`. Возвращает `str`. Вызывает: `_rgb`. Вызывается из: `_canvas_background`, `_line`, `_map`, `_navigator_body`, `_render_box`. Структура: строк: 4.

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

## `_role_names()`

*Сигнатура:*

```python
def _role_names(box: Box, roles: set) -> List[str]
```

Подписи полей визуала в указанных ролях.

## `_split_bar()`

*Сигнатура:*

```python
def _split_bar(box: Box, shares: Sequence[int], vertical: bool=False) -> str
```

Одна полоса, разбитая на доли.

В 100%-ном столбике с легендой и без оси категорий данные — один
столбик из сегментов, а не несколько отдельных полос.

## `_bars()`

*Сигнатура:*

```python
def _bars(box: Box) -> str
```

Вспомогательная функция «bars». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_role_names`, `_split_bar`. Вызывается из: `_chart_body`, `_combo`. Структура: ветвлений: 3, циклов: 2, строк: 28.

## `_waterfall()`

*Сигнатура:*

```python
def _waterfall(box: Box) -> str
```

Каскадная диаграмма: рост и падение на плавающем основании.

Рост и падение — разные цвета; последний столбец — итог от нуля,
как в Power BI (без данных в шаблоне значения схематичны).

## `_line()`

*Сигнатура:*

```python
def _line(box: Box) -> str
```

Вспомогательная функция «line». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_rgba`. Вызывается из: `_chart_body`, `_combo`. Структура: строк: 9.

## `_combo()`

*Сигнатура:*

```python
def _combo(box: Box) -> str
```

Комбинированная диаграмма: столбцы и линия поверх них.

## `_donut()`

*Сигнатура:*

```python
def _donut(box: Box) -> str
```

Вспомогательная функция «donut». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`. Вызывается из: `_chart_body`. Структура: ветвлений: 2, циклов: 1, строк: 14.

## `_treemap_rects()`

*Сигнатура:*

```python
def _treemap_rects(values: Sequence[float], left: float=0.0, top: float=0.0, width: float=100.0, height: float=100.0) -> List[Tuple[float, float, float, float]]
```

Блоки treemap: прямоугольник делится на две группы по площади.

Раньше доли укладывались в ряд, и treemap выглядел полосами. Здесь
каждая группа получает свою часть прямоугольника по длинной стороне,
поэтому получается мозаика из блоков, как в отчёте.

## `_treemap()`

*Сигнатура:*

```python
def _treemap(box: Box) -> str
```

Вспомогательная функция «treemap». Принимает: `box`. Возвращает `str`. Вызывает: `_palette`, `_treemap_rects`. Вызывается из: `_chart_body`. Структура: строк: 10.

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

Вспомогательная функция «chart body». Принимает: `box`. Возвращает `str`. Вызывает: `_donut`, `_combo`, `_line`, `_treemap`, `_gauge`, `_scatter`. Вызывается из: `_body_html`. Структура: ветвлений: 10, строк: 28.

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

Вспомогательная функция «slicer body». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`, `_field_names`. Вызывается из: `_body_html`. Структура: ветвлений: 9, циклов: 2, строк: 50.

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

Вспомогательная функция «text body». Принимает: `box`. Возвращает `str`. Вызывает: `_escape`. Вызывается из: `_body_html`. Структура: ветвлений: 5, строк: 15.

## `_navigator_body()`

*Сигнатура:*

```python
def _navigator_body(box: Box) -> str
```

Кнопки навигатора закладок/страниц с именами из файлов.

Фон, цвет текста и прозрачность берутся из селекторов ``default`` и
``selected`` оформления навигатора; если настроек нет — остаются
нейтральные значения, чтобы кнопки были читаемы.

## `_button_body()`

*Сигнатура:*

```python
def _button_body(box: Box) -> str
```

Кнопка действия или навигатор: подпись, иначе стрелка.

## `_placeholder_body()`

*Сигнатура:*

```python
def _placeholder_body(box: Box) -> str
```

Заглушка для визуала без собственной схемы отрисовки.

## `_body_html()`

*Сигнатура:*

```python
def _body_html(box: Box) -> str
```

Вспомогательная функция «body html». Принимает: `box`. Возвращает `str`. Вызывает: `_navigator_body`, `_button_body`, `_text_body`, `_kpi_body`, `_table_body`, `_slicer_body`. Вызывается из: `_render_box`. Структура: ветвлений: 10, строк: 23.

## `_bookmark_badge()`

*Сигнатура:*

```python
def _bookmark_badge(box: Box) -> str
```

Бейдж «по закладке»: визуалом управляет закладка отчёта.

## `_render_box()`

*Сигнатура:*

```python
def _render_box(box: Box, grid: bool) -> str
```

Вспомогательная функция «render box»: отрисовывает. Принимает: `box`, `grid`. Возвращает `str`. Вызывает: `_escape`, `_rgba`, `family_label`, `_title_html`, `_body_html`, `_bookmark_badge`. Вызывается из: `render_html`. Структура: ветвлений: 10, строк: 44.

## `_group_descendants()`

*Сигнатура:*

```python
def _group_descendants(page: PageDoc, visual_id: str) -> List[str]
```

ID всех вложенных визуалов группы.

## `_apply_alternative_groups()`

*Сигнатура:*

```python
def _apply_alternative_groups(page: PageDoc, bookmark: BookmarkDoc, states: List[dict]) -> None
```

Связать состояния группы с альтернативными группами листа.

В ``all/closed`` сами закладки меняют только фильтры, а на листе есть
две наложенные группы ``All`` и ``Closed`` с графиками и таблицами.
Если закладка ссылается на несколько групп, показываем группу по
порядку слоя: первое состояние — первую, второе — вторую.

## `_bookmark_state_index()`

*Сигнатура:*

```python
def _bookmark_state_index(page: PageDoc, states: List[dict]) -> int
```

Индекс состояния группы, совпадающего с исходной видимостью.

Нужен, чтобы первое нажатие сразу переключало на другое состояние, а
не применяло уже показанное (иначе группа «срабатывает» со второго
клика).

## `_bookmark_chips()`

*Сигнатура:*

```python
def _bookmark_chips(page: PageDoc) -> str
```

Переключатель закладок под листом: клик меняет видимость блоков.

Состояние отчёта хранится в ``data-base-hidden`` блоков; закладка
добавляет свои ``data-hidden``/``data-shown``, поэтому переключение
между закладками не накапливает прошлые изменения. Группа хранит
несколько состояний и переключает их по кругу.

## `_group_anchor()`

*Сигнатура:*

```python
def _group_anchor(page: PageDoc, visual: VisualDoc) -> str
```

Невидимый якорь группы в её координатах на листе.

## `_canvas_background()`

*Сигнатура:*

```python
def _canvas_background(page: PageDoc) -> str
```

CSS фона листа: цвет и картинка темы с её масштабом.

## `render_html()`

*Сигнатура:*

```python
def render_html(page: PageDoc, grid: bool=True) -> str
```

HTML-контейнер позиционного макета листа.

``grid`` — есть ли в документе структура листа: без неё ссылки с блоков
на структуру вели бы в пустоту.

## `excel_block()`

*Сигнатура:*

```python
def excel_block(box: Box) -> tuple
```

Блок на «холсте» Excel: строка, колонка, высота, ширина.

## `render_excel_blocks()`

*Сигнатура:*

```python
def render_excel_blocks(page: PageDoc) -> List[tuple]
```

Блоки для Excel: (строка, колонка, строк, колонок, подпись, цвет, ID).

## Вложенные функции

*Вложена в:* `visible_visuals`

### `hidden_chain()`

*Сигнатура:*

```python
def hidden_chain(visual_id: str) -> bool
```

Функция «hidden chain». Принимает: `visual_id`. Возвращает `bool`. Вызывает: `add`. Вызывается из: `visible_visuals`. Структура: ветвлений: 1, циклов: 1, строк: 9.

## Кто использует

- [`core.diff_map`](diff_map.md)
- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`core.mockup_grid`](mockup_grid.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_bookmarks`](../tests/test_bookmarks.md)
- [`tests.test_mockup`](../tests/test_mockup.md)
- [`tests.test_sections`](../tests/test_sections.md)
- [`tests.test_theme`](../tests/test_theme.md)
- [`tools.preview_mockup_icons`](../tools/preview_mockup_icons.md)
