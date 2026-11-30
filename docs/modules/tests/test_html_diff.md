# `tests/test_html_diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_html_diff`

**Назначение:** Сравнение двух HTML-выгрузок документации (без .pbit).

## Описание

Сравнение двух HTML-выгрузок документации (без .pbit).

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from copy import deepcopy`

**Внешние пакеты:**

- `import pytest`

**Модули проекта:**

- from [`core.diff`](../core/diff.md) import ADDED, CHANGED, REMOVED, build_diff_html
- from [`core.export_html`](../core/export_html.md) import export_html
- from [`core.html_diff`](../core/html_diff.md) import compare_html, compare_sources

## `rows_of()`

*Сигнатура:*

```python
def rows_of(diff, section_name)
```

Функция «rows of». Принимает: `diff`, `section_name`. Возвращает вычисленное значение. Вызывается из: `test_html_is_a_source_on_either_side`, `test_html_versions_compare_by_sections`, `test_impact_section_lists_dependents_of_removed_column`, `test_measure_change_reports_fragment_and_dependencies`, `test_removed_column_is_reported_between_html`. Структура: строк: 3.

## `test_html_versions_compare_by_sections()`

*Сигнатура:*

```python
def test_html_versions_compare_by_sections(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «html versions compare by sections». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `measure`, `export_html`, `compare_html`, `rows_of`, `build_diff_html`. Структура: строк: 12.

## `test_identical_html_documents_have_no_changes()`

*Сигнатура:*

```python
def test_identical_html_documents_have_no_changes(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «identical html documents have no changes». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `export_html`, `compare_html`. Структура: строк: 5.

## `test_removed_column_is_reported_between_html()`

*Сигнатура:*

```python
def test_removed_column_is_reported_between_html(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «removed column is reported between html». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `table`, `export_html`, `compare_html`, `rows_of`. Структура: строк: 10.

## `test_html_is_a_source_on_either_side()`

*Сигнатура:*

```python
def test_html_is_a_source_on_either_side(sample_result, tmp_path)
```

HTML годится и в «Было», и в «Стало» — даже в паре с разбором .pbit.

## `test_not_a_documentation_file()`

*Сигнатура:*

```python
def test_not_a_documentation_file(tmp_path)
```

Тест-функция: проверяет сценарий «not a documentation file». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `compare_html`. Структура: строк: 5.

## Кто использует

Модуль не импортируется другими модулями проекта.
