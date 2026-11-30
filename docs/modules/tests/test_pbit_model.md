# `tests/test_pbit_model.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_pbit_model`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Модули проекта:**

- from [`core.pbit_model`](../core/pbit_model.md) import parse_model, source_type_label
- from [`tests.conftest`](conftest.md) import model_schema

## `test_tables_and_columns()`

*Сигнатура:*

```python
def test_tables_and_columns()
```

Тест-функция: проверяет сценарий «tables and columns». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`, `table`, `column`. Структура: строк: 15.

## `test_calculated_table_detected()`

*Сигнатура:*

```python
def test_calculated_table_detected()
```

Тест-функция: проверяет сценарий «calculated table detected». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`, `table`, `source_type_label`. Структура: строк: 6.

## `test_measures_sorted_and_formatted()`

*Сигнатура:*

```python
def test_measures_sorted_and_formatted()
```

Тест-функция: проверяет сценарий «measures sorted and formatted». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`, `table`, `measure`. Структура: строк: 9.

## `test_relationship_state()`

*Сигнатура:*

```python
def test_relationship_state()
```

Тест-функция: проверяет сценарий «relationship state». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`. Структура: строк: 7.

## `test_parameter_detection_and_queries()`

*Сигнатура:*

```python
def test_parameter_detection_and_queries()
```

Тест-функция: проверяет сценарий «parameter detection and queries». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`. Структура: строк: 5.

## `test_roles()`

*Сигнатура:*

```python
def test_roles()
```

Тест-функция: проверяет сценарий «roles». Ничего не возвращает. Вызывает: `parse_model`, `model_schema`. Структура: строк: 6.

## `test_tolerant_to_empty_schema()`

*Сигнатура:*

```python
def test_tolerant_to_empty_schema()
```

Тест-функция: проверяет сценарий «tolerant to empty schema». Ничего не возвращает. Вызывает: `parse_model`. Структура: строк: 4.

## Кто использует

Модуль не импортируется другими модулями проекта.
