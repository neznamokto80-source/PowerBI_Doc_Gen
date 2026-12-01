"""Схема модели: расположение таблиц из ``DiagramLayout``.

Power BI хранит диаграмму модели отдельной частью пакета: координаты, размеры
и порядок наложения таблиц. Раздел «Схема модели» рисует её так же, как окно
«Модель»: таблицы блоками, связи — линиями.
"""
from __future__ import annotations

import html
from typing import Any, Dict, List, Optional, Sequence, Tuple

from core.schema import DiagramDoc, DiagramNodeDoc, ModelDoc, RelationshipDoc

# Цвета блоков: факты и измерения различаются, как в Power BI.
FACT_FILL = "#e8f0fb"
DIM_FILL = "#f7f2e8"
BORDER = "#8fa9c9"
LINE = "#a9b6c9"
INACTIVE_LINE = "#c9a3a0"


def _number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def parse_diagram(raw: Dict[str, Any]) -> DiagramDoc:
    """Разобрать ``DiagramLayout`` в :class:`DiagramDoc`."""
    if not isinstance(raw, dict) or not raw:
        return DiagramDoc()
    diagrams = raw.get("diagrams")
    diagram: Dict[str, Any] = {}
    if isinstance(diagrams, list):
        for item in diagrams:
            if isinstance(item, dict):
                diagram = item
                break
    elif isinstance(raw.get("nodes"), list):
        diagram = raw

    nodes: List[DiagramNodeDoc] = []
    for node in diagram.get("nodes") or []:
        if not isinstance(node, dict):
            continue
        location = node.get("location") if isinstance(node.get("location"), dict) else {}
        size = node.get("size") if isinstance(node.get("size"), dict) else {}
        table = str(node.get("nodeIndex") or node.get("name") or "")
        if not table:
            continue
        nodes.append(DiagramNodeDoc(
            table=table,
            x=_number(location.get("x")),
            y=_number(location.get("y")),
            width=_number(size.get("width")),
            height=_number(size.get("height")),
            z=int(_number(node.get("zIndex"))),
        ))
    return DiagramDoc(
        nodes=nodes,
        name=str(diagram.get("name") or ""),
        selected=str(raw.get("selectedDiagram") or ""),
        zoom=_number(diagram.get("zoomValue")) or 100.0,
        tables_locked=bool(diagram.get("tablesLocked")),
    )


def package_info(metadata: Dict[str, Any], settings: Dict[str, Any],
                 version: Any) -> Dict[str, str]:
    """Паспорт пакета: чем и когда создан файл.

    ``Metadata`` хранит признак создания (``CreatedFrom``), ``Settings`` —
    версию Power BI Desktop, ``Version`` — формат контейнера.
    """
    info: Dict[str, str] = {}
    if version:
        info["Формат пакета"] = str(version).strip()
    if isinstance(metadata, dict):
        created = metadata.get("CreatedFrom")
        if created:
            info["Создан из"] = str(created)
        release = metadata.get("CreatedFromRelease")
        if release:
            info["Релиз создания"] = str(release)
    if isinstance(settings, dict):
        queries = settings.get("QueriesSettings")
        if isinstance(queries, dict) and queries.get("Version"):
            info["Версия Power BI Desktop"] = str(queries["Version"])
    return info


def layout_metrics(diagram: DiagramDoc) -> Tuple[float, float]:
    """Ширина и высота диаграммы по крайним блокам."""
    if not diagram.nodes:
        return 0.0, 0.0
    width = max(node.x + node.width for node in diagram.nodes)
    height = max(node.y + node.height for node in diagram.nodes)
    return width, height


def layout_bounds(diagram: DiagramDoc) -> Tuple[float, float, float, float]:
    """Границы блоков без пустых полей слева и сверху."""
    if not diagram.nodes:
        return 0.0, 0.0, 0.0, 0.0
    left = min(node.x for node in diagram.nodes)
    top = min(node.y for node in diagram.nodes)
    right = max(node.x + node.width for node in diagram.nodes)
    bottom = max(node.y + node.height for node in diagram.nodes)
    return left, top, right, bottom


def _escape(text: Any) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def _node_order(diagram: DiagramDoc) -> List[DiagramNodeDoc]:
    return sorted(diagram.nodes, key=lambda node: (node.z, node.y, node.x,
                                                   node.table))


def _link_tip(relation: RelationshipDoc) -> str:
    """Подсказка связи: что с чем, состояние, тип и направление."""
    return (f"{relation.from_ref} → {relation.to_ref} · {relation.state} · "
            f"{relation.type_label} · {relation.direction_label}")


