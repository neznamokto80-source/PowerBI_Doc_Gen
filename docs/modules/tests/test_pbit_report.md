# `tests/test_pbit_report.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_pbit_report`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Стандартная библиотека:**

- `import json`

**Модули проекта:**

- from [`core.pbit_report`](../core/pbit_report.md) import _ast_text, parse_report, visual_title
- from [`tests.conftest`](conftest.md) import layout

## `_solid()`

*Сигнатура:*

```python
def _solid(value: str) -> dict
```

Вспомогательная функция «solid». Принимает: `value`. Возвращает `dict`. Вызывается из: `test_layout_style_text_and_theme`. Структура: строк: 2.

## `_literal()`

*Сигнатура:*

```python
def _literal(value: str) -> dict
```

Вспомогательная функция «literal». Принимает: `value`. Возвращает `dict`. Вызывается из: `test_layout_style_text_and_theme`. Структура: строк: 2.

## `test_layout_style_text_and_theme()`

*Сигнатура:*

```python
def test_layout_style_text_and_theme()
```

Цвета, прозрачность, рамка и текст контейнера читаются из Layout.

## `test_pages_and_sizes()`

*Сигнатура:*

```python
def test_pages_and_sizes()
```

Тест-функция: проверяет сценарий «pages and sizes». Ничего не возвращает. Вызывает: `parse_report`, `layout`. Структура: строк: 10.

## `test_dynamic_title_from_measure_and_column()`

*Сигнатура:*

```python
def test_dynamic_title_from_measure_and_column()
```

Динамический заголовок: «[Название]» и «таблица[Поле]» вместо пустой строки.

## `test_visual_type_title_and_placement()`

*Сигнатура:*

```python
def test_visual_type_title_and_placement()
```

Тест-функция: проверяет сценарий «visual type title and placement». Ничего не возвращает. Вызывает: `parse_report`, `layout`. Структура: строк: 6.

## `test_query_metadata_restores_real_field_name()`

*Сигнатура:*

```python
def test_query_metadata_restores_real_field_name()
```

Имя из queryMetadata важнее queryRef: «700.1 …», а не «1 …».

## `test_shape_measure_text_and_fill_are_fields()`

*Сигнатура:*

```python
def test_shape_measure_text_and_fill_are_fields()
```

Текст и заливка фигуры задаются мерами — это использование поля.

## `test_shape_with_measures_keeps_fields_in_report()`

*Сигнатура:*

```python
def test_shape_with_measures_keeps_fields_in_report()
```

Поля фигуры доходят до ``VisualDoc.fields`` при разборе листа.

## `test_format_filters_and_conditional_do_not_add_fields()`

*Сигнатура:*

```python
def test_format_filters_and_conditional_do_not_add_fields()
```

Фильтры срезов и УФ разбираются отдельно и полей не добавляют.

## `test_visual_fields_roles()`

*Сигнатура:*

```python
def test_visual_fields_roles()
```

Тест-функция: проверяет сценарий «visual fields roles». Ничего не возвращает. Вызывает: `parse_report`, `layout`. Структура: строк: 6.

## `test_filters_summary()`

*Сигнатура:*

```python
def test_filters_summary()
```

Тест-функция: проверяет сценарий «filters summary». Ничего не возвращает. Вызывает: `parse_report`, `layout`. Структура: строк: 10.

## `test_slicer_without_condition_is_not_a_filter()`

*Сигнатура:*

```python
def test_slicer_without_condition_is_not_a_filter()
```

Срез «все значения» (без ``filter.Where``) — не фильтр.

## `test_conditional_formatting()`

*Сигнатура:*

```python
def test_conditional_formatting()
```

Тест-функция: проверяет сценарий «conditional formatting». Ничего не возвращает. Вызывает: `parse_report`, `layout`. Структура: строк: 9.

## `test_conditional_current_layout_shape()`

*Сигнатура:*

```python
def test_conditional_current_layout_shape()
```

Актуальный Layout: правило в Condition, цвет в Value.

## `_query()`

*Сигнатура:*

```python
def _query(select, from_items=None, where=None)
```

Вспомогательная функция «query». Принимает: `select`, `from_items`, `where`. Возвращает вычисленное значение. Вызывается из: `test_aggregation_is_resolved_to_column`, `test_hierarchy_level_uses_alias_table`. Структура: ветвлений: 1, строк: 7.

## `test_hierarchy_level_uses_alias_table()`

*Сигнатура:*

```python
def test_hierarchy_level_uses_alias_table()
```

Уровень иерархии: таблица из From, имя — «Иерархия → Уровень».

## `test_aggregation_is_resolved_to_column()`

*Сигнатура:*

```python
def test_aggregation_is_resolved_to_column()
```

Sum(Таблица[Поле]) из Select: таблица, поле и вид агрегата.

## `test_field_parameter_role_is_kept()`

*Сигнатура:*

```python
def test_field_parameter_role_is_kept()
```

Поле-параметр роли: Y → Параметр[Параметр].

## `test_slicer_filter_from_data_transforms()`

*Сигнатура:*

```python
def test_slicer_filter_from_data_transforms()
```

Выбор среза — из dataTransforms, а не из пустого filters контейнера.

## `test_visual_display_name_from_column_properties()`

*Сигнатура:*

```python
def test_visual_display_name_from_column_properties()
```

Подпись поля в визуале — из columnProperties.displayName.

## `test_empty_layout()`

*Сигнатура:*

```python
def test_empty_layout()
```

Тест-функция: проверяет сценарий «empty layout». Ничего не возвращает. Вызывает: `parse_report`. Структура: строк: 4.

## `test_ast_text_operators()`

*Сигнатура:*

```python
def test_ast_text_operators()
```

Тест-функция: проверяет сценарий «ast text operators». Ничего не возвращает. Вызывает: `_ast_text`. Структура: строк: 4.

## `test_hidden_slider_filter_stays_on_visual()`

*Сигнатура:*

```python
def test_hidden_slider_filter_stays_on_visual()
```

Фильтр скрытого срезa-ползунка — фильтр визуала, а не фильтр листа.

## `test_conditional_format_marked_on_visual()`

*Сигнатура:*

```python
def test_conditional_format_marked_on_visual()
```

Правило УФ видно и в строке визуала, а не только отдельным разделом.

## Кто использует

Модуль не импортируется другими модулями проекта.
