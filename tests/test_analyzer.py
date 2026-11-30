import pytest

from core.analyzer import AnalysisError, analyze, detect_file_kind


def test_detect_kind(sample_pbit):
    assert detect_file_kind(sample_pbit) == "PBIT"


def test_ids_are_assigned(sample_result):
    model = sample_result.model
    assert model.table("Продажи").table_id == "s1"
    assert model.table("Календарь").table_id == "s2"
    assert [column.column_id for column in model.table("Продажи").columns] == [
        "A101", "A102", "A103"]
    assert [measure.measure_id for measure in model.all_measures] == ["M1", "M2"]
    assert model.measure("Итог").table_id == "s1"


def test_counters(sample_result):
    counters = sample_result.counters()
    assert counters["tables"] == 2
    assert counters["columns"] == 4
    assert counters["measures"] == 2
    assert counters["relationships"] == 1
    assert counters["pages"] == 1
    assert counters["visuals"] == 2
    assert counters["conditional_formats"] == 1


def test_visual_fields_resolved(sample_result):
    page = sample_result.report.pages[0]
    chart = page.visuals[0]
    assert chart.fields[0].field_id == "A201"
    assert chart.fields[1].field_id == "M1"
    assert chart.fields[1].display_name == "Итог"


def test_statistics_rows(sample_result):
    rows = dict(sample_result.statistics_rows())
    assert rows["Всего таблиц"] == 2
    assert rows["Тип файла"] == "PBIT"


def test_progress_callback(sample_pbit):
    messages = []
    analyze(sample_pbit, progress=messages.append)
    assert messages
    assert any("lineage" in message.lower() for message in messages)


def test_missing_file():
    with pytest.raises(AnalysisError):
        analyze("нет-такого-файла.pbit")


def test_bad_extension(tmp_path):
    path = tmp_path / "file.txt"
    path.write_text("не power bi", encoding="utf-8")
    with pytest.raises(AnalysisError):
        detect_file_kind(str(path))


def test_query_ref_with_distorted_prefix():
    """«! Меры SQL.100.1 …» без queryMetadata находит меру «700.1 …»."""
    from core.analyzer import _resolve_field
    from core.schema import MeasureDoc, ModelDoc, TableDoc

    table = TableDoc(name="! Меры SQL", measures=[
        MeasureDoc(name="700.1 точка безубыточности", table="! Меры SQL")])
    model = ModelDoc(tables=[table])
    resolved = _resolve_field(model, "! Меры SQL.100.1 точка безубыточности")
    assert resolved is not None
    assert resolved[1] == "700.1 точка безубыточности"
    assert resolved[0] is table


def test_broken_zip(tmp_path):
    path = tmp_path / "broken.pbit"
    path.write_bytes(b"not a zip")
    with pytest.raises(AnalysisError):
        analyze(str(path))
