# `tests/test_sections.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_sections`

**Назначение:** Разделы документа после объединения источников и связей.

## Описание

Разделы документа после объединения источников и связей.

Проверяется то, что видно в выгрузке: порядок разделов, справочник таблиц
внутри «Источников», тип и направление связи, ссылки листов и визуалов на
макет, нумерация блоков и правка рисков перед выгрузкой.

## Что использует

**Стандартная библиотека:**

- `import json`
- `from copy import deepcopy`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import analyze
- from [`core.document`](../core/document.md) import Link, build_document, build_sections, cell_text
- from [`core.export_html`](../core/export_html.md) import build_html
- from [`core.mockup_grid`](../core/mockup_grid.md) import build_grid
- from [`core.mockup_positional`](../core/mockup_positional.md) import page_boxes
- from [`core.schema`](../core/schema.md) import RelationshipDoc, mockup_box_id
- from [`tests.conftest`](conftest.md) import layout, model_schema, write_pbit

## `test_parameters_go_before_sources()`

*Сигнатура:*

```python
def test_parameters_go_before_sources(sample_result)
```

Тест-функция: проверяет сценарий «parameters go before sources». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_sections`. Структура: строк: 5.

## `test_relationship_type_and_direction_are_filled()`

*Сигнатура:*

```python
def test_relationship_type_and_direction_are_filled(sample_result)
```

«Связи»: откуда, куда, состояние, тип и направление — без пустот.

## `test_relationship_labels_default_when_missing()`

*Сигнатура:*

```python
def test_relationship_labels_default_when_missing()
```

Тест-функция: проверяет сценарий «relationship labels default when missing». Что делает: создаёт `RelationshipDoc`. Ничего не возвращает. Структура: строк: 11.

## `test_pages_link_to_mockup()`

*Сигнатура:*

```python
def test_pages_link_to_mockup(sample_result)
```

Тест-функция: проверяет сценарий «pages link to mockup». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_sections`, `build_html`. Структура: строк: 8.

## `test_pages_do_not_link_without_mockup()`

*Сигнатура:*

```python
def test_pages_do_not_link_without_mockup(sample_result)
```

Тест-функция: проверяет сценарий «pages do not link without mockup». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_sections`. Структура: строк: 4.

## `test_grid_numbering_and_link_to_positional()`

*Сигнатура:*

```python
def test_grid_numbering_and_link_to_positional(sample_result)
```

Структура: «Название (тип · №)» и переход на блок расположения.

## `test_positional_boxes_are_numbered_like_grid()`

*Сигнатура:*

```python
def test_positional_boxes_are_numbered_like_grid(sample_result)
```

Тест-функция: проверяет сценарий «positional boxes are numbered like grid». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `page_boxes`. Структура: строк: 5.

## `test_structure_replaces_visual_section()`

*Сигнатура:*

```python
def test_structure_replaces_visual_section(sample_result)
```

Раздел «Визуальные элементы» не дублирует сетку «Структура».

## `test_visual_caption_starts_with_name()`

*Сигнатура:*

```python
def test_visual_caption_starts_with_name()
```

В документе подпись — «Название (тип)», а не «тип (Название)».

## `test_grid_field_shows_table_and_field()`

*Сигнатура:*

```python
def test_grid_field_shows_table_and_field(sample_result)
```

Поле в структуре записано как в модели: ``Таблица[Поле]``.

## `test_parameter_field_in_y_is_shown()`

*Сигнатура:*

```python
def test_parameter_field_in_y_is_shown(tmp_path)
```

Поле-параметр в роли Y видно в структуре как «Параметр[Параметр]».

## `test_dax_number_suffix_removed()`

*Сигнатура:*

```python
def test_dax_number_suffix_removed(tmp_path)
```

Литерал DAX читается по-человечески: ``0L`` → ``0``.

## `test_tooltip_fields_are_shown()`

*Сигнатура:*

```python
def test_tooltip_fields_are_shown(tmp_path)
```

Поля роли Tooltips попадают в карточку визуала и в карточку макета.

## `test_measure_in_shape_text_is_used()`

*Сигнатура:*

```python
def test_measure_in_shape_text_is_used(tmp_path)
```

Мера, привязанная к тексту фигуры (Style → Text), не «неиспользуемая».

## `test_conditional_format_links_to_visual()`

*Сигнатура:*

```python
def test_conditional_format_links_to_visual(sample_result)
```

Поле УФ ведёт к визуалу, а примечание стоит у поля в структуре.

## `test_risks_override_from_gui()`

*Сигнатура:*

```python
def test_risks_override_from_gui(sample_result)
```

Отредактированный список рисков заменяет найденный автоматически.

## Кто использует

Модуль не импортируется другими модулями проекта.
