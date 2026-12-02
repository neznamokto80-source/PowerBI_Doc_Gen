# `core/pbit_model.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.pbit_model`

**Назначение:** Разбор слоя модели ``.pbit`` — ``DataModelSchema``.

## Описание

Разбор слоя модели ``.pbit`` — ``DataModelSchema``.

Функции терпимы к отсутствующим ключам: структура файла немного отличается
между версиями Power BI, поэтому любое поле читается с значением по умолчанию.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `from typing import Any, Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import ColumnDoc, ExpressionDoc, HierarchyDoc, MeasureDoc, ModelDoc, PartitionDoc, RelationshipDoc, RoleDoc, TableDoc, TablePermissionDoc, as_multiline

## Константы

| Имя | Значение |
| --- | --- |
| `SOURCE_TYPE_LABELS` | `{'m': 'Power Query (M)', 'calculated': 'Вычисляемая таблица (DAX)', 'entity': 'С` |

## `source_type_label()`

*Сигнатура:*

```python
def source_type_label(source_type: Any, table_is_calculated: bool=False) -> str
```

Человеческая подпись источника раздела.

## `_truthy()`

*Сигнатура:*

```python
def _truthy(value: Any) -> bool
```

Вспомогательная функция «truthy». Принимает: `value`. Возвращает `bool`. Вызывается из: `_expression_is_parameter`, `_parse_columns`, `_parse_measures`, `_parse_relationships`, `_slicer_hidden`. Структура: ветвлений: 2, строк: 6.

## `_clean_name()`

*Сигнатура:*

```python
def _clean_name(value: Any) -> str
```

Имя без обрамляющих одинарных кавычек.

В DataModelSchema встречается имя меры ``'!7.0 Чистая прибыль'``:
в интерфейсе и в queryRef оно без кавычек.

## `_format_from_measure()`

*Сигнатура:*

```python
def _format_from_measure(measure: Dict[str, Any]) -> str
```

Строка формата меры: поле, определение или аннотация ``Format``.

## `_annotation_map()`

*Сигнатура:*

```python
def _annotation_map(raw: Any) -> Dict[str, str]
```

Аннотации объекта в словарь имя → значение.

## `_parse_partitions()`

*Сигнатура:*

```python
def _parse_partitions(table: Dict[str, Any]) -> List[PartitionDoc]
```

Вспомогательная функция «parse partitions»: разбирает. Что делает: создаёт `PartitionDoc`. Принимает: `table`. Возвращает `List[PartitionDoc]`. Вызывает: `as_multiline`. Вызывается из: `parse_model`. Структура: ветвлений: 2, циклов: 1, строк: 15.

## `_parse_columns()`

*Сигнатура:*

```python
def _parse_columns(table: Dict[str, Any], table_name: str, calculated_table: bool) -> List[ColumnDoc]
```

Вспомогательная функция «parse columns»: разбирает. Что делает: создаёт `ColumnDoc`. Принимает: `table`, `table_name`, `calculated_table`. Возвращает `List[ColumnDoc]`. Вызывает: `as_multiline`, `_truthy`, `_annotation_map`. Вызывается из: `parse_model`. Структура: ветвлений: 2, циклов: 1, строк: 25.

## `_parse_measures()`

*Сигнатура:*

```python
def _parse_measures(table: Dict[str, Any], table_name: str) -> List[MeasureDoc]
```

Вспомогательная функция «parse measures»: разбирает. Что делает: создаёт `MeasureDoc`. Принимает: `table`, `table_name`. Возвращает `List[MeasureDoc]`. Вызывает: `_clean_name`, `as_multiline`, `_format_from_measure`, `_truthy`. Вызывается из: `parse_model`. Структура: ветвлений: 1, циклов: 1, строк: 17.

## `_parse_hierarchies()`

*Сигнатура:*

```python
def _parse_hierarchies(table: Dict[str, Any], table_name: str) -> List[HierarchyDoc]
```

Иерархии таблицы и их уровни (порядок уровней сохраняется).

## `_parse_relationships()`

*Сигнатура:*

```python
def _parse_relationships(model: Dict[str, Any]) -> List[RelationshipDoc]
```

Вспомогательная функция «parse relationships»: разбирает. Что делает: создаёт `RelationshipDoc`. Принимает: `model`. Возвращает `List[RelationshipDoc]`. Вызывает: `_truthy`. Вызывается из: `parse_model`. Структура: ветвлений: 2, циклов: 1, строк: 18.

## `_expression_is_parameter()`

*Сигнатура:*

```python
def _expression_is_parameter(expression: Dict[str, Any]) -> bool
```

Вспомогательная функция «expression is parameter». Принимает: `expression`. Возвращает `bool`. Вызывает: `as_multiline`, `_truthy`. Вызывается из: `_parse_expressions`. Структура: ветвлений: 4, циклов: 1, строк: 14.

## `_parse_expressions()`

*Сигнатура:*

```python
def _parse_expressions(model: Dict[str, Any]) -> List[ExpressionDoc]
```

Вспомогательная функция «parse expressions»: разбирает. Что делает: создаёт `ExpressionDoc`. Принимает: `model`. Возвращает `List[ExpressionDoc]`. Вызывает: `as_multiline`, `_expression_is_parameter`. Вызывается из: `parse_model`. Структура: ветвлений: 1, циклов: 1, строк: 15.

## `_parse_roles()`

*Сигнатура:*

```python
def _parse_roles(model: Dict[str, Any]) -> List[RoleDoc]
```

Вспомогательная функция «parse roles»: разбирает. Что делает: создаёт `TablePermissionDoc`, `RoleDoc`. Принимает: `model`. Возвращает `List[RoleDoc]`. Вызывает: `as_multiline`. Вызывается из: `parse_model`. Структура: ветвлений: 2, циклов: 2, строк: 19.

## `parse_model()`

*Сигнатура:*

```python
def parse_model(schema: Dict[str, Any]) -> ModelDoc
```

Разобрать ``DataModelSchema`` в :class:`ModelDoc`.

## `_parse_query_order()`

*Сигнатура:*

```python
def _parse_query_order(model_part: Dict[str, Any]) -> List[str]
```

Порядок таблиц из ``PBI_QueryOrder``: как в списке «Данные» Power BI.

## `_order_tables()`

*Сигнатура:*

```python
def _order_tables(tables: List[TableDoc], order: List[str]) -> List[TableDoc]
```

Переставить таблицы по ``PBI_QueryOrder``.

В файле таблицы идут в порядке создания, а в Power BI — в порядке запросов;
от этого зависят номера таблиц в ID столбцов. Служебные таблицы, которых
нет в списке, остаются в конце в исходном порядке.

## `model_statistics()`

*Сигнатура:*

```python
def model_statistics(model: ModelDoc) -> List[tuple]
```

Короткая сводка модели для раздела «Статистика».

## Кто использует

- [`tests.test_pbit_model`](../tests/test_pbit_model.md)
