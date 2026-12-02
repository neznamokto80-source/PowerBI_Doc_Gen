"""Сравнение двух версий отчёта: раздел «Что изменилось».

Сопоставление идёт по естественным ключам (имена таблиц, столбцов, мер и
листов), а не по служебным ID: ID в модели присваиваются заново и при
добавлении объекта сдвигаются. Для изменённых объектов выводится по строке
на каждое изменённое поле, поэтому отчёт отвечает на вопрос «что именно
поменялось», а не только «объект изменился».
"""
from __future__ import annotations

import difflib
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from core.document import Section, cell_text
from core.linkcheck import check_html
from core.schema import AnalysisResult, section_anchor
from core.severity import (BREAKING, POTENTIAL, SAFE, change_level,
                           levels_for_row, summarize, visual_usage, worst)
from core.textdiff import diff_dax, diff_fragments, diff_m_steps

ADDED = "Добавлено"
REMOVED = "Удалено"
CHANGED = "Изменено"
RENAMED = "Переименовано"

HEADERS = ["Объект", "Изменение", "Поле", "Было", "Стало", "Критичность"]
SUMMARY_NAME = "Сводка изменений"
SEVERITY_NAME = "Критичность изменений"

# (поле, как получить значение) — что сравнивается у каждого типа объектов.
_Fields = Sequence[Tuple[str, Callable[[Any], Any]]]


@dataclass
class DiffResult:
    """Результат сравнения: готовые разделы и счётчики.

    ``old``/``new`` заполнены для сравнения файлов Power BI; при сравнении
    HTML-выгрузок достаточно ``old_label``/``new_label``.
    """

    old: Optional[AnalysisResult] = None
    new: Optional[AnalysisResult] = None
    sections: List[Section] = field(default_factory=list)
    old_label: str = ""
    new_label: str = ""

    @property
    def totals(self) -> Dict[str, int]:
        totals = {ADDED: 0, REMOVED: 0, CHANGED: 0, RENAMED: 0}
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
                f"удалено {totals[REMOVED]}, переименовано {totals[RENAMED]}, "
                f"изменено {totals[CHANGED]})")

    @property
    def old_name(self) -> str:
        if self.old is not None and self.old.file_name:
            return self.old.file_name
        return self.old_label or "было"

    @property
    def new_name(self) -> str:
        if self.new is not None and self.new.file_name:
            return self.new.file_name
        return self.new_label or "стало"

    @property
    def old_stem(self) -> str:
        return _stem(self.old_name)

    @property
    def new_stem(self) -> str:
        return _stem(self.new_name)


def _stem(name: str) -> str:
    return os.path.splitext(os.path.basename(str(name or "")))[0] or "report"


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


def _visual_key(page: Any, visual: Any) -> Tuple[str, str]:
    """Ключ визуала: лист + заголовок, а без заголовка — место на листе.

    На реальных листах по 10–15 визуалов без названия: ключ по типу
    совпадал у всех, и часть изменений терялась. У визуала с заголовком
    (в том числе динамическим — «[Название]») положение остаётся
    сравниваемым полем, у безымянного — становится частью ключа.
    """
    page_key = page.name.casefold()
    title = (visual.title or "").strip()
    if title:
        return (page_key, "t:" + title.casefold())
    return (page_key, "p:" + f"{visual.visual_type.casefold()}"
                            f"@{round(visual.x)},{round(visual.y)}")


def _visuals(result: AnalysisResult) -> Dict[Tuple[str, str, int], Any]:
    """Визуалы по ключу; третий элемент — номер повтора, чтобы не терять
    одинаковые безымянные (или одноимённые) визуалы одного листа."""
    found: Dict[Tuple[str, str, int], Any] = {}
    for page in result.report.pages:
        seen: Dict[Tuple[str, str], int] = {}
        for visual in page.visuals:
            base = _visual_key(page, visual)
            seen[base] = seen.get(base, 0) + 1
            found[base + (seen[base],)] = visual
    return found


def _row_for(item: Any, change: str, field_name: str,
             was: Any = "", now: Any = "") -> List[Any]:
    return [item, change, field_name, _flat(was), _flat(now)]


def _norm(value: Any) -> str:
    """Нормализованное значение для сравнения «сути», а не оформления."""
    return " ".join(str(value or "").split()).casefold()


