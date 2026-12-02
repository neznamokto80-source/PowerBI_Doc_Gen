# `core/html_diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.html_diff`

**Назначение:** Сравнение двух HTML-выгрузок документации.

## Описание

Сравнение двух HTML-выгрузок документации.

Раздел «Сравнение» умеет работать не только с ``.pbit``/``.pbix``: если
передать два HTML-файла, сделанных этим же приложением, документы
разбираются обратно в разделы, группы и строки и сравниваются по тем же
правилам — объект, изменение, поле, было/стало.

Формат фрагмента известен и стабилен: ``<section id=...><h2>Имя</h2>``,
внутри — раскрывающиеся группы ``<details><summary>Название</summary>``
с таблицами. Группа даёт контекст строки («Продажи · Сумма»), поэтому
одинаковые имена в разных таблицах не путаются.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import re`
- `from html.parser import HTMLParser`
- `from typing import Any, Dict, List, Optional, Tuple`

**Модули проекта:**

- from [`core.diff`](diff.md) import ADDED, CHANGED, HEADERS, REMOVED, DiffResult, _summary_section
- from [`core.document`](document.md) import Section, build_document, cell_text
- from [`core.schema`](schema.md) import AnalysisResult, section_anchor
- from [`core.severity`](severity.md) import classify

## Константы

| Имя | Значение |
| --- | --- |
| `CONTENTS_NAME` | `'Содержание отчета'` |
| `MOCKUP_PREFIX` | `'mockup-'` |
| `LINEAGE_NAMES` | `{'Линейдж', 'Lineage_Upstream', 'Lineage_Downstream'}` |
| `NO_SECTIONS` | `'В файле нет разделов документации — это не HTML-выгрузка PowerBI DocGen.'` |
| `_GROUP_COUNT` | `re.compile('\\s·\\s\\d+$')` |

## `_clean()`

*Сигнатура:*

```python
def _clean(text: str) -> str
```

Вспомогательная функция «clean». Принимает: `text`. Возвращает `str`. Вызывается из: `handle_endtag`, `walk`. Структура: строк: 2.

## Класс `_DocParser`

*Базовые классы:* `HTMLParser`

Разбор собственного HTML-фрагмента: разделы → группы → строки.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self) -> None
```

Вспомогательная функция «init»: инициализирует. Возвращает `None`. Вызывает: `__init__`. Структура: строк: 14.

#### `handle_starttag()`

*Сигнатура:*

```python
def handle_starttag(self, tag: str, attrs) -> None
```

Функция «handle starttag»: обрабатывает. Принимает: `tag`, `attrs`. Возвращает `None`. Структура: ветвлений: 12, строк: 29.

#### `handle_endtag()`

*Сигнатура:*

```python
def handle_endtag(self, tag: str) -> None
```

Функция «handle endtag»: обрабатывает. Принимает: `tag`. Возвращает `None`. Вызывает: `_clean`. Структура: ветвлений: 16, строк: 40.

#### `handle_data()`

*Сигнатура:*

```python
def handle_data(self, data: str) -> None
```

Функция «handle data»: обрабатывает. Принимает: `data`. Возвращает `None`. Структура: ветвлений: 4, строк: 9.

## `parse_document()`

*Сигнатура:*

```python
def parse_document(path: str) -> List[Dict[str, Any]]
```

Разделы HTML-выгрузки: ``id``, имя и таблицы с группами.

## `_section_tables()`

*Сигнатура:*

```python
def _section_tables(path: str) -> Dict[str, List[Dict[str, Any]]]
```

Таблицы по разделам; макеты и «Содержание» не сравниваются.

## `_rows()`

*Сигнатура:*

```python
def _rows(tables: List[Dict[str, Any]]) -> Dict[str, Tuple[List[str], List[str]]]
```

Строки раздела по ключу «группа · объект» (повторы нумеруются).

## `_compare_section()`

*Сигнатура:*

```python
def _compare_section(name: str, old_tables: List[Dict[str, Any]], new_tables: List[Dict[str, Any]]) -> Optional[Section]
```

Раздел «Что изменилось» по строкам одного раздела документа.

## `_result_tables()`

*Сигнатура:*

```python
def _result_tables(result: AnalysisResult) -> Dict[str, List[Dict[str, Any]]]
```

Документ разбора .pbit/.pbix в том же виде, что и HTML-выгрузка.

Нужен для сравнения HTML с файлом Power BI в любом направлении: обе
стороны приводятся к «раздел → группы → строки» и сравниваются одинаково.

## `_source_tables()`

*Сигнатура:*

```python
def _source_tables(source: Any) -> Tuple[Dict[str, List[Dict[str, Any]]], Optional[AnalysisResult], str]
```

Таблицы, разбор (если есть) и подпись источника.

Источник — HTML-выгрузка, снапшот JSON, уже разобранный отчёт или путь
к .pbit/.pbix.

## `compare_sources()`

*Сигнатура:*

```python
def compare_sources(old: Any, new: Any) -> DiffResult
```

Сравнить два источника: HTML-выгрузки и (или) отчёты Power BI.

HTML допускается и в «было», и в «стало», в том числе в паре с .pbit:
обе стороны приводятся к разделам документации.

## `compare_html()`

*Сигнатура:*

```python
def compare_html(old_path: str, new_path: str) -> DiffResult
```

Сравнить две HTML-выгрузки документации (совместимая обёртка).

## Вложенные функции

*Вложена в:* `_result_tables`

### `walk()`

*Сигнатура:*

```python
def walk(block, groups: List[str]) -> None
```

Функция «walk». Принимает: `block`, `groups`. Возвращает `None`. Вызывает: `_clean`, `cell_text`, `walk`. Вызывается из: `_block_rows`, `_body_actions`, `_condition_field_ref`, `_result_tables`, `collect_nested`. Структура: ветвлений: 2, циклов: 1, строк: 13.

## Кто использует

- [`gui.worker`](../gui/worker.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
- [`tests.test_html_diff`](../tests/test_html_diff.md)
