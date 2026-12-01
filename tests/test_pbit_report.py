import json

from core.pbit_report import _ast_text, parse_report, visual_title
from tests.conftest import layout


def test_pages_and_sizes():
    report = parse_report(layout())
    assert report.has_report_layer
    assert len(report.pages) == 1
    page = report.pages[0]
    assert page.name == "Основная"
    assert page.page_id == "ReportSection1"
    assert page.size == "1280 x 720"
    assert page.visibility == "Да"
    assert len(page.visuals) == 2


def test_dynamic_title_from_measure_and_column():
    """Динамический заголовок: «[Название]» и «таблица[Поле]» вместо пустой строки."""
    measure = {"singleVisual": {"visualType": "columnChart", "vcObjects": {
        "title": [{"properties": {"text": {"expr": {
            "Measure": {"Expression": {"SourceRef": {"Entity": "Measure"}},
                        "Property": "Название"}}}}}]}}}
    assert visual_title(measure) == "[Название]"

    column = {"singleVisual": {"visualType": "columnChart", "vcObjects": {
        "title": [{"properties": {"text": {"expr": {
            "Column": {"Expression": {"SourceRef": {"Entity": "параметр"}},
                       "Property": "Параметр"}}}}}]}}}
    assert visual_title(column) == "параметр[Параметр]"


def test_visual_type_title_and_placement():
    report = parse_report(layout())
    chart = report.pages[0].visuals[0]
    assert chart.visual_type == "columnChart"
    assert chart.title == "Продажи по датам"
    assert chart.placement == "x:10 y:10 w:600 h:300"


def test_query_metadata_restores_real_field_name():
    """Имя из queryMetadata важнее queryRef: «700.1 …», а не «1 …»."""
    from core.pbit_report import _parse_fields

    config = {
        "singleVisual": {
            "visualType": "gauge",
            "projections": {
                "MaxValue": [{"queryRef": "! Меры SQL.100.1 точка безубыточности"}],
            },
        },
    }
    query = json.dumps({
        "Commands": [{
            "SemanticQueryDataShapeCommand": {
                "Query": {
                    "Select": [
                        {
                            "Name": "! Меры SQL.100.1 точка безубыточности",
                            "Measure": {
                                "Expression": {"SourceRef": {"Source": "!"}},
                                "Property": "700.1 точка безубыточности",
                            },
                        },
                    ],
                },
            },
        }],
    }, ensure_ascii=False)
    fields = _parse_fields(config, query)
    assert len(fields) == 1
    assert fields[0].field == "700.1 точка безубыточности"
    assert fields[0].query_ref == "700.1 точка безубыточности"
    assert fields[0].display_name == "700.1 точка безубыточности"


def test_shape_measure_text_and_fill_are_fields():
    """Текст и заливка фигуры задаются мерами — это использование поля."""
    from core.pbit_report import _dynamic_fields

    measure = {"Expression": {"SourceRef": {"Entity": "Measure"}}}
    config = {"singleVisual": {"visualType": "shape", "objects": {
        "text": [{"properties": {"text": {"expr": {
            "Measure": {**measure, "Property": "! Заголовок"}}}}},
                  {"properties": {"fontSize": {"expr": {
                      "Literal": {"Value": "30D"}}}}}],
        "fill": [{"properties": {"fillColor": {"solid": {"color": {"expr": {
            "Measure": {**measure, "Property": "Цвет заливки"}}}}}}}],
    }}}
    found = {(item.role, item.field) for item in _dynamic_fields(config)}
    assert ("Текст", "! Заголовок") in found
    assert ("Заливка", "Цвет заливки") in found


def test_shape_with_measures_keeps_fields_in_report():
    """Поля фигуры доходят до ``VisualDoc.fields`` при разборе листа."""
    shape = {"visualContainers": [{
        "x": 1, "y": 2, "width": 3, "height": 4,
        "config": json.dumps({
            "name": "shape1",
            "singleVisual": {"visualType": "shape", "objects": {
                "text": [{"properties": {"text": {"expr": {
                    "Measure": {"Property": "Подпись фигуры"}}}}}],
            }},
        }, ensure_ascii=False),
    }]}
    report = parse_report({"sections": [{
        "name": "ReportSection1", "displayName": "Лист",
        **shape,
    }]})
    visual = report.pages[0].visuals[0]
    assert visual.visual_type == "shape"
    assert [(item.role, item.field) for item in visual.fields] == [
        ("Текст", "Подпись фигуры")]


