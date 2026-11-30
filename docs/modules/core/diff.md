# `core/diff.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.diff`

**Назначение:** Сравнение двух версий отчёта: раздел «Что изменилось».

## Описание

Сравнение двух версий отчёта: раздел «Что изменилось».

Сопоставление идёт по естественным ключам (имена таблиц, столбцов, мер и
листов), а не по служебным ID: ID в модели присваиваются заново и при
добавлении объекта сдвигаются. Для изменённых объектов выводится по строке
на каждое изменённое поле, поэтому отчёт отвечает на вопрос «что именно
поменялось», а не только «объект изменился».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from dataclasses import dataclass, field`
- `from datetime import datetime`
- `from typing import Any, Callable, Dict, List, Sequence, Tuple`

**Модули проекта:**

- from [`core.document`](document.md) import Section, cell_text
- from [`core.schema`](schema.md) import AnalysisResult, section_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `ADDED` | `'Добавлено'` |
| `REMOVED` | `'Удалено'` |
| `CHANGED` | `'Изменено'` |
| `HEADERS` | `['Объект', 'Изменение', 'Поле', 'Было', 'Стало']` |
| `SUMMARY_NAME` | `'Сводка изменений'` |

## Класс `DiffResult`

*Декораторы:* `@dataclass`

Результат сравнения: готовые разделы и счётчики.

### Методы

#### `totals()`

`@property` — *Сигнатура:*

```python
def totals(self) -> Dict[str, int]
```

Функция «totals». Возвращает `Dict[str, int]`. Структура: ветвлений: 2, циклов: 2, строк: 9.

#### `total()`

`@property` — *Сигнатура:*

```python
def total(self) -> int
```

Функция «total». Возвращает `int`. Структура: строк: 2.

#### `has_changes()`

`@property` — *Сигнатура:*

```python
def has_changes(self) -> bool
```

Функция «has changes»: проверяет. Возвращает `bool`. Структура: строк: 2.

#### `summary_line()`

*Сигнатура:*

```python
def summary_line(self) -> str
```

Функция «summary line». Возвращает `str`. Вызывается из: `_on_done`, `test_identical_versions_have_no_changes`. Структура: ветвлений: 1, строк: 6.

## `_flat()`

*Сигнатура:*

```python
def _flat(value: Any, limit: int=600) -> str
```

Текст значения одной строкой — для ячейки таблицы сравнения.

## `_flag()`

*Сигнатура:*

```python
def _flag(value: bool) -> str
```

Вспомогательная функция «flag». Принимает: `value`. Возвращает `str`. Вызывается из: `compare`, `export_excel`, `export_html`. Структура: ветвлений: 1, строк: 2.

## `_visual_fields()`

*Сигнатура:*

```python
def _visual_fields(visual: Any) -> str
```

Вспомогательная функция «visual fields». Принимает: `visual`. Возвращает `str`. Структура: строк: 2.

## `_role_rules()`

*Сигнатура:*

```python
def _role_rules(role: Any) -> str
```

Вспомогательная функция «role rules». Принимает: `role`. Возвращает `str`. Структура: строк: 4.

## `_tables()`

*Сигнатура:*

```python
def _tables(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «tables». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Структура: строк: 2.

## `_columns()`

*Сигнатура:*

```python
def _columns(result: AnalysisResult) -> Dict[Tuple[str, str], Any]
```

Вспомогательная функция «columns». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Структура: строк: 3.

## `_measures()`

*Сигнатура:*

```python
def _measures(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «measures». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Структура: строк: 3.

## `_relationships()`

*Сигнатура:*

```python
def _relationships(result: AnalysisResult) -> Dict[Tuple[str, str], Any]
```

Вспомогательная функция «relationships». Что делает: формирует словарь из `result.model.relationships`. Принимает: `result`. Возвращает словарь. Структура: строк: 3.

## `_expressions()`

*Сигнатура:*

```python
def _expressions(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «expressions». Что делает: формирует словарь из `result.model.expressions`. Принимает: `result`. Возвращает словарь. Структура: строк: 3.

## `_roles()`

*Сигнатура:*

```python
def _roles(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «roles». Что делает: формирует словарь из `result.model.roles`. Принимает: `result`. Возвращает словарь. Структура: строк: 2.

## `_pages()`

*Сигнатура:*

```python
def _pages(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «pages». Что делает: формирует словарь из `result.report.pages`. Принимает: `result`. Возвращает словарь. Структура: строк: 2.

## `_visuals()`

*Сигнатура:*

```python
def _visuals(result: AnalysisResult) -> Dict[Tuple[str, str], Any]
```

Вспомогательная функция «visuals». Принимает: `result`. Возвращает `Dict[Tuple[str, str], Any]`. Структура: циклов: 2, строк: 7.

## `_row_for()`

*Сигнатура:*

```python
def _row_for(item: Any, change: str, field_name: str, was: Any='', now: Any='') -> List[Any]
```

Вспомогательная функция «row for». Принимает: `item`, `change`, `field_name`, `was`, `now`. Возвращает `List[Any]`. Вызывает: `_flat`. Вызывается из: `_compare_block`. Структура: строк: 3.

## `_compare_block()`

*Сигнатура:*

```python
def _compare_block(section: Section, title: str, old_items: Dict[Any, Any], new_items: Dict[Any, Any], fields: _Fields, label_of: Callable[[Any], Any]) -> None
```

Добавить группу строк одного типа объектов, если есть изменения.

## `_label_table()`

*Сигнатура:*

```python
def _label_table(table: Any) -> str
```

Вспомогательная функция «label table». Принимает: `table`. Возвращает `str`. Структура: строк: 2.

## `_label_column()`

*Сигнатура:*

```python
def _label_column(column: Any) -> str
```

Вспомогательная функция «label column». Принимает: `column`. Возвращает `str`. Структура: строк: 2.

## `_label_measure()`

*Сигнатура:*

```python
def _label_measure(measure: Any) -> str
```

Вспомогательная функция «label measure». Принимает: `measure`. Возвращает `str`. Структура: строк: 2.

## `_label_relation()`

*Сигнатура:*

```python
def _label_relation(relation: Any) -> str
```

Вспомогательная функция «label relation». Принимает: `relation`. Возвращает `str`. Структура: строк: 2.

## `compare()`

*Сигнатура:*

```python
def compare(old: AnalysisResult, new: AnalysisResult) -> DiffResult
```

Сравнить два результата анализа и вернуть разделы «Что изменилось».

## `build_diff_html()`

*Сигнатура:*

```python
def build_diff_html(diff: DiffResult, title: str='') -> str
```

HTML-фрагмент «Что изменилось» (тот же формат, что у документации).

## `export_diff_html()`

*Сигнатура:*

```python
def export_diff_html(diff: DiffResult, path: str, title: str='') -> str
```

Записать HTML-фрагмент сравнения в файл UTF-8 и вернуть путь.

## `default_diff_name()`

*Сигнатура:*

```python
def default_diff_name(diff: DiffResult) -> str
```

Имя файла по умолчанию: ``diff_<было>_<стало>_<дата>.html``.

## Кто использует

- [`gui.views.diff`](../gui/views/diff.md)
- [`gui.worker`](../gui/worker.md)
- [`tests.test_diff`](../tests/test_diff.md)
