# `core/diagram.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.diagram`

**Назначение:** Схема модели: расположение таблиц из ``DiagramLayout``.

## Описание

Схема модели: расположение таблиц из ``DiagramLayout``.

Power BI хранит диаграмму модели отдельной частью пакета: координаты, размеры
и порядок наложения таблиц. Раздел «Схема модели» рисует её так же, как окно
«Модель»: таблицы блоками с полями, участвующими в связях, и связи — ломаными
линиями со сторонами кардинальности (``1``/``*``) и стрелкой направления
фильтра. Наведение на линию подсвечивает оба поля связи в блоках.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
- `import math`
- `from dataclasses import dataclass, field`
- `from typing import Any, Dict, List, Optional, Sequence, Tuple`

**Модули проекта:**

- from [`core.schema`](schema.md) import DiagramDoc, DiagramNodeDoc, ModelDoc, RelationshipDoc

## Константы

| Имя | Значение |
| --- | --- |
| `FACT_FILL` | `'#e8f0fb'` |
| `DIM_FILL` | `'#f7f2e8'` |
| `BORDER` | `'#8fa9c9'` |
| `LINE` | `'#a9b6c9'` |
| `INACTIVE_LINE` | `'#c9a3a0'` |
| `ARROW` | `'#7f8a99'` |
| `REL_FIELD_FILL` | `'#dbeafe'` |
| `REL_FIELD_ACCENT` | `'#0078d4'` |
| `REL_FIELD_TEXT` | `'#0b3d66'` |
| `HEADER_H` | `30.0` |
| `ROW_H` | `18.0` |
| `BOTTOM_PAD` | `8.0` |
| `MIN_WIDTH` | `150.0` |
| `MIN_HEIGHT` | `HEADER_H + BOTTOM_PAD` |

## `_number()`

*Сигнатура:*

```python
def _number(value: Any) -> float
```

Вспомогательная функция «number». Принимает: `value`. Возвращает `float`. Вызывается из: `_fill_storage`, `_read_page`, `_read_storage`, `_read_visual`, `_read_visual_field`. Структура: строк: 5.

## `parse_diagram()`

*Сигнатура:*

```python
def parse_diagram(raw: Dict[str, Any]) -> DiagramDoc
```

Разобрать ``DiagramLayout`` в :class:`DiagramDoc`.

## `package_info()`

*Сигнатура:*

```python
def package_info(metadata: Dict[str, Any], settings: Dict[str, Any], version: Any) -> Dict[str, str]
```

Паспорт пакета: чем и когда создан файл.

``Metadata`` хранит признак создания (``CreatedFrom``), ``Settings`` —
версию Power BI Desktop, ``Version`` — формат контейнера.

## `layout_metrics()`

*Сигнатура:*

```python
def layout_metrics(diagram: DiagramDoc) -> Tuple[float, float]
```

Ширина и высота диаграммы по крайним блокам.

## `layout_bounds()`

*Сигнатура:*

```python
def layout_bounds(diagram: DiagramDoc) -> Tuple[float, float, float, float]
```

Границы блоков без пустых полей слева и сверху.

## `_escape()`

*Сигнатура:*

```python
def _escape(text: Any) -> str
```

Вспомогательная функция «escape». Принимает: `text`. Возвращает `str`. Вызывается из: `_block_html`, `_cell_html`, `_grid_html`, `_highlight_code`, `_link_html`. Структура: ветвлений: 1, строк: 2.

## `_cut()`

*Сигнатура:*

```python
def _cut(text: str, limit: int) -> str
```

Обрезать подпись по ширине блока.

## `_card()`

*Сигнатура:*

```python
def _card(value: str, default: str) -> str
```

Сторона кардинальности: ``1`` или ``*``.

## Класс `_Node`

*Декораторы:* `@dataclass`

Блок схемы с полями связей и их координатами.

## `_relation_fields()`

*Сигнатура:*

```python
def _relation_fields(table_key: str, relations: Sequence[RelationshipDoc]) -> List[Tuple[str, Tuple[int, ...]]]
```

Поля таблицы, участвующие в связях: ``(имя, номера связей)``.

