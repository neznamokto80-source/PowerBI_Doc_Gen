# `gui/views/diff.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.diff`

**Назначение:** Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

## Описание

Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух источников (`.pbit`/`.pbix`, HTML или JSON-снапшот) и
запуск сравнения, ниже — вкладки «Что изменилось» и полная документация
версии «стало» — та же, что в разделе «Документировать».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QCheckBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QProgressBar, QPushButton, QTableWidget, QTabWidget, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`core.schema`](../../core/schema.md) import AnalysisResult
- from [`core.snapshot`](../../core/snapshot.md) import default_snapshot_name, save_snapshot
- from [`gui.views.base`](base.md) import PATH_LABEL_WIDTH, EmptyState, PageHeader, apply_path_width, fill_table
- from [`gui.views.docs`](docs.md) import DocsPanel
- from [`gui.views.export`](export.md) import ExportDialog
- from [`gui.worker`](../worker.md) import CompareWorker

## Константы

| Имя | Значение |
| --- | --- |
| `FILE_FILTER` | `'Файлы Power BI, HTML и снапшоты (*.pbit *.pbix *.html *.htm *.json);;Шаблоны (*` |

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

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `PageHeader`, `QCheckBox`, `QPushButton`. Возвращает `None`. Вызывает: `_file_row`. Вызывается из: `__init__`. Структура: строк: 69.

#### `_file_row()`

*Сигнатура:*

```python
def _file_row(self, layout: QVBoxLayout, label: str, trailing: QWidget | None=None) -> QLineEdit
```

Вспомогательная функция «file row». Что делает: создаёт `QLineEdit`, `QPushButton`, `QLabel`, `QHBoxLayout`. Принимает: `layout`, `label`, `trailing`. Возвращает `QLineEdit`. Вызывается из: `_build_ui`. Структура: ветвлений: 1, строк: 19.

#### `resizeEvent()`

*Сигнатура:*

```python
def resizeEvent(self, event) -> None
```

Поля путей — по четверти ширины окна.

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

Обработчик события «on done». Что делает: создаёт `QTableWidget`, `DocsPanel`. Принимает: `diff`. Возвращает `None`. Вызывает: `_reset_progress`, `fill_table`, `summary_line`, `log`, `status`. Действия: добавляет вкладку, обновляет текст интерфейса, пишет в лог. Структура: ветвлений: 1, циклов: 1, строк: 18.

#### `_reset_progress()`

*Сигнатура:*

```python
def _reset_progress(self) -> None
```

Вспомогательная функция «reset progress»: сбрасывает. Возвращает `None`. Вызывается из: `_on_done`, `_on_failed`. Структура: строк: 5.

#### `save_current_snapshot()`

*Сигнатура:*

```python
def save_current_snapshot(self) -> None
```

Сохранить снапшот разобранного отчёта — его можно сравнивать позже.

#### `export_result()`

*Сигнатура:*

```python
def export_result(self) -> None
```

То же окно выгрузки, что и у документации, — с полной версией «стало».

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Подхватить новый разбор в режиме «Было — из Документировать».

## Кто использует

- [`gui.shell`](../shell.md)
