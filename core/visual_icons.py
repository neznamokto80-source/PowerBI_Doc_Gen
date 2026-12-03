"""Иконки визуалов Power BI для макета листа.

Пути сняты с присланной таблицы значков и сохранены в
``core.powerbi_icons_data``. Каждый значок — SVG с ``viewBox`` 128×128,
поэтому он масштабируется под размер блока без потери формы.

Если для типа визуала значка в таблице нет, возвращается пустая строка:
блок остаётся без картинки, а не получает выдуманный символ.
"""
from __future__ import annotations

from core.powerbi_icons_data import ICON_PATHS

# Синонимы типов Layout: один и тот же значок для родственных визуалов.
_ALIASES = {
    "bar": "barchart",
    "column": "columnchart",
    "line": "linechart",
    "area": "areachart",
    "pie": "piechart",
    "donut": "donutchart",
    "scatter": "scatterchart",
    "table": "tableex",
    "pivot": "pivottable",
    "matrix": "pivottable",
    "cardvisual": "card",
    "multirowcard": "multirowcard",
    "funnel": "slicer",
    "advancedslicer": "slicer",
    "listslicer": "slicer",
    "advancedslicervisual": "slicer",
    "filledmap": "map",
    "shapemap": "map",
}


def _icon(body: str) -> str:
    """Полный SVG значка; размер задаёт CSS, а не атрибуты."""
    return ('<svg viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg" '
            f'aria-hidden="true">{body}</svg>')


def visual_icon_svg(visual_type: str) -> str:
    """SVG-значок визуала или пустая строка, если значка нет."""
    key = (visual_type or "").strip().casefold()
    key = _ALIASES.get(key, key)
    body = ICON_PATHS.get(key)
    return _icon(body) if body else ""


def has_visual_icon(visual_type: str) -> bool:
    """Есть ли для типа визуала значок из присланной таблицы."""
    key = (visual_type or "").strip().casefold()
    return _ALIASES.get(key, key) in ICON_PATHS


SLICER_TYPE_LABELS = {
    "basic": "Список",
    "verticallist": "Вертикальный список",
    "horizontallist": "Плитка",
    "dropdown": "Раскрывающийся список",
    "between": "Диапазон",
    "before": "До",
    "after": "После",
    "relative": "Относительная дата",
    "single": "Одно значение",
    "relativetime": "Относительное время",
    "relativedatepicker": "Выбор даты",
}

SLICER_TYPES = {"slicer", "advancedslicer", "listslicer",
                "advancedslicervisual"}


def is_slicer(visual_type: str) -> bool:
    """Является ли тип срезом (включая новые варианты PBIR)."""
    return (visual_type or "").strip().casefold() in SLICER_TYPES


def slicer_type_label(mode: str) -> str:
    """Человеческая подпись вида среза: ``Dropdown`` → «Раскрывающийся список».

    Неизвестное значение показывается как есть — не подменяем его догадкой.
    """
    text = str(mode or "").strip()
    if not text:
        return ""
    return SLICER_TYPE_LABELS.get(text.casefold(), text)
