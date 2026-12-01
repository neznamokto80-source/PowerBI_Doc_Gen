# `tests/test_exports.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_exports`

**Назначение:** Модуль без описания.

## Описание

Модуль без описания.

## Что использует

**Внешние пакеты:**

- `from openpyxl import load_workbook`

**Модули проекта:**

- from [`core.export_excel`](../core/export_excel.md) import default_excel_name, export_excel
- from [`core.export_html`](../core/export_html.md) import build_html, export_html
- from [`core.schema`](../core/schema.md) import stable_id

## Константы

| Имя | Значение |
| --- | --- |
| `T_SALES` | `stable_id('table', 'Продажи')` |
| `COL_SUM` | `stable_id('column', 'Продажи', 'Сумма')` |
| `COL_MARGIN` | `stable_id('column', 'Продажи', 'Маржа')` |
| `M_TOTAL` | `stable_id('measure', 'Итог')` |

## `block_row()`

*Сигнатура:*

```python
def block_row(section, anchor)
```

Строка раздела по якорю группы.

## `test_excel_sheets_and_headers()`

*Сигнатура:*

```python
def test_excel_sheets_and_headers(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «excel sheets and headers». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `export_excel`. Структура: строк: 14.

## `test_excel_formula_reference_is_hyperlink()`

*Сигнатура:*

```python
def test_excel_formula_reference_is_hyperlink(sample_result, tmp_path)
```

Используемое в формуле поле в Excel — кликабельная ссылка.

## `test_excel_links_between_sections()`

*Сигнатура:*

```python
def test_excel_links_between_sections(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «excel links between sections». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `export_excel`. Структура: строк: 7.

## `test_column_formula_has_links()`

*Сигнатура:*

```python
def test_column_formula_has_links(sample_result)
```

В формуле вычисляемого столбца — ссылка на используемое поле.

## `test_service_columns_removed()`

*Сигнатура:*

```python
def test_service_columns_removed(sample_result)
```

Служебных колонок в документе нет: они заменены ссылками и группами.

## `test_html_formula_links_inside_code_block()`

*Сигнатура:*

```python
def test_html_formula_links_inside_code_block(sample_result)
```

Ссылки формулы остаются внутри блока кода и не разрывают строку.

## `test_excel_mockup_has_grid_and_positional()`

*Сигнатура:*

```python
def test_excel_mockup_has_grid_and_positional(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «excel mockup has grid and positional». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `export_excel`. Структура: строк: 7.

## `test_default_names_use_stem()`

*Сигнатура:*

```python
def test_default_names_use_stem(sample_result)
```

Тест-функция: проверяет сценарий «default names use stem». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `default_excel_name`. Структура: строк: 3.

## `test_default_names_use_report_title()`

*Сигнатура:*

```python
def test_default_names_use_report_title(sample_result)
```

Тест-функция: проверяет сценарий «default names use report title». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `default_html_name`, `default_excel_name`. Структура: строк: 7.

## `test_html_fragment_structure()`

*Сигнатура:*

```python
def test_html_fragment_structure(sample_result)
```

Тест-функция: проверяет сценарий «html fragment structure». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_html`. Структура: строк: 11.

## `test_html_mockup_last_and_links()`

*Сигнатура:*

```python
def test_html_mockup_last_and_links(sample_result)
```

Макеты — последними; внутри — расположение, затем структура.

## `test_visuals_section_has_no_placement()`

*Сигнатура:*

```python
def test_visuals_section_has_no_placement(sample_result)
```

Тест-функция: проверяет сценарий «visuals section has no placement». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_document`. Структура: строк: 5.

## `test_deferred_section_has_subitems()`

*Сигнатура:*

```python
def test_deferred_section_has_subitems(sample_result)
```

«Дополнительно» в содержании раскрывается подпунктами разделов.

## `test_html_grid_only()`

*Сигнатура:*

```python
def test_html_grid_only(sample_result)
```

Тест-функция: проверяет сценарий «html grid only». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_html`. Структура: строк: 4.

## `test_html_without_mockup()`

*Сигнатура:*

```python
def test_html_without_mockup(sample_result)
```

Тест-функция: проверяет сценарий «html without mockup». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_html`. Структура: строк: 3.

## `test_html_file_written()`

*Сигнатура:*

```python
def test_html_file_written(sample_result, tmp_path)
```

Тест-функция: проверяет сценарий «html file written». Принимает: `sample_result`, `tmp_path`. Ничего не возвращает. Вызывает: `export_html`. Действия: работает с файлами. Структура: строк: 5.

## `test_html_focus_hides_lineage()`

*Сигнатура:*

```python
def test_html_focus_hides_lineage(sample_result)
```

Служебные разделы lineage в HTML не выводятся.

## `test_catalog_table_name_links_to_columns()`

*Сигнатура:*

```python
def test_catalog_table_name_links_to_columns(sample_result)
```

«Справочник таблиц»: название — ссылка на группу столбцов таблицы.

## `test_excel_catalog_link_resolves()`

*Сигнатура:*

```python
def test_excel_catalog_link_resolves(sample_result, tmp_path)
```

В Excel ссылка из «Справочника таблиц» ведёт на лист «Столбцы».

## `test_html_sections_are_collapsible()`

*Сигнатура:*

```python
def test_html_sections_are_collapsible(sample_result)
```

Группы таблиц и визуалов раскрываются, название не повторяется.

## `test_table_description_is_muted()`

*Сигнатура:*

```python
def test_table_description_is_muted(sample_result)
```

Описание таблицы не выглядит как её название.

## `test_html_visibility_is_yes_no()`

*Сигнатура:*

```python
def test_html_visibility_is_yes_no(sample_result)
```

Тест-функция: проверяет сценарий «html visibility is yes no». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_document`, `build_html`. Структура: строк: 6.

## `test_contents_links_to_sections()`

*Сигнатура:*

```python
def test_contents_links_to_sections(sample_result)
```

«Содержание отчета»: без количества, имя раздела — ссылка.

## `test_gaps_list_objects_without_description()`

*Сигнатура:*

```python
def test_gaps_list_objects_without_description(sample_result)
```

«Что дополнить»: в списке только объекты без описания.

## `test_all_objects_are_used_by_default()`

*Сигнатура:*

```python
def test_all_objects_are_used_by_default(sample_result)
```

Тест-функция: проверяет сценарий «all objects are used by default». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_document`. Структура: строк: 6.

## `test_unused_objects_are_listed()`

*Сигнатура:*

```python
def test_unused_objects_are_listed(sample_result)
```

Тест-функция: проверяет сценарий «unused objects are listed». Что делает: создаёт `ColumnDoc`. Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `stable_id`, `build_document`, `cell_text`. Структура: строк: 14.

## `test_section_anchors_are_stable()`

*Сигнатура:*

```python
def test_section_anchors_are_stable(sample_result)
```

Якоря разделов — по названию, а не по номеру раздела.

## `test_html_has_no_search_controls()`

*Сигнатура:*

```python
def test_html_has_no_search_controls(sample_result)
```

Тест-функция: проверяет сценарий «html has no search controls». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_html`. Структура: строк: 7.

## `test_html_opens_group_and_highlights_title()`

*Сигнатура:*

```python
def test_html_opens_group_and_highlights_title(sample_result)
```

Переход по якорю группы раскрывает её и подсвечивает название.

## `test_html_highlights_formulas()`

*Сигнатура:*

```python
def test_html_highlights_formulas(sample_result)
```

Тест-функция: проверяет сценарий «html highlights formulas». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `build_html`. Структура: строк: 4.

## Кто использует

Модуль не импортируется другими модулями проекта.
