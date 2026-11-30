"""Выгрузка документации в HTML-фрагмент для Confluence.

Формат повторяет принятый в BO DocGen: ``<style>`` плюс один
``<div class="pbi-wrap">`` без ``<html>/<head>/<body>`` — Confluence сохраняет
макрос как текст, поэтому разметка и стили самодостаточны. Тот же файл
открывается локально в браузере.
"""
from __future__ import annotations

import html
import os
from datetime import datetime
from typing import Any, List, Optional, Sequence, Tuple

from core.document import Link, RichText, Section, build_document, cell_text, row_anchor
from core.mockup_grid import (
    KIND_HEADER,
    KIND_NOTE,
    KIND_ROW,
    KIND_SECTION,
    KIND_ZONE,
    build_grid,
)
from core.mockup_positional import render_html as render_positional
from core.schema import AnalysisResult, PageDoc

_STYLE = """
  .pbi-wrap{font-family:"Segoe UI",Arial,Calibri,sans-serif;color:#1f2937;line-height:1.6;
    max-width:none;width:100%;margin:0;padding:0;background:#fff}
  .pbi-wrap *{box-sizing:border-box}
  .pbi-header{background:#001a3d;background:linear-gradient(120deg,#001a3d,#004b8f);
    color:#fff;padding:26px 28px;border-radius:10px;margin-bottom:18px}
  .pbi-header h1{margin:0 0 6px;font-size:25px;color:#fff}
  .pbi-header p{margin:0;color:#cfe0f2;font-size:14px}
  .pbi-badge{display:inline-block;background:rgba(255,255,255,.16);
    border:1px solid rgba(255,255,255,.35);padding:2px 10px;border-radius:20px;
    font-size:12px;margin:6px 8px 0 0}
  .pbi-layout{display:grid;grid-template-columns:minmax(0,1fr) 285px;gap:26px;align-items:start}
  .pbi-content{background:#fff;border:1px solid #dfe3e8;border-radius:10px;
    padding:26px 28px;min-width:0}
  .pbi-content section{margin-bottom:38px;min-width:0}
  .pbi-content h2{font-size:21px;color:#00325f;border-bottom:2px solid #0078d4;
    padding-bottom:8px;margin:0 0 14px}
  .pbi-content h3{font-size:15px;color:#0b3d66;margin:18px 0 8px}
  .pbi-content a{color:#0078d4}
  .pbi-empty{border-left:4px solid #0078d4;background:#e7f1fa;padding:9px 13px;
    border-radius:0 6px 6px 0;margin:13px 0;font-size:13.5px}
  .pbi-wrap table{border-collapse:collapse;width:100%;font-size:13.5px;margin:12px 0}
  .pbi-wrap th,  .pbi-wrap td{border:1px solid #dfe3e8;padding:7px 9px;
    text-align:left;vertical-align:top;overflow-wrap:anywhere}
  .pbi-wrap th{background:#e7f1fa;color:#00325f}
  .pbi-wrap tr:nth-child(even) td{background:#fafbfc}
  .pbi-content tr:target td{background:#fff3c4}
  .pbi-content :target{scroll-margin-top:14px}
  .pbi-code{margin:0;font-family:Consolas,monospace;font-size:11.5px;
    white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;
    max-width:100%;color:#1f2430}
  .pbi-wrap .mockup-grid{table-layout:fixed;border-collapse:collapse;width:100%;background:#fff}
  .pbi-wrap .mockup-grid td{border:1px solid #c9ced6;padding:4px 6px;
    vertical-align:middle;min-height:20px}
  .pbi-wrap .mockup-zone{background:#e2efda;color:#0b3d66;font-weight:600}
  .pbi-wrap .mockup-section{background:#f2f2f2;color:#1f2430;font-weight:600}
  .pbi-wrap .mockup-h{background:#bdd7ee;color:#0b3d66;font-weight:600}
  .pbi-wrap .mockup-cell{color:#0b64a0;font-family:Consolas,monospace;font-size:11px;
    white-space:pre-wrap}
  .pbi-wrap .mockup-group{background:#d9e1f2;color:#1f2430;font-weight:600;font-size:11px}
  .pbi-wrap .mockup-empty{border:0;background:transparent;padding:0}
  .pbi-wrap .mockup-note{color:#6b7280;font-size:11px;margin:8px 0 0}
  .mockup-canvas{position:relative;width:100%;border:1px solid #c9ced6;
    background:#fff;overflow:hidden;margin:10px 0}
  .mockup-box{position:absolute;border:1px solid;border-radius:3px;overflow:hidden;
    padding:1px 2px;font-size:9px;line-height:1.15}
  .mockup-canvas a.mockup-box{display:block;text-decoration:none;color:inherit}
  .mockup-canvas a.mockup-box:hover{border-color:#0078d4;
    box-shadow:0 0 0 2px rgba(0,120,212,.25);z-index:2}
  .mockup-box-label{display:block;font-weight:600;color:#1f2430;white-space:nowrap;
    overflow:hidden;text-overflow:ellipsis}
  .mockup-box-type{display:block;color:#5b6472;font-size:8px;white-space:nowrap;
    overflow:hidden;text-overflow:ellipsis}
  .pbi-toc{background:#fff;border:1px solid #dfe3e8;border-radius:10px;padding:16px 14px}
  .pbi-toc h2{margin:0 0 10px;font-size:14px;color:#00325f;text-transform:uppercase;
    letter-spacing:.4px}
  .pbi-toc ol{list-style:none;margin:0;padding:0;border-top:1px solid #dfe3e8}
  .pbi-toc a{display:block;padding:6px 9px;border-radius:6px;color:#374151;
    font-size:13px;text-decoration:none;border-left:3px solid transparent}
  .pbi-toc a:hover{background:#e7f1fa;color:#00325f}
  .pbi-footer{color:#6b7280;font-size:12.5px;padding:8px 4px 20px}
  @media (max-width:900px){
    .pbi-layout{grid-template-columns:1fr}
    .pbi-toc{order:-1}
  }
""".strip("\n")

