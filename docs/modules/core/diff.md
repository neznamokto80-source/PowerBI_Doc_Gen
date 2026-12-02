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
- `import difflib`
- `import os`
- `from dataclasses import dataclass, field`
- `from datetime import datetime`
- `from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple`

**Модули проекта:**

- from [`core.document`](document.md) import Section, cell_text
- from [`core.linkcheck`](linkcheck.md) import check_html
- from [`core.schema`](schema.md) import AnalysisResult, section_anchor
- from [`core.severity`](severity.md) import BREAKING, POTENTIAL, SAFE, change_level, levels_for_row, summarize, visual_usage, worst
- from [`core.textdiff`](textdiff.md) import diff_dax, diff_fragments, diff_m_steps

## Константы

| Имя | Значение |
| --- | --- |
| `ADDED` | `'Добавлено'` |
| `REMOVED` | `'Удалено'` |
| `CHANGED` | `'Изменено'` |
| `RENAMED` | `'Переименовано'` |
| `HEADERS` | `['Объект', 'Изменение', 'Поле', 'Было', 'Стало', 'Критичность']` |
| `SUMMARY_NAME` | `'Сводка изменений'` |
| `SEVERITY_NAME` | `'Критичность изменений'` |

## Класс `DiffResult`

*Декораторы:* `@dataclass`

Результат сравнения: готовые разделы и счётчики.

``old``/``new`` заполнены для сравнения файлов Power BI; при сравнении
HTML-выгрузок достаточно ``old_label``/``new_label``.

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

Функция «has changes»: проверяет. Возвращает `bool`. Вызывается из: `_on_done`. Структура: строк: 2.

#### `summary_line()`

*Сигнатура:*

```python
def summary_line(self) -> str
```

Функция «summary line». Возвращает `str`. Вызывается из: `_on_done`, `_summary`, `test_identical_versions_have_no_changes`. Структура: ветвлений: 1, строк: 7.

#### `old_name()`

`@property` — *Сигнатура:*

```python
def old_name(self) -> str
```

Функция «old name». Возвращает `str`. Структура: ветвлений: 1, строк: 4.

#### `new_name()`

`@property` — *Сигнатура:*

```python
def new_name(self) -> str
```

Функция «new name». Возвращает `str`. Структура: ветвлений: 1, строк: 4.

#### `old_stem()`

`@property` — *Сигнатура:*

```python
def old_stem(self) -> str
```

Функция «old stem». Возвращает `str`. Вызывает: `_stem`. Структура: строк: 2.

#### `new_stem()`

`@property` — *Сигнатура:*

```python
def new_stem(self) -> str
```

Функция «new stem». Возвращает `str`. Вызывает: `_stem`. Структура: строк: 2.

## `_stem()`

*Сигнатура:*

```python
def _stem(name: str) -> str
```

Вспомогательная функция «stem». Принимает: `name`. Возвращает `str`. Вызывается из: `new_stem`, `old_stem`. Структура: строк: 2.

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

Вспомогательная функция «flag». Принимает: `value`. Возвращает `str`. Вызывается из: `compare`, `detail_log`, `export_excel`, `export_html`, `export_markdown`. Структура: ветвлений: 1, строк: 2.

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

Вспомогательная функция «tables». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 2.

## `_columns()`

*Сигнатура:*

```python
def _columns(result: AnalysisResult) -> Dict[Tuple[str, str], Any]
```

Вспомогательная функция «columns». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 3.

## `_measures()`

*Сигнатура:*

