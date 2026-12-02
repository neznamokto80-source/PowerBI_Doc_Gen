# `run_gui.py`

*Навигация:* [Техническая документация](../TECHNICAL.md)

**Модуль:** `run_gui`

**Назначение:** Точка входа GUI: ``python run_gui.py``.

## Описание

Точка входа GUI: ``python run_gui.py``.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import sys`

**Внешние пакеты:**

- `from PyQt5.QtCore import Qt`
- `from PyQt5.QtGui import QFont, QIcon`
- `from PyQt5.QtWidgets import QApplication`

**Модули проекта:**

- from [`gui.context`](gui/context.md) import AppContext
- from [`gui.shell`](gui/shell.md) import ShellWindow

## Константы

| Имя | Значение |
| --- | --- |
| `ROOT` | `os.path.dirname(os.path.abspath(__file__))` |

## `main()`

*Сигнатура:*

```python
def main() -> int
```

Функция «main». Что делает: создаёт `QApplication`, `QFont`, `QIcon`, `AppContext`. Возвращает `int`. Вызывает: `show`. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 1, строк: 17.

## Кто использует

Модуль не импортируется другими модулями проекта.