_LAYOUT_STYLE = ("display:grid;grid-template-columns:minmax(0,1fr) 285px;"
                 "gap:26px;align-items:start;")
_TOC_STYLE = ("position:sticky;top:14px;background:#fff;border:1px solid #dfe3e8;"
              "border-radius:10px;padding:16px 14px;")

GRID_CLASSES = {
    KIND_ZONE: "mockup-zone",
    KIND_SECTION: "mockup-section",
    KIND_HEADER: "mockup-h",
    KIND_ROW: "mockup-cell",
    KIND_NOTE: "mockup-group",
}


def _escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _cell_html(value: Any, code: bool = False) -> str:
    """Ячейка таблицы: текст, ссылка или несколько фрагментов."""
    if isinstance(value, RichText):
        return "".join(_cell_html(part, code) for part in value.parts)
    if isinstance(value, Link):
        return f'<a href="{_escape(value.href)}">{_escape(value.text)}</a>'
    text = cell_text(value)
    if text == "—":
        return "—"
    if code and "\n" in text:
        return f'<pre class="pbi-code">{_escape(text)}</pre>'
    return _escape(text).replace("\n", "<br>")


def _table_html(section: Section) -> str:
    if not section.rows:
        return '<p class="pbi-empty">Нет строк</p>'
    head = "".join(f"<th>{_escape(header)}</th>" for header in section.headers)
    code_columns = {
        index for index, header in enumerate(section.headers)
        if header in {"Формула (DAX)", "Формула (если вычисляемый)",
                      "Как создается", "DAX-выражение", "Выражение M",
                      "Правило RLS"}
    }
    body: List[str] = []
    for row in section.rows:
        anchor = row_anchor(row)
        anchor_attr = f' id="{_escape(anchor)}"' if anchor else ""
        cells = "".join(
            f"<td>{_cell_html(value, index in code_columns)}</td>"
            for index, value in enumerate(row)
        )
        body.append(f"<tr{anchor_attr}>{cells}</tr>")
    return (f"<table><thead><tr>{head}</tr></thead>"
            f"<tbody>{''.join(body)}</tbody></table>")


