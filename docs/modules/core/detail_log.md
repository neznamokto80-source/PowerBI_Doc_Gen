# `core/detail_log.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.detail_log`

**Назначение:** Детальный лог: части пакета и журнал действий.

## Описание

Детальный лог: части пакета и журнал действий.

Включается в настройках. Пишет в ``<папка выгрузки>/_debug``: распакованные
части ``.pbit`` (Report/Layout, DataModelSchema, DiagramLayout и остальные) и
общий журнал действий и ошибок. Без папки все записи игнорируются.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import re`
- `import zipfile`
- `from datetime import datetime`
- `from typing import Any, List`

## Константы

| Имя | Значение |
| --- | --- |
| `_AGGREGATE_REF` | `re.compile('^\\s*([A-Za-z]+)\\(\\s*(.+?)\\.([^.()]+)\\s*\\)\\s*$')` |
| `LOG_NAME` | `'actions.log'` |
| `DETAILS_NAME` | `'details.log'` |
| `PACKAGE_DIR` | `'package'` |

## Класс `ActionLog`

Журнал действий; без папки ничего не делает.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, directory: str='')
```

Вспомогательная функция «init»: инициализирует. Принимает: `directory`. Ничего не возвращает. Структура: ветвлений: 2, строк: 11.

#### `enabled()`

`@property` — *Сигнатура:*

```python
def enabled(self) -> bool
```

Функция «enabled». Возвращает `bool`. Структура: строк: 2.

#### `write()`

*Сигнатура:*

```python
def write(self, message: str, level: str='info') -> None
```

Дописать строку; сбой записи не должен ломать анализ.

## `_yes()`

*Сигнатура:*

```python
def _yes(value: bool) -> str
```

Вспомогательная функция «yes». Принимает: `value`. Возвращает `str`. Вызывается из: `_detail_lines`. Структура: ветвлений: 1, строк: 2.

## `_block()`

*Сигнатура:*

```python
def _block(text: str, indent: str='      ') -> str
```

Многострочное выражение с отступом, чтобы лог читался построчно.

## `_field_origin()`

*Сигнатура:*

```python
def _field_origin(item: Any, model: Any, columns: dict, measures: dict) -> str
```

Откуда взято поле: таблица, столбец/мера, ID или «не найдено».

## `_detail_lines()`

*Сигнатура:*

```python
def _detail_lines(result: Any) -> List[str]
```

Подробный разбор: модель, отчёт и источник каждого поля.

## `dump_details()`

*Сигнатура:*

```python
def dump_details(result: Any, directory: str) -> str
```

Записать подробный разбор в ``details.log``; вернуть путь.

## `_safe_name()`

*Сигнатура:*

```python
def _safe_name(name: str) -> str
```

Имя части ZIP без переходов вверх по каталогам.

## `dump_package()`

*Сигнатура:*

```python
def dump_package(path: str, directory: str) -> List[str]
```

Распаковать все части пакета в ``directory/package``.

## Кто использует

- [`core.analyzer`](analyzer.md)
- [`gui.shell`](../gui/shell.md)