def _identity_similarity(old_parts: Sequence[str],
                         new_parts: Sequence[str]) -> float:
    """Насколько совпадает содержимое объектов (0..1)."""
    if len(old_parts) != len(new_parts) or not old_parts:
        return 0.0
    scores: List[float] = []
    for was, now in zip(old_parts, new_parts):
        if not was or not now:
            scores.append(1.0 if was == now else 0.0)
            continue
        if was == now:
            scores.append(1.0)
        else:
            scores.append(difflib.SequenceMatcher(None, was, now).ratio())
    return sum(scores) / len(scores)


def _match_renames(old_items: Dict[Any, Any], new_items: Dict[Any, Any],
                   removed_keys: Sequence[Any], added_keys: Sequence[Any],
                   identity: Optional[Callable[[Any], Sequence[str]]]
                   ) -> List[Tuple[Any, Any]]:
    """Пары «удалён + добавлен», которые на деле являются переименованием.

    Совпадение имени — не признак: сравнивается содержимое (выражение, тип,
    формат). Пара принимается, только если содержимое почти не изменилось,
    поэтому настоящее удаление и добавление не склеиваются.
    """
    if identity is None or not removed_keys or not added_keys:
        return []
    candidates: List[Tuple[float, Any, Any]] = []
    for old_key in removed_keys:
        old_parts = [_norm(part) for part in identity(old_items[old_key])]
        if not any(old_parts):
            continue
        for new_key in added_keys:
            new_parts = [_norm(part) for part in identity(new_items[new_key])]
            if not any(new_parts):
                continue
            content = _identity_similarity(old_parts, new_parts)
            if content < 0.75:
                continue
            name_score = difflib.SequenceMatcher(
                None, str(old_key), str(new_key)).ratio()
            score = 0.7 * content + 0.3 * name_score
            if score >= 0.70:
                candidates.append((score, old_key, new_key))
    candidates.sort(reverse=True)
    used_old: set = set()
    used_new: set = set()
    pairs: List[Tuple[Any, Any]] = []
    for _score, old_key, new_key in candidates:
        if old_key in used_old or new_key in used_new:
            continue
        used_old.add(old_key)
        used_new.add(new_key)
        pairs.append((old_key, new_key))
    return pairs


def _dependencies(expression: str, model: Any, owner: str = "") -> set:
    """Зависимости выражения: меры, столбцы и таблицы."""
    from core.lineage import dax_references

    if model is None or not (expression or "").strip():
        return set()
    measures, columns, tables = dax_references(expression, model, owner)
    found = {f"Мера: {name}" for name in measures}
    found |= {f"Столбец: {reference}" for reference in columns}
    found |= {f"Таблица: {name}" for name in tables}
    return found


def _semantic_detail(old_model: Any, new_model: Any
                    ) -> Callable[[Any, Any, str], List[List[Any]]]:
    """Дополнительные строки: изменённые фрагменты DAX/M и зависимости."""

    def detail(old_item: Any, new_item: Any, label: str) -> List[List[Any]]:
        rows: List[List[Any]] = []
        old_expr = getattr(old_item, "expression", "") or ""
        new_expr = getattr(new_item, "expression", "") or ""
        if (old_expr.strip() and new_expr.strip()
                and _norm(old_expr) != _norm(new_expr)):
            for fragment in diff_fragments(old_expr, new_expr, limit=10):
                rows.append(_row_for(label, CHANGED,
                                     f"Фрагмент · {fragment.kind}",
                                     fragment.was or "—",
                                     fragment.now or "—"))
            # Пошаговый diff M и дерево DAX читаются быстрее сырых токенов.
            is_dax = (hasattr(new_item, "dax")
                      or hasattr(new_item, "column_type"))
            if is_dax:
                for kind, element in diff_dax(old_expr, new_expr):
                    rows.append([label, CHANGED, kind, "", element])
            else:
                for kind, step in diff_m_steps(old_expr, new_expr):
                    rows.append([label, CHANGED, kind, "", step])
        owner = getattr(new_item, "name", "") if hasattr(new_item, "dax") else ""
        was = _dependencies(old_expr, old_model, owner)
        now = _dependencies(new_expr, new_model, owner)
        for item in sorted(now - was):
            rows.append([label, CHANGED, "Зависимость добавлена", "", item])
        for item in sorted(was - now):
            rows.append([label, CHANGED, "Зависимость удалена", item, ""])
        return rows[:24]

    return detail