def _grid_html(page: PageDoc) -> str:
    rows = build_grid(page)
    if not rows:
        return '<p class="pbi-empty">Нет строк</p>'
    parts: List[str] = ['<table class="mockup-grid"><tbody>']
    for grid_row in rows:
        css = GRID_CLASSES.get(grid_row.kind, "mockup-cell")
        if grid_row.kind == KIND_ZONE:
            parts.append(f'<tr><td class="{css}" colspan="6">'
                         f'{_escape(" · ".join(grid_row.cells))}</td></tr>')
            continue
        if grid_row.kind == KIND_NOTE:
            parts.append(f'<tr><td class="{css}" colspan="6">'
                         f'{_escape(" · ".join(cell for cell in grid_row.cells if cell))}'
                         f"</td></tr>")
            continue
        cells: List[str] = []
        for cell_index, value in enumerate(grid_row.cells):
            if not value:
                cells.append('<td class="mockup-empty"></td>')
            elif cell_index == 1 and grid_row.visual_id:
                cells.append(
                    f'<td class="{css}"><a href="#row-VIS-'
                    f'{_escape(grid_row.visual_id)}">{_escape(value)}</a></td>')
            else:
                cells.append(f'<td class="{css}">{_escape(value)}</td>')
        row_id = (f' id="grid-VIS-{_escape(grid_row.visual_id)}"'
                  if grid_row.kind == KIND_SECTION and grid_row.visual_id else "")
        parts.append(f"<tr{row_id}>" + "".join(cells) + "</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def _mockup_html(page: PageDoc, mode: str) -> str:
    """Блоки макета: сначала расположение, затем структура."""
    parts: List[str] = []
    if mode in ("both", "positional"):
        parts.append("<h3>Расположение</h3>")
        parts.append(render_positional(page))
    if mode in ("both", "grid"):
        parts.append("<h3>Структура</h3>")
        parts.append(_grid_html(page))
    return "".join(parts)


def build_html(result: AnalysisResult, sections: Optional[Sequence[Section]] = None,
               title: str = "", focus: str = "",
               mockup: str = "both") -> str:
    """Собрать HTML-фрагмент документа (без ``<html>/<body>``)."""
    if sections is None:
        sections = build_document(result, focus)

    # Табличные разделы, затем макеты листов: из расположения — в строку
    # структуры, из структуры — к визуалу, из поля — к столбцу или мере.
    entries: List[Tuple[str, str]] = []
    for section in sections:
        entries.append((section.name, _table_html(section)))
    if mockup != "none" and result.report.has_report_layer:
        for page in result.report.pages:
            entries.append((f"Макет листа: {page.name}", _mockup_html(page, mockup)))

    doc_title = title or result.title
    stamp = result.generated_at or datetime.now().strftime("%d.%m.%Y %H:%M")
    nav: List[str] = []
    body: List[str] = []
    for index, (name, content) in enumerate(entries, start=1):
        anchor = f"sec-{index}"
        nav.append(f'<li><a href="#{anchor}">{_escape(name)}</a></li>')
        body.append(f'<section id="{anchor}"><h2>{_escape(name)}</h2>{content}</section>')

    badges = "".join(
        f'<span class="pbi-badge">{_escape(value)}</span>' for value in (
            f"Файл: {result.file_name}",
            f"Разделов: {len(entries)}",
            f"Экспорт {stamp}",
        ))

    footer = "Документация сформирована из метаданных Power BI."
    if not result.report.has_report_layer:
        footer += f" {result.report.absent_reason}"

    return (
        "<style>" + _STYLE + "</style>\n\n"
        '<div class="pbi-wrap">\n\n'
        '  <div class="pbi-header">\n'
        f"    <h1>{_escape(doc_title)}</h1>\n"
        "    <p>Документация по отчёту · PowerBI DocGen</p>\n"
        f"    <div>{badges}</div>\n"
        "  </div>\n\n"
        '  <div class="pbi-layout" style="' + _LAYOUT_STYLE + '">\n\n'
        '    <main class="pbi-content">\n\n'
        + "\n\n".join("      " + part for part in body)
        + "\n\n    </main>\n\n"
        f'    <aside class="pbi-toc" style="{_TOC_STYLE}">\n'
        "      <h2>Содержание</h2>\n"
        '      <nav aria-label="Содержание">\n'
        f"        <ol>{''.join(nav)}</ol>\n"
        "      </nav>\n"
        "    </aside>\n\n"
        "  </div>\n\n"
        f'  <div class="pbi-footer">{_escape(footer)}</div>\n\n'
        "</div>\n"
    )


def export_html(result: AnalysisResult, path: str, focus: str = "",
                mockup: str = "both", title: str = "") -> str:
    """Записать HTML-фрагмент в файл UTF-8 и вернуть путь."""
    content = build_html(result, title=title or result.title,
                         focus=focus, mockup=mockup)
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    return path


def default_html_name(result: AnalysisResult) -> str:
    """Имя файла по умолчанию: ``pbi_report_<файл>_<дата>.html``."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"pbi_report_{result.stem or 'report'}_{stamp}.html"
