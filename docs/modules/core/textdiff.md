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
| `_M_STEP` | `re.compile('(?m)^\\s*([A-Za-zА-Яа-яЁё_][\\w.]*)\\s*=(?!=)')` |
| `_DAX_FUNC` | `re.compile('\\b([A-Za-z_][\\w.]*)\\s*\\(')` |
| `_DAX_REF` | `re.compile('\\[([^\\]]+)\\]')` |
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

## `m_steps()`

*Сигнатура:*

```python
def m_steps(expression: str) -> dict
```

Шаги ``let`` запроса M: имя → тело шага.

Сравнение по шагам читается как обычный diff кода: видно, какой шаг
переписан, а не какой кусок текста сдвинулся.

## `diff_m_steps()`

*Сигнатура:*

```python
def diff_m_steps(old: str, new: str) -> List[Tuple[str, str]]
```

Добавленные, удалённые и изменённые шаги M.

## `dax_elements()`

*Сигнатура:*

```python
def dax_elements(text: str) -> Tuple[set, set]
```

Функции и ссылки DAX: ``{sum, divide}`` и ``{Сумма, Итог}``.

## `diff_dax()`

*Сигнатура:*

```python
def diff_dax(old: str, new: str) -> List[Tuple[str, str]]
```

Изменения дерева DAX: функции и ссылки, а не сырые токены.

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
- [`tests.test_release`](../tests/test_release.md)
