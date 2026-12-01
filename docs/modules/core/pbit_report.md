# `core/pbit_report.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.pbit_report`

**Назначение:** Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``.

## Описание

Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``.

Layout содержит листы (``sections``), визуальные контейнеры с координатами и
конфигурацией (JSON-строка) и фильтры (тоже JSON-строка). Из конфигурации
достаются тип визуала, заголовок, роли полей и правила условного форматирования.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `from typing import Any, Dict, Iterable, List, Tuple`

**Модули проекта:**

- from [`core.schema`](schema.md) import ConditionalFormatDoc, PageDoc, ReportDoc, VisualDoc, VisualFieldDoc, VisualFilterDoc, stable_id

## Константы

| Имя | Значение |
| --- | --- |
| `COMPARISON_SYMBOLS` | `{0: '=', 1: '>', 2: '>=', 3: '<', 4: '<=', 5: '<>'}` |
| `PROPERTY_LABELS` | `{'backColor': 'Значение (фон)', 'fontColor': 'Значение (шрифт)', 'fill': 'Значен` |
| `OBJECT_ROLES` | `{'text': 'Текст', 'fill': 'Заливка', 'outline': 'Контур', 'shape': 'Фигура', 'ro` |
| `FORMAT_SKIP_KEYS` | `('filter', 'selfFilter', 'Where', 'From', 'Conditional', 'selector')` |
| `SPECIFIC_PROPERTIES` | `{'backColor', 'fontColor', 'dataBars', 'icon'}` |

## `_json_obj()`

*Сигнатура:*

```python
def _json_obj(value: Any) -> Dict[str, Any]
```

JSON-строка (или уже объект) в словарь.

## `_json_any()`

*Сигнатура:*

```python
def _json_any(value: Any) -> Any
```

Вспомогательная функция «json any». Принимает: `value`. Возвращает `Any`. Вызывается из: `_filter_items`. Структура: ветвлений: 2, строк: 9.

## `_number()`

*Сигнатура:*

```python
def _number(value: Any, default: float=0.0) -> float
```

Вспомогательная функция «number». Принимает: `value`, `default`. Возвращает `float`. Вызывается из: `_fill_storage`, `_read_page`, `_read_storage`, `_read_visual`, `_read_visual_field`. Структура: строк: 5.

## `_string()`

*Сигнатура:*

```python
def _string(value: Any) -> str
```

Вспомогательная функция «string». Принимает: `value`. Возвращает `str`. Вызывается из: `_ast_text`, `_dynamic_fields`, `_expr_fields`, `_find_column_refs`, `_literal_text`. Структура: ветвлений: 1, строк: 2.

## `_unquote()`

*Сигнатура:*

```python
def _unquote(text: Any) -> str
```

Снять кавычки JSON-литерала (``"Заголовок"`` → ``Заголовок``).

## `_split_query_ref()`

*Сигнатура:*

```python
def _split_query_ref(query_ref: str) -> Tuple[str, str, str]
```

``measure: 'Таблица'.Мера`` → (тип, таблица, поле).

В Layout меры помечаются ведущим ``!`` (``Продажи.!Итог``), а имена могут
содержать точки; окончательное разрешение делает анализатор по списку
таблиц модели.

## `visual_title()`

*Сигнатура:*

```python
def visual_title(config: Dict[str, Any]) -> str
```

Заголовок визуала из ``vcObjects.title``.

## `_title_text()`

*Сигнатура:*

```python
def _title_text(node: Any) -> str
```

Текст заголовка: литерал или выражение динамического заголовка.

Динамический заголовок Power BI хранит выражением: например, для листа
с подписью «[Название]» в Layout лежит ``Measure.Property = "Название"``,
а для столбца — ``Column`` с таблицей. Готовой строки в файле нет,
поэтому подписью становится читаемая ссылка «[Название]» или
«параметр[Параметр]» — иначе визуал выглядит безымянным.

## `_semantic_select()`

*Сигнатура:*

