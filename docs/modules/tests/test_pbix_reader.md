# `tests/test_pbix_reader.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_pbix_reader`

**Назначение:** Проверки адаптера .pbix: понятные ошибки вместо падений.

## Описание

Проверки адаптера .pbix: понятные ошибки вместо падений.

Реальную модель .pbix в наборе тестов не храним (файл тяжёлый), поэтому
проверяются контракты: текст ошибки, обёртка в AnalysisError и объяснение
отсутствия слоя отчёта.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Внешние пакеты:**

- `import pytest`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import AnalysisError, analyze
- from [`core.pbix_reader`](../core/pbix_reader.md) import PbixReadError, pbix_absent_report_reason, read_pbix

## `test_read_pbix_broken_file()`

*Сигнатура:*

```python
def test_read_pbix_broken_file(tmp_path)
```

Тест-функция: проверяет сценарий «read pbix broken file». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `read_pbix`. Структура: строк: 5.

## `test_read_pbix_missing_file()`

*Сигнатура:*

```python
def test_read_pbix_missing_file(tmp_path)
```

Тест-функция: проверяет сценарий «read pbix missing file». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `read_pbix`. Структура: строк: 3.

## `test_analyze_pbix_wraps_error()`

*Сигнатура:*

```python
def test_analyze_pbix_wraps_error(tmp_path)
```

Тест-функция: проверяет сценарий «analyze pbix wraps error». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `analyze`. Структура: строк: 5.

## `test_absent_report_reason_explains_pbix()`

*Сигнатура:*

```python
def test_absent_report_reason_explains_pbix()
```

Тест-функция: проверяет сценарий «absent report reason explains pbix». Ничего не возвращает. Вызывает: `pbix_absent_report_reason`. Структура: строк: 4.

## Кто использует

Модуль не импортируется другими модулями проекта.
