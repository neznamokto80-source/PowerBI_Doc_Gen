"""Проверка на реальном шаблоне Power BI.

Путь берётся из ``PBI_DOCGEN_SAMPLE``, иначе — типовое место примеров.
Если файла нет, тест пропускается: набор тестов остаётся автономным.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from core.analyzer import analyze
from core.document import build_document
from core.export_excel import export_excel
from core.export_html import export_html

DEFAULT_SAMPLE = Path(r"D:\temp\примеры\dds.pbit")


def _sample_path() -> Path:
    env = os.environ.get("PBI_DOCGEN_SAMPLE", "")
    return Path(env) if env else DEFAULT_SAMPLE


SAMPLE = _sample_path()
pytestmark = pytest.mark.skipif(not SAMPLE.exists(),
                                reason="нет реального .pbit для интеграционной проверки")


@pytest.fixture(scope="module")
def real_result():
    return analyze(str(SAMPLE))


def test_real_model_parsed(real_result):
    counters = real_result.counters()
    assert counters["tables"] > 0
    assert counters["columns"] > 0
    assert counters["measures"] > 0
    assert counters["pages"] > 0
    assert counters["visuals"] > 0


def test_real_ids_are_unique(real_result):
    model = real_result.model
    table_ids = [table.table_id for table in model.tables]
    column_ids = [column.column_id for column in model.all_columns]
    measure_ids = [measure.measure_id for measure in model.all_measures]
    assert len(set(table_ids)) == len(table_ids)
    assert len(set(column_ids)) == len(column_ids)
    assert len(set(measure_ids)) == len(measure_ids)


def test_real_visual_fields_resolved(real_result):
    unresolved = [
        item.query_ref
        for page in real_result.report.pages
        for visual in page.visuals
        for item in visual.fields
        if not item.field_id
    ]
    assert not unresolved


def test_real_document_and_exports(real_result, tmp_path):
    sections = build_document(real_result)
    names = [section.name for section in sections]
    assert "Столбцы таблиц" in names and "Меры" in names and "Линейдж" in names

    excel_path = export_excel(real_result, str(tmp_path / "real.xlsx"))
    html_path = export_html(real_result, str(tmp_path / "real.html"))
    assert Path(excel_path).stat().st_size > 10_000
    assert Path(html_path).stat().st_size > 50_000