```python
def _semantic_select(query: Any) -> List[Dict[str, Any]]
```

``Select`` из JSON-строки ``query`` контейнера визуала.

## `_query_metadata()`

*Сигнатура:*

```python
def _query_metadata(single: Dict[str, Any], query: Any=None) -> Dict[str, str]
```

Точные имена полей из ``queryMetadata``: queryRef → имя в модели.

В Layout ``queryRef`` бывает искажён: у меры «700.1 точка безубыточности»
он записан как ``! Меры SQL.100.1 точка безубыточности``, и разбор по
точке даёт несуществующее «1 точка безубыточности». Настоящее имя лежит
в ``queryMetadata.Select[].Measure.Property`` (или ``Column.Property``).

## `_parse_fields()`

*Сигнатура:*

```python
def _parse_fields(config: Dict[str, Any], query: Any=None) -> List[VisualFieldDoc]
```

Вспомогательная функция «parse fields»: разбирает. Что делает: создаёт `VisualFieldDoc`. Принимает: `config`, `query`. Возвращает `List[VisualFieldDoc]`. Вызывает: `_query_metadata`, `_string`, `_split_query_ref`. Вызывается из: `parse_report`, `test_query_metadata_restores_real_field_name`. Структура: ветвлений: 5, циклов: 2, строк: 34.

## `_expr_fields()`

*Сигнатура:*

```python
def _expr_fields(node: Any, role: str, out: List[VisualFieldDoc], depth: int=0, skip: Tuple[str, ...]=()) -> None
```

Ссылки на меры и столбцы внутри выражения оформления.

Динамический заголовок, подзаголовок, текст и подписи фигуры — тоже
использование поля: без этих ссылок меры вида «! Update» или мера в
тексте фигуры (``objects.text``) попадали в «Неиспользуемые».

``skip`` — ветки, которые разбираются отдельно (фильтры и условное
форматирование).

## `_dynamic_fields()`

*Сигнатура:*

```python
def _dynamic_fields(config: Dict[str, Any]) -> List[VisualFieldDoc]
```

Поля из оформления визуала: заголовки, текст, заливка и подписи.

Обходятся все объекты ``vcObjects`` и ``objects``: только так находятся
меры, задающие текст и заливку фигуры (``objects.text``,
``objects.fill``) — без этого они попадали в «Неиспользуемые».

## `_merge_fields()`

*Сигнатура:*

```python
def _merge_fields(fields: List[VisualFieldDoc], extra: Iterable[VisualFieldDoc]) -> List[VisualFieldDoc]
```

Добавить динамические поля, не повторяя уже выведенные строки.

## `_find_column_refs()`

*Сигнатура:*

```python
def _find_column_refs(node: Any, out: List[Tuple[str, str]]) -> None
```

Собрать ссылки ``(сущность, свойство)`` из AST фильтра.

## `_find_literals()`

*Сигнатура:*

```python
def _find_literals(node: Any, out: List[str]) -> None
```

Собрать значения литералов фильтра.

## `_has_key()`

*Сигнатура:*

```python
def _has_key(node: Any, name: str) -> bool
```

Вспомогательная функция «has key»: проверяет. Принимает: `node`, `name`. Возвращает `bool`. Вызывает: `_has_key`. Вызывается из: `_filter_where`, `_summarize_filter`. Структура: ветвлений: 2, строк: 6.

## `_summarize_filter()`

*Сигнатура:*

```python
def _summarize_filter(data: Any, entity: str, prop: str) -> str
```

Короткое правило фильтра: ``use_in_dds IN (1)``.

## `_filter_items()`

*Сигнатура:*

```python
def _filter_items(raw: Any) -> List[Dict[str, Any]]
```

Элементы списка фильтров: ``filters`` хранится JSON-строкой.

## `_filter_where()`

*Сигнатура:*

```python
def _filter_where(item: Dict[str, Any]) -> Any
```

Условие фильтра (``Where``) или ``None`` для «все значения».

