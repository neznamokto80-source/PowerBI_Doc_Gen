# `gui/log_panel.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.log_panel`

**Назначение:** Журнал работы: общая панель внизу окна.

## Описание

Журнал работы: общая панель внизу окна.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from datetime import datetime`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QFrame, QLabel, QTextEdit, QVBoxLayout`

**Модули проекта:**

- from [`gui.themes`](themes.md) import LOG_COLORS, is_dark

## Класс `LogPanel`

*Базовые классы:* `QFrame`

Панель журнала с цветными уровнями сообщений.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, theme_name: str='', parent=None, sink=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QTextEdit`. Принимает: `theme_name`, `parent`, `sink`. Ничего не возвращает. Вызывает: `__init__`, `log`. Действия: пишет в лог. Структура: строк: 23.

#### `set_theme()`

*Сигнатура:*

```python
def set_theme(self, theme_name: str) -> None
```

Функция «set theme»: устанавливает. Принимает: `theme_name`. Возвращает `None`. Вызывается из: `_apply_theme`. Структура: строк: 2.

#### `_colors()`

*Сигнатура:*

```python
def _colors(self)
```

Вспомогательная функция «colors». Возвращает вычисленное значение. Вызывает: `is_dark`. Вызывается из: `log`. Структура: ветвлений: 1, строк: 2.

#### `log()`

*Сигнатура:*

```python
def log(self, message: str, level: str='info') -> None
```

Добавить строку: info / ok / warning / error.

## Кто использует

- [`gui.shell`](shell.md)
