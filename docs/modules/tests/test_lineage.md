# `tests/test_lineage.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_lineage`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import assign_ids
- from [`core.lineage`](../core/lineage.md) import CALCULATED_CONTEXT, RELATION_CONTAINS, RELATION_DERIVES, RELATION_USES, TYPE_TABLE, build_lineage
- from [`core.schema`](../core/schema.md) import AnalysisResult, ColumnDoc, ModelDoc, PartitionDoc, TableDoc, stable_id

## Константы

| Имя | Значение |
| --- | --- |
| `T_SALES` | `stable_id('table', 'Продажи')` |
| `C_DATE` | `stable_id('column', 'Продажи', 'Дата')` |
| `C_SUM` | `stable_id('column', 'Продажи', 'Сумма')` |
| `C_MARGIN` | `stable_id('column', 'Продажи', 'Маржа')` |
| `M_TOTAL` | `stable_id('measure', 'Итог')` |
| `M_PCT` | `stable_id('measure', 'Маржа %')` |

## `test_nodes_and_ids()`

*Сигнатура:*

```python
def test_nodes_and_ids(sample_result)
```

Тест-функция: проверяет сценарий «nodes and ids». Принимает: `sample_result`. Ничего не возвращает. Структура: строк: 6.

## `test_source_supply_edges()`

*Сигнатура:*

```python
def test_source_supply_edges(sample_result)
```

Тест-функция: проверяет сценарий «source supply edges». Принимает: `sample_result`. Ничего не возвращает. Структура: строк: 5.

## `test_calculated_column_dependency()`

*Сигнатура:*

```python
def test_calculated_column_dependency(sample_result)
```

Тест-функция: проверяет сценарий «calculated column dependency». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `upstream`. Структура: строк: 4.

## `test_measure_dependencies()`

*Сигнатура:*

```python
def test_measure_dependencies(sample_result)
```

Тест-функция: проверяет сценарий «measure dependencies». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `upstream`. Структура: строк: 6.

## `test_visual_edges()`

*Сигнатура:*

```python
def test_visual_edges(sample_result)
```

Тест-функция: проверяет сценарий «visual edges». Принимает: `sample_result`. Ничего не возвращает. Структура: строк: 6.

## `test_measure_uses_table_reference()`

*Сигнатура:*

```python
def test_measure_uses_table_reference(sample_result)
```

Тест-функция: проверяет сценарий «measure uses table reference». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `upstream`. Структура: строк: 5.

## `test_relationship_edge()`

*Сигнатура:*

```python
def test_relationship_edge(sample_result)
```

Тест-функция: проверяет сценарий «relationship edge». Принимает: `sample_result`. Ничего не возвращает. Структура: строк: 4.

## `test_focus_rows_and_search()`

*Сигнатура:*

```python
def test_focus_rows_and_search(sample_result)
```

Тест-функция: проверяет сценарий «focus rows and search». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `rows`, `find_id`. Структура: строк: 8.

## `test_calculated_table_dependency()`

*Сигнатура:*

```python
def test_calculated_table_dependency()
```

calendar зависит от '_РегистрБухгалтерии'[Дата], даже если объявлена первой.

## `test_name_key_strips_quotes_and_bang()`

*Сигнатура:*

```python
def test_name_key_strips_quotes_and_bang()
```

'!7.0 …', !7.0 … и 7.0 … — одно и то же имя.

## `test_column_reference_respects_case()`

*Сигнатура:*

```python
def test_column_reference_respects_case()
```

'_ПланСчетов'[Код] и столбец «код» — один объект (Power BI без регистра).

## `test_document_measure_formula_links_are_direct()`

*Сигнатура:*

```python
def test_document_measure_formula_links_are_direct(sample_result)
```

В формуле меры — ссылки только на прямые зависимости.

## `test_focus_options_are_sorted()`

*Сигнатура:*

```python
def test_focus_options_are_sorted(sample_result)
```

Тест-функция: проверяет сценарий «focus options are sorted». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `focus_options`. Структура: строк: 7.

## Кто использует

Модуль не импортируется другими модулями проекта.
