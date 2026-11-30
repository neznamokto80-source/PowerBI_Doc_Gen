# `gui/views/work.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.work`

**Назначение:** Раздел «Документировать»: разбор файла, разделы документации и выгрузка.

## Описание

Раздел «Документировать»: разбор файла, разделы документации и выгрузка.

Сверху — выбор файла, сводка и кнопка «Выгрузка →», ниже — одна лента вкладок:
разделы документации, макет листов и фокус lineage. Выгрузка открывается
отдельным модальным окном и переиспользует один и тот же экземпляр.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Внешние пакеты:**

- `from PyQt5.QtWidgets import QVBoxLayout, QWidget`

**Модули проекта:**

- from [`gui.views.analyze`](analyze.md) import FilePanel
- from [`gui.views.docs`](docs.md) import DocsPanel
- from [`gui.views.export`](export.md) import ExportDialog

## Класс `WorkPage`

*Базовые классы:* `QWidget`

Единый блок работы с отчётом.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context, log, parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QVBoxLayout`, `FilePanel`, `DocsPanel`. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 17.

#### `show_export()`

*Сигнатура:*

```python
def show_export(self) -> None
```

Открыть модальное окно выгрузки документации.

#### `_ensure_export_dialog()`

*Сигнатура:*

```python
def _ensure_export_dialog(self) -> ExportDialog
```

Создать окно выгрузки один раз и обновлять его при повторном открытии.

#### `open_settings()`

*Сигнатура:*

```python
def open_settings(self) -> None
```

Перейти в раздел «Настройки» (из окна выгрузки).

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Функция «refresh». Возвращает `None`. Вызывает: `refresh`. Вызывается из: `__init__`, `_ensure_export_dialog`, `_on_finished`, `_show_page`, `apply_theme`. Структура: ветвлений: 1, строк: 5.

## Кто использует

- [`gui.shell`](../shell.md)
