# `core/lineage.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.lineage`

**Назначение:** Граф зависимостей документации: источники, таблицы, столбцы, меры, визуалы.

## Описание

Граф зависимостей документации: источники, таблицы, столбцы, меры, визуалы.

Граф строится по уже разобранной модели и отчёту, поэтому одинаково работает
для ``.pbit`` и ``.pbix`` (у последнего просто нет визуалов).

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from collections import deque`
- `from dataclasses import dataclass, field`
- `from typing import Any, Dict, List, Optional, Set, Tuple`

**Модули проекта:**

- from [`core.schema`](schema.md) import AnalysisResult, ColumnDoc, MeasureDoc, ModelDoc

## Константы

| Имя | Значение |
| --- | --- |
| `TYPE_SOURCE` | `'Источник'` |
| `TYPE_TABLE` | `'Таблица'` |
| `TYPE_COLUMN` | `'Столбец'` |
| `TYPE_MEASURE` | `'Мера'` |
| `TYPE_VISUAL` | `'Визуал'` |
| `TYPE_RELATION` | `'Связь'` |
| `RELATION_SUPPLY` | `'Подача данных'` |
| `RELATION_CONTAINS` | `'Содержит'` |
| `RELATION_USES` | `'Зависит от'` |
| `RELATION_SHOWS` | `'Используется в'` |
| `RELATION_LINK` | `'Связь'` |
| `RELATION_DERIVES` | `'Зависит от'` |
| `CALCULATED_CONTEXT` | `'Вычисляемая таблица'` |
| `_COLUMN_QUOTED` | `re.compile("'([^']+)'\\s*\\[([^\\]]+)\\]")` |
| `_COLUMN_BARE` | `re.compile("(?<![\\w\\]\\['])([A-Za-zА-Яа-я_][\\w.]*)\\s*\\[([^\\]]+)\\]")` |
| `_MEASURE_REF` | `re.compile('\\[([^\\]]+)\\]')` |
| `_TABLE_QUOTED` | `re.compile("'([^']+)'")` |
| `_TABLE_BARE` | `re.compile('(?<![\\w\\].])([A-Za-zА-Яа-я_][\\w]*)\\s*(?=[\\[(])')` |

## `name_key()`

*Сигнатура:*

```python
def name_key(name: str) -> str
```

Ключ имени Power BI: без обрамляющих кавычек и ведущего «!».

В модели встречаются имена вида ``'!7.0 Чистая прибыль'``, а в queryRef —
``!7.0 Чистая прибыль``; для сравнения они должны совпадать.

## Класс `LineageNode`

*Декораторы:* `@dataclass`

Узел графа.

## Класс `LineageEdge`

*Декораторы:* `@dataclass`

Ребро графа: источник → приёмник.

### Методы

#### `row()`

*Сигнатура:*

```python
def row(self) -> Tuple[str, ...]
```

Функция «row». Возвращает `Tuple[str, ...]`. Вызывается из: `_focus_row`, `delete_rows`, `rows`. Структура: строк: 4.

## Класс `LineageGraph`

*Декораторы:* `@dataclass`

Направленный граф зависимостей документации.

### Методы

#### `add_node()`

*Сигнатура:*

```python
def add_node(self, node_id: str, node_type: str, name: str) -> str
```

Функция «add node»: добавляет. Что делает: создаёт `LineageNode`. Принимает: `node_id`, `node_type`, `name`. Возвращает `str`. Вызывается из: `_add_parameter_edges`, `build_lineage`. Структура: ветвлений: 1, строк: 4.

#### `add_edge()`

*Сигнатура:*

```python
def add_edge(self, source_id: str, target_id: str, relation: str, context: str='') -> None
```

Функция «add edge»: добавляет. Что делает: создаёт `LineageEdge`. Принимает: `source_id`, `target_id`, `relation`, `context`. Возвращает `None`. Вызывается из: `_add_conditional_edges`, `_add_parameter_edges`, `_add_security_edges`, `_add_sort_edges`, `build_lineage`. Структура: ветвлений: 2, строк: 20.

#### `_neighbours()`

*Сигнатура:*

```python
def _neighbours(self, node_id: str, forward: bool) -> List[LineageEdge]
```

Вспомогательная функция «neighbours». Принимает: `node_id`, `forward`. Возвращает `List[LineageEdge]`. Вызывается из: `_walk`. Структура: ветвлений: 1, строк: 4.

#### `_walk()`

*Сигнатура:*

```python
def _walk(self, node_id: str, forward: bool) -> List[LineageEdge]
```

Вспомогательная функция «walk». Принимает: `node_id`, `forward`. Возвращает `List[LineageEdge]`. Вызывает: `_neighbours`, `add`. Вызывается из: `downstream`, `upstream`. Структура: ветвлений: 3, циклов: 2, строк: 15.

#### `upstream()`

*Сигнатура:*

```python
def upstream(self, node_id: str) -> List[LineageEdge]
```

Что влияет на объект.

#### `downstream()`

*Сигнатура:*

```python
def downstream(self, node_id: str) -> List[LineageEdge]
```

На что влияет объект.

#### `rows()`

*Сигнатура:*

```python
def rows(self, focus: Optional[str]=None, direction: str='both') -> List[Tuple[str, ...]]
```

Строки для листа «Линейдж» (без фокуса — все рёбра).

#### `_focus_row()`

*Сигнатура:*

```python
def _focus_row(self, focus: str, edge: LineageEdge) -> Tuple[str, ...]
```

Вспомогательная функция «focus row». Принимает: `focus`, `edge`. Возвращает `Tuple[str, ...]`. Вызывает: `row`. Вызывается из: `rows`. Структура: ветвлений: 2, строк: 5.

#### `focus_options()`

*Сигнатура:*

```python
def focus_options(self) -> List[Tuple[str, str, str]]
```

Пункты для «Фокус для lineage»: (id, тип, имя).

#### `describe()`

*Сигнатура:*

```python
def describe(self, node_id: str) -> str
```

Функция «describe». Принимает: `node_id`. Возвращает `str`. Вызывается из: `focus_label`, `show`. Структура: ветвлений: 1, строк: 5.

#### `find_id()`

*Сигнатура:*

```python
def find_id(self, text: str) -> Optional[str]
```

ID узла по ID или по имени (для фокуса lineage).

## `dax_references()`

*Сигнатура:*

```python
def dax_references(expression: str, model: ModelDoc, owner_measure: str='') -> Tuple[List[str], List[str], List[str]]
```

Ссылки DAX: (меры, "таблица[столбец]", таблицы).

## `_column_index()`

*Сигнатура:*

```python
def _column_index(model: ModelDoc) -> Dict[str, ColumnDoc]
```

Вспомогательная функция «column index». Что делает: формирует словарь из `model.all_columns`. Принимает: `model`. Возвращает словарь. Вызывается из: `build_lineage`. Структура: строк: 3.

## `_measure_index()`

*Сигнатура:*

```python
def _measure_index(model: ModelDoc) -> Dict[str, MeasureDoc]
```

Вспомогательная функция «measure index». Что делает: формирует словарь из `model.all_measures`. Принимает: `model`. Возвращает словарь. Вызывает: `name_key`. Вызывается из: `build_lineage`. Структура: строк: 2.

## `_table_index()`

*Сигнатура:*

```python
def _table_index(model: ModelDoc) -> Dict[str, Any]
```

Вспомогательная функция «table index». Что делает: формирует словарь из `model.tables`. Принимает: `model`. Возвращает словарь. Вызывается из: `build_lineage`. Структура: строк: 2.

## `build_lineage()`

*Сигнатура:*

```python
def build_lineage(result: AnalysisResult) -> LineageGraph
```

Построить граф зависимостей по результату анализа.

## `_parameter_refs()`

*Сигнатура:*

```python
def _parameter_refs(parameter: str) -> List[str]
```

Ссылки поля-параметра: ``Параметр[Параметр], Параметр[Другое]``.

## `_single_column_by_name()`

*Сигнатура:*

```python
def _single_column_by_name(model: ModelDoc, name: str) -> Optional[ColumnDoc]
```

Столбец по имени, если оно однозначно во всей модели.

## `_filter_target()`

*Сигнатура:*

```python
def _filter_target(visual_filter: Any, columns: Dict[str, ColumnDoc]) -> str
```

ID столбца, на который ссылается фильтр.

## `_add_conditional_edges()`

*Сигнатура:*

```python
def _add_conditional_edges(result: AnalysisResult, graph: LineageGraph, columns: Dict[str, ColumnDoc], measures: Dict[str, MeasureDoc]) -> None
```

Условное форматирование — скрытое использование поля.

## `_add_sort_edges()`

*Сигнатура:*

```python
def _add_sort_edges(model: ModelDoc, graph: LineageGraph, columns: Dict[str, ColumnDoc]) -> None
```

Столбец сортировки другого столбца — зависимость модели.

## `_add_security_edges()`

*Сигнатура:*

```python
def _add_security_edges(model: ModelDoc, graph: LineageGraph, columns: Dict[str, ColumnDoc], measures: Dict[str, MeasureDoc], tables: Dict[str, Any]) -> None
```

RLS: поля из правил безопасности тоже используются.

## `_add_parameter_edges()`

*Сигнатура:*

```python
def _add_parameter_edges(model: ModelDoc, graph: LineageGraph) -> None
```

Параметры M, на которые ссылаются запросы таблиц.

## `lineage_section_rows()`

*Сигнатура:*

```python
def lineage_section_rows(graph: LineageGraph, focus: Optional[str]=None, direction: str='both') -> List[Tuple[str, ...]]
```

Строки раздела «Линейдж» с учётом фокуса.

## Кто использует

- [`core.analyzer`](analyzer.md)
- [`core.document`](document.md)
- [`core.impact`](impact.md)
- [`core.severity`](severity.md)
- [`tests.test_lineage`](../tests/test_lineage.md)
