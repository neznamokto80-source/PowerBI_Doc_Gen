# `tests/conftest.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.conftest`

**Назначение:** Тестовые фикстуры: синтетический ``.pbit`` по документированной схеме.

## Описание

Тестовые фикстуры: синтетический ``.pbit`` по документированной схеме.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `import zipfile`
- `from pathlib import Path`
- `from typing import Any, Dict`

**Внешние пакеты:**

- `import pytest`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import analyze

## `model_schema()`

*Сигнатура:*

```python
def model_schema() -> Dict[str, Any]
```

Модель: две таблицы, вычисляемая таблица, меры, связь, параметр, роль.

## `layout()`

*Сигнатура:*

```python
def layout() -> Dict[str, Any]
```

Отчёт: один лист, диаграмма и таблица с условным форматированием.

## `write_pbit()`

*Сигнатура:*

```python
def write_pbit(path: Path, schema: Dict[str, Any], report: Dict[str, Any]) -> Path
```

Записать пакет .pbit: JSON в UTF-16-LE без BOM, как у Power BI.

## `sample_pbit()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def sample_pbit(tmp_path: Path) -> str
```

Функция «sample pbit». Принимает: `tmp_path`. Возвращает `str`. Вызывает: `write_pbit`, `model_schema`, `layout`. Структура: строк: 3.

## `sample_result()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def sample_result(sample_pbit: str)
```

Функция «sample result». Принимает: `sample_pbit`. Возвращает `analyze(sample_pbit)`. Вызывает: `analyze`. Структура: строк: 2.

## Кто использует

- [`tests.test_pbit_model`](test_pbit_model.md)
- [`tests.test_pbit_report`](test_pbit_report.md)
