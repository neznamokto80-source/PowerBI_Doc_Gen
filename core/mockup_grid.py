"""Макет листа отчёта: структурная сетка блоков.

Макет повторяет логику бумажного макета BO_API: полоса листа (зона), затем
блоки визуалов и строки их полей. Каждая строка помечена видом — от вида
зависит заливка в Excel и класс в HTML.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Sequence

from core.schema import PageDoc, VisualDoc

KIND_ZONE = "zone"
KIND_SECTION = "section"
KIND_HEADER = "header"
KIND_ROW = "row"
KIND_NOTE = "note"


@dataclass
class GridRow:
    """Строка макета."""

    kind: str
    cells: List[str] = field(default_factory=list)
    visual_id: str = ""


def _visual_roles(visual: VisualDoc) -> str:
    roles = visual.roles
    return ", ".join(roles) if roles else "—"


def build_grid(page: PageDoc) -> List[GridRow]:
    """Структурная сетка листа: зона → визуалы → поля → фильтры."""
    rows: List[GridRow] = [
        GridRow(KIND_ZONE, [
            f"Лист: {page.name}",
            f"Размер: {page.size}",
            f"Визуалов: {len(page.visuals)}",
            f"Видимость: {page.visibility}",
        ]),
        GridRow(KIND_HEADER, ["№", "ID визуала", "Тип", "Заголовок",
                              "Расположение", "Роли"]),
    ]

    for index, visual in enumerate(page.visuals, start=1):
        rows.append(GridRow(KIND_SECTION, [
            str(index),
            f"VIS_ID :{visual.visual_id}",
            visual.visual_type,
            visual.title or "—",
            visual.placement,
            _visual_roles(visual),
        ], visual_id=visual.visual_id))
        for item in visual.fields:
            identifier = item.field_id or "—"
            rows.append(GridRow(KIND_ROW, [
                "",
                item.role,
                item.display_name or item.field,
                identifier,
                "",
                "",
            ], visual_id=visual.visual_id))
        if visual.filters:
            for visual_filter in visual.filters:
                label = visual_filter.expression or visual_filter.property_name
                rows.append(GridRow(KIND_NOTE, [
                    "", "Фильтр", label, "", "", "",
                ]))
    if not page.visuals:
        rows.append(GridRow(KIND_NOTE, ["", "На листе нет визуальных элементов"]))
    return rows


def grid_columns(rows: Sequence[GridRow]) -> int:
    """Максимальная ширина сетки."""
    return max((len(row.cells) for row in rows), default=0)