У среза без выбора в ``filters`` лежит только ссылка на поле
(``expression``/``type``), без ``filter.Where``: такой срез ничего не
ограничивает и фильтром не считается.

## `_parse_filters()`

*Сигнатура:*

```python
def _parse_filters(raw: Any, scope: str='') -> List[VisualFilterDoc]
```

Действующие фильтры с областью видимости.

Фильтр без условия (срез в состоянии «все значения») пропускается:
иначе в документе появлялись строки вида «Фильтр · Date · 4000»,
где 4000 — слой визуала, а не значение фильтра.

## `_collect_conditionals()`

*Сигнатура:*

```python
def _collect_conditionals(node: Any, path: Tuple[str, ...], out: List[Tuple[Tuple[str, ...], Dict[str, Any]]]) -> None
```

Вспомогательная функция «collect conditionals»: собирает. Принимает: `node`, `path`, `out`. Возвращает `None`. Вызывает: `_collect_conditionals`. Вызывается из: `_parse_conditional_formats`. Структура: ветвлений: 3, циклов: 2, строк: 11.

## `_literal_text()`

*Сигнатура:*

```python
def _literal_text(value: Any) -> str
```

Текст литерала: строка без кавычек, число как есть.

## `_ast_text()`

*Сигнатура:*

```python
def _ast_text(node: Any) -> str
```

Читаемый текст условия из AST Power BI (для раздела УФ).

## `_condition_cases()`

*Сигнатура:*

```python
def _condition_cases(conditional: Dict[str, Any]) -> List[Tuple[str, str]]
```

Пары (правило, цвет) по каждому случаю ``Conditional``.

В актуальном Layout правило лежит в ``Condition``, а цвет — в ``Value``;
в старых файлах пара была в ``Value``/``Color``. Поддержаны оба вида.

## `element_label()`

*Сигнатура:*

```python
def element_label(path: Iterable[str]) -> str
```

Подпись элемента оформления по пути ключей.

Сначала ищутся конкретные свойства (фон/шрифт), потому что у цвета путь
заканчивается общим ключом ``color``.

## `_parse_conditional_formats()`

*Сигнатура:*

```python
def _parse_conditional_formats(page: PageDoc, visual: VisualDoc, config: Dict[str, Any]) -> List[ConditionalFormatDoc]
```

Вспомогательная функция «parse conditional formats»: разбирает. Что делает: создаёт `ConditionalFormatDoc`. Принимает: `page`, `visual`, `config`. Возвращает `List[ConditionalFormatDoc]`. Вызывает: `_collect_conditionals`, `_condition_cases`, `element_label`. Вызывается из: `parse_report`. Структура: ветвлений: 2, циклов: 2, строк: 23.

## `_page_hidden()`

*Сигнатура:*

```python
def _page_hidden(config: Dict[str, Any]) -> bool
```

Вспомогательная функция «page hidden». Принимает: `config`. Возвращает `bool`. Вызывает: `_string`. Вызывается из: `parse_report`. Структура: строк: 3.

## `_truthy()`

*Сигнатура:*

```python
def _truthy(value: Any) -> bool
```

Вспомогательная функция «truthy». Принимает: `value`. Возвращает `bool`. Вызывает: `_string`. Вызывается из: `_expression_is_parameter`, `_parse_columns`, `_parse_measures`, `_parse_relationships`, `parse_model`. Структура: ветвлений: 2, строк: 6.

## `_parse_sort()`

*Сигнатура:*

```python
def _parse_sort(config: Dict[str, Any], single: Any) -> Tuple[str, bool]
```

Сортировка визуала: ``sortDefinition.sort[0]`` → (поле, по убыванию).

## `parse_report()`

*Сигнатура:*

```python
def parse_report(layout: Dict[str, Any]) -> ReportDoc
```

Разобрать ``Report/Layout`` в :class:`ReportDoc`.

## Кто использует

- [`tests.test_pbit_report`](../tests/test_pbit_report.md)
