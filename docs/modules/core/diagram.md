# `core/diagram.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.diagram`

**Назначение:** Схема модели: расположение таблиц из ``DiagramLayout``.

## Описание

Схема модели: расположение таблиц из ``DiagramLayout``.

Power BI хранит диаграмму модели отдельной частью пакета: координаты, размеры
и порядок наложения таблиц. Раздел «Схема модели» рисует её так же, как окно
«Модель»: таблицы блоками, связи — линиями.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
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

## `_node_order()`

*Сигнатура:*

```python
def _node_order(diagram: DiagramDoc) -> List[DiagramNodeDoc]
```

Вспомогательная функция «node order». Принимает: `diagram`. Возвращает `List[DiagramNodeDoc]`. Вызывается из: `render_html`, `rows`. Структура: строк: 3.

## `_link_tip()`

*Сигнатура:*

```python
def _link_tip(relation: RelationshipDoc) -> str
```

Подсказка связи: что с чем, состояние, тип и направление.

## `_links()`

*Сигнатура:*

```python
def _links(diagram: DiagramDoc, model: ModelDoc, inner: Sequence[RelationshipDoc]) -> str
```

Линии связей между блоками; неактивные — штриховой линией.

У каждой линии есть подсказка с парой полей, состоянием, типом связи и
направлением фильтра: по рисунку это не прочитать, а связи на схеме
терялись.

## `render_html()`

*Сигнатура:*

```python
def render_html(diagram: DiagramDoc, model: ModelDoc, anchors: Optional[Dict[str, str]]=None) -> str
```

SVG-схема модели: блоки таблиц и связи.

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
