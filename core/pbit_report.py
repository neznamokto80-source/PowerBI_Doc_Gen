"""Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``.

Layout содержит листы (``sections``), визуальные контейнеры с координатами и
конфигурацией (JSON-строка) и фильтры (тоже JSON-строка). Из конфигурации
достаются тип визуала, заголовок, роли полей и правила условного форматирования.
"""
from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List, Tuple

from core.schema import (
    ConditionalFormatDoc,
    PageDoc,
    ReportDoc,
    VisualDoc,
    VisualFieldDoc,
    VisualFilterDoc,
)

# Порядок символов сравнения в AST фильтров Power BI (приближение: точный
# enum не документирован, для документации важен сам смысл правила).
COMPARISON_SYMBOLS = {0: "=", 1: ">", 2: ">=", 3: "<", 4: "<=", 5: "<>"}

PROPERTY_LABELS = {
    "backColor": "Значение (фон)",
    "fontColor": "Значение (шрифт)",
    "fill": "Значение (фон)",
    "color": "Значение (цвет)",
    "icon": "Значение (значок)",
    "dataBars": "Значение (гистограмма)",
}


def _json_obj(value: Any) -> Dict[str, Any]:
    """JSON-строка (или уже объект) в словарь."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str) and value.strip():
        try:
            parsed = json.loads(value)
        except (json.JSONDecodeError, ValueError):
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def _json_any(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return json.loads(value)
        except (json.JSONDecodeError, ValueError):
            return None
    return None


def _number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _string(value: Any) -> str:
    return "" if value is None else str(value)


def _unquote(text: Any) -> str:
    """Снять кавычки JSON-литерала (``"Заголовок"`` → ``Заголовок``)."""
    value = _string(text).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def _split_query_ref(query_ref: str) -> Tuple[str, str, str]:
    """``measure: 'Таблица'.Мера`` → (тип, таблица, поле).

    В Layout меры помечаются ведущим ``!`` (``Продажи.!Итог``), а имена могут
    содержать точки; окончательное разрешение делает анализатор по списку
    таблиц модели.
    """
    text = _string(query_ref).strip()
    kind = "field"
    lowered = text.lower()
    if lowered.startswith("measure:"):
        kind = "measure"
        text = text[len("measure:"):].strip()
    elif lowered.startswith("column:"):
        kind = "column"
        text = text[len("column:"):].strip()
    if "." in text:
        table, field = text.rsplit(".", 1)
    else:
        table, field = "", text
    table = _unquote(table.strip())
    field = _unquote(field.strip())
    if field.startswith("!"):
        kind = "measure"
        field = field[1:]
    return kind, table, field


def visual_title(config: Dict[str, Any]) -> str:
    """Заголовок визуала из ``vcObjects.title``."""
    containers = []
    single = config.get("singleVisual")
    if isinstance(single, dict):
        containers.append(single)
    containers.append(config)

    for container in containers:
        objects = container.get("vcObjects")
        if not isinstance(objects, dict):
            continue
        titles = objects.get("title")
        if not isinstance(titles, list):
            continue
        for item in titles:
            if not isinstance(item, dict):
                continue
            properties = item.get("properties")
            if not isinstance(properties, dict):
                continue
            text = properties.get("text")
            expr = text.get("expr") if isinstance(text, dict) else None
            value = _title_text(expr)
            if value:
                return value
    return ""


def _title_text(node: Any) -> str:
    """Текст заголовка: литерал или выражение динамического заголовка.

    Динамический заголовок Power BI хранит выражением: например, для листа
    с подписью «[Название]» в Layout лежит ``Measure.Property = "Название"``,
    а для столбца — ``Column`` с таблицей. Готовой строки в файле нет,
    поэтому подписью становится читаемая ссылка «[Название]» или
    «параметр[Параметр]» — иначе визуал выглядит безымянным.
    """
    if not isinstance(node, dict):
        return ""
    literal = node.get("Literal")
    if isinstance(literal, dict):
        return _unquote(literal.get("Value"))
    for key in ("Measure", "Column"):
        item = node.get(key)
        if not isinstance(item, dict) or not item.get("Property"):
            continue
        name = _string(item.get("Property"))
        source = _json_obj(item.get("Expression")).get("SourceRef") or {}
        entity = _string(source.get("Entity"))
        if key == "Column" and entity and entity != "Measure":
            return f"{entity}[{name}]"
        return f"[{name}]"
    for value in node.values():
        found = _title_text(value)
        if found:
            return found
    return ""


def _semantic_select(query: Any) -> List[Dict[str, Any]]:
    """``Select`` из JSON-строки ``query`` контейнера визуала."""
    data = _json_obj(query)
    commands = data.get("Commands")
    if isinstance(commands, list):
        for command in commands:
            if not isinstance(command, dict):
                continue
            shape = command.get("SemanticQueryDataShapeCommand")
            if not isinstance(shape, dict):
                continue
            inner = shape.get("Query")
            if not isinstance(inner, dict):
                continue
            select = inner.get("Select")
            if isinstance(select, list):
                return [item for item in select if isinstance(item, dict)]
    return []


def _query_metadata(single: Dict[str, Any], query: Any = None) -> Dict[str, str]:
    """Точные имена полей из ``queryMetadata``: queryRef → имя в модели.

    В Layout ``queryRef`` бывает искажён: у меры «700.1 точка безубыточности»
    он записан как ``! Меры SQL.100.1 точка безубыточности``, и разбор по
    точке даёт несуществующее «1 точка безубыточности». Настоящее имя лежит
    в ``queryMetadata.Select[].Measure.Property`` (или ``Column.Property``).
    """
    result: Dict[str, str] = {}
    items: List[Dict[str, Any]] = []
    metadata = single.get("queryMetadata")
    if isinstance(metadata, dict) and isinstance(metadata.get("Select"), list):
        items = [item for item in metadata["Select"] if isinstance(item, dict)]
    if not items:
        items = _semantic_select(query)
    for item in items:
        name = _string(item.get("Name"))
        if not name:
            continue
        real = ""
        for kind in ("Measure", "Column"):
            holder = item.get(kind)
            if isinstance(holder, dict):
                real = _string(holder.get("Property")) or real
                if real:
                    break
        if not real:
            real = _string(item.get("Restatement"))
        if real:
            result[name.casefold()] = real
    return result


def _parse_fields(config: Dict[str, Any], query: Any = None) -> List[VisualFieldDoc]:
    single = config.get("singleVisual")
    if not isinstance(single, dict):
        return []
    projections = single.get("projections")
    if not isinstance(projections, dict):
        return []

    metadata = _query_metadata(single, query)
    fields: List[VisualFieldDoc] = []
    for role, items in projections.items():
        if not isinstance(items, list):
            continue
        for order, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                continue
            query_ref = _string(item.get("queryRef"))
            kind, table, field = _split_query_ref(query_ref)
            real = metadata.get(query_ref.casefold())
            if real:
                # Точное имя важнее эвристики: по нему analyzer найдёт меру
                # или столбец без разбора неоднозначных точек.
                field = real
                query_ref = real
            fields.append(VisualFieldDoc(
                role=_string(role),
                order=order,
                query_ref=query_ref,
                display_name=field or query_ref,
                table=table,
                field=field,
                field_id=kind,
            ))
    return fields


def _find_column_refs(node: Any, out: List[Tuple[str, str]]) -> None:
    """Собрать ссылки ``(сущность, свойство)`` из AST фильтра."""
    if isinstance(node, dict):
        column = node.get("Column")
        if isinstance(column, dict) and column.get("Property"):
            entity = ""
            expression = column.get("Expression")
            if isinstance(expression, dict):
                source = expression.get("SourceRef")
                if isinstance(source, dict):
                    entity = _string(source.get("Entity"))
            out.append((entity, _string(column.get("Property"))))
        for value in node.values():
            _find_column_refs(value, out)
    elif isinstance(node, list):
        for item in node:
            _find_column_refs(item, out)


def _find_literals(node: Any, out: List[str]) -> None:
    """Собрать значения литералов фильтра."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in {"Value", "Values", "Literal"}:
                if isinstance(value, (int, float)):
                    out.append(str(value))
                elif isinstance(value, str):
                    out.append(_unquote(value))
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, (int, float)):
                            out.append(str(item))
                        elif isinstance(item, str):
                            out.append(_unquote(item))
            _find_literals(value, out)
    elif isinstance(node, list):
        for item in node:
            _find_literals(item, out)