def _compare_block(section: Section, title: str, old_items: Dict[Any, Any],
                   new_items: Dict[Any, Any], fields: _Fields,
                   label_of: Callable[[Any], Any],
                   identity: Optional[Callable[[Any], Sequence[str]]] = None,
                   detail: Optional[Callable[[Any, Any, str], List[List[Any]]]] = None,
                   renames: Optional[List[Tuple[Any, Any]]] = None,
                   classifier: Optional[Callable[[str, str, str, str], str]] = None,
                   rename_map: Optional[Dict[Tuple[str, str, str], bool]] = None
                   ) -> None:
    """Добавить группу строк одного типа объектов, если есть изменения."""
    removed_keys = set(old_items) - set(new_items)
    added_keys = set(new_items) - set(old_items)
    if renames is None:
        renames = _match_renames(old_items, new_items, removed_keys,
                                 added_keys, identity)
    if rename_map is not None:
        # Карта подтверждённых переименований: отклонённые пары не
        # склеиваются, подтверждённые — склеиваются даже без эвристики.
        from core.rename_map import apply_to_renames, manual_renames

        labels = {key: str(label_of(value))
                  for key, value in {**old_items, **new_items}.items()}
        renames = apply_to_renames(title, renames, rename_map, labels)
        renames = manual_renames(title, old_items, new_items, labels,
                                 rename_map, renames)
    renamed_old = {old_key for old_key, _ in renames}
    renamed_new = {new_key for _, new_key in renames}

    added = [[label_of(new_items[key]), ADDED, "", "", ""]
             for key in sorted(added_keys - renamed_new, key=str)]
    removed = [[label_of(old_items[key]), REMOVED, "", "", ""]
               for key in sorted(removed_keys - renamed_old, key=str)]

    changed: List[List[Any]] = []
    renamed: List[List[Any]] = []
    for old_key, new_key in renames:
        old_item, new_item = old_items[old_key], new_items[new_key]
        renamed.append(_row_for(label_of(new_item), RENAMED, "Имя",
                                label_of(old_item), label_of(new_item)))
        for field_name, getter in fields:
            was, now = _flat(getter(old_item)), _flat(getter(new_item))
            if was != now:
                changed.append(_row_for(label_of(new_item), CHANGED,
                                        field_name, was, now))
        if detail is not None:
            changed.extend(detail(old_item, new_item, label_of(new_item)))

    for key in sorted(set(old_items) & set(new_items), key=str):
        old_item, new_item = old_items[key], new_items[key]
        for field_name, getter in fields:
            was, now = _flat(getter(old_item)), _flat(getter(new_item))
            if was != now:
                changed.append(_row_for(label_of(new_item), CHANGED,
                                        field_name, was, now))
        if detail is not None:
            changed.extend(detail(old_item, new_item, label_of(new_item)))

    if not (added or removed or changed or renamed):
        return
    block = section.add_block(
        title=f"{title} · +{len(added)} / ~{len(changed)} / −{len(removed)}"
              + (f" / ⇄{len(renamed)}" if renamed else ""))
    for row in added + removed + renamed + changed:
        block.add(row)
    if classifier is not None:
        for row in block.rows:
            label = str(row[0]) if row else ""
            change = str(row[1]) if len(row) > 1 else ""
            field = str(row[2]) if len(row) > 2 else ""
            row.append(classifier(change, title, field, label))


def _label_table(table: Any) -> str:
    return table.name


def _label_column(column: Any) -> str:
    return f"{column.table}[{column.name}]"


def _label_measure(measure: Any) -> str:
    return measure.name


def _label_visual(visual: Any) -> str:
    """Подпись визуала: лист, название и — для безымянных — место на листе."""
    name = visual.title or visual.visual_type or "визуал"
    parts = [visual.page, name]
    if not visual.title:
        parts.append(visual.placement)
    return " · ".join(part for part in parts if part)


def _label_relation(relation: Any) -> str:
    return f"{relation.from_ref} → {relation.to_ref}"


def _table_identity(table: Any) -> Sequence[str]:
    return (table.description,
            ", ".join(sorted(column.name.casefold()
                             for column in table.columns)))


def _column_identity(column: Any) -> Sequence[str]:
    return (column.expression, column.data_type, column.format_string)


def _measure_identity(measure: Any) -> Sequence[str]:
    return (measure.expression,)


def _page_identity(page: Any) -> Sequence[str]:
    return (str(len(page.visuals)), page.size)


