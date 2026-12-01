# `gui/views/editors.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.editors`

**Назначение:** Диалоги правки перед выгрузкой: параметры M и риски публикации.

## Описание

Диалоги правки перед выгрузкой: параметры M и риски публикации.

Значения правятся прямо в разборе (``AnalysisResult``), поэтому Excel и HTML
выгружают уже изменённые данные. Риски можно поправить или удалить: тогда
в документ попадает отредактированный список, а не найденный автоматически.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from typing import List`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QAbstractItemView, QDialog, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout`

**Модули проекта:**

- from [`core.leaks`](../../core/leaks.md) import Risk, risks_for

## Класс `_TableDialog`

*Базовые классы:* `QDialog`

Общая основа: подсказка, таблица, удаление строк и кнопки.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, title: str, hint: str, headers: List[str], parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QTableWidget`, `QHBoxLayout`. Принимает: `title`, `hint`, `headers`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 38.

#### `_fill()`

*Сигнатура:*

```python
def _fill(self, rows: List[List[str]]) -> None
```

Вспомогательная функция «fill»: заполняет. Что делает: создаёт `QTableWidgetItem`. Принимает: `rows`. Возвращает `None`. Вызывается из: `__init__`. Структура: циклов: 2, строк: 6.

#### `_text()`

`@staticmethod` — *Сигнатура:*

```python
def _text(table: QTableWidget, row: int, column: int) -> str
```

Вспомогательная функция «text». Принимает: `table`, `row`, `column`. Возвращает `str`. Вызывается из: `_fill_expressions`, `_fill_measures`, `_fill_roles`, `_fill_tables`, `_read_column`. Структура: ветвлений: 1, строк: 3.

#### `delete_rows()`

*Сигнатура:*

```python
def delete_rows(self) -> None
```

Функция «delete rows»: удаляет. Возвращает `None`. Вызывает: `row`. Структура: циклов: 1, строк: 5.

#### `apply()`

*Сигнатура:*

```python
def apply(self) -> None
```

Функция «apply»: применяет. Что делает: выбрасывает исключение. Возвращает `None`. Структура: строк: 2.

## Класс `ParameterEditor`

*Базовые классы:* `_TableDialog`

Правка параметров M: тип, значение по умолчанию, описание.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, result, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `result`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_fill`. Структура: строк: 13.

#### `apply()`

*Сигнатура:*

```python
def apply(self) -> None
```

Функция «apply»: применяет. Возвращает `None`. Вызывает: `_text`. Структура: циклов: 1, строк: 6.

## Класс `RiskEditor`

*Базовые классы:* `_TableDialog`

Правка списка рисков: изменить текст или удалить строку.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, result, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `result`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `risks_for`, `_fill`. Структура: строк: 12.

#### `apply()`

*Сигнатура:*

```python
def apply(self) -> None
```

Функция «apply»: применяет. Что делает: создаёт `Risk`. Возвращает `None`. Вызывает: `_text`. Структура: ветвлений: 3, циклов: 1, строк: 17.

## Кто использует

- [`gui.views.export`](export.md)