def _has_key(node: Any, name: str) -> bool:
    if isinstance(node, dict):
        return name in node or any(_has_key(value, name) for value in node.values())
    if isinstance(node, list):
        return any(_has_key(item, name) for item in node)
    return False


def _summarize_filter(data: Any, entity: str, prop: str) -> str:
    """Короткое правило фильтра: ``use_in_dds IN (1)``."""
    if not prop:
        return ""
    values: List[str] = []
    _find_literals(data, values)
    unique: List[str] = []
    for item in values:
        if item not in unique:
            unique.append(item)
    if _has_key(data, "In") or len(unique) > 1:
        joined = ", ".join(unique) if unique else "…"
        return f"{prop} IN ({joined})"
    if unique:
        return f"{prop} = {unique[0]}"
    return prop


def _parse_filters(raw: Any) -> List[VisualFilterDoc]:
    data = _json_any(raw)
    if data is None:
        return []
    refs: List[Tuple[str, str]] = []
    _find_column_refs(data, refs)
    seen: List[VisualFilterDoc] = []
    for entity, prop in refs:
        if any(item.property_name == prop and item.entity == entity for item in seen):
            continue
        seen.append(VisualFilterDoc(
            entity=entity,
            property_name=prop,
            expression=_summarize_filter(data, entity, prop),
            raw=_string(raw),
        ))
    return seen


