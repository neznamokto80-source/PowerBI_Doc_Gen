"""Макет листа отчёта: структурная сетка блоков.

Макет повторяет логику бумажного макета BO_API: полоса листа (зона), затем
блоки визуалов и строки их полей. Каждая строка помечена видом — от вида
зависит заливка в Excel и класс в HTML. Ячейка может нести ссылку: визуал
ведёт к своей группе в разделе «Визуальные элементы», поле — к столбцу или
мере документации.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Sequence

from core.schema import (PageDoc, VisualDoc, field_anchor, grid_anchor,
                         visual_anchor)

KIND_ZONE = "zone"
KIND_SECTION = "section"
KIND_HEADER = "header"
KIND_ROW = "row"
KIND_NOTE = "note"

GRID_HEADERS = ["№", "Тип / Роль", "Заголовок / Поле", "Расположение", "Роли"]


@dataclass
class GridRow:
    """Строка макета."""

    kind: str
    cells: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    visual_id: str = ""
    anchor: str = ""


def _visual_roles(visual: VisualDoc) -> str:
    roles = visual.roles
    return ", ".join(roles) if roles else "—"


def _field_link(item) -> str:
    """Ссылка поля визуала на строку столбца или меры."""
    return field_anchor(item.field_id)


def _field_kind(item) -> str:
    """Вид поля по его ID: мера, столбец или неразрешённое поле."""
    field_id = str(item.field_id or "")
    if field_id.startswith("M"):
        return "мера"
    if field_id.startswith("A"):
        return "столбец"
    return "поле"


def build_grid(page: PageDoc) -> List[GridRow]:
    """Структурная сетка листа: зона → визуалы → поля → фильтры."""
    rows: List[GridRow] = [
        GridRow(KIND_ZONE, [
            f"Лист: {page.name}",
            f"Размер: {page.size}",
            f"Визуалов: {len(page.visuals)}",
            f"Видимость: {page.visibility}",
        ]),
        GridRow(KIND_HEADER, list(GRID_HEADERS)),
    ]

    for index, visual in enumerate(page.visuals, start=1):
        rows.append(GridRow(
            KIND_SECTION,
            [
                str(index),
                visual.visual_type or "—",
                visual.title or "—",
                visual.placement,
                _visual_roles(visual),
            ],
            links=[f"#{visual_anchor(page, visual, index)}", "",
                   (f"#{visual_anchor(page, visual, index)}"
                    if (visual.title or "").strip() else ""), "", ""],
            visual_id=visual.visual_id,
            anchor=grid_anchor(page, visual, index),
        ))
        for item in visual.fields:
            label = item.display_name or item.field
            rows.append(GridRow(
                KIND_ROW,
                [
                    "",
                    item.role,
                    f"{label} · {_field_kind(item)}",
                    "",
                    "",
                ],
                links=["", "", _field_link(item), "", ""],
                visual_id=visual.visual_id,
            ))
        if visual.filters:
            for visual_filter in visual.filters:
                label = visual_filter.expression or visual_filter.property_name
                rows.append(GridRow(KIND_NOTE, [
                    "", "Фильтр", label, "", "",
                ]))
    if not page.visuals:
        rows.append(GridRow(KIND_NOTE, ["", "На листе нет визуальных элементов"]))
    return rows


def grid_columns(rows: Sequence[GridRow]) -> int:
    """Максимальная ширина сетки."""
    return max((len(row.cells) for row in rows), default=0)
