# `core/visual_icons.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.visual_icons`

**Назначение:** Иконки визуалов Power BI для макета листа.

## Описание

Иконки визуалов Power BI для макета листа.

Пути сняты с присланной таблицы значков и сохранены в
``core.powerbi_icons_data``. Каждый значок — SVG с ``viewBox`` 128×128,
поэтому он масштабируется под размер блока без потери формы.

Если для типа визуала значка в таблице нет, возвращается пустая строка:
блок остаётся без картинки, а не получает выдуманный символ.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Модули проекта:**

- from [`core.powerbi_icons_data`](powerbi_icons_data.md) import ICON_PATHS

## Константы

| Имя | Значение |
| --- | --- |
| `_ALIASES` | `{'bar': 'barchart', 'column': 'columnchart', 'line': 'linechart', 'area': 'areac` |
| `SLICER_TYPE_LABELS` | `{'basic': 'Список', 'verticallist': 'Вертикальный список', 'horizontallist': 'Пл` |
| `SLICER_TYPES` | `{'slicer', 'advancedslicer', 'listslicer', 'advancedslicervisual'}` |

## `_icon()`

*Сигнатура:*

```python
def _icon(body: str) -> str
```

Полный SVG значка; размер задаёт CSS, а не атрибуты.

## `visual_icon_svg()`

*Сигнатура:*

```python
def visual_icon_svg(visual_type: str) -> str
```

SVG-значок визуала или пустая строка, если значка нет.

## `has_visual_icon()`

*Сигнатура:*

```python
def has_visual_icon(visual_type: str) -> bool
```

Есть ли для типа визуала значок из присланной таблицы.

## `is_slicer()`

*Сигнатура:*

```python
def is_slicer(visual_type: str) -> bool
```

Является ли тип срезом (включая новые варианты PBIR).

## `slicer_type_label()`

*Сигнатура:*

```python
def slicer_type_label(mode: str) -> str
```

Человеческая подпись вида среза: ``Dropdown`` → «Раскрывающийся список».

Неизвестное значение показывается как есть — не подменяем его догадкой.

## Кто использует

- [`tools.preview_mockup_icons`](../tools/preview_mockup_icons.md)