def _visual_identity(visual: Any) -> Sequence[str]:
    return (visual.visual_type, visual.placement)


def _aliased(items: Dict[Any, Any], alias: Dict[Any, Any]) -> Dict[Any, Any]:
    """Переименовать таблицы в ключах столбцов: ``(таблица, столбец)``."""
    if not alias:
        return items
    found: Dict[Any, Any] = {}
    for (table_key, column_key), value in items.items():
        found[(alias.get(table_key, table_key), column_key)] = value
    return found


def compare(old: AnalysisResult, new: AnalysisResult,
            rename_map: Optional[Dict[Tuple[str, str, str], bool]] = None
            ) -> DiffResult:
    """Сравнить два результата анализа и вернуть разделы «Что изменилось»."""
    sections: List[Section] = []

    old_tables, new_tables = _tables(old), _tables(new)
    table_renames = _match_renames(
        old_tables, new_tables,
        set(old_tables) - set(new_tables),
        set(new_tables) - set(old_tables),
        _table_identity)
    alias = {old_key: new_key for old_key, new_key in table_renames}

    semantic = _semantic_detail(old.model, new.model)
    plan = (
        ("Таблицы", old_tables, new_tables, (
            ("Описание", lambda item: item.description),
            ("Скрыта", lambda item: _flag(item.is_hidden)),
            ("Вычисляемая", lambda item: _flag(item.is_calculated)),
        ), _label_table, _table_identity, None, table_renames),
        ("Столбцы таблиц", _aliased(_columns(old), alias), _columns(new), (
            ("Тип данных", lambda item: item.data_type),
            ("Формат", lambda item: item.format_string),
            ("Сортировка", lambda item: item.sort_by),
            ("Агрегация", lambda item: item.summarize_by),
            ("Формула", lambda item: item.expression),
            ("Описание", lambda item: item.description),
            ("Скрыт", lambda item: _flag(item.is_hidden)),
        ), _label_column, _column_identity, semantic, None),
        ("Меры", _measures(old), _measures(new), (
            ("Формула", lambda item: item.dax),
            ("Формат", lambda item: item.format_string),
            ("Папка", lambda item: item.display_folder),
            ("Описание", lambda item: item.description),
            ("Скрыта", lambda item: _flag(item.is_hidden)),
        ), _label_measure, _measure_identity, semantic, None),
        ("Связи", _relationships(old), _relationships(new), (
            ("Состояние", lambda item: item.state),
            ("Направление фильтра", lambda item: item.cross_filter),
        ), _label_relation, None, None, None),
        ("Листы", _pages(old), _pages(new), (
            ("Видимость", lambda item: item.visibility),
            ("Размеры", lambda item: item.size),
            ("Визуалов", lambda item: len(item.visuals)),
        ), lambda item: item.name, _page_identity, None, None),
        ("Визуалы", _visuals(old), _visuals(new), (
            ("Тип", lambda item: item.visual_type),
            ("Положение", lambda item: item.placement),
            ("Поля", _visual_fields),
        ), _label_visual, None, None, None),
        ("Источники M", _expressions(old), _expressions(new), (
            ("Выражение", lambda item: item.expression),
            ("Тип", lambda item: item.kind),
            ("Описание", lambda item: item.description),
        ), lambda item: item.name, lambda item: (item.expression,),
         semantic, None),
        ("Роли безопасности", _roles(old), _roles(new), (
            ("Разрешение модели", lambda item: item.model_permission),
            ("Правила", _role_rules),
        ), lambda item: item.name, None, None, None),
    )

    old_used = visual_usage(old)
    new_used = visual_usage(new)

    def classifier(change: str, section_name: str, field_name: str,
                   label: str) -> str:
        return change_level(old, new, change, section_name, field_name, label,
                            old_used=old_used, new_used=new_used)

    for (title, old_items, new_items, fields, label_of,
         identity, detail, renames) in plan:
        section = Section(title, HEADERS)
        section.anchor = section_anchor(title)
        _compare_block(section, title, old_items, new_items, fields, label_of,
                       identity=identity, detail=detail, renames=renames,
                       classifier=classifier, rename_map=rename_map)
        if section.count:
            sections.append(section)

    diff = DiffResult(old=old, new=new, sections=sections)

    from core.impact import build_impact_section

    impact = build_impact_section(diff)
    if impact is not None:
        diff.sections.append(impact)
    severity = _severity_section(diff)
    diff.sections.insert(0, _summary_section(diff))
    if severity is not None:
        diff.sections.insert(1, severity)
    return diff


