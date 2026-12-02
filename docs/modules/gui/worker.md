# `gui/worker.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.worker`

**Назначение:** Фоновые задачи: анализ файла и сравнение двух версий.

## Описание

Фоновые задачи: анализ файла и сравнение двух версий.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`

**Внешние пакеты:**

- `from PyQt5.QtCore import QThread, pyqtSignal`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import AnalysisError, analyze
- from [`core.diff`](../core/diff.md) import compare
- from [`core.html_diff`](../core/html_diff.md) import compare_sources
- from [`core.snapshot`](../core/snapshot.md) import SnapshotError, load_snapshot

## Класс `AnalyzeWorker`

*Базовые классы:* `QThread`

Поток анализа: прогресс, готовый результат или ошибка.

**Атрибуты класса:**

- `progress = pyqtSignal(str)`
- `finishedOk = pyqtSignal(object)`
- `failed = pyqtSignal(str)`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, path: str, on_disk: bool=False, parent=None, detail_dir: str='')
```

Вспомогательная функция «init»: инициализирует. Принимает: `path`, `on_disk`, `parent`, `detail_dir`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 6.

#### `run()`

*Сигнатура:*

```python
def run(self) -> None
```

Функция «run»: выполняет. Возвращает `None`. Вызывает: `analyze`. Вызывается из: `_build_gui`. Структура: строк: 10.

## Класс `CompareWorker`

*Базовые классы:* `QThread`

Поток сравнения: разбирает обе версии и считает разницу.

**Атрибуты класса:**

- `progress = pyqtSignal(str)`
- `finishedOk = pyqtSignal(object)`
- `failed = pyqtSignal(str)`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, old, new_path: str, parent=None, rename_map=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `old`, `new_path`, `parent`, `rename_map`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 6.

#### `run()`

*Сигнатура:*

```python
def run(self) -> None
```

Функция «run»: выполняет. Возвращает `None`. Вызывает: `compare_sources`, `_load`, `compare`. Вызывается из: `_build_gui`. Структура: ветвлений: 2, строк: 29.

#### `_load()`

*Сигнатура:*

```python
def _load(self, path: str)
```

Разобрать источник: снапшот JSON читается без файла Power BI.

## Кто использует

- [`gui.views.analyze`](views/analyze.md)
- [`gui.views.diff`](views/diff.md)
