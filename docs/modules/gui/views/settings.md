# `gui/views/settings.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.settings`

**Назначение:** Страница «Настройки»: тема и все параметры выгрузки документов.

## Описание

Страница «Настройки»: тема и все параметры выгрузки документов.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QCheckBox, QComboBox, QFileDialog, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`gui.themes`](../themes.md) import THEMES
- from [`gui.views.base`](base.md) import PageHeader
- from [`gui.views.export`](export.md) import MOCKUP_MODES

## Класс `SettingsPage`

*Базовые классы:* `QWidget`

Настройки сохраняются в QSettings и применяются сразу.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`. Структура: строк: 6.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `PageHeader`, `QGroupBox`, `QHBoxLayout`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 86.

#### `browse_dir()`

*Сигнатура:*

```python
def browse_dir(self) -> None
```

Функция «browse dir». Возвращает `None`. Действия: обновляет текст интерфейса. Структура: ветвлений: 1, строк: 5.

#### `save()`

*Сигнатура:*

```python
def save(self) -> None
```

Функция «save»: сохраняет. Возвращает `None`. Вызывает: `set_export_dir`, `set_title`, `set_export_excel`, `set_export_html`, `set_mockup_mode`, `set_export_focus`. Действия: пишет в лог. Вызывается из: `export_excel`. Структура: строк: 10.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `focus_options`. Действия: обновляет текст интерфейса. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 3, циклов: 2, строк: 24.

## Кто использует

- [`gui.shell`](../shell.md)
