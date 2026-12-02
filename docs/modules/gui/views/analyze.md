# `gui/views/analyze.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.analyze`

**Назначение:** Панель выбора и разбора файла — верхняя часть раздела «Документировать».

## Описание

Панель выбора и разбора файла — верхняя часть раздела «Документировать».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QProgressBar, QPushButton, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`gui.views.base`](base.md) import apply_path_width
- from [`gui.worker`](../worker.md) import AnalyzeWorker

## Класс `FilePanel`

*Базовые классы:* `QWidget`

Выбор файла .pbit/.pbix, разбор в фоне и краткая сводка.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_build_ui`, `refresh`. Структура: строк: 8.

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLineEdit`, `QPushButton`, `QHBoxLayout`. Возвращает `None`. Вызывается из: `__init__`. Структура: строк: 51.

#### `resizeEvent()`

*Сигнатура:*

```python
def resizeEvent(self, event) -> None
```

Поле пути — четверть ширины окна, в том числе после растягивания.

#### `browse()`

*Сигнатура:*

```python
def browse(self) -> None
```

Функция «browse». Возвращает `None`. Вызывает: `set_last_dir`. Действия: обновляет текст интерфейса. Структура: ветвлений: 1, строк: 8.

#### `run_analysis()`

*Сигнатура:*

```python
def run_analysis(self) -> None
```

Функция «run analysis»: выполняет. Что делает: создаёт `AnalyzeWorker`. Возвращает `None`. Вызывает: `log`. Действия: пишет в лог, обновляет текст интерфейса. Структура: ветвлений: 4, строк: 29.

#### `_on_thread_finished()`

*Сигнатура:*

```python
def _on_thread_finished(self) -> None
```

Обработчик события «on thread finished». Возвращает `None`. Действия: обновляет текст интерфейса. Структура: строк: 6.

#### `_request_export()`

*Сигнатура:*

```python
def _request_export(self) -> None
```

Вспомогательная функция «request export». Возвращает `None`. Структура: ветвлений: 1, строк: 3.

#### `_on_finished()`

*Сигнатура:*

```python
def _on_finished(self, path: str, result) -> None
```

Обработчик события «on finished». Принимает: `path`, `result`. Возвращает `None`. Вызывает: `set_result`, `set_last_dir`, `counters`, `log`, `status`, `refresh`. Действия: пишет в лог, обновляет текст интерфейса. Вызывается из: `run_analysis`. Структура: ветвлений: 1, циклов: 1, строк: 17.

#### `_on_failed()`

*Сигнатура:*

```python
def _on_failed(self, message: str) -> None
```

Обработчик события «on failed». Принимает: `message`. Возвращает `None`. Вызывает: `log`, `status`. Действия: пишет в лог. Структура: строк: 4.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `counters`. Действия: обновляет текст интерфейса. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 3, строк: 18.

## Кто использует

- [`gui.views.work`](work.md)
