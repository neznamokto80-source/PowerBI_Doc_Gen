# `gui/shell.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.shell`

**Назначение:** Единое окно PowerBI DocGen.

## Описание

Единое окно PowerBI DocGen.

Слева — рельс разделов: сверху «Документировать» и «Сравнение», внизу —
«Настройки» и «Справка». Внизу окна — общий журнал, в статус-баре — текущее
состояние.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Внешние пакеты:**

- `from PyQt5.QtCore import Qt`
- `from PyQt5.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QStatusBar, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`core.detail_log`](../core/detail_log.md) import ActionLog
- from [`gui.context`](context.md) import AppContext
- from [`gui.log_panel`](log_panel.md) import LogPanel
- from [`gui.version`](version.md) import APP_VERSION, app_title
- from [`gui.views.diff`](views/diff.md) import DiffPage
- from [`gui.views.help`](views/help.md) import HelpPage
- from [`gui.views.settings`](views/settings.md) import SettingsPage
- from [`gui.views.work`](views/work.md) import WorkPage

## Класс `ShellWindow`

*Базовые классы:* `QMainWindow`

Главное окно приложения.

**Атрибуты класса:**

- `SECTIONS = [('work', 'Документировать'), ('diff', 'Сравнение'), ('setti`
- `TOP_SECTIONS = ('work', 'diff')`
- `BOTTOM_SECTIONS = ('settings', 'help')`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context: AppContext | None=None, parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `AppContext`. Принимает: `context`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `app_title`, `_build_pages`, `_build_ui`, `_apply_theme`, `_show_page`. Структура: строк: 13.

#### `_build_pages()`

*Сигнатура:*

```python
def _build_pages(self) -> None
```

Вспомогательная функция «build pages»: строит. Что делает: создаёт `WorkPage`, `DiffPage`, `SettingsPage`, `HelpPage`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 8.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QWidget`, `QHBoxLayout`, `QVBoxLayout`, `QStackedWidget`. Возвращает `None`. Вызывает: `_build_sidebar`, `_show_status`. Вызывается из: `__init__`. Структура: циклов: 1, строк: 27.

#### `_build_sidebar()`

*Сигнатура:*

```python
def _build_sidebar(self) -> QFrame
```

Вспомогательная функция «build sidebar»: строит. Что делает: создаёт `QFrame`, `QVBoxLayout`, `QLabel`, `QButtonGroup`. Возвращает `QFrame`. Вызывает: `_add_nav_button`. Вызывается из: `_build_ui`. Структура: циклов: 2, строк: 39.

#### `_add_nav_button()`

*Сигнатура:*

```python
def _add_nav_button(self, layout: QVBoxLayout, label: str, key: str, index: int) -> int
```

Добавить кнопку раздела в рельс; вернуть следующий номер группы.

#### `_show_page()`

*Сигнатура:*

```python
def _show_page(self, key: str) -> None
```

Вспомогательная функция «show page»: показывает. Принимает: `key`. Возвращает `None`. Вызывает: `refresh`. Вызывается из: `__init__`, `_add_nav_button`. Структура: ветвлений: 3, строк: 11.

#### `_apply_theme()`

*Сигнатура:*

```python
def _apply_theme(self, name: str) -> None
```

Вспомогательная функция «apply theme»: применяет. Принимает: `name`. Возвращает `None`. Вызывает: `set_theme`, `apply_theme`. Вызывается из: `__init__`, `analyze`. Структура: ветвлений: 2, строк: 7.

#### `_show_status()`

*Сигнатура:*

```python
def _show_status(self, message: str) -> None
```

Вспомогательная функция «show status»: показывает. Принимает: `message`. Возвращает `None`. Вызывается из: `_build_ui`. Структура: ветвлений: 1, строк: 3.

#### `log_panel_log()`

*Сигнатура:*

```python
def log_panel_log(self, message: str, level: str='info') -> None
```

Запись в журнал (передаётся страницам как callable).

#### `_write_detail_log()`

*Сигнатура:*

```python
def _write_detail_log(self, message: str, level: str='info') -> None
```

Дубль строки журнала в детальный лог, если он включён.

## Кто использует

- [`run_gui`](../run_gui.md)