def _links(diagram: DiagramDoc, model: ModelDoc,
           inner: Sequence[RelationshipDoc]) -> str:
    """Линии связей между блоками; неактивные — штриховой линией.

    У каждой линии есть подсказка с парой полей, состоянием, типом связи и
    направлением фильтра: по рисунку это не прочитать, а связи на схеме
    терялись.
    """
    boxes = {node.table.casefold(): node for node in diagram.nodes}
    parts: List[str] = []
    for relation in inner:
        source = boxes.get((relation.from_table or "").casefold())
        target = boxes.get((relation.to_table or "").casefold())
        if source is None or target is None:
            continue
        x1 = source.x + source.width / 2
        y1 = source.y + source.height / 2
        x2 = target.x + target.width / 2
        y2 = target.y + target.height / 2
        color = LINE if relation.is_active else INACTIVE_LINE
        dash = "" if relation.is_active else ' stroke-dasharray="6 4"'
        parts.append(f'<g class="pbi-diagram-link"><title>'
                     f"{_escape(_link_tip(relation))}</title>")
        # Широкая прозрачная линия — чтобы подсказка ловилась курсором.
        parts.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" '
                     f'y2="{y2:.0f}" stroke="transparent" stroke-width="10" '
                     'pointer-events="stroke"/>')
        parts.append(
            f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" '
            f'stroke="{color}" stroke-width="1.6"{dash}/>')
        parts.append("</g>")
    return "".join(parts)


def render_html(diagram: DiagramDoc, model: ModelDoc,
                anchors: Optional[Dict[str, str]] = None) -> str:
    """SVG-схема модели: блоки таблиц и связи.

    ``anchors`` — якоря строк «Источников» (имя таблицы → ``#row-src-…``):
    блок схемы ведёт на описание таблицы.
    """
    if not diagram.nodes:
        return '<p class="pbi-empty">В файле нет диаграммы модели.</p>'
    anchors = anchors or {}
    left, top, right, bottom = layout_bounds(diagram)
    width = max(right - left, 1.0)
    height = max(bottom - top, 1.0)
    # Схема рисуется в натуральных координатах: блоки сохраняют размер
    # диаграммы Power BI, а не растягиваются на всю ширину документа.
    shifted = [DiagramNodeDoc(table=node.table, x=node.x - left, y=node.y - top,
                              width=node.width, height=node.height, z=node.z)
               for node in diagram.nodes]
    canvas = DiagramDoc(nodes=shifted, name=diagram.name,
                        selected=diagram.selected, zoom=diagram.zoom,
                        tables_locked=diagram.tables_locked)
    facts = {table.name.casefold() for table in model.tables
             if table.columns and not table.measures}
    parts: List[str] = [
        f'<div class="pbi-diagram"><svg viewBox="0 0 {width:.0f} {height:.0f}" '
        f'width="{width:.0f}" height="{height:.0f}" '
        'xmlns="http://www.w3.org/2000/svg">',
        _links(canvas, model, model.relationships),
    ]
    for node in _node_order(canvas):
        fill = FACT_FILL if node.table.casefold() in facts else DIM_FILL
        label = _escape(node.table)
        href = anchors.get(node.table.casefold(), "")
        parts.append(
            f'<a href="{_escape(href)}" class="pbi-diagram-node">'
            if href else '<g class="pbi-diagram-node">')
        parts.append(
            f'<rect x="{node.x:.0f}" y="{node.y:.0f}" width="{node.width:.0f}" '
            f'height="{node.height:.0f}" rx="3" fill="{fill}" '
            f'stroke="{BORDER}" stroke-width="1.2"/>')
        parts.append(
            f'<text x="{node.x + 8:.0f}" y="{node.y + 18:.0f}" '
            f'font-size="12" font-family="Segoe UI, Arial" fill="#1f2a37">'
            f'{label}</text>')
        parts.append("</a>" if href else "</g>")
    parts.append("</svg></div>")
    parts.append(
        '<p class="mockup-note">Таблицы расположены как на диаграмме модели '
        f'Power BI{"" if not diagram.name else f" («{_escape(diagram.name)}»)"}. '
        'Связи — линии между блоками, неактивные — штриховой линией; '
        "наведите курсор на линию: пара полей, состояние, тип и "
        "направление фильтра.</p>")
    return "".join(parts)


def rows(diagram: DiagramDoc,
         relations: Sequence[RelationshipDoc] = ()) -> List[List[str]]:
    """Строки схемы для Excel: положение таблиц в координатах диаграммы."""
    linked = {(relation.from_table or "").casefold() for relation in relations}
    linked |= {(relation.to_table or "").casefold() for relation in relations}
    result: List[List[str]] = []
    for node in _node_order(diagram):
        result.append([
            node.table,
            f"{node.x:.0f}",
            f"{node.y:.0f}",
            f"{node.width:.0f}",
            f"{node.height:.0f}",
            str(node.z),
            "Да" if node.table.casefold() in linked else "Нет",
        ])
    return result
