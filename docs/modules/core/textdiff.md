# `core/textdiff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.textdiff`

**Назначение:** Семантический diff выражений DAX и M.

## Описание

Семантический diff выражений DAX и M.

Сравнение по токенам, а не по строкам: переименование переменной, перенос
выражения на другую строку или изменение отступа не считаются изменением
всей формулы. Для изменённых мест возвращаются фрагменты «было → стало»,
а для HTML — подсветка ``<del>``/``<ins>``.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import difflib`
- `import html`
- `import re`
- `from dataclasses import dataclass`
- `from typing import List, Tuple`

## Константы

| Имя | Значение |
| --- | --- |
| `FRAGMENT_CHANGED` | `'Изменено'` |
| `FRAGMENT_ADDED` | `'Добавлено'` |
| `FRAGMENT_REMOVED` | `'Удалено'` |
| `_TOKEN` | `re.compile('//[^\\n]*\|--[^\\n]*\|/\\*.*?\\*/\|"(?:[^"]\|"")*"\|\'(?:[^\']\|\'\')*\'\|\` |

## Класс `Fragment`

*Декораторы:* `@dataclass`

Изменённый фрагмент выражения.

## `tokenize()`

*Сигнатура:*

```python
def tokenize(text: str) -> List[str]
```

Разбить выражение на токены, сохранив пробелы и переводы строк.

## `_short()`

*Сигнатура:*

```python
def _short(text: str, limit: int=180) -> str
```

Вспомогательная функция «short». Принимает: `text`, `limit`. Возвращает `str`. Вызывается из: `flush`. Структура: ветвлений: 1, строк: 5.

## `diff_fragments()`

*Сигнатура:*

```python
def diff_fragments(old: str, new: str, limit: int=20) -> List[Fragment]
```

Фрагменты, которые действительно изменились.

Подряд идущие изменения и изменения, разделённые только пробелами,
склеиваются в один фрагмент: так таблица читается как «было → стало».

## `semantic_changed()`

*Сигнатура:*

```python
def semantic_changed(old: str, new: str) -> bool
```

Отличаются ли выражения по существу (без учёта пробелов и регистра).

## `highlight_html()`

*Сигнатура:*

```python
def highlight_html(old: str, new: str) -> Tuple[str, str]
```

Подсветить изменённые токены: ``(было, стало)`` с ``del``/``ins``.

Возвращается экранированный HTML без внешней обёртки: вызывающая сторона
сама решает, ставить ли ``<pre>`` и класс подсветки.

## Вложенные функции

*Вложена в:* `diff_fragments`

### `flush()`

*Сигнатура:*

```python
def flush() -> None
```

Функция «flush». Возвращает `None`. Вызывает: `_short`. Вызывается из: `diff_fragments`. Структура: ветвлений: 2, строк: 7.

## Кто использует

- [`core.diff`](diff.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
