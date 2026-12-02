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

- `from PyQt5.QtWidgets import QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout`

**Модули проекта:**

- from [`core.diff`](../../core/diff.md) import default_diff_excel_name, default_diff_name, export_diff_html
- from [`core.export_excel`](../../core/export_excel.md) import default_excel_name, export_diff_excel, export_excel
- from [`core.export_html`](../../core/export_html.md) import default_html_name, export_html
- from [`core.export_markdown`](../../core/export_markdown.md) import default_markdown_name, export_markdown
- from [`core.leaks`](../../core/leaks.md) import risks_for
- from [`core.snapshot`](../../core/snapshot.md) import default_snapshot_name, save_snapshot
- from [`gui.views.base`](base.md) import offer_open
- from [`gui.views.editors`](editors.md) import ParameterEditor, RiskEditor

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
def __init__(self, context, log, parent=None, diff=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`, `diff`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`, `_fit_to_content`. Структура: ветвлений: 1, строк: 13.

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

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QPushButton`, `QHBoxLayout`. Возвращает `None`. Вызывается из: `__init__`. Структура: ветвлений: 1, строк: 66.

#### `_formats()`

*Сигнатура:*

```python
def _formats(self) -> List[str]
```

Вспомогательная функция «formats». Возвращает `List[str]`. Вызывается из: `_summary`, `refresh`. Структура: ветвлений: 3, строк: 9.

#### `_summary()`

*Сигнатура:*

```python
def _summary(self) -> str
```

Вспомогательная функция «summary». Возвращает `str`. Вызывает: `summary_line`, `_formats`. Вызывается из: `refresh`. Структура: ветвлений: 3, циклов: 1, строк: 23.

#### `_editable_result()`

*Сигнатура:*

```python
def _editable_result(self)
```

Разбор, который можно править (сравнение не редактируется).

#### `edit_parameters()`

*Сигнатура:*

```python
def edit_parameters(self) -> None
```

Функция «edit parameters». Что делает: создаёт `ParameterEditor`. Возвращает `None`. Вызывает: `_editable_result`, `log`, `refresh`. Действия: пишет в лог. Структура: ветвлений: 2, строк: 9.

#### `edit_risks()`

*Сигнатура:*

```python
def edit_risks(self) -> None
```

Функция «edit risks». Что делает: создаёт `RiskEditor`. Возвращает `None`. Вызывает: `_editable_result`, `log`, `refresh`. Действия: пишет в лог. Структура: ветвлений: 2, строк: 9.

#### `export_documents()`

*Сигнатура:*

```python
def export_documents(self) -> None
```

Функция «export documents»: выгружает. Возвращает `None`. Вызывает: `risks_for`, `log`, `find_id`, `default_diff_excel_name`, `export_diff_excel`, `default_diff_name`. Действия: пишет в лог, обновляет текст интерфейса. Структура: ветвлений: 16, циклов: 1, строк: 127.

#### `_offer_open()`

*Сигнатура:*

```python
def _offer_open(self, files: List[str]) -> None
```

Спросить, что открыть: единственный файл или папку с файлами.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `_summary`, `_editable_result`, `risks_for`, `_formats`. Действия: обновляет текст интерфейса. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 4, строк: 24.

## Кто использует

- [`gui.views.diff`](diff.md)
- [`gui.views.settings`](settings.md)
- [`gui.views.work`](work.md)
