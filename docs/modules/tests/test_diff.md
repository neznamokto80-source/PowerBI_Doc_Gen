# `tests/test_diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_diff`

**Назначение:** Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка.

## Описание

Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `from copy import deepcopy`
- `from pathlib import Path`

**Внешние пакеты:**

- `from openpyxl import load_workbook`

**Модули проекта:**

- from [`core.diff`](../core/diff.md) import ADDED, CHANGED, REMOVED, build_diff_html, compare, default_diff_excel_name, default_diff_name, export_diff_html
- from [`core.document`](../core/document.md) import cell_text
- from [`core.export_excel`](../core/export_excel.md) import export_diff_excel
- from [`core.schema`](../core/schema.md) import ColumnDoc, stable_id

## `block_rows()`

*Сигнатура:*

```python
def block_rows(diff, section_name)
```

Функция «block rows». Принимает: `diff`, `section_name`. Возвращает вычисленное значение. Вызывается из: `test_added_and_removed_objects`, `test_measure_and_description_changes`, `test_new_page_is_reported`, `test_untitled_visuals_are_matched_without_loss`. Структура: строк: 3.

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

Тест-функция: проверяет сценарий «measure and description changes». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `table`, `compare`, `block_rows`. Структура: строк: 20.

## `test_added_and_removed_objects()`

*Сигнатура:*

```python
def test_added_and_removed_objects(sample_result)
```

Тест-функция: проверяет сценарий «added and removed objects». Что делает: создаёт `ColumnDoc`. Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `stable_id`, `compare`, `block_rows`, `cell_text`. Структура: строк: 18.

## `test_new_page_is_reported()`

*Сигнатура:*

```python
def test_new_page_is_reported(sample_result)
```

Тест-функция: проверяет сценарий «new page is reported». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `compare`, `block_rows`. Структура: строк: 11.

## `test_untitled_visuals_are_matched_without_loss()`

*Сигнатура:*

```python
def test_untitled_visuals_are_matched_without_loss(tmp_path)
```

Лист из безымянных визуалов: ключ по месту, ни одно изменение не теряется.

## `test_diff_html_export()`

*Сигнатура:*

```python
def test_diff_html_export(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «diff html export». Что делает: создаёт `Path`. Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `measure`, `compare`, `build_diff_html`, `export_diff_html`, `default_diff_name`. Структура: строк: 27.

## `test_diff_excel_contains_changes_and_new_document()`

*Сигнатура:*

```python
def test_diff_excel_contains_changes_and_new_document(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «diff excel contains changes and new document». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `measure`, `compare`, `export_diff_excel`, `default_diff_excel_name`. Структура: строк: 19.

## Вложенные функции

*Вложена в:* `test_untitled_visuals_are_matched_without_loss`

### `config()`

*Сигнатура:*

```python
def config(refs)
```

Функция «config». Принимает: `refs`. Возвращает вычисленное значение. Вызывается из: `layout`. Структура: строк: 5.

*Вложена в:* `test_untitled_visuals_are_matched_without_loss`

### `layout()`

*Сигнатура:*

```python
def layout(visuals)
```

Функция «layout». Принимает: `visuals`. Возвращает вычисленное значение. Вызывает: `config`. Вызывается из: `_fit_to_content`, `sample_pbit`, `test_conditional_format_marked_on_visual`, `test_conditional_formatting`, `test_dax_number_suffix_removed`. Структура: строк: 11.

## Кто использует

Модуль не импортируется другими модулями проекта.
