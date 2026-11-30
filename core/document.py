"""Разделы документации — общий слой для Excel и HTML.

Здесь строится один набор строк, который затем одинаково выгружается в книгу
Excel и в HTML-фрагмент: расхождений между форматами не возникает.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, List, NamedTuple, Optional, Sequence

from core.lineage import (
    RELATION_CONTAINS,
    RELATION_LINK,
    RELATION_SUPPLY,
    TYPE_COLUMN,
    TYPE_MEASURE,
    TYPE_TABLE,
    LineageGraph,
    name_key,
)
from core.schema import (
    EMPTY,
    AnalysisResult,
    text_or_dash,
)

# Иконки типов объектов — те же, что в названиях ссылок.
ICONS = {TYPE_TABLE: "📊", TYPE_COLUMN: "📋", TYPE_MEASURE: "📐"}

_TABLE_ID = re.compile(r"^s\d+$")
_FIELD_ID = re.compile(r"^[AM]\d+$")


class Link(NamedTuple):
    """Ячейка-ссылка на строку другого раздела."""

    text: Any
    href: str


class RichText(NamedTuple):
    """Ячейка из нескольких фрагментов: текст и ссылки."""

    parts: Sequence[Any]


@dataclass
class Section:
    """Табличный раздел документа."""

    name: str
    headers: List[str]
    rows: List[Sequence[Any]] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.rows)


def cell_text(value: Any) -> str:
    """Плоский текст ячейки — для Excel и для поиска ID."""
    if value is None:
        return EMPTY
    if isinstance(value, Link):
        return cell_text(value.text)
    if isinstance(value, RichText):
        text = "".join(cell_text(part) for part in value.parts)
        # Пустые строки между ссылками не нужны ни в Excel, ни в поиске.
        return "\n".join(line for line in text.splitlines() if line.strip())
    text = str(value)
    # Переводы строк — разделители фрагментов (например, списка зависимостей):
    # их нельзя затирать прочерком, иначе ссылки склеиваются в одну строку.
    if "\n" in text:
        return text
    return text if text.strip() else EMPTY


def row_anchor(cells: Sequence[Any]) -> str:
    """ID строки для якоря: первый столбец с ID-подобным значением."""
    for value in cells[:2]:
        if isinstance(value, (Link, RichText)):
            continue
        text = cell_text(value)
        if not text or text == EMPTY:
            continue
        if text.startswith("VIS_ID"):
            identifier = text.split(":", 1)[-1].strip()
            if identifier:
                return f"row-VIS-{identifier}"
        if text[0] in "sAM" and text[1:].replace(".", "").replace(":", "").isdigit():
            return f"row-{text}"
        if text.startswith("VIS:"):
            return f"row-{text.replace(':', '-')}"
    return ""


def node_link(node_id: str, node_type: str, name: str) -> Link:
    """Ссылка на объект модели в стиле «📊 S1»."""
    icon = ICONS.get(node_type, "•")
    label = node_id.replace("VIS:", "VIS ") if node_type not in ICONS else node_id
    if node_type == TYPE_TABLE:
        label = node_id.upper()
    text = f"{icon} {label}"
    if name and node_type != TYPE_TABLE:
        text = f"{icon} {label} · {name}"
    return Link(text, f"#row-{node_id.replace(':', '-')}")


_COLUMN_QUOTED_REF = re.compile(r"'([^']+)'\s*\[([^\]]+)\]")
_COLUMN_BARE_REF = re.compile(r"(?<![\w\]])([A-Za-zА-Яа-я_][\w.]*)\s*\[([^\]]+)\]")
_BRACKET_REF = re.compile(r"\[([^\]]+)\]")


def _formula_links(result: AnalysisResult, expression: str,
                   owner_id: str = "") -> Any:
    """Формула с ссылками на используемые поля, меры и таблицы.

    Ссылки в DAX ведут к строкам разделов «Столбцы»/«Меры»; в Excel остаётся
    текст (одна ячейка — одна гиперссылка), а в HTML — все переходы.
    """
    text = (expression or "").strip()
    if not text:
        return EMPTY
    model = result.model
    columns = {f"{column.table}[{column.name}]".casefold(): column
               for column in model.all_columns}
    tables = {table.name.casefold(): table for table in model.tables}
    measures = {name_key(measure.name): measure for measure in model.all_measures}
    by_name: dict = {}
    for column in model.all_columns:
        by_name.setdefault(name_key(column.name), []).append(column)

    matches = []
    consumed = []
    for match in _COLUMN_QUOTED_REF.finditer(text):
        column = columns.get(f"{match.group(1)}[{match.group(2)}]".casefold())
        if column is not None:
            matches.append((match.start(), match.end(), column.column_id))
            consumed.append(match.span())
    for match in _COLUMN_BARE_REF.finditer(text):
        if any(start <= match.start() < end for start, end in consumed):
            continue
        table = tables.get(match.group(1).casefold())
        if table is None:
            continue
        column = columns.get(f"{table.name}[{match.group(2)}]".casefold())
        if column is not None:
            matches.append((match.start(), match.end(), column.column_id))
            consumed.append(match.span())
    for match in _BRACKET_REF.finditer(text):
        if any(start <= match.start() < end for start, end in consumed):
            continue
        name = match.group(1)
        measure = measures.get(name_key(name))
        if measure is not None:
            matches.append((match.start(), match.end(), measure.measure_id))
            continue
        candidates = by_name.get(name_key(name), [])
        if len(candidates) == 1:
            matches.append((match.start(), match.end(), candidates[0].column_id))

    matches = [item for item in matches if item[2] != owner_id]
    if not matches:
        return text
    parts: List[Any] = []
    position = 0
    for start, end, node_id in sorted(matches):
        if start < position:
            continue
        if start > position:
            parts.append(text[position:start])
        parts.append(Link(text[start:end], f"#row-{node_id}"))
        position = end
    if position < len(text):
        parts.append(text[position:])
    return RichText(parts)


def _dependency_links(result: AnalysisResult, node_id: str) -> RichText:
    """Прямые зависимости узла по графу lineage (что на него влияет)."""
    graph: Optional[LineageGraph] = result.lineage
    if graph is None or not node_id or node_id not in graph.nodes:
        return RichText([EMPTY])
    parts: List[Any] = []
    seen: set[str] = set()
    # Только входящие рёбра: зависимости самой формулы, а не весь транзитивный
    # граф — иначе прямые [200.2 %] и [0.1 Период] тонут среди дальних.
    for edge in graph.edges:
        if edge.target_id != node_id:
            continue
        # Связи модели — не зависимости формулы: они живут в разделе «Связи»
        # и в Lineage, а здесь показываем только то, что влияет на значение.
        if edge.relation in (RELATION_CONTAINS, RELATION_SUPPLY, RELATION_LINK):
            continue
        key = edge.source_id
        if key in seen or key == node_id:
            continue
        if edge.source_type not in ICONS:
            continue
        seen.add(key)
        if parts:
            parts.append("\n")
        parts.append(node_link(edge.source_id, edge.source_type, edge.source_name))
    if not parts:
        return RichText([EMPTY])
    return RichText(parts)


def _table_ref(table_id: str, table_name: str) -> Link:
    return Link(f"📊 {table_id.upper()} · {table_name}", f"#row-{table_id}")


def _object_ref(node_id: str, node_type: str, name: str) -> Any:
    if not node_id:
        return f"{name}"
    return node_link(node_id, node_type, name)


def _source_label(result: AnalysisResult, table_name: str) -> str:
    from core.pbit_model import source_type_label

    table = result.model.table(table_name)
    if table is None:
        return ""
    return source_type_label(table.source_type, table.is_calculated)


def build_sections(result: AnalysisResult) -> List[Section]:
    """Полный набор разделов документа."""
    model = result.model
    graph = result.lineage
    sections: List[Section] = []

    # 1. Справочник таблиц ------------------------------------------------
    table_rows: List[Sequence[Any]] = []
    for table in model.tables:
        table_rows.append([
            table.table_id,
            table.name,
            text_or_dash(table.description),
        ])
    sections.append(Section("Справочник таблиц",
                            ["№ таблицы", "Имя таблицы", "Описание"], table_rows))

    # 2. Столбцы ----------------------------------------------------------
    column_rows: List[Sequence[Any]] = []
    for table in model.tables:
        for column in table.columns:
            column_rows.append([
                column.column_id,
                column.table_id,
                Link(table.name, f"#row-{table.table_id}"),
                column.name,
                text_or_dash(column.description),
                text_or_dash(column.data_type),
                column.value_type,
                text_or_dash(column.format_string),
                text_or_dash(column.sort_by),
                text_or_dash(column.summarize_by),
                _formula_links(result, column.expression, column.column_id),
                _dependency_links(result, column.column_id),
            ])
    sections.append(Section(
        "Столбцы",
        ["№ столбца", "№ таблицы", "Таблица", "Столбец", "Описание", "Тип данных",
         "Тип значения", "Формат", "Сортировка по столбцу",
         "Агрегация по умолчанию", "Формула (если вычисляемый)", "Зависимости"],
        column_rows))

    # 3. Меры -------------------------------------------------------------
    measure_rows: List[Sequence[Any]] = []
    for table in model.tables:
        for measure in table.measures:
            measure_rows.append([
                measure.measure_id,
                measure.table_id,
                Link(table.name, f"#row-{table.table_id}"),
                measure.name,
                text_or_dash(measure.description),
                text_or_dash(measure.dax),
                text_or_dash(measure.format_string),
                text_or_dash(measure.display_folder),
                _dependency_links(result, measure.measure_id),
            ])
    sections.append(Section(
        "Меры",
        ["№ меры", "№ таблицы", "Таблица", "Мера", "Описание", "Формула (DAX)",
         "Формат", "Папка отображения", "Зависимости"],
        measure_rows))

    # 4. Источники --------------------------------------------------------
    source_rows: List[Sequence[Any]] = []
    for table in model.tables:
        source_rows.append([
            table.table_id,
            Link(table.name, f"#row-{table.table_id}"),
            text_or_dash(_source_label(result, table.name)),
            text_or_dash(table.source_expression),
            _dependency_links(result, table.table_id),
        ])
    sections.append(Section(
        "Источники",
        ["№ таблицы", "Таблица", "Тип источника", "Как создается", "Зависимости"],
        source_rows))

    # 5. Вычисляемые таблицы ---------------------------------------------
    calculated_rows: List[Sequence[Any]] = []
    for table in model.tables:
        if not table.is_calculated:
            continue
        calculated_rows.append([
            table.table_id,
            Link(table.name, f"#row-{table.table_id}"),
            text_or_dash(table.source_expression),
            len(table.columns),
            len(table.measures),
            _dependency_links(result, table.table_id),
        ])
    sections.append(Section(
        "Вычисляемые таблицы",
        ["№ таблицы", "Таблица", "DAX-выражение", "Столбцов", "Мер", "Зависимости"],
        calculated_rows))

    # 6. Параметры M ------------------------------------------------------
    parameter_rows: List[Sequence[Any]] = []
    for expression in model.parameters:
        parameter_rows.append([
            expression.name,
            text_or_dash(expression.param_type),
            text_or_dash(expression.default_value),
            text_or_dash(expression.expression),
            text_or_dash(expression.description),
        ])
    sections.append(Section(
        "Параметры M",
        ["Имя параметра", "Тип", "Значение по умолчанию", "Выражение M", "Описание"],
        parameter_rows))

    # 7. Связи ------------------------------------------------------------
    relation_rows: List[Sequence[Any]] = []
    for relation in model.relationships:
        from_table = model.table(relation.from_table)
        to_table = model.table(relation.to_table)
        from_id = from_table.table_id if from_table else ""
        to_id = to_table.table_id if to_table else ""
        from_text = relation.from_ref + (f" ({from_id})" if from_id else "")
        to_text = relation.to_ref + (f" ({to_id})" if to_id else "")
        relation_rows.append([
            text_or_dash(relation.name),
            from_text,
            to_text,
            relation.state,
            text_or_dash(relation.cross_filter),
        ])
    sections.append(Section(
        "Связи",
        ["Название связи", "Откуда", "Куда", "Состояние", "Направление фильтра"],
        relation_rows))

    # 8. Листы ------------------------------------------------------------
    page_rows: List[Sequence[Any]] = []
    for index, page in enumerate(result.report.pages, start=1):
        page_rows.append([
            index,
            page.name,
            page.page_id,
            page.visibility,
            len(page.visuals),
            page.size,
        ])
    sections.append(Section(
        "Листы",
        ["№ листа", "Имя листа", "ID листа", "Видимость", "Количество визуалов", "Размеры"],
        page_rows))

    # 9. Визуальные элементы ---------------------------------------------
    visual_rows: List[Sequence[Any]] = []
    for page in result.report.pages:
        for visual in page.visuals:
            if not visual.fields:
                visual_rows.append([
                    page.name,
                    f"VIS_ID :{visual.visual_id}",
                    visual.visual_type,
                    EMPTY, EMPTY, EMPTY, text_or_dash(visual.title),
                    EMPTY, EMPTY,
                    "—", "—", "—",
                ])
                continue
            for item in visual.fields:
                filters = visual.filters[0] if visual.filters else None
                table_cell = (Link(item.table_id, f"#row-{item.table_id}")
                              if _TABLE_ID.match(item.table_id or "") else EMPTY)
                field_cell = (Link(item.field_id, f"#row-{item.field_id}")
                              if _FIELD_ID.match(item.field_id or "") else EMPTY)
                visual_rows.append([
                    page.name,
                    f"VIS_ID :{visual.visual_id}",
                    visual.visual_type,
                    item.role,
                    item.order,
                    item.display_name or item.field,
                    text_or_dash(item.display_name),
                    table_cell,
                    field_cell,
                    text_or_dash(filters.entity) if filters else "—",
                    text_or_dash(filters.property_name) if filters else "—",
                    text_or_dash(filters.expression) if filters else "—",
                ])
    sections.append(Section(
        "Визуальные элементы",
        ["Имя листа", "ID визуала", "Тип визуала", "Роль", "Порядок", "Поле",
         "Отображаемое имя", "№ таблицы", "№ столбца/меры",
         "FilterTargetEntity", "FilterTargetProperty", "FilterExpressionShort"],
        visual_rows))

    # 10. Условное форматирование ----------------------------------------
    format_rows: List[Sequence[Any]] = []
    for item in result.report.conditional_formats:
        format_rows.append([
            item.page,
            f"VIS_ID :{item.visual_id}",
            text_or_dash(item.field),
            text_or_dash(item.element),
            text_or_dash(item.rule),
            text_or_dash(item.color),
        ])
    sections.append(Section(
        "Условное форматирование",
        ["Имя листа", "ID визуала", "Поле", "Элемент", "Правило", "Цвет"],
        format_rows))

    # 11. RLS/OLS ---------------------------------------------------------
    role_rows: List[Sequence[Any]] = []
    for role in model.roles:
        if not role.table_permissions and not role.column_permissions:
            role_rows.append([role.name, text_or_dash(role.model_permission),
                              EMPTY, EMPTY, EMPTY])
            continue
        for permission in role.table_permissions:
            role_rows.append([
                role.name,
                text_or_dash(role.model_permission),
                text_or_dash(permission.table),
                text_or_dash(permission.filter),
                "\n".join(role.column_permissions) if role.column_permissions else EMPTY,
            ])
        for restriction in role.column_permissions:
            role_rows.append([
                role.name,
                text_or_dash(role.model_permission),
                EMPTY, EMPTY, restriction,
            ])
    sections.append(Section(
        "Безопасность (RLS/OLS)",
        ["Роль", "Разрешение модели", "Таблица", "Правило RLS", "Объектные ограничения"],
        role_rows))

    # 12. Линейдж ---------------------------------------------------------
    lineage_headers = ["Тип источника", "ID источника", "Имя источника",
                       "Тип приемника", "ID приемника", "Имя приемника",
                       "Тип связи", "Контекст"]
    all_edges = graph.rows() if graph is not None else []
    sections.append(Section("Линейдж", lineage_headers, all_edges))

    focus_headers = ["ID фокуса", "Тип фокуса", "Имя фокуса"] + lineage_headers
    upstream_rows: List[Sequence[Any]] = []
    downstream_rows: List[Sequence[Any]] = []
    if graph is not None:
        # Как в эталонном документе: зависимости по каждому объекту модели.
        for node_id, node_type, _name in graph.focus_options():
            if node_type not in (TYPE_TABLE, TYPE_COLUMN, TYPE_MEASURE):
                continue
            upstream_rows.extend(graph.rows(node_id, "up"))
            downstream_rows.extend(graph.rows(node_id, "down"))
    sections.append(Section("Lineage_Upstream", focus_headers, upstream_rows))
    sections.append(Section("Lineage_Downstream", focus_headers, downstream_rows))

    # 13. Статистика ------------------------------------------------------
    sections.append(Section("Статистика", ["Параметр", "Значение"],
                            result.statistics_rows()))
    return sections


def build_focus_sections(result: AnalysisResult, focus: str) -> List[Section]:
    """Разделы Lineage_Upstream/Downstream для выбранного фокуса."""
    graph = result.lineage
    headers = ["ID фокуса", "Тип фокуса", "Имя фокуса",
               "Тип источника", "ID источника", "Имя источника",
               "Тип приемника", "ID приемника", "Имя приемника",
               "Тип связи", "Контекст"]
    if graph is None:
        return [Section("Lineage_Upstream", headers, []),
                Section("Lineage_Downstream", headers, [])]
    node_id = graph.find_id(focus) or focus
    return [
        Section("Lineage_Upstream", headers, graph.rows(node_id, "up")),
        Section("Lineage_Downstream", headers, graph.rows(node_id, "down")),
    ]


def build_contents(sections: Sequence[Section]) -> Section:
    """Раздел «Содержание отчета»: номер, имя и количество строк."""
    rows = [[index, section.name, section.count]
            for index, section in enumerate(sections, start=1)]
    return Section("Содержание отчета", ["№ раздела", "Имя раздела", "Количество"], rows)


def build_document(result: AnalysisResult,
                   focus: str = "") -> List[Section]:
    """Документ целиком: содержание + разделы (+ линедж по фокусу)."""
    base = build_sections(result)
    if focus:
        focus_sections = build_focus_sections(result, focus)
        by_name = {section.name: section for section in base}
        by_name["Lineage_Upstream"] = focus_sections[0]
        by_name["Lineage_Downstream"] = focus_sections[1]
    contents = build_contents(base)
    return [contents] + base
