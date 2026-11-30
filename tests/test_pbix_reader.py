"""Проверки адаптера .pbix: понятные ошибки вместо падений.

Реальную модель .pbix в наборе тестов не храним (файл тяжёлый), поэтому
проверяются контракты: текст ошибки, обёртка в AnalysisError и объяснение
отсутствия слоя отчёта.
"""
from __future__ import annotations

import pytest

from core.analyzer import AnalysisError, analyze
from core.pbix_reader import PbixReadError, pbix_absent_report_reason, read_pbix


def test_read_pbix_broken_file(tmp_path):
    path = tmp_path / "broken.pbix"
    path.write_bytes(b"not a pbix at all")
    with pytest.raises(PbixReadError):
        read_pbix(str(path))


def test_read_pbix_missing_file(tmp_path):
    with pytest.raises(PbixReadError):
        read_pbix(str(tmp_path / "missing.pbix"))


def test_analyze_pbix_wraps_error(tmp_path):
    path = tmp_path / "model.pbix"
    path.write_bytes(b"broken")
    with pytest.raises(AnalysisError):
        analyze(str(path))


def test_absent_report_reason_explains_pbix():
    reason = pbix_absent_report_reason()
    assert "PBIX" in reason
    assert "pbit" in reason
