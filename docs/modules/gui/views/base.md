# `gui/views/base.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.base`

**Назначение:** Общие элементы страниц: заголовок, пустое состояние, таблица раздела.

## Описание

Общие элементы страниц: заголовок, пустое состояние, таблица раздела.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from typing import List, Sequence`

**Внешние пакеты:**

- `from PyQt5.QtCore import QUrl`
- `from PyQt5.QtGui import QDesktopServices`
- `from PyQt5.QtWidgets import QAbstractItemView, QFrame, QLabel, QMessageBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`core.document`](../../core/document.md) import Section, cell_text

## Константы

| Имя | Значение |
| --- | --- |
| `PATH_WIDTH_DIVISOR` | `4` |
| `MIN_PATH_WIDTH` | `160` |
| `PATH_LABEL_WIDTH` | `64` |

## `path_field_width()`

*Сигнатура:*

```python
def path_field_width(widget) -> int
```

Четверть ширины окна — общая мера для полей путей.

## `apply_path_width()`

*Сигнатура:*

```python
def apply_path_width(widget, *edits) -> None
```

Подогнать поля путей под четверть окна без лишних перестроек.

## `offer_open()`

*Сигнатура:*

```python
def offer_open(parent, files: List[str]) -> None
```

Спросить, что открыть: единственный файл или папку с файлами.

Один файл — открываем его самого; несколько форматов — папку, чтобы
не выбирать между Excel и HTML. Общий вариант для всех выгрузок.

## Класс `PageHeader`

*Базовые классы:* `QWidget`

Заголовок страницы с подписью.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, title: str, subtitle: str='', parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QVBoxLayout`, `QLabel`. Принимает: `title`, `subtitle`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: ветвлений: 1, строк: 15.

## Класс `EmptyState`

*Базовые классы:* `QFrame`

Пустое состояние: описание и подсказки, пока файл не разобран.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, title: str, description: str, bullets: Sequence[str]=(), note: str='', parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QVBoxLayout`, `QLabel`. Принимает: `title`, `description`, `bullets`, `note`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: ветвлений: 1, циклов: 1, строк: 28.

## `fill_table()`

*Сигнатура:*

```python
def fill_table(table: QTableWidget, section: Section, max_rows: int=3000) -> None
```

Заполнить таблицу разделом документа (с ограничением строк).

## Кто использует

- [`gui.views.analyze`](analyze.md)
- [`gui.views.diff`](diff.md)
- [`gui.views.docs`](docs.md)
- [`gui.views.export`](export.md)
- [`gui.views.settings`](settings.md)
