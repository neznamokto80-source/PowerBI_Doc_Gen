# `core/export_markdown.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.export_markdown`

**Назначение:** Документация как код: Markdown-выгрузка в репозиторий.

## Описание

Документация как код: Markdown-выгрузка в репозиторий.

Один стабильный ``.md`` на отчёт: тот же состав разделов, что в Excel и HTML,
но в текстовом виде — изменения видны в ``git diff`` при ревью.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from typing import List, Optional, Sequence`

**Модули проекта:**

- from [`core.document`](document.md) import Block, Section, build_document, cell_text
- from [`core.schema`](schema.md) import AnalysisResult

## `_md()`

*Сигнатура:*

```python
def _md(value: object) -> str
```

Текст ячейки для Markdown: без переводов строк и без «|».

## `_code()`

*Сигнатура:*

```python
def _code(value: object) -> str
```

Многострочное значение в блоке кода.

## `_table()`

*Сигнатура:*

```python
def _table(section: Section, rows: Sequence[Sequence[object]]) -> List[str]
```

Вспомогательная функция «table». Принимает: `section`, `rows`. Возвращает `List[str]`. Вызывает: `_md`, `cell_text`, `_code`. Вызывается из: `_block`, `to_dict`. Структура: ветвлений: 3, циклов: 2, строк: 22.

## `_block()`

*Сигнатура:*

```python
def _block(section: Section, block: Block, level: int) -> List[str]
```

Вспомогательная функция «block». Принимает: `section`, `block`, `level`. Возвращает `List[str]`. Вызывает: `_table`, `_block`. Вызывается из: `_detail_lines`, `build_markdown`. Структура: ветвлений: 4, циклов: 1, строк: 17.

## `build_markdown()`

*Сигнатура:*

```python
def build_markdown(result: AnalysisResult, sections: Optional[Sequence[Section]]=None) -> str
```

Markdown-документ по разбору отчёта.

## `export_markdown()`

*Сигнатура:*

```python
def export_markdown(result: AnalysisResult, path: str) -> str
```

Записать Markdown-документ в файл UTF-8 и вернуть путь.

## `default_markdown_name()`

*Сигнатура:*

```python
def default_markdown_name(result: AnalysisResult) -> str
```

Стабильное имя файла — удобно для репозитория и ``git diff``.

## Кто использует

- [`gui.views.export`](../gui/views/export.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
