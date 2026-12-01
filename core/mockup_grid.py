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

from core.mockup_positional import page_visual_count
from core.schema import (PageDoc, VisualDoc, field_anchor, grid_anchor,
                         mockup_box_id, visual_anchor)

KIND_ZONE = "zone"
KIND_SECTION = "section"
KIND_HEADER = "header"
KIND_ROW = "row"
KIND_NOTE = "note"

GRID_HEADERS = ["№", "Тип / Роль", "Заголовок / Поле", "Расположение",
                 "Роли", "Слой", "Группа"]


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


def _placement(page: PageDoc, visual: VisualDoc) -> str:
    """Координаты на листе (у вложенных в группу — абсолютные)."""
    x, y = page.absolute_geometry(visual)
    return f"x:{x:g} y:{y:g} w:{visual.width:g} h:{visual.height:g}"


def _filter_cell(item) -> str:
    """«Поле: условие» — без слоя и прочих свойств визуала."""
    condition = getattr(item, "condition", "") or item.expression
    target = getattr(item, "field_ref", "") or ""
    if target and condition:
        return f"{target}: {condition}"
    return condition or target


def _field_kind(item) -> str:
    """Вид поля по его ID: мера, столбец или неразрешённое поле."""
    field_id = str(item.field_id or "")
    if field_id.startswith("M-"):
        return "мера"
    if field_id.startswith("C-"):
        return "столбец"
    return "поле"


def visual_row_label(visual: VisualDoc, index: int) -> str:
    """Подпись элемента в структуре: «Название (тип · №)».

    Без названия остаются только тип и номер в скобках — так строка
    структуры и блок на расположении читаются одинаково.
    """
    if getattr(visual, "is_group", False):
        visual_type = "Группа"
    else:
        visual_type = (visual.visual_type or "Визуал").strip() or "Визуал"
    title = (visual.title or "").strip()
    if title:
        return f"{title} ({visual_type} · {index})"
    return f"({visual_type} · {index})"


def visual_link(page: PageDoc, visual: VisualDoc, index: int,
                positional: bool = True) -> str:
    """Куда ведёт строка структуры: на блок расположения или к визуалу."""
    if positional:
        return f"#{mockup_box_id(visual)}"
    return f"#{visual_anchor(page, visual, index)}"


def build_grid(page: PageDoc,
               positional: bool = True) -> List[GridRow]:
    """Структурная сетка листа: зона → визуалы → поля → фильтры."""
    rows: List[GridRow] = [
        GridRow(KIND_ZONE, [
            f"Лист: {page.name}",
            f"Размер: {page.size}",
            f"Визуалов: {page_visual_count(page)}",
            f"Видимость: {page.visibility}",
        ]),
        GridRow(KIND_HEADER, list(GRID_HEADERS)),
    ]

    # Фильтры листа — до визуалов: они действуют на все элементы листа.
    for page_filter in page.filters:
        rows.append(GridRow(KIND_NOTE, [
            "", "Фильтр листа", _filter_cell(page_filter), "", "", "", "",
        ]))

    index_by_id = {visual.visual_id: number
                   for number, visual in enumerate(page.visuals, start=1)}
    for index, visual in enumerate(page.visuals, start=1):
        visual_type = ("Группа" if getattr(visual, "is_group", False)
                       else (visual.visual_type or "—"))
        target = visual_link(page, visual, index, positional)
        rows.append(GridRow(
            KIND_SECTION,
            [
                str(index),
                visual_type,
                visual_row_label(visual, index),
                _placement(page, visual),
                _visual_roles(visual),
                str(visual.z),
                visual.group_name or "—",
            ],
            links=[target, "", target, "", "", "", ""],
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
                    str(visual.z),
                    visual.group_name or "—",
                ],
                links=["", "", _field_link(item), "", "", "", ""],
                visual_id=visual.visual_id,
            ))
        for visual_filter in visual.filters:
            rows.append(GridRow(KIND_NOTE, [
                "", "Фильтр визуала", _filter_cell(visual_filter), "", "",
                str(visual.z), visual.group_name or "—",
            ]))
        if visual.is_group:
            members = page.children_of(visual.visual_id)
            if not members:
                rows.append(GridRow(
                    KIND_NOTE,
                    ["", "Группа", "Нет вложенных элементов", "", "",
                     str(visual.z), visual.title or "—"],
                    visual_id=visual.visual_id,
                ))
            for member in members:
                number = index_by_id.get(member.visual_id, 1)
                rows.append(GridRow(
                    KIND_ROW,
                    [
                        str(number),
                        "в группе",
                        visual_row_label(member, number),
                        _placement(page, member),
                        _visual_roles(member),
                        str(member.z),
                        visual.title or "—",
                    ],
                    links=["", "",
                           visual_link(page, member, number, positional),
                           "", "", "", ""],
                    visual_id=member.visual_id,
                ))
    if not page.visuals:
        rows.append(GridRow(KIND_NOTE, ["", "На листе нет визуальных элементов"]))
    return rows


def grid_columns(rows: Sequence[GridRow]) -> int:
    """Максимальная ширина сетки."""
    return max((len(row.cells) for row in rows), default=0)
