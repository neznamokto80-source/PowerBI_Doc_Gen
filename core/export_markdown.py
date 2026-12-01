"""Документация как код: Markdown-выгрузка в репозиторий.

Один стабильный ``.md`` на отчёт: тот же состав разделов, что в Excel и HTML,
но в текстовом виде — изменения видны в ``git diff`` при ревью.
"""
from __future__ import annotations

import os
from typing import List, Optional, Sequence

from core.document import Block, Section, build_document, cell_text
from core.schema import AnalysisResult


def _md(value: object) -> str:
    """Текст ячейки для Markdown: без переводов строк и без «|»."""
    text = cell_text(value).replace("|", "\\|")
    return " ".join(text.split()) or "—"


def _code(value: object) -> str:
    """Многострочное значение в блоке кода."""
    text = cell_text(value).rstrip()
    if "\n" not in text:
        return f"`{text}`" if text and text != "—" else "—"
    return "```\n" + text + "\n```"


def _table(section: Section, rows: Sequence[Sequence[object]]) -> List[str]:
    if not rows:
        return []
    headers = section.headers or [f"Колонка {index + 1}"
                                  for index in range(len(rows[0]))]
    lines = ["| " + " | ".join(_md(header) for header in headers) + " |",
             "|" + "|".join("---" for _ in headers) + "|"]
    code_columns = {
        index for index, header in enumerate(headers)
        if header.startswith("Формула") or header in {
            "DAX-выражение", "Выражение M", "Как создается",
            "Правило RLS", "Правило",
        }
    }
    for row in rows:
        cells = []
        for index in range(len(headers)):
            value = row[index] if index < len(row) else ""
            cells.append(_code(value) if index in code_columns and "\n" in cell_text(value)
                         else _md(value))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def _block(section: Section, block: Block, level: int) -> List[str]:
    lines: List[str] = []
    if block.title:
        lines.append("")
        lines.append("#" * min(level, 6) + " " + block.title)
    if block.note:
        lines.append("")
        lines.append(f"_{block.note}_")
    if block.subtitle:
        lines.append("")
        lines.append(block.subtitle)
    if block.rows:
        lines.append("")
        lines.extend(_table(section, block.rows))
    for child in block.blocks:
        lines.extend(_block(section, child, level + 1))
    return lines


def build_markdown(result: AnalysisResult,
                   sections: Optional[Sequence[Section]] = None) -> str:
    """Markdown-документ по разбору отчёта."""
    # Макетов в Markdown нет, поэтому визуалы остаются отдельным разделом:
    # в HTML и Excel их строки и поля выводит структура листа.
    sections = (list(sections) if sections is not None
                else build_document(result, mockup="none"))
    lines: List[str] = [f"# {result.title}", ""]
    lines.append(f"- Файл: `{result.file_name}`")
    lines.append(f"- Тип: {result.file_kind}")
    counters = result.counters()
    lines.append(
        f"- Состав: таблиц — {counters['tables']}, столбцов — "
        f"{counters['columns']}, мер — {counters['measures']}, "
        f"связей — {counters['relationships']}")
    if result.warnings:
        lines.extend(["", "## Предупреждения", ""])
        lines.extend(f"- {warning}" for warning in result.warnings)

    for section in sections:
        lines.extend(["", f"## {section.name}", ""])
        for block in section.blocks:
            lines.extend(_block(section, block, 3))
    return "\n".join(lines).rstrip() + "\n"


def export_markdown(result: AnalysisResult, path: str) -> str:
    """Записать Markdown-документ в файл UTF-8 и вернуть путь."""
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(build_markdown(result))
    return path


def default_markdown_name(result: AnalysisResult) -> str:
    """Стабильное имя файла — удобно для репозитория и ``git diff``."""
    return f"docs_{result.stem or 'report'}.md"
