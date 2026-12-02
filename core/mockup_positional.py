"""Позиционный макет листа: блоки пропорционально координатам Layout.

Второй режим макета показывает, как элементы расположены на листе: позиция и
размер блока считаются в процентах от размеров листа, поэтому макет
масштабируется под любую ширину страницы.

Контейнер-группа на макете не рисуется: вместо неё выводятся все вложенные
визуалы по слоям. Координаты детей в Layout локальны внутри группы, поэтому
перед расчётом процентов они суммируются по цепочке родителей.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from core.schema import PageDoc, VisualDoc, grid_anchor, mockup_box_id

# Цветовые семейства визуалов: (заливка, рамка, подпись)
FAMILIES: Dict[str, tuple] = {
    "chart": ("#dbe8f7", "#9dc3e6", "Диаграмма"),
    "table": ("#fff2cc", "#d6b656", "Таблица"),
    "slicer": ("#e2efda", "#a9d08e", "Срез"),
    "kpi": ("#fce4d6", "#f4b183", "Карточка/KPI"),
    "text": ("#ededed", "#bfbfbf", "Текст/фигура"),
    "filter": ("#d9e1f2", "#8ea9db", "Фильтр"),
    "image": ("#e7e6e6", "#b7b7b7", "Изображение"),
    "group": ("#f7f7fa", "#8b93a1", "Группа"),
    "other": ("#f2f2f2", "#c9ced6", "Визуал"),
}

CHART_TYPES = {
    "barchart", "columnchart", "clusteredbarchart", "clusteredcolumnchart",
    "stackedbarchart", "stackedcolumnchart", "linechart", "areachart",
    "piechart", "donutchart", "combochart", "scatterchart", "funnel",
    "waterfallchart", "ribbonchart", "treemap", "map", "filledmap", "shapeMap",
    "azuremap", "gauge", "kpi", "card", "multirowcard", "cardvisual",
}
TABLE_TYPES = {"tableex", "pivottable", "matrix", "table"}
SLICER_TYPES = {"slicer", "advancedslicer"}
TEXT_TYPES = {"textbox", "shape", "basicshape", "actionbutton", "button",
              "image", "picture", "text"}
FILTER_TYPES = {"filter", "filtercard"}


def visual_family(visual_type: str) -> str:
    """Семейство визуала по типу."""
    key = (visual_type or "").strip().lower()
    if key in TABLE_TYPES:
        return "table"
    if key in SLICER_TYPES:
        return "slicer"
    if key in TEXT_TYPES:
        return "text"
    if key in FILTER_TYPES:
        return "filter"
    if key in CHART_TYPES:
        return "kpi" if key in {"kpi", "card", "multirowcard", "cardvisual"} else "chart"
    return "other"


def family_label(family: str) -> str:
    return FAMILIES.get(family, FAMILIES["other"])[2]


def visual_label(visual: VisualDoc, index: int = 0) -> str:
    """Подпись блока: «Название (тип · №)», как в структуре листа."""
    if visual.is_group:
        visual_type = "Группа"
    else:
        visual_type = (visual.visual_type or "").strip() or "Визуал"
    title = (visual.title or "").strip()
    suffix = f"{visual_type} · {index}" if index else visual_type
    if title:
        return f"{title} ({suffix})"
    return f"({suffix})"


def visible_visuals(page: PageDoc) -> List[VisualDoc]:
    """Элементы, которые рисуются на макете.

    Группа с детьми на макет не попадает — вместо неё рисуется каждый
    вложенный элемент. Группа без детей остаётся рамкой.
    """
    result: List[VisualDoc] = []
    for visual in page.visuals:
        if visual.is_group and page.children_of(visual.visual_id):
            continue
        result.append(visual)
    return result


def page_visual_count(page: PageDoc) -> int:
    """Количество визуальных элементов на макете листа."""
    return len(visible_visuals(page))


@dataclass
class Box:
    """Блок макета в процентах от размеров листа."""

    left: float = 0.0
    top: float = 0.0
    width: float = 0.0
    height: float = 0.0
    label: str = ""
    family: str = "other"
    title: str = ""
    visual_id: str = ""
    anchor: str = ""
    box_id: str = ""
    z: int = 0

    @property
    def fill(self) -> str:
        return FAMILIES.get(self.family, FAMILIES["other"])[0]

    @property
    def border(self) -> str:
        return FAMILIES.get(self.family, FAMILIES["other"])[1]


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def page_boxes(page: PageDoc) -> List[Box]:
    """Блоки листа в процентах: позиция, размер, подписи.

    Порядок блоков — по слою (``z``): сначала фоновые фигуры, затем
    карточки и тексты поверх них; так же они рисуются в HTML и Excel.
    """
    page_width = page.width or 1280.0
    page_height = page.height or 720.0
    boxes: List[Box] = []
    ordered = sorted(
        visible_visuals(page),
        key=lambda item: (item.z, round(page.absolute_geometry(item)[1], 2),
                          round(page.absolute_geometry(item)[0], 2),
                          item.visual_id),
    )
    # Номер для якоря — позиция контейнера в листе (группы тоже считаются).
    index_by_id = {visual.visual_id: number
                   for number, visual in enumerate(page.visuals, start=1)}
    for visual in ordered:
        number = index_by_id.get(visual.visual_id, 1)
        absolute_x, absolute_y = page.absolute_geometry(visual)
        left = _clamp(absolute_x / page_width * 100)
        top = _clamp(absolute_y / page_height * 100)
        width = _clamp(visual.width / page_width * 100)
        height = _clamp(visual.height / page_height * 100)
        # Минимальный размер, чтобы мелкие элементы оставались видны.
        width = max(width, 3.0)
        height = max(height, 2.5)
        if left + width > 100:
            width = max(100 - left, 3.0)
        if top + height > 100:
            height = max(100 - top, 2.5)
        family = ("group" if visual.is_group
                  else visual_family(visual.visual_type))
        fields = ", ".join(item.display_name or item.field
                           for item in visual.fields[:4])
        boxes.append(Box(
            left=round(left, 2),
            top=round(top, 2),
            width=round(width, 2),
            height=round(height, 2),
            label=visual_label(visual, number),
            family=family,
            title=fields,
            visual_id=visual.visual_id,
            anchor=grid_anchor(page, visual, number),
            box_id=mockup_box_id(visual),
            z=visual.z,
        ))
    return boxes


def render_html(page: PageDoc, grid: bool = True) -> str:
    """HTML-контейнер позиционного макета листа.

    ``grid`` — есть ли в документе структура листа: без неё ссылки с блоков
    на структуру вели бы в пустоту.
    """
    boxes = page_boxes(page)
    if not boxes:
        return '<p class="mockup-note">На листе нет визуальных элементов.</p>'
    parts: List[str] = [
        f'<div class="mockup-canvas" style="aspect-ratio:{page.width or 1280:g} / {page.height or 720:g}">'
    ]
    for box in boxes:
        tooltip = f' title="{_escape(box.title or box.label)}"'
        target = (f' href="#{_escape(box.anchor)}"'
                  if box.anchor and grid else "")
        tag = "a" if target else "div"
        # Кнопки меняют слой блока: наложения в макете иначе не разобрать.
        parts.append(
            f'<{tag} class="mockup-box" id="{_escape(box.box_id)}"{target} '
            f'data-z="{box.z}" '
            f'style="left:{box.left}%;top:{box.top}%;'
            f'width:{box.width}%;height:{box.height}%;background:{box.fill};'
            f'border-color:{box.border};z-index:{box.z}"{tooltip}>'
            f'<span class="mockup-box-label">{_escape(box.label)}</span>'
            '<span class="mockup-raise" role="button" tabindex="0" '
            'title="На передний план" aria-label="На передний план">⤒</span>'
            '<span class="mockup-back" role="button" tabindex="0" '
            'title="На задний план" aria-label="На задний план">⤓</span>'
            f'</{tag}>'
        )
    parts.append("</div>")
    note = ("Блоки расположены пропорционально координатам листа "
            f"({page.size}). Цвет — семейство визуала, номер — как в структуре. "
            + ("Клик по блоку ведёт к строке в структуре листа. "
               if grid else "")
            + "Кнопка ⤒ поднимает блок на передний план, ⤓ — отправляет "
              "на задний.")
    parts.append(f'<p class="mockup-note">{_escape(note)}</p>')
    return "".join(parts)


def _escape(text: str) -> str:
    import html

    return html.escape(str(text or ""), quote=True)


def render_excel_blocks(page: PageDoc) -> List[tuple]:
    """Блоки для Excel: (строка, колонка, строк, колонок, подпись, цвет, ID)."""
    columns = 40
    rows = 26
    blocks: List[tuple] = []
    for box in page_boxes(page):
        column = 1 + int(box.left / 100 * columns)
        row = 1 + int(box.top / 100 * rows)
        width = max(2, int(box.width / 100 * columns))
        height = max(1, int(box.height / 100 * rows))
        if column + width - 1 > columns:
            width = columns - column + 1
        if row + height - 1 > rows:
            height = rows - row + 1
        blocks.append((row, column, height, width, box.label, box.fill,
                       box.box_id))
    return blocks