```python
def _measures(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «measures». Что делает: формирует словарь из `result.model.tables`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 3.

## `_relationships()`

*Сигнатура:*

```python
def _relationships(result: AnalysisResult) -> Dict[Tuple[str, str], Any]
```

Вспомогательная функция «relationships». Что делает: формирует словарь из `result.model.relationships`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 3.

## `_expressions()`

*Сигнатура:*

```python
def _expressions(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «expressions». Что делает: формирует словарь из `result.model.expressions`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 3.

## `_roles()`

*Сигнатура:*

```python
def _roles(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «roles». Что делает: формирует словарь из `result.model.roles`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 2.

## `_pages()`

*Сигнатура:*

```python
def _pages(result: AnalysisResult) -> Dict[str, Any]
```

Вспомогательная функция «pages». Что делает: формирует словарь из `result.report.pages`. Принимает: `result`. Возвращает словарь. Вызывается из: `compare`. Структура: строк: 2.

## `_visual_key()`

*Сигнатура:*

```python
def _visual_key(page: Any, visual: Any) -> Tuple[str, str]
```

Ключ визуала: лист + заголовок, а без заголовка — место на листе.

На реальных листах по 10–15 визуалов без названия: ключ по типу
совпадал у всех, и часть изменений терялась. У визуала с заголовком
(в том числе динамическим — «[Название]») положение остаётся
сравниваемым полем, у безымянного — становится частью ключа.

## `_visuals()`

*Сигнатура:*

```python
def _visuals(result: AnalysisResult) -> Dict[Tuple[str, str, int], Any]
```

Визуалы по ключу; третий элемент — номер повтора, чтобы не терять
одинаковые безымянные (или одноимённые) визуалы одного листа.

## `_row_for()`

*Сигнатура:*

```python
def _row_for(item: Any, change: str, field_name: str, was: Any='', now: Any='') -> List[Any]
```

Вспомогательная функция «row for». Принимает: `item`, `change`, `field_name`, `was`, `now`. Возвращает `List[Any]`. Вызывает: `_flat`. Вызывается из: `_compare_block`, `detail`. Структура: строк: 3.

## `_norm()`

*Сигнатура:*

```python
def _norm(value: Any) -> str
```

Нормализованное значение для сравнения «сути», а не оформления.

## `_identity_similarity()`

*Сигнатура:*

```python
def _identity_similarity(old_parts: Sequence[str], new_parts: Sequence[str]) -> float
```

Насколько совпадает содержимое объектов (0..1).

## `_match_renames()`

*Сигнатура:*

```python
def _match_renames(old_items: Dict[Any, Any], new_items: Dict[Any, Any], removed_keys: Sequence[Any], added_keys: Sequence[Any], identity: Optional[Callable[[Any], Sequence[str]]]) -> List[Tuple[Any, Any]]
```

Пары «удалён + добавлен», которые на деле являются переименованием.

Совпадение имени — не признак: сравнивается содержимое (выражение, тип,
формат). Пара принимается, только если содержимое почти не изменилось,
поэтому настоящее удаление и добавление не склеиваются.

## `_dependencies()`

*Сигнатура:*

```python
def _dependencies(expression: str, model: Any, owner: str='') -> set
```

Зависимости выражения: меры, столбцы и таблицы.

## `_semantic_detail()`

*Сигнатура:*

```python
def _semantic_detail(old_model: Any, new_model: Any) -> Callable[[Any, Any, str], List[List[Any]]]
```

Дополнительные строки: изменённые фрагменты DAX/M и зависимости.

## `_compare_block()`

*Сигнатура:*

```python
def _compare_block(section: Section, title: str, old_items: Dict[Any, Any], new_items: Dict[Any, Any], fields: _Fields, label_of: Callable[[Any], Any], identity: Optional[Callable[[Any], Sequence[str]]]=None, detail: Optional[Callable[[Any, Any, str], List[List[Any]]]]=None, renames: Optional[List[Tuple[Any, Any]]]=None, classifier: Optional[Callable[[str, str, str, str], str]]=None, rename_map: Optional[Dict[Tuple[str, str, str], bool]]=None) -> None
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

## `_label_visual()`

*Сигнатура:*

```python
def _label_visual(visual: Any) -> str
```

Подпись визуала: лист, название и — для безымянных — место на листе.

## `_label_relation()`

*Сигнатура:*

```python
def _label_relation(relation: Any) -> str
```

Вспомогательная функция «label relation». Принимает: `relation`. Возвращает `str`. Структура: строк: 2.

## `_table_identity()`

*Сигнатура:*

```python
def _table_identity(table: Any) -> Sequence[str]
```

Вспомогательная функция «table identity». Принимает: `table`. Возвращает `Sequence[str]`. Структура: строк: 4.

## `_column_identity()`

*Сигнатура:*

```python
def _column_identity(column: Any) -> Sequence[str]
```

Вспомогательная функция «column identity». Принимает: `column`. Возвращает `Sequence[str]`. Структура: строк: 2.

## `_measure_identity()`

*Сигнатура:*

```python
def _measure_identity(measure: Any) -> Sequence[str]
```

Вспомогательная функция «measure identity». Принимает: `measure`. Возвращает `Sequence[str]`. Структура: строк: 2.

## `_page_identity()`

*Сигнатура:*

```python
def _page_identity(page: Any) -> Sequence[str]
```

Вспомогательная функция «page identity». Принимает: `page`. Возвращает `Sequence[str]`. Структура: строк: 2.

## `_visual_identity()`

*Сигнатура:*

```python
def _visual_identity(visual: Any) -> Sequence[str]
```

Вспомогательная функция «visual identity». Принимает: `visual`. Возвращает `Sequence[str]`. Структура: строк: 2.

## `_aliased()`

*Сигнатура:*

```python
def _aliased(items: Dict[Any, Any], alias: Dict[Any, Any]) -> Dict[Any, Any]
```

Переименовать таблицы в ключах столбцов: ``(таблица, столбец)``.

## `compare()`

*Сигнатура:*

```python
def compare(old: AnalysisResult, new: AnalysisResult, rename_map: Optional[Dict[Tuple[str, str, str], bool]]=None) -> DiffResult
```

Сравнить два результата анализа и вернуть разделы «Что изменилось».

## `_severity_section()`

*Сигнатура:*

```python
def _severity_section(diff: DiffResult) -> Optional[Section]
```

Раздел «Критичность изменений»: только ломающее и потенциальное.

## `_summary_section()`

*Сигнатура:*

```python
def _summary_section(diff: DiffResult) -> Section
```

«Сводка изменений»: файлы, дата и счётчики.

## `_nav_list()`

*Сигнатура:*

```python
def _nav_list(entries: Sequence[Tuple]) -> str
```

Плоский список содержания; у «Дополнительно» — вложенные подпункты.

## `build_diff_html()`

*Сигнатура:*

```python
def build_diff_html(diff: DiffResult, title: str='', mockup: str='both') -> str
```

HTML-фрагмент «Что изменилось» и полная документация «стало».

Сначала идут разделы изменений (их якоря с префиксом ``changes-``, чтобы
не совпасть с одноимёнными разделами документа), затем — весь документ
новой версии: разделы модели, отчёта и макеты листов.

## `export_diff_html()`

*Сигнатура:*

```python
def export_diff_html(diff: DiffResult, path: str, title: str='', mockup: str='both', problems: Optional[List[str]]=None) -> str
```

Записать HTML-фрагмент сравнения в файл UTF-8 и вернуть путь.

Если передан ``problems``, в него попадут найденные при самопроверке
дефекты ссылок — так же, как у документации.

## `_report_stem()`

*Сигнатура:*

```python
def _report_stem(diff: DiffResult) -> str
```

Название отчёта для имени файла: версия «стало», иначе «было».

## `default_diff_name()`

*Сигнатура:*

```python
def default_diff_name(diff: DiffResult, title: str='') -> str
```

Имя файла по умолчанию: ``FSD_<отчёт>_<дата>.html``.

## `default_diff_excel_name()`

*Сигнатура:*

```python
def default_diff_excel_name(diff: DiffResult, title: str='') -> str
```

Имя книги сравнения: ``FSD_<отчёт>_<дата>.xlsx``.

## Вложенные функции

*Вложена в:* `_semantic_detail`

### `detail()`

*Сигнатура:*

```python
def detail(old_item: Any, new_item: Any, label: str) -> List[List[Any]]
```

Функция «detail». Принимает: `old_item`, `new_item`, `label`. Возвращает `List[List[Any]]`. Вызывает: `_norm`, `diff_fragments`, `_row_for`, `diff_dax`, `diff_m_steps`, `_dependencies`. Вызывается из: `_compare_block`. Структура: ветвлений: 3, циклов: 5, строк: 28.

*Вложена в:* `compare`

### `classifier()`

*Сигнатура:*

```python
def classifier(change: str, section_name: str, field_name: str, label: str) -> str
```

Функция «classifier». Принимает: `change`, `section_name`, `field_name`, `label`. Возвращает `str`. Вызывает: `change_level`. Вызывается из: `_compare_block`. Структура: строк: 4.

## Кто использует

- [`core.ci_check`](ci_check.md)
- [`core.diff_map`](diff_map.md)
- [`core.html_diff`](html_diff.md)
- [`core.impact`](impact.md)
- [`gui.views.diff`](../gui/views/diff.md)
- [`gui.views.export`](../gui/views/export.md)
- [`gui.worker`](../gui/worker.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
- [`tests.test_diff`](../tests/test_diff.md)
- [`tests.test_html_diff`](../tests/test_html_diff.md)
