from core.pbit_model import parse_model, source_type_label
from tests.conftest import model_schema


def test_tables_and_columns():
    model = parse_model(model_schema())
    assert [table.name for table in model.tables] == ["Продажи", "Календарь"]

    sales = model.table("Продажи")
    assert sales is not None
    assert sales.description == "Факты продаж"
    assert [column.name for column in sales.columns] == ["Дата", "Сумма", "Маржа"]
    margin = model.column("Продажи", "Маржа")
    assert margin is not None and margin.is_calculated
    assert margin.value_type == "Вычисляемый столбец"
    amount = model.column("Продажи", "Сумма")
    assert amount is not None
    assert amount.value_type == "Десятичное число"
    assert amount.summarize_by == "sum"


def test_calculated_table_detected():
    model = parse_model(model_schema())
    calendar = model.table("Календарь")
    assert calendar is not None
    assert calendar.is_calculated
    assert source_type_label(calendar.source_type, calendar.is_calculated) == "Вычисляемая таблица (DAX)"


def test_measures_sorted_and_formatted():
    model = parse_model(model_schema())
    sales = model.table("Продажи")
    assert [measure.name for measure in sales.measures] == ["Итог", "Маржа %"]
    total = model.measure("Итог")
    assert total is not None
    assert total.format_string == "#,##0"
    assert total.display_folder == "Базовые"
    assert total.dax.startswith("Итог =\n")


def test_relationship_state():
    model = parse_model(model_schema())
    assert len(model.relationships) == 1
    relation = model.relationships[0]
    assert relation.from_ref == "Продажи[Дата]"
    assert relation.to_ref == "Календарь[Дата]"
    assert relation.state == "Активна"


def test_parameter_detection_and_queries():
    model = parse_model(model_schema())
    assert [item.name for item in model.parameters] == ["server"]
    assert model.parameters[0].is_parameter
    assert [item.name for item in model.power_queries] == ["Запрос"]


def test_roles():
    model = parse_model(model_schema())
    assert len(model.roles) == 1
    role = model.roles[0]
    assert role.name == "Роль продаж"
    assert role.table_permissions[0].filter == "[Сумма] > 0"


def test_tolerant_to_empty_schema():
    model = parse_model({})
    assert model.tables == []
    assert model.relationships == []
