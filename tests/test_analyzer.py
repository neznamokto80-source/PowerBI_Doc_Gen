import pytest

from core.analyzer import AnalysisError, analyze, detect_file_kind
from core.schema import stable_id


def test_detect_kind(sample_pbit):
    assert detect_file_kind(sample_pbit) == "PBIT"


def test_ids_are_stable_and_independent_of_order(sample_result):
    """ID — хеш от имени, а не номер объекта в модели."""
    model = sample_result.model
    assert model.table("Продажи").table_id == stable_id("table", "Продажи")
    assert model.table("Календарь").table_id == stable_id("table", "Календарь")
    assert [column.column_id for column in model.table("Продажи").columns] == [
        stable_id("column", "Продажи", "Дата"),
        stable_id("column", "Продажи", "Сумма"),
        stable_id("column", "Продажи", "Маржа"),
    ]
    assert [measure.measure_id for measure in model.all_measures] == [
        stable_id("measure", "Итог"),
        stable_id("measure", "Маржа %"),
    ]
    assert model.measure("Итог").table_id == model.table("Продажи").table_id


def test_ids_do_not_change_when_object_is_inserted(sample_result):
    """Вставка таблицы не сдвигает ID остальных объектов."""
    from copy import deepcopy

    from core.schema import TableDoc

    new = deepcopy(sample_result)
    new.model.tables.insert(0, TableDoc(name="Новая"))
    from core.analyzer import assign_ids

    assign_ids(new.model)
    assert new.model.table("Продажи").table_id == \
        sample_result.model.table("Продажи").table_id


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
    assert chart.fields[0].field_id == stable_id("column", "Календарь", "Дата")
    assert chart.fields[1].field_id == stable_id("measure", "Итог")
    assert chart.fields[1].display_name == "Итог"


def test_statistics_rows(sample_result):
    rows = dict(sample_result.statistics_rows())
    assert rows["Всего таблиц"] == 2
    assert rows["Тип файла"] == "PBIT"


def test_detail_log_has_field_origins(sample_pbit, tmp_path):
    """Детальный лог: модель, визуалы и откуда взято каждое поле."""
    log_dir = tmp_path / "log"
    analyze(sample_pbit, detail_dir=str(log_dir))

    assert (log_dir / "actions.log").exists()
    assert (log_dir / "package" / "Report" / "Layout").exists()
    text = (log_dir / "details.log").read_text(encoding="utf-8")
    assert "Таблица «Продажи»" in text
    assert "мера «Итог»" in text
    assert "поле Y: queryRef «measure: Продажи.Итог»" in text
    assert "мера «Итог» (M-" in text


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
