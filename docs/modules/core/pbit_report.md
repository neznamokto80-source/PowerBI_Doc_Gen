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

- from [`core.schema`](schema.md) import BookmarkDoc, ConditionalFormatDoc, PageDoc, ReportDoc, VisualDoc, VisualFieldDoc, VisualFilterDoc, stable_id

## Константы

| Имя | Значение |
| --- | --- |
| `COMPARISON_SYMBOLS` | `{0: '=', 1: '>', 2: '>=', 3: '<', 4: '<=', 5: '<>'}` |
| `PROPERTY_LABELS` | `{'backColor': 'Значение (фон)', 'fontColor': 'Значение (шрифт)', 'fill': 'Значен` |
| `OBJECT_ROLES` | `{'text': 'Текст', 'fill': 'Заливка', 'outline': 'Контур', 'shape': 'Фигура', 'ro` |
| `FORMAT_SKIP_KEYS` | `('filter', 'selfFilter', 'Where', 'From', 'Conditional', 'selector')` |
| `AGGREGATION_NAMES` | `{0: 'Sum', 1: 'Average', 2: 'Count', 3: 'Min', 4: 'Max', 5: 'CountNonNull', 6: '` |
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

Вспомогательная функция «number». Принимает: `value`, `default`. Возвращает `float`. Вызывается из: `_color_prop`, `_fill_storage`, `_read_page`, `_read_storage`, `_read_visual`. Структура: строк: 5.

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

## `_semantic_query()`

*Сигнатура:*

```python
def _semantic_query(query: Any) -> Dict[str, Any]
```

Внутренний ``Query`` команды ``SemanticQueryDataShapeCommand``.

## `_query_aliases()`

*Сигнатура:*

```python
def _query_aliases(query: Any) -> Dict[str, str]
```

Алиасы ``From`` запроса: ``"c"`` → ``"calendar"``.

## `_source_entity()`

*Сигнатура:*

```python
def _source_entity(node: Any, aliases: Dict[str, str]) -> str
```

Имя таблицы из первого ``SourceRef`` внутри узла AST.

## `_select_details()`

*Сигнатура:*

```python
def _select_details(query: Any) -> Dict[str, Dict[str, str]]
```

Разбор ``Select`` запроса: queryRef → таблица, поле, уровень, агрегат.

Именно из ``Select`` видно, что поле — уровень иерархии
(``calendar.Date.…Год`` → ``calendar``, «Иерархия дат», «Год»), а не
столбец таблицы с длинным GUID-именем.

## `_parse_display_names()`

*Сигнатура:*

```python
def _parse_display_names(single: Dict[str, Any]) -> Dict[str, str]
```

Подписи полей в визуале: ``columnProperties[].displayName``.

## `_parse_field_parameters()`

*Сигнатура:*

```python
def _parse_field_parameters(single: Dict[str, Any]) -> Dict[str, str]
```

Поле-параметры роли: какая именно роль подменяется параметром.

В визуале с полем-параметром в проекции стоит конкретное поле, а
``queryFieldParametersByRole`` показывает, что на самом деле роль
занимает параметр («Y → Параметр[Параметр]»).

## `_attach_parameters()`

*Сигнатура:*

```python
def _attach_parameters(fields: List[VisualFieldDoc], parameters: Dict[str, str]) -> None
```

Пометить поля ролей, которые занимает поле-параметр.

В проекции стоит конкретное поле (мера, выбранная в параметре), а
``queryFieldParametersByRole`` показывает сам параметр. Без пометки в
структуре была видна только мера, и роль выглядела обычной.

## `_parse_expansion()`

*Сигнатура:*

```python
def _parse_expansion(single: Dict[str, Any]) -> List[str]
```

Раскрытые и свёрнутые уровни матрицы (``expansionStates``).

## `_parse_fields()`

*Сигнатура:*

```python
def _parse_fields(config: Dict[str, Any], query: Any=None) -> List[VisualFieldDoc]
```