def _collect_conditionals(node: Any, path: Tuple[str, ...],
                          out: List[Tuple[Tuple[str, ...], Dict[str, Any]]]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "Conditional" and isinstance(value, dict):
                out.append((path, value))
            else:
                _collect_conditionals(value, path + (str(key),), out)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _collect_conditionals(item, path + (str(index),), out)


def _literal_text(value: Any) -> str:
    """Текст литерала: строка без кавычек, число как есть."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return _unquote(_string(value))


def _ast_text(node: Any) -> str:
    """Читаемый текст условия из AST Power BI (для раздела УФ)."""
    if isinstance(node, dict):
        column = node.get("Column")
        if isinstance(column, dict) and column.get("Property"):
            return _string(column.get("Property"))
        measure = node.get("Measure")
        if isinstance(measure, dict) and measure.get("Property"):
            return _string(measure.get("Property"))
        literal = node.get("Literal")
        if isinstance(literal, dict):
            return _literal_text(literal.get("Value"))
        comparison = node.get("Comparison")
        if isinstance(comparison, dict):
            left = _ast_text(comparison.get("Left"))
            right = _ast_text(comparison.get("Right"))
            symbol = COMPARISON_SYMBOLS.get(comparison.get("ComparisonKind"), "?")
            return f"{left} {symbol} {right}"
        for key, glue in (("And", " и "), ("Or", " или ")):
            if key in node and isinstance(node[key], dict):
                pair = node[key]
                return (f"{_ast_text(pair.get('Left'))}{glue}"
                        f"{_ast_text(pair.get('Right'))}")
        if "Not" in node and isinstance(node["Not"], dict):
            return f"не {_ast_text(node['Not'].get('Expression'))}"
        for key in ("In", "Contains", "StartsWith", "EndsWith"):
            if key in node and isinstance(node[key], dict):
                payload = node[key]
                expressions = payload.get("Expressions") or []
                values = payload.get("Values") or []
                left = ", ".join(_ast_text(item) for item in expressions)
                right = ", ".join(_ast_text(item) for item in values)
                return f"{left} {key} ({right})"
        for value in node.values():
            text = _ast_text(value)
            if text:
                return text
        return ""
    if isinstance(node, list):
        parts = [_ast_text(item) for item in node]
        return ", ".join(part for part in parts if part)
    return _literal_text(node)


def _condition_cases(conditional: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Пары (правило, цвет) по каждому случаю ``Conditional``.

    В актуальном Layout правило лежит в ``Condition``, а цвет — в ``Value``;
    в старых файлах пара была в ``Value``/``Color``. Поддержаны оба вида.
    """
    cases = conditional.get("Cases")
    if not isinstance(cases, list):
        return []
    result: List[Tuple[str, str]] = []
    for case in cases:
        if not isinstance(case, dict):
            continue
        if "Condition" in case:
            rule = _ast_text(case.get("Condition"))
            color = _ast_text(case.get("Value"))
        else:
            rule = _ast_text(case.get("Value"))
            color = _ast_text(case.get("Color"))
        if rule or color:
            result.append((rule, color))
    return result


SPECIFIC_PROPERTIES = {"backColor", "fontColor", "dataBars", "icon"}


def element_label(path: Iterable[str]) -> str:
    """Подпись элемента оформления по пути ключей.

    Сначала ищутся конкретные свойства (фон/шрифт), потому что у цвета путь
    заканчивается общим ключом ``color``.
    """
    parts = list(path)
    for key in reversed(parts):
        if key in SPECIFIC_PROPERTIES:
            return PROPERTY_LABELS[key]
    for key in reversed(parts):
        if key in PROPERTY_LABELS:
            return PROPERTY_LABELS[key]
    if parts:
        return f"Значение ({parts[-1]})"
    return "Значение"


def _parse_conditional_formats(page: PageDoc, visual: VisualDoc,
                               config: Dict[str, Any]) -> List[ConditionalFormatDoc]:
    found: List[Tuple[Tuple[str, ...], Dict[str, Any]]] = []
    single = config.get("singleVisual")
    if isinstance(single, dict):
        _collect_conditionals(single.get("vcObjects"), ("vcObjects",), found)
        _collect_conditionals(single.get("objects"), ("objects",), found)
    _collect_conditionals(config.get("vcObjects"), ("vcObjects",), found)
    _collect_conditionals(config.get("objects"), ("objects",), found)

    field_name = visual.fields[0].query_ref if visual.fields else ""
    formats: List[ConditionalFormatDoc] = []
    for path, conditional in found:
        for rule, color in _condition_cases(conditional):
            formats.append(ConditionalFormatDoc(
                page=page.name,
                visual_id=visual.visual_id,
                field=field_name,
                element=element_label(path),
                rule=rule,
                color=color,
            ))
    return formats


def _page_hidden(config: Dict[str, Any]) -> bool:
    visibility = _string(config.get("visibility"))
    return visibility.lower() in {"hiddeninviewmode", "hidden"}


def parse_report(layout: Dict[str, Any]) -> ReportDoc:
    """Разобрать ``Report/Layout`` в :class:`ReportDoc`."""
    report = ReportDoc(has_report_layer=True)
    sections = layout.get("sections")
    if not isinstance(sections, list):
        sections = []

    pages: List[PageDoc] = []
    for index, section in enumerate(sections, start=1):
        if not isinstance(section, dict):
            continue
        section_config = _json_obj(section.get("config"))
        page = PageDoc(
            page_id=_string(section.get("name") or section.get("id")),
            display_name=_string(section.get("displayName")),
            internal_name=_string(section.get("name")),
            ordinal=int(_number(section.get("ordinal"), index)),
            width=_number(section.get("width")),
            height=_number(section.get("height")),
            hidden=_page_hidden(section_config),
        )

        containers = section.get("visualContainers")
        if not isinstance(containers, list):
            containers = []
        for container in containers:
            if not isinstance(container, dict):
                continue
            config = _json_obj(container.get("config"))
            single = config.get("singleVisual")
            visual_type = ""
            if isinstance(single, dict):
                visual_type = _string(single.get("visualType"))
            visual = VisualDoc(
                visual_id=_string(container.get("id") or container.get("name")),
                visual_type=visual_type or "unknown",
                title=visual_title(config),
                x=_number(container.get("x")),
                y=_number(container.get("y")),
                width=_number(container.get("width")),
                height=_number(container.get("height")),
                z=int(_number(container.get("z"))),
                page=page.name,
                fields=_parse_fields(config, container.get("query")),
                filters=_parse_filters(container.get("filters")),
            )
            page.visuals.append(visual)
            report.conditional_formats.extend(
                _parse_conditional_formats(page, visual, config)
            )

        page.visuals.sort(key=lambda item: (round(item.y, 2), round(item.x, 2),
                                           item.visual_id))
        pages.append(page)

    pages.sort(key=lambda item: (item.ordinal, item.display_name))
    report.pages = pages
    if not pages:
        report.has_report_layer = False
        report.absent_reason = "В файле нет листов отчёта."
    return report
