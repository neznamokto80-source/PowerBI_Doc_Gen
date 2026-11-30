# `tests/test_help_links.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_help_links`

**Назначение:** Ссылки в «Технической документации»: относительные пути и папки.

## Описание

Ссылки в «Технической документации»: относительные пути и папки.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from pathlib import Path`

**Модули проекта:**

- from [`gui.views.help`](../gui/views/help.md) import resolve_doc_link

## Константы

| Имя | Значение |
| --- | --- |
| `ROOT` | `Path(__file__).resolve().parents[1]` |

## `test_module_link_from_technical_index()`

*Сигнатура:*

```python
def test_module_link_from_technical_index()
```

Тест-функция: проверяет сценарий «module link from technical index». Что делает: создаёт `Path`. Ничего не возвращает. Вызывает: `resolve_doc_link`. Структура: строк: 5.

## `test_back_link_from_module_page()`

*Сигнатура:*

```python
def test_back_link_from_module_page()
```

Тест-функция: проверяет сценарий «back link from module page». Что делает: создаёт `Path`. Ничего не возвращает. Вызывает: `resolve_doc_link`. Структура: строк: 5.

## `test_folder_link_opens_index()`

*Сигнатура:*

```python
def test_folder_link_opens_index()
```

Тест-функция: проверяет сценарий «folder link opens index». Что делает: создаёт `Path`. Ничего не возвращает. Вызывает: `resolve_doc_link`. Структура: строк: 5.

## `test_external_and_missing_links_are_not_files()`

*Сигнатура:*

```python
def test_external_and_missing_links_are_not_files()
```

Тест-функция: проверяет сценарий «external and missing links are not files». Ничего не возвращает. Вызывает: `resolve_doc_link`. Структура: строк: 5.

## Кто использует

Модуль не импортируется другими модулями проекта.
