# `tests/test_sample_integration.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_sample_integration`

**Назначение:** Проверка на реальном шаблоне Power BI.

## Описание

Проверка на реальном шаблоне Power BI.

Путь берётся из ``PBI_DOCGEN_SAMPLE``, иначе — типовое место примеров.
Если файла нет, тест пропускается: набор тестов остаётся автономным.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from pathlib import Path`

**Внешние пакеты:**

- `import pytest`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import analyze
- from [`core.document`](../core/document.md) import build_document
- from [`core.export_excel`](../core/export_excel.md) import export_excel
- from [`core.export_html`](../core/export_html.md) import export_html

## Константы

| Имя | Значение |
| --- | --- |
| `DEFAULT_SAMPLE` | `Path('D:\\temp\\примеры\\dds.pbit')` |
| `SAMPLE` | `_sample_path()` |

## `_sample_path()`

*Сигнатура:*

```python
def _sample_path() -> Path
```

Вспомогательная функция «sample path». Что делает: создаёт `Path`. Возвращает `Path`. Структура: ветвлений: 1, строк: 3.

## `real_result()`

*Декораторы:* `@pytest.fixture(scope='module')`

*Сигнатура:*

```python
def real_result()
```

Функция «real result». Возвращает `analyze(str(SAMPLE))`. Вызывает: `analyze`. Структура: строк: 2.

## `test_real_model_parsed()`

*Сигнатура:*

```python
def test_real_model_parsed(real_result)
```

Тест-функция: проверяет сценарий «real model parsed». Принимает: `real_result`. Ничего не возвращает. Вызывает: `counters`. Структура: строк: 7.

## `test_real_ids_are_unique()`

*Сигнатура:*

```python
def test_real_ids_are_unique(real_result)
```

Тест-функция: проверяет сценарий «real ids are unique». Принимает: `real_result`. Ничего не возвращает. Структура: строк: 8.

## `test_real_visual_fields_resolved()`

*Сигнатура:*

```python
def test_real_visual_fields_resolved(real_result)
```

Тест-функция: проверяет сценарий «real visual fields resolved». Принимает: `real_result`. Ничего не возвращает. Структура: строк: 9.

## `test_real_document_and_exports()`

*Сигнатура:*

```python
def test_real_document_and_exports(real_result, tmp_path)
```

Тест-функция: проверяет сценарий «real document and exports». Что делает: создаёт `Path`. Принимает: `real_result`, `tmp_path`. Ничего не возвращает. Вызывает: `build_document`, `export_excel`, `export_html`. Структура: строк: 9.

## Кто использует

Модуль не импортируется другими модулями проекта.
