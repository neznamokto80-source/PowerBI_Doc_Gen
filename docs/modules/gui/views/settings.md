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

Настройки сохраняются в QSettings и применяются сразу, без кнопки.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`. Структура: строк: 7.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `PageHeader`, `QGroupBox`, `QHBoxLayout`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 105.

#### `browse_dir()`

*Сигнатура:*

```python
def browse_dir(self) -> None
```

Функция «browse dir». Возвращает `None`. Действия: обновляет текст интерфейса. Структура: ветвлений: 1, строк: 5.

#### `browse_detail_dir()`

*Сигнатура:*

```python
def browse_detail_dir(self) -> None
```

Функция «browse detail dir». Возвращает `None`. Действия: обновляет текст интерфейса. Структура: ветвлений: 1, строк: 6.

#### `_applied()`

*Сигнатура:*

```python
def _applied(self) -> None
```

Вспомогательная функция «applied». Возвращает `None`. Вызывает: `status`. Вызывается из: `_apply_detail`, `_apply_excel`, `_apply_html`, `_apply_markdown`, `_apply_mockup`. Структура: строк: 2.

#### `_apply_dir()`

*Сигнатура:*

```python
def _apply_dir(self, value: str) -> None
```

Вспомогательная функция «apply dir»: применяет. Принимает: `value`. Возвращает `None`. Вызывает: `set_export_dir`. Структура: ветвлений: 1, строк: 4.

#### `_apply_title()`

*Сигнатура:*

```python
def _apply_title(self, value: str) -> None
```

Вспомогательная функция «apply title»: применяет. Принимает: `value`. Возвращает `None`. Вызывает: `set_title`. Структура: ветвлений: 1, строк: 4.

#### `_apply_excel()`

*Сигнатура:*

```python
def _apply_excel(self, checked: bool) -> None
```

Вспомогательная функция «apply excel»: применяет. Принимает: `checked`. Возвращает `None`. Вызывает: `set_export_excel`, `_applied`. Структура: ветвлений: 1, строк: 5.

#### `_apply_html()`

*Сигнатура:*

```python
def _apply_html(self, checked: bool) -> None
```

Вспомогательная функция «apply html»: применяет. Принимает: `checked`. Возвращает `None`. Вызывает: `set_export_html`, `_applied`. Структура: ветвлений: 1, строк: 5.

#### `_apply_markdown()`

*Сигнатура:*

```python
def _apply_markdown(self, checked: bool) -> None
```

Вспомогательная функция «apply markdown»: применяет. Принимает: `checked`. Возвращает `None`. Вызывает: `set_export_markdown`, `_applied`. Структура: ветвлений: 1, строк: 5.

#### `_apply_mockup()`

*Сигнатура:*

```python
def _apply_mockup(self, _index: int) -> None
```

Вспомогательная функция «apply mockup»: применяет. Принимает: `_index`. Возвращает `None`. Вызывает: `set_mockup_mode`, `_applied`. Структура: ветвлений: 1, строк: 6.

#### `_apply_detail()`

*Сигнатура:*

```python
def _apply_detail(self, checked: bool) -> None
```

Вспомогательная функция «apply detail»: применяет. Принимает: `checked`. Возвращает `None`. Вызывает: `set_detail_log`, `_update_detail_state`, `_applied`. Структура: ветвлений: 1, строк: 6.

#### `_apply_detail_dir()`

*Сигнатура:*

```python
def _apply_detail_dir(self, value: str) -> None
```

Вспомогательная функция «apply detail dir»: применяет. Принимает: `value`. Возвращает `None`. Вызывает: `set_detail_dir`, `_update_detail_hint`. Структура: ветвлений: 1, строк: 5.

#### `_update_detail_state()`

*Сигнатура:*

```python
def _update_detail_state(self) -> None
```

Папка логов доступна только при включённом логе.

#### `_update_detail_hint()`

*Сигнатура:*

```python
def _update_detail_hint(self) -> None
```

Куда пишется лог и что в нём будет.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `_update_detail_state`. Действия: обновляет текст интерфейса. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 1, циклов: 1, строк: 21.

## Кто использует

- [`gui.shell`](../shell.md)
