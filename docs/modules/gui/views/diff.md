# `gui/views/diff.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.diff`

**Назначение:** Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

## Описание

Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух источников (`.pbit`/`.pbix` или HTML-выгрузки) и запуск
сравнения, ниже — вкладки разделов «Что изменилось». Результат выгружается
в HTML и (или) Excel вместе с полной документацией версии «стало».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QCheckBox, QDialog, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QProgressBar, QPushButton, QTableWidget, QTabWidget, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`core.diff`](../../core/diff.md) import default_diff_excel_name, default_diff_name, export_diff_html
- from [`core.document`](../../core/document.md) import build_document
- from [`core.export_excel`](../../core/export_excel.md) import export_diff_excel
- from [`gui.views.base`](base.md) import PATH_MAX_WIDTH, EmptyState, PageHeader, fill_table, offer_open
- from [`gui.worker`](../worker.md) import CompareWorker

## Константы

| Имя | Значение |
| --- | --- |
| `FILE_FILTER` | `'Файлы Power BI и HTML (*.pbit *.pbix *.html *.htm);;Шаблоны (*.pbit);;Модели (*` |

## Класс `DiffExportDialog`

*Базовые классы:* `QDialog`

Окно выгрузки сравнения: форматы, полная документация «стало».

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, diff, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `diff`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`. Структура: строк: 9.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QCheckBox`, `QHBoxLayout`. Возвращает `None`. Вызывает: `_summary`. Вызывается из: `__init__`. Структура: строк: 46.

#### `_summary()`

*Сигнатура:*

```python
def _summary(self) -> str
```

Вспомогательная функция «summary». Возвращает `str`. Вызывает: `summary_line`, `build_document`. Вызывается из: `_build_ui`, `refresh`. Структура: ветвлений: 1, строк: 7.

#### `export_result()`

*Сигнатура:*

```python
def export_result(self) -> None
```

Функция «export result»: выгружает. Возвращает `None`. Вызывает: `default_diff_name`, `export_diff_html`, `log`, `default_diff_excel_name`, `export_diff_excel`, `status`. Действия: пишет в лог, обновляет текст интерфейса. Структура: ветвлений: 4, циклов: 1, строк: 50.

## Класс `DiffPage`

*Базовые классы:* `QWidget`

Сравнение двух версий отчёта и выгрузка «Что изменилось».

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`. Структура: строк: 7.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `PageHeader`, `QCheckBox`, `QPushButton`. Возвращает `None`. Вызывает: `_file_row`. Вызывается из: `__init__`. Структура: строк: 64.

#### `_file_row()`

*Сигнатура:*

```python
def _file_row(self, layout: QVBoxLayout, label: str, trailing: QWidget | None=None) -> QLineEdit
```

Вспомогательная функция «file row». Что делает: создаёт `QLineEdit`, `QPushButton`, `QHBoxLayout`, `QLabel`. Принимает: `layout`, `label`, `trailing`. Возвращает `QLineEdit`. Вызывается из: `_build_ui`. Структура: ветвлений: 1, строк: 18.

#### `_browse()`

*Сигнатура:*

```python
def _browse(self, edit: QLineEdit) -> None
```

Вспомогательная функция «browse». Принимает: `edit`. Возвращает `None`. Вызывает: `set_last_dir`. Действия: обновляет текст интерфейса. Вызывается из: `_file_row`. Структура: ветвлений: 1, строк: 8.

#### `_use_current()`

*Сигнатура:*

```python
def _use_current(self, checked: bool) -> None
```

Взять за «Было» уже разобранный отчёт из «Документировать».

#### `run_compare()`

*Сигнатура:*

```python
def run_compare(self) -> None
```

Функция «run compare»: выполняет. Что делает: создаёт `CompareWorker`. Возвращает `None`. Действия: обновляет текст интерфейса. Структура: ветвлений: 3, строк: 22.

#### `_on_progress()`

*Сигнатура:*

```python
def _on_progress(self, message: str) -> None
```

Обработчик события «on progress». Принимает: `message`. Возвращает `None`. Вызывает: `status`. Действия: обновляет текст интерфейса. Структура: строк: 3.

#### `_on_failed()`

*Сигнатура:*

```python
def _on_failed(self, message: str) -> None
```

Обработчик события «on failed». Принимает: `message`. Возвращает `None`. Вызывает: `_reset_progress`, `log`. Действия: обновляет текст интерфейса, пишет в лог. Структура: строк: 5.

#### `_on_done()`

*Сигнатура:*

```python
def _on_done(self, diff) -> None
```

Обработчик события «on done». Что делает: создаёт `QTableWidget`. Принимает: `diff`. Возвращает `None`. Вызывает: `_reset_progress`, `fill_table`, `summary_line`, `log`, `status`. Действия: добавляет вкладку, обновляет текст интерфейса, пишет в лог. Структура: циклов: 1, строк: 14.

#### `_reset_progress()`

*Сигнатура:*

```python
def _reset_progress(self) -> None
```

Вспомогательная функция «reset progress»: сбрасывает. Возвращает `None`. Вызывается из: `_on_done`, `_on_failed`. Структура: строк: 5.

#### `export_result()`

*Сигнатура:*

```python
def export_result(self) -> None
```

Функция «export result»: выгружает. Что делает: создаёт `DiffExportDialog`. Возвращает `None`. Структура: ветвлений: 1, строк: 4.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Подхватить новый разбор в режиме «Было — из Документировать».

## Кто использует

- [`gui.shell`](../shell.md)
