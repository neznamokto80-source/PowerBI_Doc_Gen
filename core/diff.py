"""Сравнение двух версий отчёта: раздел «Что изменилось».

Сопоставление идёт по естественным ключам (имена таблиц, столбцов, мер и
листов), а не по служебным ID: ID в модели присваиваются заново и при
добавлении объекта сдвигаются. Для изменённых объектов выводится по строке
на каждое изменённое поле, поэтому отчёт отвечает на вопрос «что именно
поменялось», а не только «объект изменился».
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Sequence, Tuple

from core.document import Section, cell_text
from core.schema import AnalysisResult, section_anchor

ADDED = "Добавлено"
REMOVED = "Удалено"
CHANGED = "Изменено"

HEADERS = ["Объект", "Изменение", "Поле", "Было", "Стало"]
SUMMARY_NAME = "Сводка изменений"

# (поле, как получить значение) — что сравнивается у каждого типа объектов.
_Fields = Sequence[Tuple[str, Callable[[Any], Any]]]


@dataclass
class DiffResult:
    """Результат сравнения: готовые разделы и счётчики."""

    old: AnalysisResult
    new: AnalysisResult
    sections: List[Section] = field(default_factory=list)

    @property
    def totals(self) -> Dict[str, int]:
        totals = {ADDED: 0, REMOVED: 0, CHANGED: 0}
        for section in self.sections:
            if section.name == SUMMARY_NAME:
                continue
            for row in section.rows:
                if len(row) > 1 and row[1] in totals:
                    totals[row[1]] += 1
        return totals

    @property
    def total(self) -> int:
        return sum(self.totals.values())

    @property
    def has_changes(self) -> bool:
        return self.total > 0

    def summary_line(self) -> str:
        if not self.has_changes:
            return "Изменений нет"
        totals = self.totals
        return (f"изменений: {self.total} (добавлено {totals[ADDED]}, "
                f"удалено {totals[REMOVED]}, изменено {totals[CHANGED]})")


# --------------------------------------------------------------------------- #
#  Значения
# --------------------------------------------------------------------------- #

def _flat(value: Any, limit: int = 600) -> str:
    """Текст значения одной строкой — для ячейки таблицы сравнения."""
    if value is None:
        return "—"
    text = " ".join(cell_text(value).split())
    if not text:
        return "—"
    if len(text) > limit:
        return text[: limit - 1] + "…"
    return text


def _flag(value: bool) -> str:
    return "Да" if value else "Нет"


def _visual_fields(visual: Any) -> str:
    return ", ".join(f"{item.role}: {item.field}" for item in visual.fields) or "—"


def _role_rules(role: Any) -> str:
    rules = [f"{item.table}: {item.filter}" for item in role.table_permissions]
    rules += list(role.column_permissions)
    return "; ".join(rules) or "—"


# --------------------------------------------------------------------------- #
#  Сравнение по типам
# --------------------------------------------------------------------------- #

def _tables(result: AnalysisResult) -> Dict[str, Any]:
    return {table.name.casefold(): table for table in result.model.tables}


def _columns(result: AnalysisResult) -> Dict[Tuple[str, str], Any]:
    return {(column.table.casefold(), column.name.casefold()): column
            for table in result.model.tables for column in table.columns}


def _measures(result: AnalysisResult) -> Dict[str, Any]:
    return {measure.name.casefold(): measure
            for table in result.model.tables for measure in table.measures}


def _relationships(result: AnalysisResult) -> Dict[Tuple[str, str], Any]:
    return {(relation.from_ref.casefold(), relation.to_ref.casefold()): relation
            for relation in result.model.relationships}


def _expressions(result: AnalysisResult) -> Dict[str, Any]:
    return {expression.name.casefold(): expression
            for expression in result.model.expressions}


def _roles(result: AnalysisResult) -> Dict[str, Any]:
    return {role.name.casefold(): role for role in result.model.roles}


def _pages(result: AnalysisResult) -> Dict[str, Any]:
    return {page.name.casefold(): page for page in result.report.pages}


def _visuals(result: AnalysisResult) -> Dict[Tuple[str, str], Any]:
    found: Dict[Tuple[str, str], Any] = {}
    for page in result.report.pages:
        for index, visual in enumerate(page.visuals, start=1):
            label = visual.title or visual.visual_type or f"Визуал {index}"
            found[(page.name.casefold(), label.casefold())] = visual
    return found


def _row_for(item: Any, change: str, field_name: str,
             was: Any = "", now: Any = "") -> List[Any]:
    return [item, change, field_name, _flat(was), _flat(now)]


def _compare_block(section: Section, title: str, old_items: Dict[Any, Any],
                   new_items: Dict[Any, Any], fields: _Fields,
                   label_of: Callable[[Any], Any]) -> None:
    """Добавить группу строк одного типа объектов, если есть изменения."""
    added, removed, changed = [], [], []
    for key in sorted(set(new_items) - set(old_items), key=str):
        added.append([label_of(new_items[key]), ADDED, "", "", ""])
    for key in sorted(set(old_items) - set(new_items), key=str):
        removed.append([label_of(old_items[key]), REMOVED, "", "", ""])
    for key in sorted(set(old_items) & set(new_items), key=str):
        old_item, new_item = old_items[key], new_items[key]
        for field_name, getter in fields:
            was, now = _flat(getter(old_item)), _flat(getter(new_item))
            if was != now:
                changed.append(_row_for(label_of(new_item), CHANGED,
                                        field_name, was, now))
    if not (added or removed or changed):
        return
    block = section.add_block(
        title=f"{title} · +{len(added)} / ~{len(changed)} / −{len(removed)}")
    for row in added + removed + changed:
        block.add(row)


def _label_table(table: Any) -> str:
    return table.name


def _label_column(column: Any) -> str:
    return f"{column.table}[{column.name}]"


def _label_measure(measure: Any) -> str:
    return measure.name


def _label_relation(relation: Any) -> str:
    return f"{relation.from_ref} → {relation.to_ref}"


def compare(old: AnalysisResult, new: AnalysisResult) -> DiffResult:
    """Сравнить два результата анализа и вернуть разделы «Что изменилось»."""
    sections: List[Section] = []

    plan = (
        ("Таблицы", _tables, (
            ("Описание", lambda item: item.description),
            ("Скрыта", lambda item: _flag(item.is_hidden)),
            ("Вычисляемая", lambda item: _flag(item.is_calculated)),
        ), _label_table),
        ("Столбцы", _columns, (
            ("Тип данных", lambda item: item.data_type),
            ("Формат", lambda item: item.format_string),
            ("Сортировка", lambda item: item.sort_by),
            ("Агрегация", lambda item: item.summarize_by),
            ("Формула", lambda item: item.expression),
            ("Описание", lambda item: item.description),
            ("Скрыт", lambda item: _flag(item.is_hidden)),
        ), _label_column),
        ("Меры", _measures, (
            ("Формула", lambda item: item.dax),
            ("Формат", lambda item: item.format_string),
            ("Папка", lambda item: item.display_folder),
            ("Описание", lambda item: item.description),
            ("Скрыта", lambda item: _flag(item.is_hidden)),
        ), _label_measure),
        ("Связи", _relationships, (
            ("Состояние", lambda item: item.state),
            ("Направление фильтра", lambda item: item.cross_filter),
        ), _label_relation),
        ("Листы", _pages, (
            ("Видимость", lambda item: item.visibility),
            ("Размеры", lambda item: item.size),
            ("Визуалов", lambda item: len(item.visuals)),
        ), lambda item: item.name),
        ("Визуалы", _visuals, (
            ("Тип", lambda item: item.visual_type),
            ("Положение", lambda item: item.placement),
            ("Поля", _visual_fields),
        ), lambda item: item.title or item.visual_type),
        ("Источники M", _expressions, (
            ("Выражение", lambda item: item.expression),
            ("Тип", lambda item: item.kind),
            ("Описание", lambda item: item.description),
        ), lambda item: item.name),
        ("Роли безопасности", _roles, (
            ("Разрешение модели", lambda item: item.model_permission),
            ("Правила", _role_rules),
        ), lambda item: item.name),
    )

    for title, getter, fields, label_of in plan:
        section = Section(title, HEADERS)
        section.anchor = section_anchor(title)
        _compare_block(section, title, getter(old), getter(new),
                       fields, label_of)
        if section.count:
            sections.append(section)

    summary = Section(SUMMARY_NAME, ["Параметр", "Значение"])
    summary.anchor = section_anchor(SUMMARY_NAME)
    diff = DiffResult(old=old, new=new, sections=[summary] + sections)
    summary.add(["Файл «было»", old.file_name])
    summary.add(["Файл «стало»", new.file_name])
    summary.add(["Дата сравнения",
                 datetime.now().strftime("%d.%m.%Y %H:%M")])
    totals = diff.totals
    summary.add(["Всего изменений", diff.total])
    summary.add(["Добавлено", totals[ADDED]])
    summary.add(["Удалено", totals[REMOVED]])
    summary.add(["Изменено", totals[CHANGED]])
    if not diff.has_changes:
        summary.add(["Итог", "Изменений нет"])
    return diff


# --------------------------------------------------------------------------- #
#  HTML-выгрузка сравнения
# --------------------------------------------------------------------------- #

def build_diff_html(diff: DiffResult, title: str = "") -> str:
    """HTML-фрагмент «Что изменилось» (тот же формат, что у документации)."""
    from core.export_html import _LAYOUT_STYLE, _STYLE, _TOC_STYLE
    from core.export_html import _escape, _section_html

    entries = [(section.anchor or section_anchor(section.name),
                section.name, _section_html(section))
               for section in diff.sections]
    doc_title = title or f"Что изменилось: {diff.old.stem} → {diff.new.stem}"

    nav: List[str] = []
    body: List[str] = []
    for anchor, name, content in entries:
        nav.append(f'<li><a href="#{_escape(anchor)}">{_escape(name)}</a></li>')
        body.append(f'<section id="{_escape(anchor)}"><h2>{_escape(name)}</h2>'
                    f"{content}</section>")

    totals = diff.totals
    badges = "".join(
        f'<span class="pbi-badge">{_escape(value)}</span>' for value in (
            f"Было: {diff.old.file_name}",
            f"Стало: {diff.new.file_name}",
            f"Добавлено: {totals[ADDED]}",
            f"Удалено: {totals[REMOVED]}",
            f"Изменено: {totals[CHANGED]}",
        ))

    return (
        "<style>" + _STYLE + "</style>\n\n"
        '<div class="pbi-wrap" lang="ru">\n\n'
        '  <div class="pbi-header">\n'
        f"    <h1>{_escape(doc_title)}</h1>\n"
        "    <p>Сравнение версий отчёта · PowerBI DocGen</p>\n"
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
        '  <div class="pbi-footer">Сравнение сформировано по метаданным '
        "Power BI.</div>\n\n"
        "</div>\n"
    )


def export_diff_html(diff: DiffResult, path: str, title: str = "") -> str:
    """Записать HTML-фрагмент сравнения в файл UTF-8 и вернуть путь."""
    content = build_diff_html(diff, title)
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    return path


def default_diff_name(diff: DiffResult) -> str:
    """Имя файла по умолчанию: ``diff_<было>_<стало>_<дата>.html``."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    old = diff.old.stem or "old"
    new = diff.new.stem or "new"
    return f"diff_{old}_{new}_{stamp}.html"
