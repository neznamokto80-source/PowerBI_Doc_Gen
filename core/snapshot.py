"""Снапшот разбора в JSON: хранение модели и сравнение версий по файлам.

Снапшот — стабильный текстовый снимок уже разобранного отчёта: модель, слой
отчёта и предупреждения. Его можно положить в репозиторий и ревьюить через
``git diff``, а также сравнивать с новым разбором — без повторного чтения
``.pbit``/``.pbix``.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, List

from core.schema import (
    AnalysisResult,
    ColumnDoc,
    ConditionalFormatDoc,
    ExpressionDoc,
    MeasureDoc,
    ModelDoc,
    PageDoc,
    PartitionDoc,
    RelationshipDoc,
    ReportDoc,
    RoleDoc,
    StorageStatDoc,
    TableDoc,
    TablePermissionDoc,
    VisualDoc,
    VisualFieldDoc,
    VisualFilterDoc,
)

FORMAT = "powerbi-docgen-snapshot"
VERSION = 1


class SnapshotError(ValueError):
    """Файл не является снапшотом PowerBI DocGen."""


# --------------------------------------------------------------------------- #
#  Разбор → словарь
# --------------------------------------------------------------------------- #

def _partition(part: PartitionDoc) -> Dict[str, Any]:
    return {"name": part.name, "source_type": part.source_type,
            "expression": part.expression, "mode": part.mode}


def _column(column: ColumnDoc) -> Dict[str, Any]:
    return {
        "name": column.name,
        "table": column.table,
        "description": column.description,
        "data_type": column.data_type,
        "column_type": column.column_type,
        "format_string": column.format_string,
        "sort_by": column.sort_by,
        "summarize_by": column.summarize_by,
        "expression": column.expression,
        "is_hidden": column.is_hidden,
        "column_id": column.column_id,
        "table_id": column.table_id,
    }


def _measure(measure: MeasureDoc) -> Dict[str, Any]:
    return {
        "name": measure.name,
        "table": measure.table,
        "expression": measure.expression,
        "format_string": measure.format_string,
        "display_folder": measure.display_folder,
        "description": measure.description,
        "is_hidden": measure.is_hidden,
        "measure_id": measure.measure_id,
        "table_id": measure.table_id,
    }


def _table(table: TableDoc) -> Dict[str, Any]:
    return {
        "name": table.name,
        "description": table.description,
        "is_hidden": table.is_hidden,
        "is_calculated": table.is_calculated,
        "table_id": table.table_id,
        "columns": [_column(item) for item in table.columns],
        "measures": [_measure(item) for item in table.measures],
        "partitions": [_partition(item) for item in table.partitions],
    }


def _relationship(relation: RelationshipDoc) -> Dict[str, Any]:
    return {
        "name": relation.name,
        "from_table": relation.from_table,
        "from_column": relation.from_column,
        "to_table": relation.to_table,
        "to_column": relation.to_column,
        "is_active": relation.is_active,
        "cross_filter": relation.cross_filter,
        "from_cardinality": relation.from_cardinality,
        "to_cardinality": relation.to_cardinality,
    }


def _expression(expression: ExpressionDoc) -> Dict[str, Any]:
    return {
        "name": expression.name,
        "expression": expression.expression,
        "description": expression.description,
        "kind": expression.kind,
        "is_parameter": expression.is_parameter,
        "param_type": expression.param_type,
        "default_value": expression.default_value,
    }


def _role(role: RoleDoc) -> Dict[str, Any]:
    return {
        "name": role.name,
        "model_permission": role.model_permission,
        "table_permissions": [
            {"table": item.table, "filter": item.filter}
            for item in role.table_permissions
        ],
        "column_permissions": list(role.column_permissions),
    }


def _storage(item: StorageStatDoc) -> Dict[str, Any]:
    return {
        "table": item.table,
        "column": item.column,
        "cardinality": item.cardinality,
        "data_size": item.data_size,
        "dictionary": item.dictionary,
        "hash_index": item.hash_index,
    }


def _visual_field(item: VisualFieldDoc) -> Dict[str, Any]:
    return {
        "role": item.role,
        "order": item.order,
        "query_ref": item.query_ref,
        "display_name": item.display_name,
        "table": item.table,
        "field": item.field,
        "table_id": item.table_id,
        "field_id": item.field_id,
    }


def _visual_filter(item: VisualFilterDoc) -> Dict[str, Any]:
    return {
        "entity": item.entity,
        "property_name": item.property_name,
        "expression": item.expression,
        "raw": item.raw,
    }


def _visual(visual: VisualDoc) -> Dict[str, Any]:
    return {
        "visual_id": visual.visual_id,
        "visual_type": visual.visual_type,
        "title": visual.title,
        "x": visual.x,
        "y": visual.y,
        "width": visual.width,
        "height": visual.height,
        "z": visual.z,
        "page": visual.page,
        "is_group": visual.is_group,
        "group_name": visual.group_name,
        "fields": [_visual_field(item) for item in visual.fields],
        "filters": [_visual_filter(item) for item in visual.filters],
    }


def _page(page: PageDoc) -> Dict[str, Any]:
    return {
        "page_id": page.page_id,
        "display_name": page.display_name,
        "internal_name": page.internal_name,
        "ordinal": page.ordinal,
        "width": page.width,
        "height": page.height,
        "hidden": page.hidden,
        "visuals": [_visual(item) for item in page.visuals],
        "filters": [_visual_filter(item) for item in page.filters],
    }


def _conditional_format(item: ConditionalFormatDoc) -> Dict[str, Any]:
    return {
        "page": item.page,
        "visual_id": item.visual_id,
        "field": item.field,
        "element": item.element,
        "rule": item.rule,
        "color": item.color,
    }


def to_dict(result: AnalysisResult) -> Dict[str, Any]:
    """Снимок разбора в виде, пригодном для ``json.dump``."""
    model = result.model
    report = result.report
    return {
        "format": FORMAT,
        "version": VERSION,
        # Абсолютного пути и даты в снимке нет: иначе каждый прогон
        # даёт ложные изменения в git diff.
        "file_name": result.file_name,
        "file_kind": result.file_kind,
        "model": {
            "name": model.name,
            "compatibility_level": model.compatibility_level,
            "culture": model.culture,
            "tables": [_table(item) for item in model.tables],
            "relationships": [_relationship(item)
                              for item in model.relationships],
            "expressions": [_expression(item) for item in model.expressions],
            "roles": [_role(item) for item in model.roles],
            "storage": [_storage(item) for item in model.storage],
        },
        "report": {
            "has_report_layer": report.has_report_layer,
            "absent_reason": report.absent_reason,
            "pages": [_page(item) for item in report.pages],
            "conditional_formats": [_conditional_format(item)
                                    for item in report.conditional_formats],
        },
        "warnings": list(result.warnings),
    }


# --------------------------------------------------------------------------- #
#  Словарь → разбор
# --------------------------------------------------------------------------- #

def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_dict(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> List[Any]:
    return value if isinstance(value, list) else []


def _read_partition(data: Dict[str, Any]) -> PartitionDoc:
    return PartitionDoc(
        name=_text(data.get("name")),
        source_type=_text(data.get("source_type")),
        expression=_text(data.get("expression")),
        mode=_text(data.get("mode")),
    )


def _read_column(data: Dict[str, Any]) -> ColumnDoc:
    return ColumnDoc(
        name=_text(data.get("name")),
        table=_text(data.get("table")),
        description=_text(data.get("description")),
        data_type=_text(data.get("data_type")),
        column_type=_text(data.get("column_type")),
        format_string=_text(data.get("format_string")),
        sort_by=_text(data.get("sort_by")),
        summarize_by=_text(data.get("summarize_by")),
        expression=_text(data.get("expression")),
        is_hidden=bool(data.get("is_hidden")),
        column_id=_text(data.get("column_id")),
        table_id=_text(data.get("table_id")),
    )


def _read_measure(data: Dict[str, Any]) -> MeasureDoc:
    return MeasureDoc(
        name=_text(data.get("name")),
        table=_text(data.get("table")),
        expression=_text(data.get("expression")),
        format_string=_text(data.get("format_string")),
        display_folder=_text(data.get("display_folder")),
        description=_text(data.get("description")),
        is_hidden=bool(data.get("is_hidden")),
        measure_id=_text(data.get("measure_id")),
        table_id=_text(data.get("table_id")),
    )


def _read_table(data: Dict[str, Any]) -> TableDoc:
    return TableDoc(
        name=_text(data.get("name")),
        description=_text(data.get("description")),
        is_hidden=bool(data.get("is_hidden")),
        is_calculated=bool(data.get("is_calculated")),
        columns=[_read_column(_as_dict(item))
                 for item in _as_list(data.get("columns"))],
        measures=[_read_measure(_as_dict(item))
                  for item in _as_list(data.get("measures"))],
        partitions=[_read_partition(_as_dict(item))
                    for item in _as_list(data.get("partitions"))],
        table_id=_text(data.get("table_id")),
    )


def _read_relationship(data: Dict[str, Any]) -> RelationshipDoc:
    return RelationshipDoc(
        name=_text(data.get("name")),
        from_table=_text(data.get("from_table")),
        from_column=_text(data.get("from_column")),
        to_table=_text(data.get("to_table")),
        to_column=_text(data.get("to_column")),
        is_active=bool(data.get("is_active", True)),
        cross_filter=_text(data.get("cross_filter")),
        from_cardinality=_text(data.get("from_cardinality")),
        to_cardinality=_text(data.get("to_cardinality")),
    )


def _read_expression(data: Dict[str, Any]) -> ExpressionDoc:
    return ExpressionDoc(
        name=_text(data.get("name")),
        expression=_text(data.get("expression")),
        description=_text(data.get("description")),
        kind=_text(data.get("kind")) or "m",
        is_parameter=bool(data.get("is_parameter")),
        param_type=_text(data.get("param_type")),
        default_value=_text(data.get("default_value")),
    )


def _read_role(data: Dict[str, Any]) -> RoleDoc:
    permissions = [
        TablePermissionDoc(table=_text(_as_dict(item).get("table")),
                           filter=_text(_as_dict(item).get("filter")))
        for item in _as_list(data.get("table_permissions"))
    ]
    return RoleDoc(
        name=_text(data.get("name")),
        model_permission=_text(data.get("model_permission")),
        table_permissions=permissions,
        column_permissions=[_text(item)
                            for item in _as_list(data.get("column_permissions"))],
    )


def _read_storage(data: Dict[str, Any]) -> StorageStatDoc:
    return StorageStatDoc(
        table=_text(data.get("table")),
        column=_text(data.get("column")),
        cardinality=int(_number(data.get("cardinality"))),
        data_size=int(_number(data.get("data_size"))),
        dictionary=int(_number(data.get("dictionary"))),
        hash_index=int(_number(data.get("hash_index"))),
    )


def _read_visual_field(data: Dict[str, Any]) -> VisualFieldDoc:
    return VisualFieldDoc(
        role=_text(data.get("role")),
        order=int(_number(data.get("order"))),
        query_ref=_text(data.get("query_ref")),
        display_name=_text(data.get("display_name")),
        table=_text(data.get("table")),
        field=_text(data.get("field")),
        table_id=_text(data.get("table_id")),
        field_id=_text(data.get("field_id")),
    )


def _read_visual_filter(data: Dict[str, Any]) -> VisualFilterDoc:
    return VisualFilterDoc(
        entity=_text(data.get("entity")),
        property_name=_text(data.get("property_name")),
        expression=_text(data.get("expression")),
        raw=_text(data.get("raw")),
    )


def _read_visual(data: Dict[str, Any]) -> VisualDoc:
    return VisualDoc(
        visual_id=_text(data.get("visual_id")),
        visual_type=_text(data.get("visual_type")),
        title=_text(data.get("title")),
        x=_number(data.get("x")),
        y=_number(data.get("y")),
        width=_number(data.get("width")),
        height=_number(data.get("height")),
        z=int(_number(data.get("z"))),
        page=_text(data.get("page")),
        is_group=bool(data.get("is_group")),
        group_name=_text(data.get("group_name")),
        fields=[_read_visual_field(_as_dict(item))
                for item in _as_list(data.get("fields"))],
        filters=[_read_visual_filter(_as_dict(item))
                 for item in _as_list(data.get("filters"))],
    )


def _read_page(data: Dict[str, Any]) -> PageDoc:
    return PageDoc(
        page_id=_text(data.get("page_id")),
        display_name=_text(data.get("display_name")),
        internal_name=_text(data.get("internal_name")),
        ordinal=int(_number(data.get("ordinal"))),
        width=_number(data.get("width")),
        height=_number(data.get("height")),
        hidden=bool(data.get("hidden")),
        visuals=[_read_visual(_as_dict(item))
                 for item in _as_list(data.get("visuals"))],
        filters=[_read_visual_filter(_as_dict(item))
                 for item in _as_list(data.get("filters"))],
    )


def _read_conditional_format(data: Dict[str, Any]) -> ConditionalFormatDoc:
    return ConditionalFormatDoc(
        page=_text(data.get("page")),
        visual_id=_text(data.get("visual_id")),
        field=_text(data.get("field")),
        element=_text(data.get("element")),
        rule=_text(data.get("rule")),
        color=_text(data.get("color")),
    )


def from_dict(data: Dict[str, Any]) -> AnalysisResult:
    """Собрать результат анализа из снапшота.

    Если в снимке нет ID (например, он собран вручную), они присваиваются
    заново; граф lineage всегда строится по модели, чтобы сравнение и
    анализ влияния работали так же, как для исходного файла.
    """
    if not isinstance(data, dict):
        raise SnapshotError("Снапшот должен быть объектом JSON.")
    if data.get("format") != FORMAT:
        raise SnapshotError(
            "Файл не похож на снапшот PowerBI DocGen: нет поля format.")

    model_part = _as_dict(data.get("model"))
    report_part = _as_dict(data.get("report"))
    model = ModelDoc(
        name=_text(model_part.get("name")),
        compatibility_level=model_part.get("compatibility_level", ""),
        culture=_text(model_part.get("culture")),
        tables=[_read_table(_as_dict(item))
                for item in _as_list(model_part.get("tables"))],
        relationships=[_read_relationship(_as_dict(item))
                       for item in _as_list(model_part.get("relationships"))],
        expressions=[_read_expression(_as_dict(item))
                     for item in _as_list(model_part.get("expressions"))],
        roles=[_read_role(_as_dict(item))
               for item in _as_list(model_part.get("roles"))],
        storage=[_read_storage(_as_dict(item))
                 for item in _as_list(model_part.get("storage"))],
    )
    report = ReportDoc(
        pages=[_read_page(_as_dict(item))
               for item in _as_list(report_part.get("pages"))],
        conditional_formats=[
            _read_conditional_format(_as_dict(item))
            for item in _as_list(report_part.get("conditional_formats"))
        ],
        has_report_layer=bool(report_part.get("has_report_layer", True)),
        absent_reason=_text(report_part.get("absent_reason")),
    )

    result = AnalysisResult(
        source_path=(_text(data.get("source_path"))
                     or _text(data.get("file_name"))),
        file_kind=_text(data.get("file_kind")) or "PBIT",
        model=model,
        report=report,
        warnings=[_text(item) for item in _as_list(data.get("warnings"))],
    )

    from core.analyzer import assign_ids
    from core.lineage import build_lineage

    if any(not table.table_id for table in model.tables):
        assign_ids(model)
    for table in model.tables:
        for column in table.columns:
            column.table_id = column.table_id or table.table_id
            column.table = column.table or table.name
        for measure in table.measures:
            measure.table_id = measure.table_id or table.table_id
            measure.table = measure.table or table.name
    result.lineage = build_lineage(result)
    return result


# --------------------------------------------------------------------------- #
#  Файлы
# --------------------------------------------------------------------------- #

def save_snapshot(result: AnalysisResult, path: str) -> str:
    """Записать снапшот в UTF-8 JSON и вернуть путь."""
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(to_dict(result), handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return path


def load_snapshot(path: str) -> AnalysisResult:
    """Прочитать снапшот; ``SnapshotError`` — если это не снапшот."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except OSError as error:
        raise SnapshotError(f"Не удалось прочитать снапшот: {error}") from error
    except json.JSONDecodeError as error:
        raise SnapshotError(f"Снапшот повреждён: {error}") from error
    return from_dict(data)


def is_snapshot(path: str) -> bool:
    """Похож ли файл на снапшот (по расширению и полю ``format``)."""
    if not str(path).lower().endswith(".json"):
        return False
    try:
        with open(path, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and data.get("format") == FORMAT


def default_snapshot_name(result: AnalysisResult) -> str:
    """Стабильное имя снапшота — удобно для репозитория и ``git diff``."""
    return f"snapshot_{result.stem or 'report'}.json"


def snapshot_stamp() -> str:
    """Отметка времени для ручных снимков."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")
