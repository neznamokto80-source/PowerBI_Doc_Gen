"""Разбор слоя модели ``.pbit`` — ``DataModelSchema``.

Функции терпимы к отсутствующим ключам: структура файла немного отличается
между версиями Power BI, поэтому любое поле читается с значением по умолчанию.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

from core.schema import (
    ColumnDoc,
    ExpressionDoc,
    HierarchyDoc,
    MeasureDoc,
    ModelDoc,
    PartitionDoc,
    RelationshipDoc,
    RoleDoc,
    TableDoc,
    TablePermissionDoc,
    as_multiline,
)

SOURCE_TYPE_LABELS = {
    "m": "Power Query (M)",
    "calculated": "Вычисляемая таблица (DAX)",
    "entity": "Сущность",
    "structuredData": "Структурированные данные",
    "query": "Запрос",
    "policyRange": "Диапазон политики",
}


def source_type_label(source_type: Any, table_is_calculated: bool = False) -> str:
    """Человеческая подпись источника раздела."""
    key = str(source_type or "")
    if key in SOURCE_TYPE_LABELS:
        return SOURCE_TYPE_LABELS[key]
    if table_is_calculated:
        return SOURCE_TYPE_LABELS["calculated"]
    return key or "Не указан"


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in {"true", "1", "yes"}


def _clean_name(value: Any) -> str:
    """Имя без обрамляющих одинарных кавычек.

    В DataModelSchema встречается имя меры ``'!7.0 Чистая прибыль'``:
    в интерфейсе и в queryRef оно без кавычек.
    """
    text = str(value or "").strip()
    if len(text) >= 2 and text.startswith("'") and text.endswith("'"):
        text = text[1:-1].strip()
    return text


def _format_from_measure(measure: Dict[str, Any]) -> str:
    """Строка формата меры: поле, определение или аннотация ``Format``."""
    direct = str(measure.get("formatString") or "").strip()
    if direct:
        return direct

    definition = measure.get("formatStringDefinition")
    if isinstance(definition, dict):
        expression = as_multiline(definition.get("expression")).strip()
        if expression:
            return expression
    elif isinstance(definition, str) and definition.strip():
        try:
            parsed = json.loads(definition)
        except json.JSONDecodeError:
            return definition.strip()
        if isinstance(parsed, dict):
            expression = as_multiline(parsed.get("expression")).strip()
            if expression:
                return expression

    for annotation in measure.get("annotations") or []:
        if not isinstance(annotation, dict):
            continue
        if str(annotation.get("name")) != "Format":
            continue
        value = annotation.get("value")
        if isinstance(value, dict):
            value = value.get("expression")
        text = as_multiline(value).strip()
        if not text:
            continue
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return text
        if isinstance(parsed, dict):
            return str(parsed.get("formatString") or "").strip()
        return text
    return ""


def _annotation_map(raw: Any) -> Dict[str, str]:
    """Аннотации объекта в словарь имя → значение."""
    result: Dict[str, str] = {}
    for annotation in raw or []:
        if not isinstance(annotation, dict):
            continue
        name = str(annotation.get("name") or "")
        if not name:
            continue
        value = annotation.get("value")
        result[name] = as_multiline(value) if isinstance(value, list) else \
            str(value if value is not None else "")
    return result


def _parse_partitions(table: Dict[str, Any]) -> List[PartitionDoc]:
    partitions: List[PartitionDoc] = []
    for partition in table.get("partitions") or []:
        if not isinstance(partition, dict):
            continue
        source = partition.get("source") or {}
        if not isinstance(source, dict):
            source = {}
        partitions.append(PartitionDoc(
            name=str(partition.get("name") or ""),
            source_type=str(source.get("type") or ""),
            expression=as_multiline(source.get("expression")),
            mode=str(partition.get("mode") or ""),
        ))
    return partitions


def _parse_columns(table: Dict[str, Any], table_name: str,
                   calculated_table: bool) -> List[ColumnDoc]:
    columns: List[ColumnDoc] = []
    for column in table.get("columns") or []:
        if not isinstance(column, dict):
            continue
        column_type = str(column.get("type") or "")
        if calculated_table and not column_type:
            column_type = "calculatedTableColumn"
        columns.append(ColumnDoc(
            name=str(column.get("name") or ""),
            table=table_name,
            description=str(column.get("description") or ""),
            data_type=str(column.get("dataType") or ""),
            column_type=column_type,
            format_string=str(column.get("formatString") or ""),
            sort_by=str(column.get("sortByColumn") or ""),
            summarize_by=str(column.get("summarizeBy") or ""),
            expression=as_multiline(column.get("expression")),
            is_hidden=_truthy(column.get("isHidden")),
            lineage_tag=str(column.get("lineageTag") or ""),
            source_column=str(column.get("sourceColumn") or ""),
            annotations=_annotation_map(column.get("annotations")),
        ))
    return columns


def _parse_measures(table: Dict[str, Any], table_name: str) -> List[MeasureDoc]:
    measures: List[MeasureDoc] = []
    for measure in table.get("measures") or []:
        if not isinstance(measure, dict):
            continue
        measures.append(MeasureDoc(
            name=_clean_name(measure.get("name")),
            table=table_name,
            expression=as_multiline(measure.get("expression")),
            format_string=_format_from_measure(measure),
            display_folder=str(measure.get("displayFolder") or ""),
            description=str(measure.get("description") or ""),
            is_hidden=_truthy(measure.get("isHidden")),
            lineage_tag=str(measure.get("lineageTag") or ""),
        ))
    measures.sort(key=lambda item: item.name.casefold())
    return measures


def _parse_hierarchies(table: Dict[str, Any],
                       table_name: str) -> List[HierarchyDoc]:
    """Иерархии таблицы и их уровни (порядок уровней сохраняется)."""
    hierarchies: List[HierarchyDoc] = []
    for raw in table.get("hierarchies") or []:
        if not isinstance(raw, dict):
            continue
        levels = [str(level.get("name") or "")
                  for level in raw.get("levels") or []
                  if isinstance(level, dict) and level.get("name")]
        hierarchies.append(HierarchyDoc(
            name=str(raw.get("name") or ""),
            table=table_name,
            levels=levels,
        ))
    return hierarchies


def _parse_relationships(model: Dict[str, Any]) -> List[RelationshipDoc]:
    relationships: List[RelationshipDoc] = []
    for relation in model.get("relationships") or []:
        if not isinstance(relation, dict):
            continue
        is_active = relation.get("isActive")
        relationships.append(RelationshipDoc(
            name=str(relation.get("name") or ""),
            from_table=str(relation.get("fromTable") or ""),
            from_column=str(relation.get("fromColumn") or ""),
            to_table=str(relation.get("toTable") or ""),
            to_column=str(relation.get("toColumn") or ""),
            is_active=True if is_active is None else _truthy(is_active),
            cross_filter=str(relation.get("crossFilteringBehavior") or ""),
            from_cardinality=str(relation.get("fromCardinality") or ""),
            to_cardinality=str(relation.get("toCardinality") or ""),
        ))
    return relationships


def _expression_is_parameter(expression: Dict[str, Any]) -> bool:
    text = as_multiline(expression.get("expression"))
    if "IsParameterQuery=true" in text or "IsParameterQuery = true" in text:
        return True
    for annotation in expression.get("annotations") or []:
        if not isinstance(annotation, dict):
            continue
        name = str(annotation.get("name") or "")
        if name in {"PBI_IsParameterQuery", "IsParameterQuery"}:
            return _truthy(annotation.get("value"))
        if name == "PBI_ResultType" and text.strip():
            # Параметр-запрос всегда помечен этим типом результата.
            return "meta [" in text
    return False


def _parse_expressions(model: Dict[str, Any]) -> List[ExpressionDoc]:
    expressions: List[ExpressionDoc] = []
    for expression in model.get("expressions") or []:
        if not isinstance(expression, dict):
            continue
        text = as_multiline(expression.get("expression"))
        expressions.append(ExpressionDoc(
            name=str(expression.get("name") or ""),
            expression=text,
            description=str(expression.get("description") or ""),
            kind=str(expression.get("kind") or "m"),
            is_parameter=_expression_is_parameter(expression),
        ))
    expressions.sort(key=lambda item: (not item.is_parameter, item.name.casefold()))
    return expressions


def _parse_roles(model: Dict[str, Any]) -> List[RoleDoc]:
    roles: List[RoleDoc] = []
    for role in model.get("roles") or []:
        if not isinstance(role, dict):
            continue
        permissions: List[TablePermissionDoc] = []
        for permission in role.get("tablePermissions") or []:
            if not isinstance(permission, dict):
                continue
            permissions.append(TablePermissionDoc(
                table=str(permission.get("name") or ""),
                filter=as_multiline(permission.get("filterExpression")),
            ))
        roles.append(RoleDoc(
            name=str(role.get("name") or ""),
            model_permission=str(role.get("modelPermission") or ""),
            table_permissions=permissions,
        ))
    return roles


def parse_model(schema: Dict[str, Any]) -> ModelDoc:
    """Разобрать ``DataModelSchema`` в :class:`ModelDoc`."""
    model_part = schema.get("model") or {}
    if not isinstance(model_part, dict):
        model_part = {}

    model = ModelDoc(
        name=str(schema.get("name") or model_part.get("name") or ""),
        compatibility_level=schema.get("compatibilityLevel") or "",
        culture=str(model_part.get("culture") or ""),
        relationships=_parse_relationships(model_part),
        expressions=_parse_expressions(model_part),
        roles=_parse_roles(model_part),
    )

    for raw_table in model_part.get("tables") or []:
        if not isinstance(raw_table, dict):
            continue
        name = str(raw_table.get("name") or "")
        partitions = _parse_partitions(raw_table)
        calculated = any(item.source_type == "calculated" for item in partitions)
        model.hierarchies.extend(_parse_hierarchies(raw_table, name))
        table_annotations = _annotation_map(raw_table.get("annotations"))
        model.tables.append(TableDoc(
            name=name,
            description=str(raw_table.get("description") or ""),
            is_hidden=_truthy(raw_table.get("isHidden")),
            is_calculated=calculated,
            columns=_parse_columns(raw_table, name, calculated),
            measures=_parse_measures(raw_table, name),
            partitions=partitions,
            lineage_tag=str(raw_table.get("lineageTag") or ""),
            navigation_step=table_annotations.get("PBI_NavigationStepName", ""),
        ))

    model.query_order = _parse_query_order(model_part)
    model.tables = _order_tables(model.tables, model.query_order)
    return model


def _parse_query_order(model_part: Dict[str, Any]) -> List[str]:
    """Порядок таблиц из ``PBI_QueryOrder``: как в списке «Данные» Power BI."""
    for annotation in model_part.get("annotations") or []:
        if not isinstance(annotation, dict):
            continue
        if str(annotation.get("name")) != "PBI_QueryOrder":
            continue
        value = annotation.get("value")
        items = value
        if isinstance(value, str):
            try:
                items = json.loads(value)
            except json.JSONDecodeError:
                return []
        if isinstance(items, list):
            return [str(item) for item in items]
    return []


def _order_tables(tables: List[TableDoc], order: List[str]) -> List[TableDoc]:
    """Переставить таблицы по ``PBI_QueryOrder``.

    В файле таблицы идут в порядке создания, а в Power BI — в порядке запросов;
    от этого зависят номера таблиц в ID столбцов. Служебные таблицы, которых
    нет в списке, остаются в конце в исходном порядке.
    """
    if not order:
        return tables
    by_name = {table.name.casefold(): table for table in tables}
    ordered: List[TableDoc] = []
    for name in order:
        table = by_name.pop(name.casefold(), None)
        if table is not None and table not in ordered:
            ordered.append(table)
    for table in tables:
        if table not in ordered:
            ordered.append(table)
    return ordered


def model_statistics(model: ModelDoc) -> List[tuple]:
    """Короткая сводка модели для раздела «Статистика»."""
    return [
        ("Всего таблиц", len(model.tables)),
        ("Всего столбцов", len(model.all_columns)),
        ("Всего мер", len(model.all_measures)),
        ("Всего связей", len(model.relationships)),
        ("Всего источников (M)", len(model.power_queries)),
        ("Всего параметров M", len(model.parameters)),
        ("Всего ролей безопасности", len(model.roles)),
    ]
