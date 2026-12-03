"""Предпросмотр макета с иконками визуалов Power BI.

Скрипт не меняет рабочий экспорт: он собирает отдельную HTML-страницу по
реальному ``.pbit``, чтобы можно было посмотреть, как значки встанут в блоки
макета и как читаются типы срезов.

Запуск:
    PYTHONPATH=. python tools/preview_mockup_icons.py [файл.pbit] [out.html]
"""
from __future__ import annotations

import html
import os
import sys
from typing import List, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.analyzer import analyze  # noqa: E402
from core.mockup_positional import page_boxes  # noqa: E402
from core.schema import AnalysisResult, VisualDoc  # noqa: E402
from core.visual_icons import (  # noqa: E402
    is_slicer,
    slicer_type_label,
    visual_icon_svg,
)

DEFAULT_SOURCE = r"C:\temp\_pbit\примеры\Аналитика продаж.pbit"
DEFAULT_OUTPUT = os.path.join("docs", "preview", "mockup_icons.html")

CSS = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#eef3f8;color:#1f2937;
  font-family:"Segoe UI",Arial,Calibri,sans-serif;line-height:1.45}
.wrap{max-width:1480px;margin:0 auto;padding:28px 26px 48px}
header{background:linear-gradient(120deg,#001a3d,#004b8f);color:#fff;
  border-radius:12px;padding:24px 28px;margin-bottom:22px}
header h1{margin:0 0 6px;font-size:24px}
header p{margin:0;color:#cfe0f2;font-size:14px;max-width:900px}
.badge{display:inline-block;background:rgba(255,255,255,.16);
  border:1px solid rgba(255,255,255,.35);padding:2px 10px;border-radius:20px;
  font-size:12px;margin:10px 8px 0 0}
section{background:#fff;border:1px solid #dfe3e8;border-radius:12px;
  padding:20px 22px;margin:0 0 22px;box-shadow:0 1px 2px rgba(15,40,70,.04)}
h2{margin:0 0 4px;font-size:19px;color:#00325f}
.sub{color:#5b6472;font-size:13px;margin:0 0 14px}
.canvas{position:relative;width:100%;border:1px solid #c9ced6;
  background:#fff;overflow:hidden;border-radius:4px;margin:12px 0 4px}
.box{position:absolute;border:1px solid;border-radius:3px;overflow:hidden;
  padding:2px 3px;font-size:9px;line-height:1.15}
.head{display:flex;align-items:flex-start;gap:3px;min-width:0;position:relative;z-index:2}
.head .icon{flex:0 0 auto;width:20px;height:20px;background:#fff;
  border-radius:4px;overflow:hidden;box-shadow:0 0 0 1px rgba(31,78,121,.14)}
.head .icon svg{display:block;width:100%;height:100%}
.label{font-weight:600;white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis;min-width:0;text-shadow:0 0 2px #fff,0 0 2px #fff}
.big-icon{position:absolute;left:50%;top:53%;transform:translate(-50%,-50%);
  pointer-events:none;background:#fff;border-radius:12px;overflow:hidden;
  box-shadow:0 0 0 1px rgba(31,78,121,.14),0 2px 8px rgba(31,78,121,.08)}
.big-icon svg{display:block;width:100%;height:100%}
.slicer{display:block;position:absolute;left:3px;right:3px;bottom:2px;
  color:#3f6212;font-size:8px;font-weight:600;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
.type{display:block;color:#5b6472;font-size:7px;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
.note{color:#6b7280;font-size:12px;margin:8px 0 0}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{border:1px solid #dfe3e8;padding:7px 9px;text-align:left;vertical-align:top}
th{background:#e7f1fa;color:#00325f}
tr:nth-child(even) td{background:#fafbfc}
code{font-family:Consolas,monospace;font-size:11.5px;color:#0b3d66}
.icons{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));
  gap:10px;margin-top:12px}
.icon-card{display:flex;align-items:center;gap:10px;border:1px solid #dfe3e8;
  border-radius:8px;padding:9px 11px;background:#fbfcfe}
.icon-card .pic{width:30px;height:30px;flex:0 0 auto}
.icon-card .pic svg{display:block;width:100%;height:100%}
.icon-card .empty{width:30px;height:30px;border:1px dashed #b9c6d6;
  border-radius:6px;flex:0 0 auto}
.icon-card b{display:block;font-size:12.5px}
.icon-card span{display:block;color:#5b6472;font-size:11.5px}
.warn{background:#fff7ed;border-left:4px solid #d97706;padding:9px 12px;
  border-radius:0 6px 6px 0;color:#7c2d12;font-size:12.5px;margin:10px 0}
.scales{display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap;margin-top:14px}
.scale-item{text-align:center;color:#5b6472;font-size:11px}
.scale-chip{background:#fff;border:1px solid #d6d2cf;border-radius:10px;
  padding:5px;box-sizing:border-box;margin:0 auto 5px}
.scale-chip svg{display:block;width:100%;height:100%}
"""


def _esc(text: object) -> str:
    return html.escape(str(text or ""), quote=True)


def _icon_size(box, page_height: float) -> int:
    """Размер значка в пикселях под высоту блока на листе."""
    height_px = max(box.height / 100 * (page_height or 720), 1)
    width_px = max(box.width / 100 * 1280, 1)
    return int(max(15, min(72, min(width_px, height_px) * 0.32)))


def _box_html(page, box, visual: VisualDoc) -> str:
    icon = visual_icon_svg(visual.visual_type)
    size = _icon_size(box, page.height)
    compact = box.height / 100 * (page.height or 720) < 70
    style = (
        f"left:{box.left}%;top:{box.top}%;width:{box.width}%;"
        f"height:{box.height}%;background:{box.fill};"
        f"border-color:{box.border};z-index:{box.z}"
    )
    tooltip = box.title or box.label
    if is_slicer(visual.visual_type):
        tooltip += f" · срез: {slicer_type_label(visual.selection_mode)}"
    if compact:
        head_icon = (
            f'<span class="icon">{icon}</span>' if icon else ""
        )
        head = (
            '<div class="head">'
            f'{head_icon}<span class="label">{_esc(box.label)}</span>'
            "</div>"
        )
        big = ""
    else:
        head = f'<span class="label">{_esc(box.label)}</span>'
        big = (
            f'<span class="big-icon" style="width:{size}px;height:{size}px">'
            f"{icon}</span>" if icon else ""
        )
    slicer = ""
    if is_slicer(visual.visual_type):
        label = slicer_type_label(visual.selection_mode) or "не указан"
        slicer = f'<span class="slicer">Срез: {_esc(label)}</span>'
    kind = ""
    if compact:
        kind = f'<span class="type">{_esc(visual.visual_type)}</span>'
    return (
        f'<div class="box" style="{style}" title="{_esc(tooltip)}">'
        f"{head}{big}{kind}{slicer}</div>"
    )


def _page_html(page) -> str:
    visual_by_id = {visual.visual_id: visual for visual in page.visuals}
    parts = [
        f"<h2>Лист: {_esc(page.name)}</h2>",
        f'<p class="sub">Размер: {_esc(page.size)} · визуалов: '
        f"{len(page.visuals)}</p>",
        f'<div class="canvas" style="aspect-ratio:{page.width or 1280:g} / '
        f'{page.height or 720:g}">',
    ]
    for box in page_boxes(page):
        visual = visual_by_id.get(box.visual_id)
        if visual is not None:
            parts.append(_box_html(page, box, visual))
    parts.append("</div>")
    return "".join(parts)


def _slicer_rows(result: AnalysisResult) -> List[Tuple[str, str, str, str, str]]:
    rows: List[Tuple[str, str, str, str, str]] = []
    for page in result.report.pages:
        for visual in page.visuals:
            if not is_slicer(visual.visual_type):
                continue
            fields = "; ".join(
                item.display_name or item.field or item.query_ref
                for item in visual.fields
            )
            raw = visual.selection_mode or "—"
            title = visual.title or (f"Срез по {fields}" if fields else "Срез")
            rows.append((
                page.name,
                title,
                fields or "—",
                raw,
                slicer_type_label(visual.selection_mode) or "не указан",
            ))
    return rows


def _slicer_table(rows: List[Tuple[str, str, str, str, str]]) -> str:
    if not rows:
        return '<p class="note">В отчёте нет срезов.</p>'
    body = "".join(
        "<tr>"
        f"<td>{_esc(page)}</td><td>{_esc(title)}</td>"
        f"<td>{_esc(fields)}</td><td><code>{_esc(raw)}</code></td>"
        f"<td><b>{_esc(label)}</b></td>"
        "</tr>"
        for page, title, fields, raw, label in rows
    )
    return (
        "<table><thead><tr><th>Лист</th><th>Срез</th><th>Поле</th>"
        "<th>Значение в Layout</th><th>Вид среза</th></tr></thead>"
        f"<tbody>{body}</tbody></table>"
    )


def _icons_legend(result: AnalysisResult) -> str:
    seen = {}
    for page in result.report.pages:
        for visual in page.visuals:
            seen.setdefault(visual.visual_type, 0)
            seen[visual.visual_type] += 1
    cards = []
    for visual_type, count in sorted(seen.items()):
        icon = visual_icon_svg(visual_type)
        pic = (f'<span class="pic">{icon}</span>' if icon
               else '<span class="empty" title="Значка нет"></span>')
        state = "есть значок" if icon else "значка нет — блок остаётся пустым"
        cards.append(
            f'<div class="icon-card">{pic}<span><b>{_esc(visual_type)}</b>'
            f"<span>{state} · на листах: {count}</span></span></div>"
        )
    return '<div class="icons">' + "".join(cards) + "</div>"


def _scale_demo() -> str:
    """Один значок в разных размерах: проверка масштабирования SVG."""
    icon = visual_icon_svg("columnChart")
    items = []
    for size in (16, 24, 32, 48, 72, 96):
        pad = 2 if size < 32 else 6
        items.append(
            f'<div class="scale-item"><div class="scale-chip" '
            f'style="width:{size + pad * 2}px;height:{size + pad * 2}px;'
            f'padding:{pad}px">{icon}</div>{size}px</div>'
        )
    return '<div class="scales">' + "".join(items) + "</div>"


def build_preview(result: AnalysisResult, source: str) -> str:
    pages = "".join(_page_html(page) for page in result.report.pages)
    slicers = _slicer_rows(result)
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Прототип: иконки в макете Power BI</title>
<style>{CSS}</style></head>
<body><div class="wrap">
<header>
  <h1>Прототип: иконки визуалов в макете страницы</h1>
  <p>Блоки построены по реальному Report/Layout. Значок стоит в центре
  крупного блока и слева от подписи в мелком. Если значка для типа нет,
  блок остаётся пустым — без выдуманной картинки.</p>
  <span class="badge">Файл: {_esc(os.path.basename(source))}</span>
  <span class="badge">Листов: {len(result.report.pages)}</span>
  <span class="badge">Визуалов: {len(result.report.visuals)}</span>
  <span class="badge">Срезов: {len(slicers)}</span>
</header>
<section>
  <h2>Макет листов</h2>
  <p class="sub">Цвет и рамка — семейство визуала, как в текущем макете.
  Подпись и номер взяты из структуры листа.</p>
  {pages}
  <p class="note">Значок не является кнопкой и не заменяет подпись: тип
  визуала по-прежнему виден в строке структуры.</p>
</section>
<section>
  <h2>Типы срезов</h2>
  <p class="sub">Значение берётся из Layout, поле <code>objects.data.mode</code>
  (в разборе — <code>selection_mode</code>).</p>
  {_slicer_table(slicers)}
  <div class="warn">В этом примере встречаются только <code>Between</code>
  и <code>Basic</code>. Остальные подписи (Dropdown, VerticalList,
  HorizontalList, Before, After, Relative и т. д.) добавлены по схеме
  Power BI, но на реальных файлах ещё не проверялись.</div>
</section>
<section>
  <h2>Масштабирование</h2>
  <p class="sub">Один и тот же SVG-значок в разных размерах:
  <code>viewBox</code> сохраняет форму, а размер задаёт контейнер.</p>
  {_scale_demo()}
</section>
<section>
  <h2>Покрытие значков</h2>
  <p class="sub">Показаны только типы, которые есть в этом отчёте.</p>
  {_icons_legend(result)}
</section>
</div></body></html>"""


def main(argv: List[str]) -> int:
    source = argv[1] if len(argv) > 1 else DEFAULT_SOURCE
    output = argv[2] if len(argv) > 2 else DEFAULT_OUTPUT
    if not os.path.exists(source):
        print(f"Нет файла: {source}")
        return 1
    result = analyze(source)
    page = build_preview(result, source)
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    with open(output, "w", encoding="utf-8") as file:
        file.write(page)
    print(f"Готово: {output} ({len(page)} символов)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
