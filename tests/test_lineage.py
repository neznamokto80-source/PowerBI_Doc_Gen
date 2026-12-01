from core.analyzer import assign_ids
from core.lineage import (
    CALCULATED_CONTEXT,
    RELATION_CONTAINS,
    RELATION_DERIVES,
    RELATION_USES,
    TYPE_TABLE,
    build_lineage,
)
from core.schema import (
    AnalysisResult,
    ColumnDoc,
    ModelDoc,
    PartitionDoc,
    TableDoc,
    stable_id,
)

T_SALES = stable_id("table", "Продажи")
C_DATE = stable_id("column", "Продажи", "Дата")
C_SUM = stable_id("column", "Продажи", "Сумма")
C_MARGIN = stable_id("column", "Продажи", "Маржа")
M_TOTAL = stable_id("measure", "Итог")
M_PCT = stable_id("measure", "Маржа %")


def test_nodes_and_ids(sample_result):
    graph = sample_result.lineage
    assert graph.nodes[T_SALES].node_type == TYPE_TABLE
    assert graph.nodes[T_SALES].name == "Продажи"
    assert graph.nodes[C_DATE].name == "Дата"
    assert graph.nodes[M_TOTAL].name == "Итог"


def test_source_supply_edges(sample_result):
    graph = sample_result.lineage
    assert any(edge.relation == "Подача данных" for edge in graph.edges)
    assert any(edge.relation == RELATION_CONTAINS and edge.target_id == C_SUM
               for edge in graph.edges)


def test_calculated_column_dependency(sample_result):
    graph = sample_result.lineage
    upstream = {edge.source_id for edge in graph.upstream(C_MARGIN)}
    assert C_SUM in upstream


def test_measure_dependencies(sample_result):
    graph = sample_result.lineage
    upstream = {edge.source_id for edge in graph.upstream(M_PCT)}
    assert M_TOTAL in upstream
    assert C_MARGIN in upstream
    assert any(edge.relation == RELATION_USES for edge in graph.upstream(M_PCT))


def test_visual_edges(sample_result):
    graph = sample_result.lineage
    visuals = [node for node in graph.nodes.values() if node.node_type == "Визуал"]
    assert visuals
    assert any(edge.relation == "Используется в" and edge.target_type == "Визуал"
               for edge in graph.edges)


def test_measure_uses_table_reference(sample_result):
    graph = sample_result.lineage
    upstream = {(edge.source_id, edge.relation)
                for edge in graph.upstream(M_TOTAL)}
    assert (T_SALES, "Зависит от") in upstream


def test_relationship_edge(sample_result):
    graph = sample_result.lineage
    assert any(edge.relation == "Связь" and edge.context == "Активна"
               for edge in graph.edges)


def test_focus_rows_and_search(sample_result):
    graph = sample_result.lineage
    rows = graph.rows(M_TOTAL, "up")
    assert rows and rows[0][0] == M_TOTAL
    assert rows[0][1] == "Мера"
    assert graph.find_id("Итог") == M_TOTAL
    assert graph.find_id(T_SALES) == T_SALES
    assert graph.find_id("нет такого") is None


def test_calculated_table_dependency():
    """calendar зависит от '_РегистрБухгалтерии'[Дата], даже если объявлена первой."""
    base = TableDoc(name="_РегистрБухгалтерии", columns=[
        ColumnDoc(name="Дата", table="_РегистрБухгалтерии", data_type="dateTime")])
    calendar = TableDoc(
        name="calendar",
        is_calculated=True,
        columns=[ColumnDoc(name="Date", table="calendar",
                           column_type="calculatedTableColumn")],
        partitions=[PartitionDoc(
            name="calendar", source_type="calculated",
            expression=("VAR _dates = CALENDAR(MIN('_РегистрБухгалтерии'[Дата]), "
                        "MAX('_РегистрБухгалтерии'[Дата]))\n"
                        "RETURN ADDCOLUMNS(_dates, \"Год\", YEAR([Date]))"))],
    )
    model = ModelDoc(tables=[calendar, base])
    assign_ids(model)
    result = AnalysisResult(source_path="calendar.pbit", model=model)
    result.lineage = build_lineage(result)

    calendar_id = stable_id("table", "calendar")
    base_id = stable_id("table", "_РегистрБухгалтерии")
    date_id = stable_id("column", "_РегистрБухгалтерии", "Дата")
    edges = [edge for edge in result.lineage.upstream(calendar_id)
             if edge.relation == RELATION_DERIVES]
    sources = {(edge.source_id, edge.source_type) for edge in edges}
    assert (base_id, "Таблица") in sources
    assert (date_id, "Столбец") in sources
    assert all(edge.context == CALCULATED_CONTEXT for edge in edges)
    # Ссылка [Date] без таблицы неоднозначна (calendar и Last Refresh отсутствует)
    assert not any(edge.source_id == stable_id("column", "calendar", "Date")
                   for edge in edges)


def test_name_key_strips_quotes_and_bang():
    """'!7.0 …', !7.0 … и 7.0 … — одно и то же имя."""
    from core.lineage import name_key

    assert name_key("'!7.0 Чистая прибыль'") == name_key("!7.0 Чистая прибыль")
    assert name_key("!7.0 Чистая прибыль") == name_key("7.0 Чистая прибыль")


def test_column_reference_respects_case():
    """'_ПланСчетов'[Код] и столбец «код» — один объект (Power BI без регистра)."""
    base = TableDoc(name="_ПланСчетов", columns=[
        ColumnDoc(name="код", table="_ПланСчетов")])
    calc = TableDoc(name="Тип", columns=[
        ColumnDoc(name="тип", table="Тип",
                  expression="LEFT('_ПланСчетов'[Код], 1)")])
    model = ModelDoc(tables=[base, calc])
    assign_ids(model)
    result = AnalysisResult(source_path="case.pbit", model=model)
    result.lineage = build_lineage(result)

    target = model.table("Тип").columns[0].column_id
    source = model.table("_ПланСчетов").columns[0].column_id
    edges = [edge for edge in result.lineage.edges
             if edge.target_id == target and edge.source_type == "Столбец"]
    assert [edge.source_id for edge in edges] == [source]


def test_document_measure_formula_links_are_direct(sample_result):
    """В формуле меры — ссылки только на прямые зависимости."""
    from core.document import Link, build_document

    sections = {section.name: section for section in build_document(sample_result)}
    row = next(item for block in sections["Меры"].blocks
               for item in block.rows if item[0] == "Маржа %")
    formula = row[2]
    links = [part.href for part in formula.parts if isinstance(part, Link)]
    assert links == [f"#row-{C_MARGIN}", f"#row-{M_TOTAL}"]


def test_focus_options_are_sorted(sample_result):
    graph = sample_result.lineage
    options = graph.focus_options()
    types = [item[1] for item in options]
    assert types[0] == "Таблица"
    assert types == sorted(types, key=lambda name: {"Таблица": 0, "Столбец": 1,
                                                    "Мера": 2, "Визуал": 3}.get(name, 9))
