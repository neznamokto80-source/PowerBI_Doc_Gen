# `core/schema.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.schema`

**Назначение:** Единый контракт результата анализа Power BI.

## Описание

Единый контракт результата анализа Power BI.

Извлекатели (``pbit_model``, ``pbit_report``, ``pbix_reader``) наполняют эти
структуры, а экспортёры (Excel, HTML, GUI) читают только их. Поэтому форматы
выгрузки не зависят от того, откуда пришли данные — из ``.pbit`` или ``.pbix``.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import hashlib`
- `import re`
- `from dataclasses import dataclass, field`
- `from datetime import datetime`
- `from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple`

## Константы

| Имя | Значение |
| --- | --- |
| `FILE_KIND_PBIT` | `'PBIT'` |
| `FILE_KIND_PBIX` | `'PBIX'` |
| `EMPTY` | `'—'` |
| `DATA_TYPE_LABELS` | `{'int64': 'Целое число', 'int32': 'Целое число', 'double': 'Десятичное число', '` |
| `COLUMN_TYPE_LABELS` | `{'calculated': 'Вычисляемый столбец', 'calculatedTableColumn': 'Столбец вычисляе` |
| `DEFAULT_PALETTE` | `['#118dff', '#12239e', '#e66c37', '#6b007b', '#e044a7', '#744ec2', '#d9b300', '#` |
| `_TRANSLIT` | `{'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e', 'ж': 'zh'` |
| `_FIELD_ID` | `re.compile('^[TCMV]-[0-9a-f]{8}$')` |
| `SERVICE_TABLE_PREFIXES` | `('localdatetable', 'datetabletemplate')` |

## `data_type_label()`

*Сигнатура:*

```python
def data_type_label(data_type: Any) -> str
```

Человеческая подпись типа данных модели.

## `value_type_label()`

*Сигнатура:*

```python
def value_type_label(data_type: Any, column_type: Any) -> str
```

«Тип значения»: вычисляемость важнее физического типа.

Для обычных столбцов (``type == "data"``) показывается тип данных: так
документация отвечает на вопрос «что за значение», а не «откуда взялось».

## `text_or_dash()`

*Сигнатура:*

```python
def text_or_dash(value: Any) -> str
```

Текст ячейки без пустых значений — с прочерком, как в эталоне.

## `as_multiline()`

*Сигнатура:*

```python
def as_multiline(value: Any) -> str
```

Выражение модели: список строк DAX/M склеивается переводами строк.

## `theme_color()`

*Сигнатура:*

```python
def theme_color(token: str, palette: Sequence[str]=()) -> str
```

Цвет темы ``ColorId[:Percent]`` → hex.

В Layout фон и рамка часто заданы не литералом, а ссылкой на палитру
темы (``ThemeDataColor: {ColorId: 0, Percent: -0.2}``). Без разрешения
такой ссылки реалистичный макет теряет все цвета отчёта.

## `_shade()`

*Сигнатура:*

```python
def _shade(color: str, percent: float) -> str
```

Осветлить (``percent > 0``) или затемнить (``< 0``) hex-цвет.

## Класс `PartitionDoc`

*Декораторы:* `@dataclass`

Раздел таблицы (источник данных).

## Класс `ColumnDoc`

*Декораторы:* `@dataclass`

Столбец таблицы.

### Методы

#### `qualified()`

`@property` — *Сигнатура:*

```python
def qualified(self) -> str
```

Функция «qualified». Возвращает `str`. Структура: строк: 2.

#### `is_calculated()`

`@property` — *Сигнатура:*

```python
def is_calculated(self) -> bool
```

Функция «is calculated»: проверяет. Возвращает `bool`. Структура: строк: 2.

#### `value_type()`

`@property` — *Сигнатура:*

```python
def value_type(self) -> str
```

Функция «value type». Возвращает `str`. Вызывает: `value_type_label`. Структура: строк: 2.

## Класс `MeasureDoc`

*Декораторы:* `@dataclass`

Мера модели: DAX-выражение и оформление.

### Методы

#### `dax()`

`@property` — *Сигнатура:*

```python
def dax(self) -> str
```

DAX в виде «Имя = выражение», как в окне Power BI.

## Класс `TableDoc`

*Декораторы:* `@dataclass`

Таблица модели.

### Методы

#### `source_type()`

`@property` — *Сигнатура:*

```python
def source_type(self) -> str
```

Функция «source type». Возвращает `str`. Структура: ветвлений: 1, циклов: 1, строк: 5.

#### `source_expression()`

`@property` — *Сигнатура:*

```python
def source_expression(self) -> str
```

Функция «source expression». Возвращает `str`. Структура: ветвлений: 1, циклов: 1, строк: 5.

## Класс `RelationshipDoc`

*Декораторы:* `@dataclass`

Связь между таблицами модели.

### Методы

#### `from_ref()`

`@property` — *Сигнатура:*

```python
def from_ref(self) -> str
```

Функция «from ref». Возвращает `str`. Структура: строк: 2.

#### `to_ref()`

`@property` — *Сигнатура:*

```python
def to_ref(self) -> str
```

Функция «to ref». Возвращает `str`. Структура: строк: 2.

#### `state()`

`@property` — *Сигнатура:*

```python
def state(self) -> str
```

Функция «state». Возвращает `str`. Структура: ветвлений: 1, строк: 2.

#### `type_label()`

`@property` — *Сигнатура:*

```python
def type_label(self) -> str
```

Тип связи в записи Power BI: ``1:1``, ``1:*``, ``*:1``, ``*:*``.

Power BI для связи «*:1» не пишет кардинальности в файл: они
действуют по умолчанию, а явно сохраняются только отличные от
``many``/``one``. Поэтому отсутствующая сторона читается как сторона
по умолчанию, иначе у обычной связи звезды тип всегда был бы «Не
указан». Запись ``*:1`` короче текста «многие к 1» и совпадает
с обозначениями на схеме модели.

#### `direction_label()`

`@property` — *Сигнатура:*

```python
def direction_label(self) -> str
```

Направление фильтра по ``crossFilteringBehavior`` — никогда пусто.

## Класс `ExpressionDoc`

*Декораторы:* `@dataclass`

Общее выражение модели: запрос Power Query или M-параметр.

## Класс `TablePermissionDoc`

*Декораторы:* `@dataclass`

Правило RLS для таблицы.

## Класс `RoleDoc`

*Декораторы:* `@dataclass`

Роль безопасности модели (RLS/OLS).

## Класс `StorageStatDoc`

*Декораторы:* `@dataclass`

Статистика хранения столбца (только для PBIX).

## Класс `HierarchyDoc`

*Декораторы:* `@dataclass`

Иерархия таблицы: уровни в порядке отображения.

## Класс `DiagramNodeDoc`

*Декораторы:* `@dataclass`

Таблица на диаграмме модели (``DiagramLayout``).

## Класс `DiagramDoc`

*Декораторы:* `@dataclass`

Диаграмма модели: расположение таблиц и настройки вида.

## Класс `ModelDoc`

*Декораторы:* `@dataclass`

Слой модели данных.

### Методы

#### `table()`

*Сигнатура:*

```python
def table(self, name: str) -> Optional[TableDoc]
```

Функция «table». Принимает: `name`. Возвращает `Optional[TableDoc]`. Вызывается из: `_field_href`, `_fill_measures`, `_filter_href`, `_parameter_items`, `_resolve_field`. Структура: ветвлений: 1, циклов: 1, строк: 5.

#### `column()`

*Сигнатура:*

```python
def column(self, table: str, name: str) -> Optional[ColumnDoc]
```

Функция «column». Принимает: `table`, `name`. Возвращает `Optional[ColumnDoc]`. Вызывает: `table`. Вызывается из: `_filter_href`, `_parameter_items`, `test_tables_and_columns`. Структура: ветвлений: 2, циклов: 1, строк: 8.

#### `measure()`

*Сигнатура:*

```python
def measure(self, name: str) -> Optional[MeasureDoc]
```

Функция «measure». Принимает: `name`. Возвращает `Optional[MeasureDoc]`. Вызывается из: `test_diff_excel_contains_changes_and_new_document`, `test_diff_html_export`, `test_html_is_a_source_on_either_side`, `test_html_versions_compare_by_sections`, `test_ids_are_stable_and_independent_of_order`. Структура: ветвлений: 1, циклов: 2, строк: 6.

#### `all_columns()`

`@property` — *Сигнатура:*

```python
def all_columns(self) -> List[ColumnDoc]
```

Функция «all columns». Что делает: формирует список из `self.tables`. Возвращает список. Структура: строк: 2.

#### `all_measures()`

`@property` — *Сигнатура:*

```python
def all_measures(self) -> List[MeasureDoc]
```

Функция «all measures». Что делает: формирует список из `self.tables`. Возвращает список. Структура: строк: 2.

#### `parameters()`

`@property` — *Сигнатура:*

```python
def parameters(self) -> List[ExpressionDoc]
```

Функция «parameters». Что делает: формирует список из `self.expressions`. Возвращает список. Структура: строк: 2.

#### `power_queries()`

`@property` — *Сигнатура:*

```python
def power_queries(self) -> List[ExpressionDoc]
```

Функция «power queries». Что делает: формирует список из `self.expressions`. Возвращает список. Структура: строк: 2.

## Класс `VisualFieldDoc`

*Декораторы:* `@dataclass`

Поле визуала в конкретной роли.

### Методы

#### `is_level()`

`@property` — *Сигнатура:*

```python
def is_level(self) -> bool
```

Функция «is level»: проверяет. Возвращает `bool`. Структура: строк: 2.

## Класс `VisualFilterDoc`

*Декораторы:* `@dataclass`

Действующий фильтр отчёта, листа или визуала.

``scope`` — где задан фильтр (``Отчёт``, ``Лист``, ``Визуал``), чтобы
правило не приписывалось чужому элементу. Фильтры «все значения»
(срез без выбора) сюда не попадают: они ничего не ограничивают.

### Методы

#### `field_ref()`

`@property` — *Сигнатура:*

```python
def field_ref(self) -> str
```

Функция «field ref». Возвращает `str`. Структура: строк: 3.

## Класс `VisualDoc`

*Декораторы:* `@dataclass`

Визуальный элемент листа отчёта.

### Методы

#### `placement()`

`@property` — *Сигнатура:*

```python
def placement(self) -> str
```

Функция «placement». Возвращает `str`. Структура: строк: 3.

#### `roles()`

`@property` — *Сигнатура:*

```python
def roles(self) -> List[str]
```

Функция «roles». Возвращает `List[str]`. Структура: ветвлений: 1, циклов: 1, строк: 6.

#### `fields_of()`

*Сигнатура:*

```python
def fields_of(self, role: str) -> List[VisualFieldDoc]
```

Функция «fields of». Что делает: формирует список из `self.fields`. Принимает: `role`. Возвращает список. Структура: строк: 2.

## Класс `BookmarkDoc`

*Декораторы:* `@dataclass`

Закладка отчёта (``Layout.config.bookmarks``).

### Методы

#### `leaf_bookmarks()`

`@property` — *Сигнатура:*

```python
def leaf_bookmarks(self) -> List['BookmarkDoc']
```

Закладки-состояния: у группы — все потомки, у обычной — она сама.

## Класс `PageDoc`

*Декораторы:* `@dataclass`

Лист отчёта.

### Методы

#### `bookmark_controls()`

`@property` — *Сигнатура:*

```python
def bookmark_controls(self) -> List['BookmarkDoc']
```

Что показывать переключателем на макете: группы и одиночные закладки.

Дочерние закладки группы на макете не дублируются: группа сама
переключает свои состояния.

#### `visual_by_id()`

*Сигнатура:*

```python
def visual_by_id(self, visual_id: str) -> Optional['VisualDoc']
```

Функция «visual by id». Принимает: `visual_id`. Возвращает `Optional['VisualDoc']`. Вызывается из: `absolute_geometry`. Структура: ветвлений: 1, циклов: 1, строк: 5.

#### `children_of()`

*Сигнатура:*

```python
def children_of(self, visual_id: str) -> List['VisualDoc']
```

Функция «children of». Что делает: формирует список из `self.visuals`. Принимает: `visual_id`. Возвращает список. Вызывается из: `_group_descendants`, `build_grid`, `build_sections`, `page_boxes`, `render_html`. Структура: строк: 3.

#### `absolute_geometry()`

*Сигнатура:*

```python
def absolute_geometry(self, visual: 'VisualDoc') -> Tuple[float, float]
```

Координаты элемента на листе с учётом вложенности в группы.

В Layout дочерние контейнеры хранят координаты относительно группы,
поэтому без суммирования карточки «Доход» вставали в левый верхний
угол листа.

#### `name()`

`@property` — *Сигнатура:*

```python
def name(self) -> str
```

Функция «name». Возвращает `str`. Структура: строк: 2.

#### `size()`

`@property` — *Сигнатура:*

```python
def size(self) -> str
```

Функция «size». Возвращает `str`. Вызывается из: `_paint_page_background`. Структура: ветвлений: 2, строк: 4.

#### `visibility()`

`@property` — *Сигнатура:*

```python
def visibility(self) -> str
```

Функция «visibility». Возвращает `str`. Структура: ветвлений: 1, строк: 2.

## Класс `ConditionalFormatDoc`

*Декораторы:* `@dataclass`

Условное форматирование визуала.

## Класс `ReportDoc`

*Декораторы:* `@dataclass`

Слой отчёта (есть только у .pbit).

### Методы

#### `visuals()`

`@property` — *Сигнатура:*

```python
def visuals(self) -> List[VisualDoc]
```

Функция «visuals». Что делает: формирует список из `self.pages`. Возвращает список. Структура: строк: 2.

#### `page()`

*Сигнатура:*

```python
def page(self, name: str) -> Optional[PageDoc]
```

Функция «page». Принимает: `name`. Возвращает `Optional[PageDoc]`. Вызывается из: `show_page`. Структура: ветвлений: 1, циклов: 1, строк: 5.

## Класс `AnalysisResult`

*Декораторы:* `@dataclass`

Всё, что нужно экспортёрам: модель, отчёт, lineage, предупреждения.

### Методы

#### `__post_init__()`

*Сигнатура:*

```python
def __post_init__(self) -> None
```

Вспомогательная функция «post init». Возвращает `None`. Структура: ветвлений: 1, строк: 3.

#### `file_name()`

`@property` — *Сигнатура:*

```python
def file_name(self) -> str
```

Функция «file name». Возвращает `str`. Структура: строк: 4.

#### `stem()`

`@property` — *Сигнатура:*

```python
def stem(self) -> str
```

Функция «stem». Возвращает `str`. Структура: строк: 5.

#### `title()`

`@property` — *Сигнатура:*

```python
def title(self) -> str
```

Функция «title». Возвращает `str`. Вызывается из: `direction_label`. Структура: строк: 2.

#### `counters()`

*Сигнатура:*

```python
def counters(self) -> Dict[str, int]
```

Функция «counters». Возвращает `Dict[str, int]`. Вызывается из: `_on_finished`, `build_markdown`, `refresh`, `statistics_rows`, `test_counters`. Структура: строк: 14.

#### `statistics_rows()`

*Сигнатура:*

```python
def statistics_rows(self) -> List[tuple]
```

Пара «параметр — значение» для раздела «Статистика».

## `iter_columns()`

*Сигнатура:*

```python
def iter_columns(tables: Iterable[TableDoc]) -> Iterable[ColumnDoc]
```

Плоский перебор столбцов по таблицам.

## `iter_measures()`

*Сигнатура:*

```python
def iter_measures(tables: Iterable[TableDoc]) -> Iterable[MeasureDoc]
```

Плоский перебор мер по таблицам.

## `_anchor_slug()`

*Сигнатура:*

```python
def _anchor_slug(value: Any) -> str
```

Безопасная часть якоря: буквы, цифры, «-» и «_».

## `translit()`

*Сигнатура:*

```python
def translit(value: Any) -> str
```

Латиница из русского текста — для стабильных якорей и имён.

## `section_anchor()`

*Сигнатура:*

```python
def section_anchor(name: str) -> str
```

Стабильный якорь раздела: не зависит от порядка разделов в документе.

## `page_anchor()`

*Сигнатура:*

```python
def page_anchor(page: 'PageDoc') -> str
```

Якорь листа отчёта.

## `stable_id()`

*Сигнатура:*

```python
def stable_id(kind: str, *parts: Any) -> str
```

Стабильный ID объекта: короткий хеш от его типа и пути.

Позиционные номера (``s1``, ``A101``, ``M1``) сдвигались при вставке
объекта, и ссылки между версиями рвались. Хеш от типа и имени/пути
не зависит от порядка объектов в модели.

## `visual_anchor()`

*Сигнатура:*

```python
def visual_anchor(page: 'PageDoc', visual: 'VisualDoc', index: int=1) -> str
```

Якорь визуала: заголовок его группы в разделе «Визуальные элементы».

В ``Report/Layout`` поле ``id`` контейнера часто пустое, поэтому номер
визуала на листе входит в якорь — иначе все визуалы листа совпали бы.

## `grid_anchor()`

*Сигнатура:*

```python
def grid_anchor(page: 'PageDoc', visual: 'VisualDoc', index: int=1) -> str
```

Якорь визуала в структурной сетке листа («Структура»).

## `is_service_table_name()`

*Сигнатура:*

```python
def is_service_table_name(name: str) -> bool
```

Служебная автотаблица дат: ссылки на её поля не строятся.

## `mockup_box_id()`

*Сигнатура:*

```python
def mockup_box_id(visual: 'VisualDoc') -> str
```

ID блока визуала на позиционном макете листа.

Лист входит в id: Power BI повторяет ``visual_id`` при копировании
страниц, и без префикса в HTML получались одинаковые якоря.

## `mockup_page_anchor()`

*Сигнатура:*

```python
def mockup_page_anchor(page: 'PageDoc') -> str
```

Якорь раздела «Макет листа: …» в HTML.

## `field_anchor()`

*Сигнатура:*

```python
def field_anchor(field_id: Any) -> str
```

Якорь строки столбца/меры по ID поля.

Из ``Report/Layout`` приходят и служебные значения (``field``), для них
ссылки нет: иначе в документе появляется битый переход.

## Кто использует

- [`core.analyzer`](analyzer.md)
- [`core.audit`](audit.md)
- [`core.diagram`](diagram.md)
- [`core.diff`](diff.md)
- [`core.diff_map`](diff_map.md)
- [`core.document`](document.md)
- [`core.export_excel`](export_excel.md)
- [`core.export_html`](export_html.md)
- [`core.export_markdown`](export_markdown.md)
- [`core.html_diff`](html_diff.md)
- [`core.impact`](impact.md)
- [`core.leaks`](leaks.md)
- [`core.lineage`](lineage.md)
- [`core.mockup_grid`](mockup_grid.md)
- [`core.mockup_positional`](mockup_positional.md)
- [`core.pbit_model`](pbit_model.md)
- [`core.pbit_report`](pbit_report.md)
- [`core.pbix_reader`](pbix_reader.md)
- [`core.severity`](severity.md)
- [`core.snapshot`](snapshot.md)
- [`gui.context`](../gui/context.md)
- [`gui.views.diff`](../gui/views/diff.md)
- [`gui.views.docs`](../gui/views/docs.md)
- [`tests.test_analyzer`](../tests/test_analyzer.md)
- [`tests.test_bookmarks`](../tests/test_bookmarks.md)
- [`tests.test_diff`](../tests/test_diff.md)
- [`tests.test_exports`](../tests/test_exports.md)
- [`tests.test_lineage`](../tests/test_lineage.md)
- [`tests.test_release`](../tests/test_release.md)
- [`tests.test_sections`](../tests/test_sections.md)
- [`tools.preview_mockup_icons`](../tools/preview_mockup_icons.md)
