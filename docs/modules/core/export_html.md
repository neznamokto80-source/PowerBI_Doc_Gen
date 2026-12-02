# `core/export_html.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.export_html`

**Назначение:** Выгрузка документации в HTML-фрагмент для Confluence.

## Описание

Выгрузка документации в HTML-фрагмент для Confluence.

Формат фрагмента: ``<meta charset>``, ``<style>`` плюс один
``<div class="pbi-wrap">`` без ``<html>/<head>/<body>`` — Confluence
сохраняет макрос как текст, поэтому разметка и стили самодостаточны.
Мета-тег кодировки обязателен: без него браузер на машине с русской
локалью читает UTF-8 как cp1251 и показывает «кракозябры». Тот же файл
открывается локально в браузере.

Таблицы разделов раскрываются: группировка идёт по таблицам модели и листам
отчёта, поэтому название таблицы стоит один раз в заголовке группы, а ниже —
все её столбцы или меры. Служебные разделы lineage в HTML не выводятся.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import base64`
- `import html`
- `import os`
- `import re`
- `import sys`
- `from datetime import datetime`
- `from typing import Any, List, Optional, Sequence, Tuple`

**Модули проекта:**

- from [`core.document`](document.md) import Block, Link, Muted, RichText, Section, build_document, cell_text
- from [`core.fields`](fields.md) import FIELD_KIND_LEGEND
- from [`core.linkcheck`](linkcheck.md) import check_html
- from [`core.mockup_grid`](mockup_grid.md) import KIND_HEADER, KIND_NOTE, KIND_ROW, KIND_SECTION, KIND_ZONE, build_grid, grid_columns
- from [`core.mockup_positional`](mockup_positional.md) import page_visual_count
- from [`core.mockup_positional`](mockup_positional.md) import render_html as render_positional
- from [`core.schema`](schema.md) import AnalysisResult, PageDoc, mockup_page_anchor, translit

## Константы

| Имя | Значение |
| --- | --- |
| `CHARSET_META` | `'<meta charset="utf-8">'` |
| `CONTENTS_NAME` | `'Содержание отчета'` |
| `LINEAGE_NAMES` | `{'Линейдж', 'Lineage_Upstream', 'Lineage_Downstream'}` |
| `HIDDEN_NAMES` | `LINEAGE_NAMES \| {'Связи'}` |
| `DEFERRED_NAMES` | `{'Статистика', 'Что дополнить', 'Неиспользуемые объекты', 'Риски публикации', 'А` |
| `_STYLE` | `'\n  .pbi-wrap{font-family:"Segoe UI",Arial,Calibri,sans-serif;color:#1f2937;lin` |
| `_SCRIPT` | `'\n(function(){\n  function idFrom(hash){\n    try{return decodeURIComponent((ha` |
| `_TOOLS_SCRIPT` | `"\n(function(){\n  var all=function(){return document.querySelectorAll('.pbi-con` |
| `_MOCKUP_SCRIPT` | `"\n(function(){\n  document.addEventListener('click',function(event){\n    var t` |
| `_LOGO_HTML` | `None` |
| `_DIAGRAM_SCRIPT` | `'\n(function(){\n  function toggle(rel,on){\n    if(!rel){return;}\n    document` |
| `MOCKUP_LEGEND` | `(('Диаграмма', '#cfe2f3'), ('Таблица', '#fbe5d6'), ('Срез', '#e2efda'), ('Текст'` |
| `_LAYOUT_STYLE` | `'display:grid;grid-template-columns:minmax(0,1fr) 285px;gap:26px;align-items:sta` |
| `_TOC_STYLE` | `'position:sticky;top:14px;background:#fff;border:1px solid #dfe3e8;border-radius` |
| `CODE_HEADERS` | `{'Формула (DAX)', 'Формула (если вычисляемый)', 'Как создается', 'DAX-выражение'` |
| `CODE_KEYWORDS` | `{'var', 'return', 'in', 'not', 'and', 'or', 'true', 'false', 'blank', 'evaluate'` |
| `_CODE_TOKEN` | `re.compile('(?P<comment>//[^\\n]*\|/\\*.*?\\*/)\|(?P<string>\\"(?:[^\\"]\|\\"\\")*\` |
| `GRID_WIDTHS` | `('4%', '11%', '25%', '13%', '9%', '5%', '11%', '22%')` |
| `GRID_CLASSES` | `{KIND_ZONE: 'mockup-zone', KIND_SECTION: 'mockup-section', KIND_HEADER: 'mockup-` |
| `_HEX_COLOR` | `re.compile('^#(?:[0-9a-fA-F]{3}\|[0-9a-fA-F]{6})$')` |
| `_RGB_COLOR` | `re.compile('^rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)')` |
| `DIFF_ROW_TINTS` | `{'Добавлено': '#eef7e9', 'Удалено': '#fdecea', 'Изменено': '#fff8e1', 'Переимено` |

## `_logo_html()`

*Сигнатура:*

```python
def _logo_html() -> str
```

Иконка приложения в шапке HTML (пусто, если файла нет).

## `_escape()`

*Сигнатура:*

```python
def _escape(value: Any) -> str
```

Вспомогательная функция «escape». Принимает: `value`. Возвращает `str`. Вызывается из: `_block_html`, `_cell_html`, `_chart_body`, `_filter_body`, `_grid_html`. Структура: ветвлений: 1, строк: 2.

## `_soft_breaks()`

*Сигнатура:*

```python
def _soft_breaks(text: str) -> str
```

Мягкие переносы после подчёркиваний.

Без них браузер рвёт ``СПР_стоимость_доставки`` посреди слова
(«СПР_стоимос» / «ть_доставки»), а по правилам перенос ставится
на границе частей: после ``_``.

## `_color_value()`

*Сигнатура:*

```python
def _color_value(value: Any) -> str
```

Нормализованный цвет для заливки или пустая строка.

## `_contrast_color()`

*Сигнатура:*

```python
def _contrast_color(color: str) -> str
```

Цвет текста, отличный от заливки и читаемый на ней.

## `_link_html()`

*Сигнатура:*

```python
def _link_html(value: Link) -> str
```

Вспомогательная функция «link html». Принимает: `value`. Возвращает `str`. Вызывает: `_escape`, `_soft_breaks`. Вызывается из: `_cell_html`. Структура: строк: 3.

## `_highlight_code()`

*Сигнатура:*

```python
def _highlight_code(text: str) -> str
```

Подсветка DAX/M: ключевые слова, функции, строки, числа, комментарии.

## `_text_html()`

*Сигнатура:*

```python
def _text_html(value: Any, code: bool) -> str
```

Вспомогательная функция «text html». Принимает: `value`, `code`. Возвращает `str`. Вызывает: `cell_text`, `_highlight_code`, `_soft_breaks`, `_escape`. Вызывается из: `_cell_html`. Структура: ветвлений: 1, строк: 5.

## `_muted_html()`

*Сигнатура:*

```python
def _muted_html(value: Muted) -> str
```

Вспомогательная функция «muted html». Принимает: `value`. Возвращает `str`. Вызывает: `_escape`, `cell_text`. Вызывается из: `_cell_html`. Структура: строк: 2.

## `_cell_html()`

*Сигнатура:*

```python
def _cell_html(value: Any, code: bool=False) -> str
```

Ячейка таблицы: текст, ссылка или несколько фрагментов.

## `_table_html()`

*Сигнатура:*

```python
def _table_html(section: Section, block: Block) -> str
```

Вспомогательная функция «table html». Принимает: `section`, `block`. Возвращает `str`. Вызывает: `_escape`, `cell_text`, `_color_value`, `_contrast_color`, `_cell_html`. Вызывается из: `_block_html`, `flush_table`. Структура: ветвлений: 8, циклов: 2, строк: 40.

## `_has_content()`

*Сигнатура:*

```python
def _has_content(block: Block) -> bool
```

Вспомогательная функция «has content»: проверяет. Принимает: `block`. Возвращает `bool`. Вызывает: `_has_content`. Вызывается из: `_block_html`, `_section_html`. Структура: строк: 3.

## `_block_html()`

*Сигнатура:*

```python
def _block_html(section: Section, block: Block) -> str
```

Блок раздела: раскрывающаяся группа строк.

## `_section_html()`

*Сигнатура:*

```python
def _section_html(section: Section) -> str
```

Вспомогательная функция «section html». Принимает: `section`. Возвращает `str`. Вызывает: `_block_html`, `_has_content`. Вызывается из: `build_diff_html`, `document_entries`. Структура: строк: 4.

## `_contents_section()`

*Сигнатура:*

```python
def _contents_section(entries: Sequence[Tuple[str, str, Optional[str]]]) -> Section
```

«Содержание отчета» по фактически выведенным разделам.

## `_grid_html()`

*Сигнатура:*

```python
def _grid_html(page: PageDoc, positional: bool=True) -> str
```

Вспомогательная функция «grid html». Принимает: `page`, `positional`. Возвращает `str`. Вызывает: `build_grid`, `grid_columns`, `_escape`, `_soft_breaks`. Вызывается из: `_mockup_html`. Структура: ветвлений: 11, циклов: 2, строк: 62.

## `_diagram_html()`

*Сигнатура:*

```python
def _diagram_html(result: AnalysisResult) -> str
```

SVG-схема модели; блоки таблиц ведут на строки «Источников».

## `_mockup_html()`

*Сигнатура:*

```python
def _mockup_html(page: PageDoc, mode: str) -> str
```

Блоки макета: сначала расположение, затем структура.

## `document_entries()`

*Сигнатура:*

```python
def document_entries(result: AnalysisResult, focus: str='', mockup: str='both', sections: Optional[Sequence[Section]]=None) -> List[Tuple[str, str, str, List[Tuple[str, str]]]]
```

Разделы документа для HTML: ``(anchor, имя, содержимое, подпункты)``.

Табличные разделы идут без служебного lineage, затем макеты листов;
«Содержание отчета» получает ссылки на уже выведенные разделы.
Справочные разделы собираются в блок «Дополнительно», и его подпункты
(Риски, Аудит, Статистика…) выводятся в содержании вложенным списком.

## `build_html()`

*Сигнатура:*

```python
def build_html(result: AnalysisResult, sections: Optional[Sequence[Section]]=None, title: str='', focus: str='', mockup: str='both') -> str
```

Собрать HTML-фрагмент документа (без ``<html>/<body>``).

## `export_html()`

*Сигнатура:*

```python
def export_html(result: AnalysisResult, path: str, focus: str='', mockup: str='both', title: str='', problems: Optional[List[str]]=None) -> str
```

Записать HTML-фрагмент в файл UTF-8 и вернуть путь.

Если передан ``problems``, в него попадут найденные при самопроверке
дефекты ссылок: пустой id, дубликат id, переход без цели.

## `file_stem()`

*Сигнатура:*

```python
def file_stem(stem: str, title: str='') -> str
```

Часть имени файла: название отчёта из настроек или имя файла.

## `default_html_name()`

*Сигнатура:*

```python
def default_html_name(result: AnalysisResult, title: str='') -> str
```

Имя файла по умолчанию: ``FSD_<отчёт>_<дата>.html``.

## Кто использует

- [`gui.views.export`](../gui/views/export.md)
- [`out.preview_mockup`](../out/preview_mockup.md)
- [`out.preview_only`](../out/preview_only.md)
- [`tests.test_exports`](../tests/test_exports.md)
- [`tests.test_html_diff`](../tests/test_html_diff.md)
- [`tests.test_linkcheck`](../tests/test_linkcheck.md)
- [`tests.test_sample_integration`](../tests/test_sample_integration.md)
- [`tests.test_sections`](../tests/test_sections.md)