def _severity_section(diff: DiffResult) -> Optional[Section]:
    """Раздел «Критичность изменений»: только ломающее и потенциальное."""
    rows: List[List[Any]] = []
    for section in diff.sections:
        if section.name in (SUMMARY_NAME, SEVERITY_NAME):
            continue
        for row in section.rows:
            level = levels_for_row(row)
            if level not in (BREAKING, POTENTIAL):
                continue
            rows.append([level, row[0], row[1],
                         row[2] if len(row) > 2 else ""])
    if not rows:
        return None
    rows.sort(key=lambda item: (0 if item[0] == BREAKING else 1,
                               str(item[1]).casefold()))
    counts = summarize(item[0] for item in rows)
    section = Section(SEVERITY_NAME,
                      ["Критичность", "Объект", "Изменение", "Поле"])
    section.anchor = section_anchor(SEVERITY_NAME)
    block = section.add_block(
        title=f"{SEVERITY_NAME} · ломающих — {counts[BREAKING]}, "
              f"потенциально ломающих — {counts[POTENTIAL]}")
    for row in rows:
        block.add(row)
    return section


def _summary_section(diff: DiffResult) -> Section:
    """«Сводка изменений»: файлы, дата и счётчики."""
    summary = Section(SUMMARY_NAME, ["Параметр", "Значение"])
    summary.anchor = section_anchor(SUMMARY_NAME)
    summary.add(["Файл «было»", diff.old_name])
    summary.add(["Файл «стало»", diff.new_name])
    summary.add(["Дата сравнения",
                 datetime.now().strftime("%d.%m.%Y %H:%M")])
    totals = diff.totals
    summary.add(["Всего изменений", diff.total])
    summary.add(["Добавлено", totals[ADDED]])
    summary.add(["Удалено", totals[REMOVED]])
    summary.add(["Переименовано", totals[RENAMED]])
    summary.add(["Изменено", totals[CHANGED]])

    levels = [levels_for_row(row) for section in diff.sections
              if section.name not in (SUMMARY_NAME, SEVERITY_NAME)
              for row in section.rows]
    levels = [level for level in levels if level]
    if levels:
        counts = summarize(levels)
        summary.add(["Ломающих изменений", counts[BREAKING]])
        summary.add(["Потенциально ломающих", counts[POTENTIAL]])
        summary.add(["Безопасных", counts[SAFE]])
    if not diff.has_changes:
        summary.add(["Итог", "Изменений нет"])
    elif levels:
        summary.add(["Итог", ("Есть ломающие изменения"
                                if worst(levels) == BREAKING
                                else "Есть потенциально ломающие изменения"
                                if worst(levels) == POTENTIAL
                                else "Только безопасные изменения")])
    return summary


# --------------------------------------------------------------------------- #
#  HTML-выгрузка сравнения
# --------------------------------------------------------------------------- #

def _nav_list(entries: Sequence[Tuple]) -> str:
    """Плоский список содержания; у «Дополнительно» — вложенные подпункты."""
    from core.export_html import _escape

    parts: List[str] = []
    for entry in entries:
        anchor, name = entry[0], entry[1]
        children = entry[3] if len(entry) > 3 else []
        item = (f'<li><a href="#{_escape(anchor)}">{_escape(name)}</a>')
        if children:
            item += '<ul>' + "".join(
                f'<li><a href="#{_escape(child_anchor)}">'
                f"{_escape(child_name)}</a></li>"
                for child_anchor, child_name in children) + "</ul>"
        parts.append(item + "</li>")
    return "<ol>" + "".join(parts) + "</ol>"


