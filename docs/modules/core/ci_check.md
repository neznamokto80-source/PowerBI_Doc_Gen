# `core/ci_check.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.ci_check`

**Назначение:** CI-гейт сравнения версий: код возврата при ломающих изменениях.

## Описание

CI-гейт сравнения версий: код возврата при ломающих изменениях.

Пример:

    python -m core.ci_check old.pbit new.pbit --fail-on breaking
    python -m core.ci_check old.html new.html --fail-on potential

Коды возврата: 0 — изменений выбранного уровня нет, 2 — есть, 1 — ошибка
чтения источников.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import argparse`
- `import sys`
- `from typing import Any, List, Optional, Sequence`

**Модули проекта:**

- from [`core.diff`](diff.md) import SUMMARY_NAME, compare
- from [`core.severity`](severity.md) import BREAKING, POTENTIAL, summarize

## Константы

| Имя | Значение |
| --- | --- |
| `FAIL_CHOICES` | `('breaking', 'potential', 'any')` |

## `_as_result()`

*Сигнатура:*

```python
def _as_result(source: str) -> Optional[Any]
```

Разбор для файлов Power BI и снапшотов; ``None`` для HTML.

## `build_diff()`

*Сигнатура:*

```python
def build_diff(old: str, new: str)
```

Сравнить источники: разборы — точно, HTML — по разделам.

## `levels_of()`

*Сигнатура:*

```python
def levels_of(diff) -> List[str]
```

Уровни критичности всех строк изменений.

## `main()`

*Сигнатура:*

```python
def main(argv: Optional[Sequence[str]]=None) -> int
```

Функция «main». Принимает: `argv`. Возвращает `int`. Вызывает: `build_diff`, `summarize`, `levels_of`. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 5, циклов: 2, строк: 41.

## Кто использует

- [`tests.test_release`](../tests/test_release.md)
