# `tests/test_linkcheck.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_linkcheck`

**Назначение:** Самопроверка ссылок и якорей: дубликаты id и переходы без цели.

## Описание

Самопроверка ссылок и якорей: дубликаты id и переходы без цели.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from pathlib import Path`

**Модули проекта:**

- from [`core.export_excel`](../core/export_excel.md) import export_excel
- from [`core.export_html`](../core/export_html.md) import build_html, export_html
- from [`core.linkcheck`](../core/linkcheck.md) import check_html, check_targets

## `test_check_targets_finds_duplicate_and_dead_link()`

*Сигнатура:*

```python
def test_check_targets_finds_duplicate_and_dead_link()
```

Тест-функция: проверяет сценарий «check targets finds duplicate and dead link». Ничего не возвращает. Вызывает: `check_targets`. Структура: строк: 5.

## `test_check_targets_flags_empty_id()`

*Сигнатура:*

```python
def test_check_targets_flags_empty_id()
```

Тест-функция: проверяет сценарий «check targets flags empty id». Ничего не возвращает. Вызывает: `check_targets`. Структура: строк: 2.

## `test_html_links_of_sample_document_are_intact()`

*Сигнатура:*

```python
def test_html_links_of_sample_document_are_intact(sample_result)
```

Тест-функция: проверяет сценарий «html links of sample document are intact». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `check_html`, `build_html`. Структура: строк: 2.

## `test_duplicate_ids_and_dead_links_are_reported()`

*Сигнатура:*

```python
def test_duplicate_ids_and_dead_links_are_reported()
```

Тест-функция: проверяет сценарий «duplicate ids and dead links are reported». Ничего не возвращает. Вызывает: `check_html`. Структура: строк: 6.

## `test_quirk_template_exports_intact_links()`

*Сигнатура:*

```python
def test_quirk_template_exports_intact_links(quirk_result, tmp_path)
```

Пустые id листа и визуалов, служебный field_id — переходы целые.

## Кто использует

Модуль не импортируется другими модулями проекта.
