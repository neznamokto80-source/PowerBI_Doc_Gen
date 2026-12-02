import json

from core.pbit_report import _ast_text, parse_report, visual_title
from tests.conftest import layout


def _solid(value: str) -> dict:
    return {"solid": {"color": {"expr": {"Literal": {"Value": value}}}}}


def _literal(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def test_layout_style_text_and_theme():
    """Цвета, прозрачность, рамка и текст контейнера читаются из Layout."""
    data = {"sections": [{
        "name": "p1", "displayName": "Лист", "width": 1000,
        "height": 500,
        "config": {"objects": {"background": [{"properties": {
            "color": _solid("'#eef7f5'"),
            "transparency": _literal("10D"),
        }}]}},
        "visualContainers": [{
            "x": 10, "y": 10, "width": 300, "height": 200, "z": 1,
            "config": {"name": "v1", "singleVisual": {
                "visualType": "textbox",
                "objects": {"text": [{"properties": {
                    "text": _literal("'Привет'")}}]},
                "vcObjects": {
                    "background": [{"properties": {
                        "color": _solid("'#f9f7f2'")}}],
                    "border": [{"properties": {
                        "radius": _literal("10D"),
                        "show": _literal("true")}}],
                    "title": [{"properties": {
                        "fontColor": {"solid": {"color": {"expr": {
                            "ThemeDataColor": {"ColorId": 0,
                                               "Percent": -0.2}}}}}}}]}}},
        }],
    }]}
    report = parse_report(data)
    page = report.pages[0]
    assert page.background == "#eef7f5"
    assert abs(page.background_alpha - 0.9) < 1e-6
    visual = page.visuals[0]
    assert visual.body_text == "Привет"
    assert visual.background == "#f9f7f2"
    assert visual.border_radius == 10
    assert visual.title_color.startswith("theme:")
    assert visual.border_show is True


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


def _query(select, from_items=None, where=None):
    query = {"From": from_items or [{"Name": "c", "Entity": "calendar"}],
             "Select": select}
    if where is not None:
        query["Where"] = where
    return json.dumps({"Commands": [{"SemanticQueryDataShapeCommand": {
        "Query": query}}]}, ensure_ascii=False)


def test_hierarchy_level_uses_alias_table():
    """Уровень иерархии: таблица из From, имя — «Иерархия → Уровень»."""
    from core.pbit_report import _parse_fields

    reference = "c.Date.Изменение.Иерархия дат.Год"
    config = {"singleVisual": {"visualType": "columnChart", "projections": {
        "Category": [{"queryRef": reference}]}}}
    query = _query([{
        "Name": reference,
        "HierarchyLevel": {
            "Expression": {"Hierarchy": {
                "Expression": {"PropertyVariationSource": {
                    "Expression": {"SourceRef": {"Source": "c"}},
                    "Name": "Изменение", "Property": "Date"}},
                "Hierarchy": "Иерархия дат"}},
            "Level": "Год",
        },
    }])
    fields = _parse_fields(config, query)
    item = fields[0]
    assert item.table == "calendar"
    assert item.hierarchy == "Иерархия дат"
    assert item.level == "Год"
    assert item.is_level
    assert item.display_name == "Иерархия дат → Год"


def test_aggregation_is_resolved_to_column():
    """Sum(Таблица[Поле]) из Select: таблица, поле и вид агрегата."""
    from core.pbit_report import _parse_fields

    reference = "Sum(Продажи.Прибыль)"
    config = {"singleVisual": {"visualType": "pivotTable", "projections": {
        "Values": [{"queryRef": reference}]}}}
    query = _query([{
        "Name": reference,
        "Aggregation": {
            "Expression": {"Column": {
                "Expression": {"SourceRef": {"Source": "п"}},
                "Property": "Прибыль"}},
            "Function": 0,
        },
    }], from_items=[{"Name": "п", "Entity": "Продажи"}])
    item = _parse_fields(config, query)[0]
    assert item.table == "Продажи"
    assert item.field == "Прибыль"
    assert item.aggregation == "Sum"


def test_field_parameter_role_is_kept():
    """Поле-параметр роли: Y → Параметр[Параметр]."""
    from core.pbit_report import _parse_field_parameters

    config = {"queryFieldParametersByRole": {"Y": [{"expr": {"Column": {
        "Expression": {"SourceRef": {"Entity": "Параметр"}},
        "Property": "Параметр"}}}]}}
    assert _parse_field_parameters(config) == {"Y": "Параметр[Параметр]"}


def test_slicer_filter_from_data_transforms():
    """Выбор среза — из dataTransforms, а не из пустого filters контейнера."""
    filter_payload = {"filter": {
        "Version": 2,
        "From": [{"Name": "c", "Entity": "calendar"}],
        "Where": [
            {"Condition": {"Comparison": {
                "ComparisonKind": 3,
                "Left": {"Column": {
                    "Expression": {"SourceRef": {"Source": "c"}},
                    "Property": "Date"}},
                "Right": {"Literal": {
                    "Value": "datetime'2022-04-30T00:00:00'"}},
            }}},
        ],
    }}
    container = {
        "config": json.dumps({"singleVisual": {"visualType": "slicer"}}),
        "filters": "[]",
        "dataTransforms": json.dumps({
            "objects": {"general": [{"properties": {"filter": filter_payload}}]},
            "projectionActiveItems": {"Values": [{"queryRef": "calendar.Date"}]},
        }, ensure_ascii=False),
    }
    report = parse_report({"sections": [{
        "name": "ReportSection1", "displayName": "Лист",
        "visualContainers": [container],
    }]})
    visual = report.pages[0].visuals[0]
    assert visual.filters
    item = visual.filters[0]
    assert item.entity == "calendar"
    assert item.property_name == "Date"
    assert item.condition == "Date < 30.04.2022"
    assert item.values == ["30.04.2022"]
    assert visual.active_items == ["Values: calendar.Date"]


def test_visual_display_name_from_column_properties():
    """Подпись поля в визуале — из columnProperties.displayName."""
    from core.pbit_report import _parse_fields

    config = {"singleVisual": {
        "visualType": "card",
        "projections": {"Values": [{"queryRef": "Продажи.Прибыль"}]},
        "columnProperties": {"Продажи.Прибыль": {"displayName": "Прибыль, ₽"}},
    }}
    fields = _parse_fields(config)
    assert fields[0].display_name == "Прибыль, ₽"
    assert fields[0].field == "Прибыль"


def test_empty_layout():
    report = parse_report({})
    assert not report.has_report_layer
    assert report.pages == []


def test_ast_text_operators():
    node = {"Comparison": {"ComparisonKind": 5, "Left": {"Column": {"Property": "A"}},
                           "Right": {"Literal": {"Value": "1"}}}}
    assert _ast_text(node) == "A <> 1"


def test_hidden_slider_filter_stays_on_visual():
    """Фильтр скрытого срезa-ползунка — фильтр визуала, а не фильтр листа."""
    report = layout()
    config = {"singleVisual": {
        "visualType": "slicer",
        "objects": {
            "header": [{"properties": {"show": {"expr": {
                "Literal": {"Value": "false"}}}}}],
            "slider": [{"properties": {"show": {"expr": {
                "Literal": {"Value": "false"}}}}}],
            "general": [{"properties": {"filter": {"filter": {
                "From": [{"Name": "c", "Entity": "calendar"}],
                "Where": [{"Condition": {"Comparison": {
                    "ComparisonKind": 3,
                    "Left": {"Column": {
                        "Expression": {"SourceRef": {"Source": "c"}},
                        "Property": "Date"}},
                    "Right": {"Literal": {
                        "Value": "datetime'2022-04-30T00:00:00'"}}}}}]}}}}],
        },
    }}
    report["sections"][0]["visualContainers"].append(
        {"id": "v3", "x": 0, "y": 400, "z": 5, "width": 200,
         "height": 100, "config": json.dumps(config)})

    page = parse_report(report).pages[0]
    slicer = next(item for item in page.visuals
                  if item.visual_type == "slicer")
    assert slicer.hidden_slicer
    assert [item.condition for item in slicer.filters] == ["Date < 30.04.2022"]
    # Копия в фильтрах листа не появляется.
    assert not [item for item in page.filters if item.property_name == "Date"]


def test_conditional_format_marked_on_visual():
    """Правило УФ видно и в строке визуала, а не только отдельным разделом."""
    page = parse_report(layout()).pages[0]
    marked = [visual for visual in page.visuals
              if visual.conditional_formats]
    assert marked
    assert all(rule for rule in marked[0].conditional_formats)
    # Правило привязано к полю из условия (Measure → Маржа %), а не к
    # первому полю визуала.
    assert marked[0].conditional_formats[0].field.endswith("[Маржа %]")
