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
def __init__(self, path: str, on_disk: bool=False, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `path`, `on_disk`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 4.

#### `run()`

*Сигнатура:*

```python
def run(self) -> None
```

Функция «run»: выполняет. Возвращает `None`. Вызывает: `analyze`. Структура: строк: 10.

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
def __init__(self, old_path: str, new_path: str, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `old_path`, `new_path`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 4.

#### `run()`

*Сигнатура:*

```python
def run(self) -> None
```

Функция «run»: выполняет. Возвращает `None`. Вызывает: `analyze`, `compare`. Структура: строк: 16.

## Кто использует

- [`gui.views.analyze`](views/analyze.md)
- [`gui.views.diff`](views/diff.md)