Вспомогательная функция «parse fields»: разбирает. Что делает: создаёт `VisualFieldDoc`. Принимает: `config`, `query`. Возвращает `List[VisualFieldDoc]`. Вызывает: `_query_metadata`, `_select_details`, `_parse_display_names`, `_string`, `_split_query_ref`. Вызывается из: `parse_report`, `test_aggregation_is_resolved_to_column`, `test_hierarchy_level_uses_alias_table`, `test_query_metadata_restores_real_field_name`, `test_visual_display_name_from_column_properties`. Структура: ветвлений: 10, циклов: 2, строк: 58.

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
def _find_column_refs(node: Any, out: List[Tuple[str, str]], aliases: Dict[str, str]=None) -> None
```

Собрать ссылки ``(сущность, свойство)`` из AST фильтра.

В ``query.Where`` таблица указана алиасом (``"c"``), поэтому им переводится
в имя по ``From`` запроса (``"calendar"``).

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

## `_filters_from_where()`

*Сигнатура:*

```python
def _filters_from_where(where: Any, aliases: Dict[str, str], scope: str='Визуал') -> List[VisualFilterDoc]
```

Фильтры из семантического запроса (``Query.Where``).

В большинстве файлов выбор среза хранится не в ``filters`` контейнера,
а в запросе визуала: без этого раздел «Фильтры» показывал ноль, хотя
срезы ограничивают данные.

## `_query_filters()`

*Сигнатура:*

```python
def _query_filters(raw_query: Any, scope: str='Визуал') -> List[VisualFilterDoc]
```

Фильтры из ``query.Where`` визуального контейнера.

## `_transform_filters()`

*Сигнатура:*

```python
def _transform_filters(container: Dict[str, Any], scope: str='Визуал') -> List[VisualFilterDoc]
```

Фильтры из ``dataTransforms`` (выбор среза, диапазон дат).

## `_slicer_object_filters()`

*Сигнатура:*

```python
def _slicer_object_filters(single: Dict[str, Any]) -> List[VisualFilterDoc]
```

Фильтр среза, записанный в его оформлении (``objects.general``).

У скрытого срезa-ползунка нет выбора в ``dataTransforms``: условие лежит
в ``objects.general[].properties.filter.filter.Where``. Без разбора этого
места фильтр скрытого срезa приписывался листу.

## `_transform_selection()`

*Сигнатура:*

```python
def _transform_selection(container: Dict[str, Any]) -> Tuple[str, List[str]]
```

Режим среза и его активные элементы из ``dataTransforms``.

``projectionActiveItems`` показывает, какая роль реально выбрана
в срезе (одно значение или диапазон), а ``mode`` — способ выбора.

## `_merge_filters()`

*Сигнатура:*

```python
def _merge_filters(*groups: Iterable[VisualFilterDoc]) -> List[VisualFilterDoc]
```

Склеить фильтры без повторов (одинаковые поле и условие).

## `_collect_conditionals()`

*Сигнатура:*

```python
def _collect_conditionals(node: Any, path: Tuple[str, ...], out: List[Tuple[Tuple[str, ...], Dict[str, Any], str]], metadata: str='') -> None
```

Вспомогательная функция «collect conditionals»: собирает. Принимает: `node`, `path`, `out`, `metadata`. Возвращает `None`. Вызывает: `_collect_conditionals`. Вызывается из: `_parse_conditional_formats`. Структура: ветвлений: 4, циклов: 2, строк: 19.

## `_literal_text()`

*Сигнатура:*

```python
def _literal_text(value: Any) -> str
```

Текст литерала: строка без кавычек, число как есть.

Числовые литералы DAX приходят из Layout с суффиксом типа (``0L``,
``0D``): в документе они читаются как обычные числа — ``Прибыль < 0``.
Даты (``datetime'2022-04-30T00:00:00'``) сокращаются до ``30.04.2022``.

## `_date_text()`

*Сигнатура:*

```python
def _date_text(text: str) -> str
```

ISO-дата из литерала Power BI: ``2022-04-30T00:00:00`` → ``30.04.2022``.

## `_number_text()`

*Сигнатура:*

```python
def _number_text(text: str) -> str
```

Убрать суффикс типа DAX у числового литерала: ``0L`` → ``0``.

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

## `_field_doc_ref()`

*Сигнатура:*

```python
def _field_doc_ref(item: VisualFieldDoc) -> str
```

Поле визуала в записи ``Таблица[Поле]``.

``queryRef`` в Layout бывает коротким (``Менеджер``): для документа
нужна полная ссылка, иначе неясно, из какой таблицы поле.

## `_visual_field_ref()`

*Сигнатура:*

```python
def _visual_field_ref(visual: VisualDoc) -> str
```

Первое поле визуала — только запасной вариант для УФ.

## `_metadata_ref()`

*Сигнатура:*

```python
def _metadata_ref(metadata: str) -> str
```

Поле из ``selector.metadata``: ``Sum(Продажи.Прибыль)`` →
``Продажи[Прибыль]``.

## `_condition_field_ref()`

*Сигнатура:*

```python
def _condition_field_ref(conditional: Dict[str, Any], visual: VisualDoc) -> str
```

Поле из AST условия правила: ``Measure``/``Column`` → ссылка.

В условии есть только ``Property`` (``Прибыль``), поэтому имя
сопоставляется с полями визуала и берётся их ``Таблица[Поле]``.

## `_parse_conditional_formats()`

*Сигнатура:*

```python
def _parse_conditional_formats(page: PageDoc, visual: VisualDoc, config: Dict[str, Any]) -> List[ConditionalFormatDoc]
```

Вспомогательная функция «parse conditional formats»: разбирает. Что делает: создаёт `ConditionalFormatDoc`. Принимает: `page`, `visual`, `config`. Возвращает `List[ConditionalFormatDoc]`. Вызывает: `_collect_conditionals`, `_visual_field_ref`, `_metadata_ref`, `_condition_field_ref`, `_condition_cases`, `element_label`. Вызывается из: `parse_report`. Структура: ветвлений: 1, циклов: 2, строк: 26.

## `_split_top()`

*Сигнатура:*

```python
def _split_top(text: str) -> List[str]
```

Разделить строку по запятым верхнего уровня.

Кавычки и вложенные вызовы (``NAMEOF('Measure'[Выручка])``) не
разрезаются: иначе строки таблицы-параметра распались бы на части.

## `_parameter_rows()`

*Сигнатура:*

```python
def _parameter_rows(expression: str) -> List[List[str]]
```

Строки вычисляемой таблицы-параметра: ``{(...), (...)}``.

## `_parameter_items()`

*Сигнатура:*

```python
def _parameter_items(model: Any, table: str, column: str) -> List[str]
```

Подписи значений параметра для плиток среза.

Таблица-параметр — вычисляемая таблица из кортежей
``("Выручка", NAMEOF('Measure'[Выручка]), 0, "Выручка")``: номер
элемента берётся из ``source_column`` столбца (``[Value4]`` → 4-й).

## `_slicer_style()`

*Сигнатура:*

```python
def _slicer_style(config: Dict[str, Any]) -> Dict[str, Any]
```

Режим, ориентация и диапазон дат среза из ``objects``.

## `_visual_hidden()`

*Сигнатура:*

```python
def _visual_hidden(config: Dict[str, Any], single: Any) -> bool
```

Визуал скрыт: ``isHidden`` или ``display.mode = hidden``.

Power BI хранит невидимые элементы (кнопки навигации и т. п.) в двух
видах: флагом ``isHidden`` и режимом отображения ``hidden``.

## `_slicer_hidden()`

*Сигнатура:*

```python
def _slicer_hidden(single: Any) -> bool
```

Срез без шапки и ползунка: на листе его не видно.

Power BI хранит такой фильтр-ползунок полноценным визуалом, но с
``header.show`` и ``slider.show`` в ``false``. Пользователь не видит его
в отчёте, а условие при этом действует — документ должен это сказать.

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

Вспомогательная функция «truthy». Принимает: `value`. Возвращает `bool`. Вызывает: `_string`. Вызывается из: `_bool_prop`, `_expression_is_parameter`, `_parse_bookmark_item`, `_parse_columns`, `_parse_measures`. Структура: ветвлений: 2, строк: 6.

## `_props_of()`

*Сигнатура:*

```python
def _props_of(block: Any, name: str) -> Dict[str, Any]
```

Свойства объекта оформления (``objects.title[0].properties``).

## `_expr_value()`

*Сигнатура:*

```python
def _expr_value(node: Any) -> Any
```

Литеральное значение свойства оформления.

## `_number_prop()`

*Сигнатура:*

```python
def _number_prop(node: Any, default: float=0.0) -> float
```

Вспомогательная функция «number prop». Принимает: `node`, `default`. Возвращает `float`. Вызывает: `_expr_value`, `_string`. Вызывается из: `_navigator_style`, `_slicer_style`, `_visual_style`. Структура: ветвлений: 1, строк: 9.

## `_bool_prop()`

*Сигнатура:*

```python
def _bool_prop(node: Any, default: bool=True) -> bool
```

Вспомогательная функция «bool prop». Принимает: `node`, `default`. Возвращает `bool`. Вызывает: `_expr_value`, `_truthy`. Вызывается из: `_navigator_style`, `_visual_style`. Структура: ветвлений: 1, строк: 3.

## `_color_prop()`

*Сигнатура:*

```python
def _color_prop(node: Any) -> Tuple[str, str]
```

Цвет свойства: ``(hex, токен темы)``.

Фон в Layout чаще задан ссылкой на цвет темы
(``ThemeDataColor {ColorId, Percent}``), а не литералом — без второго
значения реалистичный макет потерял бы цвета отчёта.

## `_runs_text()`

*Сигнатура:*

```python
def _runs_text(node: Any, depth: int=0) -> str
```

Текст абзацев текстового поля (``paragraphs`` → ``textRuns``).

## `_text_prop()`

*Сигнатура:*

```python
def _text_prop(properties: Dict[str, Any]) -> str
```

Текст из объекта оформления: строка или абзацы.

## `_text_align()`

*Сигнатура:*

```python
def _text_align(properties: Dict[str, Any]) -> str
```

Выравнивание текста из абзацев или самого объекта.

## `_text_run_size()`

*Сигнатура:*

```python
def _text_run_size(properties: Dict[str, Any]) -> float
```

Размер шрифта первого текстового прогона; ``24pt`` → 32px.

## `_style_containers()`

*Сигнатура:*

```python
def _style_containers(config: Dict[str, Any]) -> List[Dict[str, Any]]
```

Где искать объекты оформления: ``singleVisual`` и контейнер.

## `_style_props()`

*Сигнатура:*

```python
def _style_props(config: Dict[str, Any], name: str) -> Dict[str, Any]
```

Свойства объекта оформления из ``vcObjects`` (приоритет) или ``objects``.

## `_selector_props()`

*Сигнатура:*

```python
def _selector_props(config: Dict[str, Any], name: str, selector: str) -> Dict[str, Any]
```

Свойства объекта оформления для состояния ``default``/``selected``.

## `_navigator_group()`

*Сигнатура:*

```python
def _navigator_group(config: Dict[str, Any]) -> Tuple[str, str]
```

Группа и выбранная закладка навигатора из ``objects.bookmarks``.

## `_navigator_style()`

*Сигнатура:*

```python
def _navigator_style(config: Dict[str, Any]) -> Dict[str, Any]
```

Оформление кнопок навигатора закладок/страниц.

У навигатора цвета заданы не в первом элементе ``fill``/``text``, а в
селекторах ``default`` и ``selected``. Без их разбора кнопки теряли
фон и цвет текста, хотя в Power BI они настроены.

## `_data_colors()`

*Сигнатура:*

```python
def _data_colors(config: Dict[str, Any]) -> List[str]
```

Цвета точек данных из ``objects.dataPoint`` — палитра диаграммы.

## `_visual_style()`

*Сигнатура:*

```python
def _visual_style(config: Dict[str, Any]) -> Dict[str, Any]
```

Оформление контейнера для макета: фон, рамка, заголовок, текст.

## `_parse_sort()`

*Сигнатура:*

```python
def _parse_sort(config: Dict[str, Any], single: Any) -> Tuple[str, bool]
```

Сортировка визуала: ``sortDefinition.sort[0]`` → (поле, по убыванию).

## `_parse_appearance()`

*Сигнатура:*

```python
def _parse_appearance(layout: Dict[str, Any], report: ReportDoc) -> None
```

Тема, версия Layout и настройки отчёта из ``Layout.config``.

## `_filter_key()`

*Сигнатура:*

```python
def _filter_key(item: VisualFilterDoc) -> Tuple[str, str, str]
```

Ключ фильтра для сравнения: поле и условие без учёта регистра.

## `_promote_page_filters()`

*Сигнатура:*

```python
def _promote_page_filters(page: PageDoc) -> None
```

Фильтр, повторяющийся у двух и более визуалов, — фильтр листа.

Power BI вставляет выбор срезов в запрос каждого визуала, поэтому без
такого переноса «Фильтры» дублировали бы один и тот же срез на каждом
элементе. Уникальные для визуала условия остаются у него.

Скрытый срез (без шапки и ползунка) — исключение: он сам не виден на
листе, но его условие действует, поэтому фильтр остаётся у среза с
пометкой «скрытый срез», а не превращается в фильтр листа.

## `_bookmark_filters()`

*Сигнатура:*

```python
def _bookmark_filters(node: Any) -> int
```

Сколько фильтров хранит закладка в узле ``filters``.

## `_parse_bookmark_item()`

*Сигнатура:*

```python
def _parse_bookmark_item(item: Dict[str, Any], report: ReportDoc, pages: Dict[str, PageDoc], visuals: Dict[str, VisualDoc], page_visuals: Dict[str, Dict[str, VisualDoc]], parent: Any=None, depth: int=0) -> BookmarkDoc
```

Одна закладка или группа: состояние, дочерние закладки, агрегаты.

## `_parse_bookmarks()`

*Сигнатура:*

```python
def _parse_bookmarks(layout: Dict[str, Any], report: ReportDoc) -> None
```

Закладки отчёта: группы, их дочерние закладки, видимость и фильтры.

В legacy-Layout они лежат в ``Layout.config.bookmarks`` вложенным
списком: у группы есть ``children``, но нет собственного
``explorationState``. Поэтому обход рекурсивный, а группа хранит
объединённые изменения своих состояний.

## `_populate_navigators()`

*Сигнатура:*

```python
def _populate_navigators(report: ReportDoc) -> None
```

Подставить имена закладок/страниц в навигаторы после их разбора.

## `parse_report()`

*Сигнатура:*

```python
def parse_report(layout: Dict[str, Any], model: Any=None) -> ReportDoc
```

Разобрать ``Report/Layout`` в :class:`ReportDoc`.

## Вложенные функции

*Вложена в:* `_condition_field_ref`

### `walk()`

*Сигнатура:*

```python
def walk(node: Any) -> None
```

Функция «walk». Принимает: `node`. Возвращает `None`. Вызывает: `walk`. Вызывается из: `_block_rows`, `_body_actions`, `_condition_field_ref`, `_result_tables`, `collect_nested`. Структура: ветвлений: 3, циклов: 3, строк: 11.

## Кто использует

- [`tests.test_pbit_report`](../tests/test_pbit_report.md)
