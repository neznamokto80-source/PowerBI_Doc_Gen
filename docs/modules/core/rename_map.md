# `core/rename_map.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.rename_map`

**Назначение:** Постоянная карта подтверждённых переименований.

## Описание

Постоянная карта подтверждённых переименований.

Эвристика по содержимому иногда ошибается: принимает удаление за
переименование или склеивает похожие меры. Карта фиксирует решение
пользователя и применяется в следующих сравнениях: подтверждённые пары
склеиваются, отклонённые — нет.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `import os`
- `from typing import Any, Dict, Iterable, List, Optional, Tuple`

## Константы

| Имя | Значение |
| --- | --- |
| `FORMAT` | `'powerbi-docgen-rename-map'` |
| `VERSION` | `1` |
| `DEFAULT_NAME` | `'rename_map.json'` |

## `_key()`

*Сигнатура:*

```python
def _key(section: str, old: str, new: str) -> RenameKey
```

Вспомогательная функция «key». Принимает: `section`, `old`, `new`. Возвращает `RenameKey`. Вызывается из: `apply_to_renames`, `load`. Структура: строк: 2.

## `load()`

*Сигнатура:*

```python
def load(path: str) -> Dict[RenameKey, bool]
```

Прочитать карту; пустой словарь, если файла нет или он повреждён.

## `save()`

*Сигнатура:*

```python
def save(path: str, mapping: Dict[RenameKey, bool]) -> str
```

Записать карту в UTF-8 JSON и вернуть путь.

## `default_path()`

*Сигнатура:*

```python
def default_path(directory: str) -> str
```

Путь карты по умолчанию рядом с выгрузкой.

## `pairs_from_diff()`

*Сигнатура:*

```python
def pairs_from_diff(diff: Any) -> List[Tuple[str, str, str, bool]]
```

Найденные пары переименований: ``(раздел, было, стало, принято)``.

Пары берутся из строк «Переименовано»; подтверждёнными считаются те,
что уже есть в карте.

## `apply_to_renames()`

*Сигнатура:*

```python
def apply_to_renames(section: str, renames: Iterable[Tuple[Any, Any]], mapping: Optional[Dict[RenameKey, bool]], labels: Dict[Any, str]) -> List[Tuple[Any, Any]]
```

Отфильтровать пары эвристики по карте (отклонённые — убрать).

## `manual_renames()`

*Сигнатура:*

```python
def manual_renames(section: str, old_items: Dict[Any, Any], new_items: Dict[Any, Any], labels: Dict[Any, str], mapping: Optional[Dict[RenameKey, bool]], known: Iterable[Tuple[Any, Any]]) -> List[Tuple[Any, Any]]
```

Пары, подтверждённые вручную и ещё не найденные эвристикой.

## Кто использует

- [`gui.views.diff`](../gui/views/diff.md)
- [`tests.test_release`](../tests/test_release.md)
