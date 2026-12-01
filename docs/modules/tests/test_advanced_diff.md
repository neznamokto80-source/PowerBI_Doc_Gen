# `tests/test_advanced_diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_advanced_diff`

**Назначение:** Новые возможности сравнения: снапшоты, семантика, переименования,

## Описание

Новые возможности сравнения: снапшоты, семантика, переименования,
влияние, карта макета и Markdown-выгрузка.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from copy import deepcopy`
- `from pathlib import Path`

**Внешние пакеты:**

- `from openpyxl import load_workbook`

**Модули проекта:**

- from [`core.diff`](../core/diff.md) import CHANGED, RENAMED, build_diff_html, compare
- from [`core.diff_map`](../core/diff_map.md) import MAP_NAME, render_html
- from [`core.export_excel`](../core/export_excel.md) import export_diff_excel
- from [`core.export_markdown`](../core/export_markdown.md) import build_markdown, default_markdown_name, export_markdown
- from [`core.html_diff`](../core/html_diff.md) import compare_sources
- from [`core.impact`](../core/impact.md) import IMPACT_NAME
- from [`core.snapshot`](../core/snapshot.md) import default_snapshot_name, is_snapshot, load_snapshot, save_snapshot, to_dict
- from [`core.textdiff`](../core/textdiff.md) import diff_fragments, highlight_html, semantic_changed

## `rows_of()`

*Сигнатура:*

```python
def rows_of(diff, section_name)
```

Функция «rows of». Принимает: `diff`, `section_name`. Возвращает вычисленное значение. Вызывается из: `test_html_is_a_source_on_either_side`, `test_html_versions_compare_by_sections`, `test_impact_section_lists_dependents_of_removed_column`, `test_measure_change_reports_fragment_and_dependencies`, `test_removed_column_is_reported_between_html`. Структура: строк: 3.

## `test_snapshot_roundtrip_keeps_document_unchanged()`

*Сигнатура:*

```python
def test_snapshot_roundtrip_keeps_document_unchanged(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «snapshot roundtrip keeps document unchanged». Что делает: создаёт `Path`. Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `save_snapshot`, `is_snapshot`, `load_snapshot`, `counters`, `compare`, `default_snapshot_name`. Структура: строк: 14.

## `test_snapshot_is_a_comparison_source()`

*Сигнатура:*

```python
def test_snapshot_is_a_comparison_source(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «snapshot is a comparison source». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `save_snapshot`, `measure`, `compare_sources`, `rows_of`. Структура: строк: 10.

## `test_token_diff_ignores_whitespace_and_highlights_changes()`

*Сигнатура:*

```python
def test_token_diff_ignores_whitespace_and_highlights_changes()
```

Тест-функция: проверяет сценарий «token diff ignores whitespace and highlights changes». Ничего не возвращает. Вызывает: `semantic_changed`, `diff_fragments`, `highlight_html`. Структура: строк: 7.

## `test_measure_change_reports_fragment_and_dependencies()`

*Сигнатура:*

```python
def test_measure_change_reports_fragment_and_dependencies(sample_result)
```

Тест-функция: проверяет сценарий «measure change reports fragment and dependencies». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `compare`, `rows_of`. Структура: строк: 9.

## `test_renamed_measure_is_not_added_and_removed()`

*Сигнатура:*

```python
def test_renamed_measure_is_not_added_and_removed(sample_result)
```

Тест-функция: проверяет сценарий «renamed measure is not added and removed». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `compare`, `rows_of`. Структура: строк: 14.

## `test_impact_section_lists_dependents_of_removed_column()`

*Сигнатура:*

```python
def test_impact_section_lists_dependents_of_removed_column(sample_result)
```

Тест-функция: проверяет сценарий «impact section lists dependents of removed column». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `compare`, `rows_of`. Структура: строк: 8.

## `test_change_map_marks_moved_visual()`

*Сигнатура:*

```python
def test_change_map_marks_moved_visual(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «change map marks moved visual». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `compare`, `render_html`, `build_diff_html`, `export_diff_excel`. Структура: строк: 13.

## `test_markdown_documentation_export()`

*Сигнатура:*

```python
def test_markdown_documentation_export(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «markdown documentation export». Что делает: создаёт `Path`. Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `build_markdown`, `export_markdown`, `default_markdown_name`. Структура: строк: 14.

## Кто использует

Модуль не импортируется другими модулями проекта.
