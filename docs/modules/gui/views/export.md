# `gui/views/export.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.export`

**Назначение:** Окно «Выгрузка»: сводка настроек и запуск записи документов.

## Описание

Окно «Выгрузка»: сводка настроек и запуск записи документов.

Параметры выгрузки (папка, форматы, макет, фокус lineage, заголовок) задаются
в разделе «Настройки»; окно только показывает их и формирует файлы.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from typing import List`

**Внешние пакеты:**

- `from PyQt5.QtCore import QUrl`
- `from PyQt5.QtGui import QDesktopServices`
- `from PyQt5.QtWidgets import QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout`

**Модули проекта:**

- from [`core.export_excel`](../../core/export_excel.md) import default_excel_name, export_excel
- from [`core.export_html`](../../core/export_html.md) import default_html_name, export_html

## Константы

| Имя | Значение |
| --- | --- |
| `MOCKUP_MODES` | `{'Оба макета (структура и расположение)': 'both', 'Только структура': 'grid', 'Т` |

## Класс `ExportDialog`

*Базовые классы:* `QDialog`

Модальное окно выгрузки: показывает настройки и пишет файлы.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, on_settings=None, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `on_settings`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`, `_fit_to_content`. Структура: строк: 11.

#### `_fit_to_content()`

*Сигнатура:*

```python
def _fit_to_content(self) -> None
```

Подогнать окно под содержимое, чтобы не оставалось пустот.

#### `showEvent()`

*Сигнатура:*

```python
def showEvent(self, event) -> None
```

При каждом открытии пересчитать высоту под текущую сводку.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QPushButton`, `QHBoxLayout`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 43.

#### `_summary()`

*Сигнатура:*

```python
def _summary(self) -> str
```

Вспомогательная функция «summary». Возвращает `str`. Вызывается из: `refresh`. Структура: ветвлений: 4, циклов: 1, строк: 21.

#### `open_settings()`

*Сигнатура:*

```python
def open_settings(self) -> None
```

Функция «open settings»: открывает. Возвращает `None`. Структура: ветвлений: 1, строк: 4.

#### `export_documents()`

*Сигнатура:*

```python
def export_documents(self) -> None
```

Функция «export documents»: выгружает. Возвращает `None`. Вызывает: `find_id`, `default_excel_name`, `export_excel`, `log`, `default_html_name`, `export_html`. Действия: пишет в лог, обновляет текст интерфейса. Структура: ветвлений: 5, строк: 48.

#### `_offer_open()`

*Сигнатура:*

```python
def _offer_open(self, files: List[str]) -> None
```

Спросить, что открыть: единственный файл или папку с файлами.

Один файл — открываем его самого; несколько форматов — папку, чтобы
не выбирать между Excel и HTML.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `_summary`. Действия: обновляет текст интерфейса. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 1, строк: 10.

## Кто использует

- [`gui.views.settings`](settings.md)
- [`gui.views.work`](work.md)