Одно поле может быть стороной нескольких связей (например, ``Order_ID``
в цепочке) — тогда строка одна, а номера связей перечислены.

## `_node_order()`

*Сигнатура:*

```python
def _node_order(diagram: DiagramDoc) -> List[Any]
```

Вспомогательная функция «node order». Принимает: `diagram`. Возвращает `List[Any]`. Вызывается из: `_nodes`, `rows`. Структура: строк: 3.

## `_nodes()`

*Сигнатура:*

```python
def _nodes(diagram: DiagramDoc, relations: Sequence[RelationshipDoc]) -> List[_Node]
```

Блоки по содержимому: шапка и строки полей связей.

## `_connector()`

*Сигнатура:*

```python
def _connector(source: _Node, target: _Node, from_column: str, to_column: str) -> List[Tuple[float, float]]
```

Ломаная связи: выход из поля источника, вход в поле цели.

Как в Power BI, линия выходит из строки поля и идёт по ортогональным
отрезкам, а не по прямой через центры блоков.

## `_path()`

*Сигнатура:*

```python
def _path(points: Sequence[Tuple[float, float]]) -> str
```

Вспомогательная функция «path». Принимает: `points`. Возвращает `str`. Вызывается из: `_links`. Структура: строк: 5.

## `_point_at()`

*Сигнатура:*

```python
def _point_at(points: Sequence[Tuple[float, float]], fraction: float) -> Tuple[float, float, float, float]
```

Точка на ломаной: координаты и направление текущего отрезка.

## `_arrow()`

*Сигнатура:*

```python
def _arrow(points: Sequence[Tuple[float, float]], reverse: bool=False) -> str
```

Треугольник направления фильтра на середине линии.

## `_filter_direction()`

*Сигнатура:*

```python
def _filter_direction(relation: RelationshipDoc) -> int
```

Куда идёт фильтр: ``1`` — от ``from`` к ``to``, ``-1`` — обратно,
``0`` — в обе стороны (двунаправленная связь).

## `_card_label()`

*Сигнатура:*

```python
def _card_label(x: float, y: float, text: str, anchor: str, rel: str) -> str
```

Подпись стороны кардинальности у края блока.

## `_links()`

*Сигнатура:*

```python
def _links(nodes: Sequence[_Node], relations: Sequence[RelationshipDoc]) -> Tuple[str, str]
```

Связи: ломаные линии со стрелкой и отдельно — подписи ``1``/``*``.

Подписи рисуются поверх блоков отдельным слоем: у края блока они иначе
уходят под его заливку.

У каждой линии есть подсказка с парой полей, состоянием, типом и
направлением фильтра; ``data-rel`` связывает линию со строками полей,
чтобы при наведении подсветить оба поля в блоках.

## `_link_tip()`

*Сигнатура:*

```python
def _link_tip(relation: RelationshipDoc) -> str
```

Подсказка связи: куда идёт фильтр, состояние, тип и направление.

Пара полей показывается в порядке фильтрации, а не в порядке записи
связи: у связи «*:1» фильтр идёт от стороны «1» к стороне «*», и
прежняя подсказка читалась наоборот — будто фильтр течёт от фактов
к измерению.

## `_node_html()`

*Сигнатура:*

```python
def _node_html(node: _Node, facts: set, href: str) -> str
```

Блок таблицы: шапка и поля, участвующие в связях.

## `render_html()`

*Сигнатура:*

```python
def render_html(diagram: DiagramDoc, model: ModelDoc, anchors: Optional[Dict[str, str]]=None) -> str
```

SVG-схема модели: блоки таблиц с полями связей и связи.

``anchors`` — якоря строк «Источников» (имя таблицы → ``#row-src-…``):
блок схемы ведёт на описание таблицы.

## `rows()`

*Сигнатура:*

```python
def rows(diagram: DiagramDoc, relations: Sequence[RelationshipDoc]=()) -> List[List[str]]
```

Строки схемы для Excel: положение таблиц в координатах диаграммы.

## Кто использует

- [`core.analyzer`](analyzer.md)
