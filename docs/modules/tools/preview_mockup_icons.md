# `tools/preview_mockup_icons.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tools](index.md)

**Модуль:** `tools.preview_mockup_icons`

**Назначение:** Предпросмотр макета с иконками визуалов Power BI.

## Описание

Предпросмотр макета с иконками визуалов Power BI.

Скрипт не меняет рабочий экспорт: он собирает отдельную HTML-страницу по
реальному ``.pbit``, чтобы можно было посмотреть, как значки встанут в блоки
макета и как читаются типы срезов.

Запуск:
    PYTHONPATH=. python tools/preview_mockup_icons.py [файл.pbit] [out.html]

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
- `import os`
- `import sys`
- `from typing import List, Tuple`

**Модули проекта:**

- from [`core.analyzer`](../core/analyzer.md) import analyze
- from [`core.mockup_positional`](../core/mockup_positional.md) import page_boxes
- from [`core.schema`](../core/schema.md) import AnalysisResult, VisualDoc
- from [`core.visual_icons`](../core/visual_icons.md) import is_slicer, slicer_type_label, visual_icon_svg

## Константы

| Имя | Значение |
| --- | --- |
| `DEFAULT_SOURCE` | `'C:\\temp\\_pbit\\примеры\\Аналитика продаж.pbit'` |
| `DEFAULT_OUTPUT` | `os.path.join('docs', 'preview', 'mockup_icons.html')` |
| `CSS` | `'\n:root{color-scheme:light}\n*{box-sizing:border-box}\nbody{margin:0;background` |

## `_esc()`

*Сигнатура:*

```python
def _esc(text: object) -> str
```

Вспомогательная функция «esc». Принимает: `text`. Возвращает `str`. Вызывается из: `_box_html`, `_icons_legend`, `_page_html`, `_slicer_table`, `build_preview`. Структура: строк: 2.

## `_icon_size()`

*Сигнатура:*

```python
def _icon_size(box, page_height: float) -> int
```

Размер значка в пикселях под высоту блока на листе.

## `_box_html()`

*Сигнатура:*

```python
def _box_html(page, box, visual: VisualDoc) -> str
```

Вспомогательная функция «box html». Принимает: `page`, `box`, `visual`. Возвращает `str`. Вызывает: `visual_icon_svg`, `_icon_size`, `is_slicer`, `slicer_type_label`, `_esc`. Вызывается из: `_page_html`. Структура: ветвлений: 6, строк: 39.

## `_page_html()`

*Сигнатура:*

```python
def _page_html(page) -> str
```

Вспомогательная функция «page html». Принимает: `page`. Возвращает `str`. Вызывает: `_esc`, `page_boxes`, `_box_html`. Вызывается из: `build_preview`. Структура: ветвлений: 1, циклов: 1, строк: 15.

## `_slicer_rows()`

*Сигнатура:*

```python
def _slicer_rows(result: AnalysisResult) -> List[Tuple[str, str, str, str, str]]
```

Вспомогательная функция «slicer rows». Принимает: `result`. Возвращает `List[Tuple[str, str, str, str, str]]`. Вызывает: `is_slicer`, `slicer_type_label`. Вызывается из: `build_preview`. Структура: ветвлений: 2, циклов: 2, строк: 20.

## `_slicer_table()`

*Сигнатура:*

```python
def _slicer_table(rows: List[Tuple[str, str, str, str, str]]) -> str
```

Вспомогательная функция «slicer table». Принимает: `rows`. Возвращает `str`. Вызывает: `_esc`. Вызывается из: `build_preview`. Структура: ветвлений: 1, строк: 16.

## `_icons_legend()`

*Сигнатура:*

```python
def _icons_legend(result: AnalysisResult) -> str
```

Вспомогательная функция «icons legend». Принимает: `result`. Возвращает `str`. Вызывает: `visual_icon_svg`, `_esc`. Вызывается из: `build_preview`. Структура: ветвлений: 2, циклов: 3, строк: 17.

## `_scale_demo()`

*Сигнатура:*

```python
def _scale_demo() -> str
```

Один значок в разных размерах: проверка масштабирования SVG.

## `build_preview()`

*Сигнатура:*

```python
def build_preview(result: AnalysisResult, source: str) -> str
```

Функция «build preview»: строит. Принимает: `result`, `source`. Возвращает `str`. Вызывает: `_page_html`, `_slicer_rows`, `_esc`, `_slicer_table`, `_scale_demo`, `_icons_legend`. Вызывается из: `main`. Структура: строк: 49.

## `main()`

*Сигнатура:*

```python
def main(argv: List[str]) -> int
```

Функция «main». Принимает: `argv`. Возвращает `int`. Вызывает: `analyze`, `build_preview`, `write`. Действия: работает с файлами. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 3, строк: 13.

## Кто использует

Модуль не импортируется другими модулями проекта.
