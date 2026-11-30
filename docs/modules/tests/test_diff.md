# `tests/test_diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_diff`

**Назначение:** Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка.

## Описание

Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from copy import deepcopy`
- `from pathlib import Path`

**Модули проекта:**

- from [`core.diff`](../core/diff.md) import ADDED, CHANGED, REMOVED, build_diff_html, compare, default_diff_name, export_diff_html
- from [`core.document`](../core/document.md) import cell_text
- from [`core.schema`](../core/schema.md) import ColumnDoc

## `block_rows()`

*Сигнатура:*

```python
def block_rows(diff, section_name)
```

Функция «block rows». Принимает: `diff`, `section_name`. Возвращает вычисленное значение. Вызывается из: `test_added_and_removed_objects`, `test_measure_and_description_changes`, `test_new_page_is_reported`. Структура: строк: 3.

## `test_identical_versions_have_no_changes()`

*Сигнатура:*

```python
def test_identical_versions_have_no_changes(sample_result)
```

Тест-функция: проверяет сценарий «identical versions have no changes». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `compare`, `summary_line`. Структура: строк: 6.

## `test_measure_and_description_changes()`

*Сигнатура:*

```python
def test_measure_and_description_changes(sample_result)
```

Тест-функция: проверяет сценарий «measure and description changes». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `table`, `compare`, `block_rows`. Структура: строк: 18.

## `test_added_and_removed_objects()`

*Сигнатура:*

```python
def test_added_and_removed_objects(sample_result)
```

Тест-функция: проверяет сценарий «added and removed objects». Что делает: создаёт `ColumnDoc`. Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `compare`, `block_rows`, `cell_text`. Структура: строк: 16.

## `test_new_page_is_reported()`

*Сигнатура:*

```python
def test_new_page_is_reported(sample_result)
```

Тест-функция: проверяет сценарий «new page is reported». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `compare`, `block_rows`. Структура: строк: 11.

## `test_diff_html_export()`

*Сигнатура:*

```python
def test_diff_html_export(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «diff html export». Что делает: создаёт `Path`. Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `measure`, `compare`, `build_diff_html`, `export_diff_html`, `default_diff_name`. Структура: строк: 16.

## Кто использует

Модуль не импортируется другими модулями проекта.
