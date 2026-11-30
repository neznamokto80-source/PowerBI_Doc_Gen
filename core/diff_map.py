"""Карта изменений на макете листа.

Поверх позиционного макета подсвечиваются изменённые визуалы: добавленные —
зелёным, изменённые — жёлтым, удалённые — красным. Для Excel — таблица
«Лист · Статус · Визуал · Что изменилось · Положение».
"""
from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from core.diff import ADDED, CHANGED, REMOVED
from core.mockup_positional import Box, page_boxes
from core.schema import PageDoc

MAP_NAME = "Карта изменений"

STATUS_COLORS = {
    ADDED: ("#e2efda", "#548235"),
    CHANGED: ("#fff2cc", "#bf9000"),
    REMOVED: ("#fce4ec", "#c00000"),
}


@dataclass
class VisualChange:
    """Изменение визуала на листе."""

    status: str
    label: str
    detail: str
    box: Box


def _visual_key(page: PageDoc, visual: Any) -> Tuple[Any, ...]:
    """Ключ визуала — тот же, что в сравнении: заголовок или место."""
    title = (visual.title or "").strip()
    if title:
        return (page.name.casefold(), "t:" + title.casefold())
    return (page.name.casefold(), "p:" + visual.visual_type.casefold()
            + f"@{round(visual.x)},{round(visual.y)}")


def _fields_signature(visual: Any) -> str:
    return ", ".join(f"{item.role}:{item.field}" for item in visual.fields)


def _diff_detail(old: Any, new: Any) -> str:
    parts: List[str] = []
    if old.visual_type != new.visual_type:
        parts.append(f"тип: {old.visual_type} → {new.visual_type}")
    if old.placement != new.placement:
        parts.append(f"положение: {old.placement} → {new.placement}")
    if _fields_signature(old) != _fields_signature(new):
        parts.append("поля")
    if (old.title or "") != (new.title or ""):
        parts.append(f"заголовок: {old.title or '—'} → {new.title or '—'}")
    return "; ".join(parts)


def _indexed(page: PageDoc) -> Dict[Tuple[Any, ...], Tuple[Any, Box]]:
    """Визуалы листа с блоками макета: ключ → (визуал, блок)."""
    boxes = page_boxes(page)
    found: Dict[Tuple[Any, ...], Tuple[Any, Box]] = {}
    seen: Dict[Tuple[Any, ...], int] = {}
    for visual, box in zip(page.visuals, boxes):
        base = _visual_key(page, visual)
        seen[base] = seen.get(base, 0) + 1
        key = base if seen[base] == 1 else base + (seen[base],)
        found[key] = (visual, box)
    return found


def page_changes(diff: Any) -> List[Tuple[PageDoc, List[VisualChange]]]:
    """Изменения по листам: ``(лист, изменения)``.

    Лист берётся из новой версии; полностью удалённый лист — из старой,
    чтобы его визуалы тоже попали на карту.
    """
    old = getattr(diff, "old", None)
    new = getattr(diff, "new", None)
    if old is None and new is None:
        return []

    old_pages = {page.name.casefold(): page
                 for page in (old.report.pages if old is not None else [])}
    new_pages = {page.name.casefold(): page
                 for page in (new.report.pages if new is not None else [])}
    names = list(new_pages)
    names += [name for name in old_pages if name not in new_pages]

    result: List[Tuple[PageDoc, List[VisualChange]]] = []
    for name in names:
        old_page = old_pages.get(name)
        new_page = new_pages.get(name)
        old_items = _indexed(old_page) if old_page is not None else {}
        new_items = _indexed(new_page) if new_page is not None else {}
        changes: List[VisualChange] = []

        for key, (visual, box) in new_items.items():
            if key not in old_items:
                changes.append(VisualChange(ADDED, box.label, "новый визуал", box))
                continue
            old_visual, _old_box = old_items[key]
            detail = _diff_detail(old_visual, visual)
            if detail:
                changes.append(VisualChange(CHANGED, box.label, detail, box))

        for key, (visual, box) in old_items.items():
            if key in new_items:
                continue
            changes.append(VisualChange(REMOVED, box.label, "визуал удалён", box))

        if changes:
            result.append((new_page or old_page, changes))
    return result


def has_changes(diff: Any) -> bool:
    return bool(page_changes(diff))


def _escape(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def render_html(diff: Any) -> str:
    """HTML карты изменений: контейнеры листов с подсвеченными блоками."""
    pages = page_changes(diff)
    if not pages:
        return ""
    parts: List[str] = [
        '<p class="mockup-note">На макете подсвечены добавленные (зелёные), '
        "изменённые (жёлтые) и удалённые (красные) визуалы.</p>"
    ]
    for page, changes in pages:
        width = page.width or 1280
        height = page.height or 720
        parts.append(f"<h3>Лист: {_escape(page.name)}</h3>")
        parts.append(
            f'<div class="mockup-canvas" style="aspect-ratio:{width:g} / '
            f'{height:g}">')
        for change in changes:
            fill, border = STATUS_COLORS.get(change.status, ("#f2f2f2", "#c9ced6"))
            box = change.box
            tooltip = f"{change.status}: {change.label}"
            if change.detail:
                tooltip += f" ({change.detail})"
            parts.append(
                f'<div class="mockup-box" title="{_escape(tooltip)}" '
                f'style="left:{box.left}%;top:{box.top}%;width:{box.width}%;'
                f'height:{box.height}%;background:{fill};border-color:{border};'
                'border-width:2px">'
                f'<span class="mockup-box-label">{_escape(change.label)}</span>'
                f'<span class="mockup-box-type">{_escape(change.status)}</span>'
                "</div>")
        parts.append("</div>")
        legend: List[str] = []
        for status in (ADDED, CHANGED, REMOVED):
            count = sum(1 for item in changes if item.status == status)
            if count:
                legend.append(f"{status}: {count}")
        if legend:
            parts.append(f'<p class="mockup-note">{_escape(" · ".join(legend))}</p>')
    return "".join(parts)


def excel_rows(diff: Any) -> List[List[Any]]:
    """Строки листа «Карта изменений» для Excel."""
    rows: List[List[Any]] = []
    for page, changes in page_changes(diff):
        for change in changes:
            rows.append([
                page.name,
                change.status,
                change.label,
                change.detail or "—",
                change.box.title or "—",
            ])
    return rows


def build_section(diff: Any):
    """Раздел карты изменений для Excel-книги сравнения."""
    from core.document import Section

    rows = excel_rows(diff)
    if not rows:
        return None
    section = Section(MAP_NAME, ["Лист", "Статус", "Визуал",
                                 "Что изменилось", "Поля"])
    for row in rows:
        section.add(row)
    return section
