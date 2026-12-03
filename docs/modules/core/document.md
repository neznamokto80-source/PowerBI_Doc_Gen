# `core/document.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.document`

**Назначение:** Разделы документации — общий слой для Excel и HTML.

## Описание

Разделы документации — общий слой для Excel и HTML.

Здесь строится один набор строк, который затем одинаково выгружается в книгу
Excel и в HTML-фрагмент: расхождений между форматами не возникает.

Раздел состоит из блоков: блок — группа строк с общим заголовком (таблица
модели, лист отчёта, визуал). Блоки могут быть вложенными, поэтому название
таблицы не повторяется в каждой строке: оно стоит один раз в заголовке
группы, а ниже идут все столбцы или меры этой таблицы.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from dataclasses import dataclass, field`
- `from typing import Any, List, NamedTuple, Sequence`

**Модули проекта:**

- from [`core.fields`](fields.md) import FIELD_KIND_ICONS, field_kind, field_text, visual_extras
- from [`core.lineage`](lineage.md) import RELATION_LINK, name_key
- from [`core.schema`](schema.md) import EMPTY, AnalysisResult, data_type_label, field_anchor, grid_anchor, is_service_table_name, mockup_box_id, mockup_page_anchor, page_anchor, section_anchor, text_or_dash, visual_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `ICONS` | `{'Таблица': '📊', 'Столбец': '📋', 'Мера': '📐'}` |
| `_COLUMN_QUOTED_REF` | `re.compile("'([^']+)'\\s*\\[([^\\]]+)\\]")` |
| `_COLUMN_BARE_REF` | `re.compile('(?<![\\w\\]])([A-Za-zА-Яа-я_][\\w.]*)\\s*\\[([^\\]]+)\\]')` |
| `_BRACKET_REF` | `re.compile('\\[([^\\]]+)\\]')` |
| `ANNOTATION_NOTES` | `{'UnderlyingDateTimeDataType': 'дата/время', 'SummarizationSetBy': 'итог', 'PBI_` |

## Класс `Link`

*Базовые классы:* `NamedTuple`

Ячейка-ссылка на строку другого раздела.

## Класс `RichText`

*Базовые классы:* `NamedTuple`

Ячейка из нескольких фрагментов: текст и ссылки.

## Класс `Muted`

*Базовые классы:* `NamedTuple`

Второстепенный текст: пояснение рядом с названием (не само название).

## Класс `Block`

*Декораторы:* `@dataclass`

Группа строк раздела: таблица модели, лист отчёта, визуал.

### Методы

#### `count()`

`@property` — *Сигнатура:*

```python
def count(self) -> int
```

Функция «count». Возвращает `int`. Вызывается из: `_add_section_tab`, `focus_text`, `test_mockup_shows_only_group_control`. Структура: строк: 2.

#### `add()`

*Сигнатура:*

```python
def add(self, row: Sequence[Any], anchor: str='') -> None
```

Функция «add»: добавляет. Принимает: `row`, `anchor`. Возвращает `None`. Вызывается из: `_affected`, `_collect_callers`, `_compare_block`, `_compare_section`, `_contents_section`. Структура: строк: 3.

#### `add_block()`

*Сигнатура:*

```python
def add_block(self, title: str='', anchor: str='', note: str='', subtitle: str='', link: str='') -> 'Block'
```

Функция «add block»: добавляет. Что делает: создаёт `Block`. Принимает: `title`, `anchor`, `note`, `subtitle`, `link`. Возвращает `'Block'`. Вызывается из: `_compare_block`, `_compare_section`, `_contents_section`, `_severity_section`, `build_contents`. Структура: строк: 7.

## Класс `Section`

*Декораторы:* `@dataclass`

Табличный раздел документа.

### Методы

#### `rows()`

`@property` — *Сигнатура:*

```python
def rows(self) -> List[Sequence[Any]]
```

Плоский список строк — для поиска по документу и просмотра в GUI.

#### `count()`

`@property` — *Сигнатура:*

```python
def count(self) -> int
```

Функция «count». Возвращает `int`. Вызывается из: `_add_section_tab`, `focus_text`, `test_mockup_shows_only_group_control`. Структура: строк: 2.

#### `add()`

*Сигнатура:*

```python
def add(self, row: Sequence[Any], anchor: str='') -> None
```

Добавить строку в первую (безымянную) группу раздела.

#### `add_block()`

*Сигнатура:*

```python
def add_block(self, title: str='', anchor: str='', note: str='', subtitle: str='', link: str='') -> Block
```

Функция «add block»: добавляет. Что делает: создаёт `Block`. Принимает: `title`, `anchor`, `note`, `subtitle`, `link`. Возвращает `Block`. Вызывается из: `_compare_block`, `_compare_section`, `_contents_section`, `_severity_section`, `build_contents`. Структура: строк: 7.

#### Вложенные функции

*Вложена в:* `Section.rows`

#### `walk()`

*Сигнатура:*

```python
def walk(block: Block) -> None
```

Функция «walk». Принимает: `block`. Возвращает `None`. Вызывает: `walk`. Вызывается из: `_block_rows`, `_body_actions`, `_condition_field_ref`, `_result_tables`, `collect_nested`. Структура: циклов: 1, строк: 4.

## `cell_text()`

*Сигнатура:*

```python
def cell_text(value: Any) -> str
```

Плоский текст ячейки — для Excel и для поиска ID.

## `node_link()`

*Сигнатура:*

```python
def node_link(node_id: str, node_type: str, name: str) -> Link
```

Ссылка на объект модели в стиле «📊 S1».

## `_formula_links()`

*Сигнатура:*

```python
def _formula_links(result: AnalysisResult, expression: str, owner_id: str='') -> Any
```

Формула с ссылками на используемые поля, меры и таблицы.

Ссылки в DAX ведут к строкам разделов «Столбцы»/«Меры»; в Excel остаётся
текст (одна ячейка — одна гиперссылка), а в HTML — все переходы.

## `visual_label()`

*Сигнатура:*

```python
def visual_label(visual: Any) -> str
```

Подпись визуала: сначала название, в скобках — тип.

Так же нумеруются блоки на макете и строки структуры: «Название
(columnChart)», а не «columnChart (Название)».

## `_table_description()`

*Сигнатура:*

```python
def _table_description(table: Any) -> str
```

Описание таблицы одной строкой (пусто, если описания нет).

## `_table_link()`

*Сигнатура:*

```python
def _table_link(table: Any) -> Any
```

Название таблицы — ссылка на её группу в «Столбцах» или «Мерах».

В «Справочнике таблиц» описание уже есть отдельной колонкой, поэтому
в скобках оно не повторяется.

## `_data_type_text()`

*Сигнатура:*

```python
def _data_type_text(column: Any) -> str
```

Тип данных столбца; у вычисляемых — с пометкой «(DAX)».

## `_field_href()`

*Сигнатура:*

```python
def _field_href(item: Any, model: Any) -> str
```

Ссылка поля визуала на строку столбца или меры.

## `_filter_text()`

*Сигнатура:*

```python
def _filter_text(item: Any) -> str
```

Правило фильтра: поле и условие (без области видимости).

## `_filter_href()`

*Сигнатура:*

```python
def _filter_href(item: Any, model: Any) -> str
```

Ссылка поля фильтра на строку столбца документации.

## `_column_notes()`

*Сигнатура:*

```python
def _column_notes(column: Any) -> str
```

Пометки столбца из аннотаций модели.

``SummarizationSetBy`` отдельно говорит, что итог задан вручную:
это решение автора, а не выбор по умолчанию.

## `_is_service_table()`

*Сигнатура:*

```python
def _is_service_table(table: Any) -> bool
```

Служебная автотаблица дат (``LocalDateTable…`` и подобные).

## `_visible_tables()`

*Сигнатура:*

```python
def _visible_tables(result: AnalysisResult) -> List[Any]
```

Таблицы модели без служебных автотаблиц дат.

Скрытые пользовательские таблицы остаются: на их поля ссылаются
визуалы, и без строк «Столбцов»/«Мер» ссылки в документе битые.
Признак скрытия выводится в «Источниках» и в заголовках групп.

## `_source_label()`

*Сигнатура:*

```python
def _source_label(result: AnalysisResult, table_name: str) -> str
```

Вспомогательная функция «source label». Принимает: `result`, `table_name`. Возвращает `str`. Вызывает: `table`, `source_type_label`. Вызывается из: `build_sections`. Структура: ветвлений: 1, строк: 7.

## `_conditional_anchor()`

*Сигнатура:*

```python
def _conditional_anchor(result: AnalysisResult, item: Any, mockup: str) -> str
```

Якорь визуала, к которому применено условное форматирование.

## `_conditional_field_icon()`

*Сигнатура:*

```python
def _conditional_field_icon(result: AnalysisResult, item: Any) -> str
```

Значок вида поля из визуала: агрегат, мера или столбец.

## `_conditional_field_value()`

*Сигнатура:*

```python
def _conditional_field_value(result: AnalysisResult, item: Any) -> str
```

Поле условного форматирования с значком вида: ``Таблица[Поле] ▦``.

## `_bookmark_visuals()`

*Сигнатура:*

```python
def _bookmark_visuals(ids: Sequence[str], visuals: dict) -> Any
```

Подписи визуалов закладки; неизвестный id остаётся как есть.

## `build_sections()`

*Сигнатура:*

```python
def build_sections(result: AnalysisResult, mockup: str='both') -> List[Section]
```

Полный набор разделов документа.

``mockup`` — режим макетов (``both``/``grid``/``positional``/``none``):
от него зависит, куда ведут ссылки листов и визуалов — на блок макета
или на строку структуры; при ``none`` ссылок на макет нет.

## `build_risks_section()`

*Сигнатура:*

```python
def build_risks_section(result: AnalysisResult) -> Section
```

«Риски публикации»: секреты, токены, пути и PII в выражениях.

## `build_audit_section()`

*Сигнатура:*

```python
def build_audit_section(result: AnalysisResult) -> Section
```

«Аудит модели»: рискованные и неполные решения.

## `build_gaps_section()`

*Сигнатура:*

```python
def build_gaps_section(result: AnalysisResult) -> Section
```

«Что дополнить»: объекты модели без описания.

## `_field_parameter_columns()`

*Сигнатура:*

```python
def _field_parameter_columns(model: Any) -> set
```

Служебные столбцы параметра поля: ``Поля: Параметр``.

Таблица-параметр поля (вычисляемая таблица с ``NAMEOF``) хранит рядом
с подписью служебный столбец со ссылками на поля. В визуалах он не
используется, но и неиспользуемым объектом модели не является.

## `build_unused_section()`

*Сигнатура:*

```python
def build_unused_section(result: AnalysisResult) -> Section
```

«Неиспользуемые объекты»: нет рёбер — значит нигде не участвует.

## `build_focus_sections()`

*Сигнатура:*

```python
def build_focus_sections(result: AnalysisResult, focus: str) -> List[Section]
```

Разделы Lineage_Upstream/Downstream для выбранного фокуса.

## `_rows_block()`

*Сигнатура:*

```python
def _rows_block(rows: Sequence[Sequence[Any]]) -> List[Block]
```

Вспомогательная функция «rows block». Что делает: создаёт `Block`. Принимает: `rows`. Возвращает `List[Block]`. Вызывает: `add`. Вызывается из: `build_focus_sections`. Структура: циклов: 1, строк: 5.

## `build_contents()`

*Сигнатура:*

```python
def build_contents(sections: Sequence[Section]) -> Section
```

Раздел «Содержание отчета»: номер и имя раздела со ссылкой.

## `build_document()`

*Сигнатура:*

```python
def build_document(result: AnalysisResult, focus: str='', mockup: str='both') -> List[Section]
```

Документ целиком: содержание + разделы (+ линедж по фокусу).

## Вложенные функции

*Вложена в:* `build_sections`

### `_column_link()`

*Сигнатура:*

```python
def _column_link(table: Any, reference: str) -> Any
```

Ссылка на группу столбцов таблицы связи.

## Кто использует

- [`core.diff`](diff.md)
- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`core.export_markdown`](export_markdown.md)
- [`core.html_diff`](html_diff.md)
- [`core.impact`](impact.md)
- [`gui.views.base`](../gui/views/base.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_bookmarks`](../tests/test_bookmarks.md)
- [`tests.test_diff`](../tests/test_diff.md)
- [`tests.test_sample_integration`](../tests/test_sample_integration.md)
- [`tests.test_sections`](../tests/test_sections.md)
