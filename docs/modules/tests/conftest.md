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

## Константы

| Имя | Значение |
| --- | --- |
| `THEME_EXTRA` | `{'Report/StaticResources/SharedResources/BaseThemes/Base.json': {'name': 'Base',` |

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
def write_pbit(path: Path, schema: Dict[str, Any], report: Dict[str, Any], extra: Dict[str, Any] | None=None) -> Path
```

Записать пакет .pbit: JSON в UTF-16-LE без BOM, как у Power BI.

## `bookmark_layout()`

*Сигнатура:*

```python
def bookmark_layout() -> Dict[str, Any]
```

Отчёт с закладкой: скрывает таблицу, показывает скрытую диаграмму.

## `grouped_bookmark_layout()`

*Сигнатура:*

```python
def grouped_bookmark_layout() -> Dict[str, Any]
```

Две закладки в одной группе: переключение таблицы и диаграммы.

## `theme_layout()`

*Сигнатура:*

```python
def theme_layout() -> Dict[str, Any]
```

Отчёт с базовой и пользовательской темой, у второй — фон-картинка.

## `theme_pbit()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def theme_pbit(tmp_path: Path) -> str
```

Функция «theme pbit». Принимает: `tmp_path`. Возвращает `str`. Вызывает: `write_pbit`, `model_schema`, `theme_layout`. Структура: строк: 4.

## `theme_result()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def theme_result(theme_pbit: str)
```

Функция «theme result». Принимает: `theme_pbit`. Возвращает `analyze(theme_pbit)`. Вызывает: `analyze`. Структура: строк: 2.

## `grouped_bookmark_pbit()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def grouped_bookmark_pbit(tmp_path: Path) -> str
```

Функция «grouped bookmark pbit». Принимает: `tmp_path`. Возвращает `str`. Вызывает: `write_pbit`, `model_schema`, `grouped_bookmark_layout`. Структура: строк: 4.

## `grouped_bookmark_result()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def grouped_bookmark_result(grouped_bookmark_pbit: str)
```

Функция «grouped bookmark result». Принимает: `grouped_bookmark_pbit`. Возвращает `analyze(grouped_bookmark_pbit)`. Вызывает: `analyze`. Структура: строк: 2.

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

## `bookmark_pbit()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def bookmark_pbit(tmp_path: Path) -> str
```

Функция «bookmark pbit». Принимает: `tmp_path`. Возвращает `str`. Вызывает: `write_pbit`, `model_schema`, `bookmark_layout`. Структура: строк: 4.

## `bookmark_result()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def bookmark_result(bookmark_pbit: str)
```

Функция «bookmark result». Принимает: `bookmark_pbit`. Возвращает `analyze(bookmark_pbit)`. Вызывает: `analyze`. Структура: строк: 2.

## `quirk_layout()`

*Сигнатура:*

```python
def quirk_layout() -> Dict[str, Any]
```

Шаблон с тем, на чём ломались якоря в реальных файлах.

У листа и у обоих визуалов пустые ``id`` (так бывает в Report/Layout),
проекции без префикса ``measure:`` дают служебный ``field_id = "field"``,
а визуалы одинаковые — различать их можно только по номеру на листе.

## `quirk_result()`

*Декораторы:* `@pytest.fixture`

*Сигнатура:*

```python
def quirk_result(tmp_path: Path)
```

Функция «quirk result». Принимает: `tmp_path`. Возвращает `analyze(str(path))`. Вызывает: `write_pbit`, `model_schema`, `quirk_layout`, `analyze`. Структура: строк: 3.

## Кто использует

- [`tests.test_pbit_model`](test_pbit_model.md)
- [`tests.test_pbit_report`](test_pbit_report.md)
- [`tests.test_sections`](test_sections.md)