def test_format_filters_and_conditional_do_not_add_fields():
    """Фильтры срезов и УФ разбираются отдельно и полей не добавляют."""
    from core.pbit_report import _dynamic_fields

    config = {"singleVisual": {"visualType": "slicer", "objects": {
        "general": [{"properties": {"selfFilter": {"filter": {"Where": [
            {"Condition": {"In": {"Expressions": [{"Column": {
                "Expression": {"SourceRef": {"Source": "c"}},
                "Property": "Дата"}}]}}}], "From": [
            {"Name": "c", "Entity": "calendar"}]}}}}],
        "values": [{"properties": {"backColor": {"solid": {"color": {
            "expr": {"Conditional": {"Cases": [{"Condition": {
                "Measure": {"Property": "Маржа"}}}]}}}}}}}],
    }}}
    assert _dynamic_fields(config) == []


def test_visual_fields_roles():
    report = parse_report(layout())
    chart = report.pages[0].visuals[0]
    assert [item.role for item in chart.fields] == ["Category", "Y"]
    assert chart.fields[1].field == "Итог"
    assert chart.fields[0].table == "Календарь"


def test_filters_summary():
    report = parse_report(layout())
    chart = report.pages[0].visuals[0]
    assert len(chart.filters) == 1
    visual_filter = chart.filters[0]
    assert visual_filter.entity == "Календарь"
    assert visual_filter.property_name == "Дата"
    assert visual_filter.expression == "Дата IN (1, 2)"
    assert visual_filter.scope == "Визуал"
    assert "1" in visual_filter.condition and "2" in visual_filter.condition


def test_slicer_without_condition_is_not_a_filter():
    """Срез «все значения» (без ``filter.Where``) — не фильтр."""
    from core.pbit_report import _parse_filters

    raw = json.dumps([{
        "name": "filterConfig",
        "expression": {"Column": {
            "Expression": {"SourceRef": {"Entity": "calendar"}},
            "Property": "Date"}},
        "type": "Categorical",
        "isHiddenInViewMode": False,
    }], ensure_ascii=False)
    assert _parse_filters(raw, "Визуал") == []


def test_conditional_formatting():
    report = parse_report(layout())
    assert len(report.conditional_formats) == 1
    item = report.conditional_formats[0]
    assert item.visual_id == "v2"
    assert item.element == "Значение (фон)"
    assert item.color == "#e7bdb1"
    assert "Маржа %" in item.rule
    assert "<" in item.rule


def test_conditional_current_layout_shape():
    """Актуальный Layout: правило в Condition, цвет в Value."""
    from core.pbit_report import _condition_cases

    cases = _condition_cases({"Cases": [
        {"Condition": {"Comparison": {"ComparisonKind": 3,
                                       "Left": {"Measure": {"Property": "X"}},
                                       "Right": {"Literal": {"Value": "0"}}}},
         "Value": {"Literal": {"Value": "'#e7bdb1'"}}},
        {"Condition": {"Comparison": {"ComparisonKind": 1,
                                       "Left": {"Measure": {"Property": "X"}},
                                       "Right": {"Literal": {"Value": "1"}}}},
         "Value": {"Literal": {"Value": "'#99c5b9'"}}},
    ]})
    assert len(cases) == 2
    assert cases[0] == ("X < 0", "#e7bdb1")
    assert cases[1] == ("X > 1", "#99c5b9")


def test_empty_layout():
    report = parse_report({})
    assert not report.has_report_layer
    assert report.pages == []


def test_ast_text_operators():
    node = {"Comparison": {"ComparisonKind": 5, "Left": {"Column": {"Property": "A"}},
                           "Right": {"Literal": {"Value": "1"}}}}
    assert _ast_text(node) == "A <> 1"