def build_diff_html(diff: DiffResult, title: str = "",
                    mockup: str = "both") -> str:
    """HTML-фрагмент «Что изменилось» и полная документация «стало».

    Сначала идут разделы изменений (их якоря с префиксом ``changes-``, чтобы
    не совпасть с одноимёнными разделами документа), затем — весь документ
    новой версии: разделы модели, отчёта и макеты листов.
    """
    from core.export_html import (CHARSET_META, _LAYOUT_STYLE, _SCRIPT, _STYLE,
                                  _TOC_STYLE, _escape, _section_html,
                                  document_entries)

    changes = [(f"changes-{section.anchor or section_anchor(section.name)}",
                section.name, _section_html(section))
               for section in diff.sections]

    from core.diff_map import render_html as render_diff_map

    change_map = render_diff_map(diff)
    if change_map:
        changes.append(("changes-map", "Карта изменений на макете", change_map))
    documentation: List[Tuple] = []
    if diff.new is not None:
        documentation = document_entries(diff.new, mockup=mockup)

    doc_title = title or f"Что изменилось: {diff.old_stem} → {diff.new_stem}"

    body: List[str] = []
    # Сначала «Содержание» версии «стало», ниже — блок изменений.
    for entry in documentation + changes:
        anchor, name, content = entry[0], entry[1], entry[2]
        body.append(f'<section id="{_escape(anchor)}"><h2>{_escape(name)}</h2>'
                    f"{content}</section>")

    nav: List[str] = []
    if documentation:
        nav.append("      <h3>Содержание</h3>\n"
                   f"      {_nav_list(documentation)}\n")
    if changes:
        nav.append("      <h3>Изменения</h3>\n"
                   f"      {_nav_list(changes)}\n")

    totals = diff.totals
    badges = [
        f"Было: {diff.old_name}",
        f"Стало: {diff.new_name}",
        f"Добавлено: {totals[ADDED]}",
        f"Удалено: {totals[REMOVED]}",
        f"Переименовано: {totals[RENAMED]}",
        f"Изменено: {totals[CHANGED]}",
    ]
    levels = [levels_for_row(row) for section in diff.sections
              for row in section.rows]
    levels = [level for level in levels if level]
    if levels:
        counts = summarize(levels)
        badges.append(f"Ломающих: {counts[BREAKING]}")
        badges.append(f"Потенциально ломающих: {counts[POTENTIAL]}")
    if documentation:
        badges.append(f"Разделов «стало»: {len(documentation)}")
    badge_html = "".join(
        f'<span class="pbi-badge">{_escape(value)}</span>' for value in badges)

    return (
        CHARSET_META + "\n"
        "<style>" + _STYLE + "</style>\n\n"
        '<div class="pbi-wrap" lang="ru">\n\n'
        '  <div class="pbi-header">\n'
        f"    <h1>{_escape(doc_title)}</h1>\n"
        "    <p>Сравнение версий отчёта · PowerBI DocGen</p>\n"
        f"    <div>{badge_html}</div>\n"
        "  </div>\n\n"
        '  <div class="pbi-layout" style="' + _LAYOUT_STYLE + '">\n\n'
        '    <main class="pbi-content">\n\n'
        + "\n\n".join("      " + part for part in body)
        + "\n\n    </main>\n\n"
        f'    <aside class="pbi-toc" style="{_TOC_STYLE}">\n'
        "      <h2>Содержание</h2>\n"
        '      <nav aria-label="Содержание">\n'
        + "".join(nav) +
        "      </nav>\n"
        "    </aside>\n\n"
        "  </div>\n\n"
        '  <div class="pbi-footer">Сравнение сформировано по метаданным '
        "Power BI.</div>\n\n"
        f"  <script>{_SCRIPT}</script>\n\n"
        "</div>\n"
    )


def export_diff_html(diff: DiffResult, path: str, title: str = "",
                     mockup: str = "both",
                     problems: Optional[List[str]] = None) -> str:
    """Записать HTML-фрагмент сравнения в файл UTF-8 и вернуть путь.

    Если передан ``problems``, в него попадут найденные при самопроверке
    дефекты ссылок — так же, как у документации.
    """
    content = build_diff_html(diff, title, mockup=mockup)
    if problems is not None:
        problems.extend(check_html(content))
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    return path


def _report_stem(diff: DiffResult) -> str:
    """Название отчёта для имени файла: версия «стало», иначе «было»."""
    return diff.new_stem or diff.old_stem or "report"


def default_diff_name(diff: DiffResult, title: str = "") -> str:
    """Имя файла по умолчанию: ``FSD_<отчёт>_<дата>.html``."""
    from core.export_html import file_stem

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"FSD_{file_stem(_report_stem(diff), title)}_{stamp}.html"


def default_diff_excel_name(diff: DiffResult, title: str = "") -> str:
    """Имя книги сравнения: ``FSD_<отчёт>_<дата>.xlsx``."""
    from core.export_html import file_stem

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"FSD_{file_stem(_report_stem(diff), title)}_{stamp}.xlsx"
