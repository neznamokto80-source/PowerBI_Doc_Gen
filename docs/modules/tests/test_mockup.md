# `tests/test_mockup.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_mockup`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Модули проекта:**

- from [`core.mockup_grid`](../core/mockup_grid.md) import KIND_ROW, KIND_ZONE, build_grid
- from [`core.mockup_positional`](../core/mockup_positional.md) import family_label, page_boxes, render_excel_blocks, render_html, visual_family

## `test_grid_starts_with_zone()`

*Сигнатура:*

```python
def test_grid_starts_with_zone(sample_result)
```

Тест-функция: проверяет сценарий «grid starts with zone». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_grid`. Структура: строк: 7.

## `test_grid_marks_filters()`

*Сигнатура:*

```python
def test_grid_marks_filters(sample_result)
```

Тест-функция: проверяет сценарий «grid marks filters». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_grid`. Структура: строк: 5.

## `test_grid_links_visual_and_field()`

*Сигнатура:*

```python
def test_grid_links_visual_and_field(sample_result)
```

Строка визуала ведёт к нему, поле — к мере или столбцу.

## `test_boxes_are_percentages()`

*Сигнатура:*

```python
def test_boxes_are_percentages(sample_result)
```

Тест-функция: проверяет сценарий «boxes are percentages». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `page_boxes`. Структура: строк: 9.

## `test_group_is_expanded_into_children()`

*Сигнатура:*

```python
def test_group_is_expanded_into_children()
```

Группа не рисуется; дети стоят по абсолютным координатам группы.

## `test_families()`

*Сигнатура:*

```python
def test_families()
```

Тест-функция: проверяет сценарий «families». Ничего не возвращает. Вызывает: `visual_family`, `family_label`. Структура: строк: 6.

## `test_mockup_uses_layout_style_and_content()`

*Сигнатура:*

```python
def test_mockup_uses_layout_style_and_content()
```

Фон, рамка и заголовок из Layout попадают в макет; диаграмма рисуется.

## `test_theme_color_resolves()`

*Сигнатура:*

```python
def test_theme_color_resolves()
```

Тест-функция: проверяет сценарий «theme color resolves». Ничего не возвращает. Вызывает: `theme_color`. Структура: строк: 6.

## `test_positional_html_and_excel()`

*Сигнатура:*

```python
def test_positional_html_and_excel(sample_result)
```

Тест-функция: проверяет сценарий «positional html and excel». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `render_html`, `render_excel_blocks`. Структура: строк: 11.

## Кто использует

Модуль не импортируется другими модулями проекта.
