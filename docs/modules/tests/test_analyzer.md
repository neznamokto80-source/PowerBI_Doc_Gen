# `tests/test_analyzer.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_analyzer`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Внешние пакеты:**

- `import pytest`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import AnalysisError, analyze, detect_file_kind
- from [`core.schema`](../core/schema.md) import stable_id

## `test_detect_kind()`

*Сигнатура:*

```python
def test_detect_kind(sample_pbit)
```

Тест-функция: проверяет сценарий «detect kind». Принимает: `sample_pbit`. Ничего не возвращает. Вызывает: `detect_file_kind`. Структура: строк: 2.

## `test_ids_are_stable_and_independent_of_order()`

*Сигнатура:*

```python
def test_ids_are_stable_and_independent_of_order(sample_result)
```

ID — хеш от имени, а не номер объекта в модели.

## `test_ids_do_not_change_when_object_is_inserted()`

*Сигнатура:*

```python
def test_ids_do_not_change_when_object_is_inserted(sample_result)
```

Вставка таблицы не сдвигает ID остальных объектов.

## `test_counters()`

*Сигнатура:*

```python
def test_counters(sample_result)
```

Тест-функция: проверяет сценарий «counters». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `counters`. Структура: строк: 9.

## `test_visual_fields_resolved()`

*Сигнатура:*

```python
def test_visual_fields_resolved(sample_result)
```

Тест-функция: проверяет сценарий «visual fields resolved». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `stable_id`. Структура: строк: 6.

## `test_statistics_rows()`

*Сигнатура:*

```python
def test_statistics_rows(sample_result)
```

Тест-функция: проверяет сценарий «statistics rows». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `statistics_rows`. Структура: строк: 4.

## `test_detail_log_has_field_origins()`

*Сигнатура:*

```python
def test_detail_log_has_field_origins(sample_pbit, tmp_path)
```

Детальный лог: модель, визуалы и откуда взято каждое поле.

## `test_progress_callback()`

*Сигнатура:*

```python
def test_progress_callback(sample_pbit)
```

Тест-функция: проверяет сценарий «progress callback». Принимает: `sample_pbit`. Ничего не возвращает. Вызывает: `analyze`. Структура: строк: 5.

## `test_missing_file()`

*Сигнатура:*

```python
def test_missing_file()
```

Тест-функция: проверяет сценарий «missing file». Ничего не возвращает. Вызывает: `analyze`. Структура: строк: 3.

## `test_bad_extension()`

*Сигнатура:*

```python
def test_bad_extension(tmp_path)
```

Тест-функция: проверяет сценарий «bad extension». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `detect_file_kind`. Структура: строк: 5.

## `test_query_ref_with_distorted_prefix()`

*Сигнатура:*

```python
def test_query_ref_with_distorted_prefix()
```

«! Меры SQL.100.1 …» без queryMetadata находит меру «700.1 …».

## `test_broken_zip()`

*Сигнатура:*

```python
def test_broken_zip(tmp_path)
```

Тест-функция: проверяет сценарий «broken zip». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `analyze`. Структура: строк: 5.

## Кто использует

Модуль не импортируется другими модулями проекта.
