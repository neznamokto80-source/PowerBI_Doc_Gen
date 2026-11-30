# `gui/worker.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.worker`

**Назначение:** Фоновый анализ файла: тяжёлая работа не блокирует интерфейс.

## Описание

Фоновый анализ файла: тяжёлая работа не блокирует интерфейс.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Внешние пакеты:**

- `from PyQt5.QtCore import QThread, pyqtSignal`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import AnalysisError, analyze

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

## Кто использует

- [`gui.views.analyze`](views/analyze.md)
