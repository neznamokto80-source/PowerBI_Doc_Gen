"""Критичность, риски публикации, аудит, карта переименований и CI-гейт."""
from __future__ import annotations

from copy import deepcopy

from core.audit import ADVICE, WARNING, audit_model
from core.ci_check import main
from core.leaks import HIGH, MEDIUM, find_risks, has_high_risks, scan_text
from core.rename_map import DEFAULT_NAME, load, save
from core.schema import MeasureDoc, stable_id
from core.severity import (BREAKING, POTENTIAL, SAFE, classify, summarize,
                           worst)
from core.snapshot import save_snapshot
from core.textdiff import diff_dax, diff_m_steps, m_steps


# --------------------------------------------------------------------------- #
#  Риски публикации
# --------------------------------------------------------------------------- #

def test_scan_text_flags_token_and_local_path():
    found = scan_text('Web.Contents("https://api.example.com?token=abc123")')
    assert (HIGH, "Токен в URL") in [(level, rule) for level, rule, _ in found]

    path = scan_text(r'Folder.Files("C:\Users\ivan\Отчёты")')
    assert any(level == MEDIUM and rule == "Локальный путь"
               for level, rule, _ in path)


def test_scan_text_ignores_plain_query():
    assert scan_text('let Источник = Sql.Database("srv", "db") in Источник') == []


def test_find_risks_links_to_object(sample_result):
    sample_result.model.table("Продажи").partitions[0].expression = (
        'Web.Contents("https://api.example.com?token=abc123")')
    risks = find_risks(sample_result)
    assert risks and risks[0].level == HIGH
    assert risks[0].href.startswith("#row-src-")
    assert has_high_risks(sample_result)


# --------------------------------------------------------------------------- #
#  Аудит модели
# --------------------------------------------------------------------------- #

def test_audit_finds_hidden_field_and_duplicate_dax(sample_result):
    result = sample_result
    # «Сумма» выведена в таблицу визуала, но помечена скрытой.
    result.model.table("Продажи").columns[1].is_hidden = True
    result.model.table("Продажи").measures.append(MeasureDoc(
        name="Итог 2", table="Продажи",
        expression="SUM(Продажи[Сумма])",
        measure_id=stable_id("measure", "Итог 2"),
        table_id=stable_id("table", "Продажи")))

    findings = audit_model(result)
    assert any(item.level == WARNING and item.area == "Визуалы"
               for item in findings)
    assert any(item.area == "Модель" and "Одинаковый DAX" in item.message
               for item in findings)
    assert all(item.level in (WARNING, ADVICE) for item in findings)
    assert any(item.area == "Оформление" for item in findings)  # «Маржа %»


def test_audit_reports_uncovered_rls(sample_result):
    findings = audit_model(sample_result)
    assert any(item.area == "Безопасность" and "RLS" in item.message
               for item in findings)


# --------------------------------------------------------------------------- #
#  Критичность
# --------------------------------------------------------------------------- #

def test_classify_levels():
    assert classify("Удалено", "Столбцы таблиц", "Формула",
                    used_before=True) == BREAKING
    assert classify("Удалено", "Столбцы таблиц", "Формула") == POTENTIAL
    assert classify("Добавлено", "Столбцы таблиц", "") == SAFE
    assert classify("Изменено", "Связи", "Состояние") == BREAKING
    assert classify("Изменено", "Описания", "Описание") == SAFE
    assert classify("Изменено", "Меры", "DAX · функция добавлена") == POTENTIAL
    assert worst([SAFE, BREAKING, POTENTIAL]) == BREAKING
    assert summarize([BREAKING, SAFE]) == {
        BREAKING: 1, POTENTIAL: 0, SAFE: 1}
    assert worst([]) == SAFE


# --------------------------------------------------------------------------- #
#  Семантический diff M и DAX
# --------------------------------------------------------------------------- #

M_OLD = ('let\n'
         '    Источник = Sql.Database("srv", "db"),\n'
         '    Отбор = Table.SelectRows(Источник, each [Сумма] > 1)\n'
         'in\n    Отбор')
M_NEW = ('let\n'
         '    Источник = Sql.Database("srv", "db"),\n'
         '    Отбор = Table.SelectRows(Источник, each [Сумма] > 2)\n'
         'in\n    Отбор')


def test_m_steps_and_diff():
    assert set(m_steps(M_OLD)) == {"Источник", "Отбор"}
    assert diff_m_steps(M_OLD, M_NEW) == [("Шаг M изменён", "Отбор")]

    removed = 'let\n    Источник = 1\nin\n    Источник'
    assert diff_m_steps(M_OLD, removed) == [("Шаг M изменён", "Источник"),
                                            ("Шаг M удалён", "Отбор")]
    assert ("Шаг M добавлен", "Отбор") in diff_m_steps(removed, M_OLD)


def test_dax_diff_uses_functions_and_references():
    old = "SUM(Продажи[Сумма])"
    new = "DIVIDE(SUM(Продажи[Сумма]), SUM(Продажи[Количество]))"
    result = diff_dax(old, new)
    assert ("DAX · функция добавлена", "divide") in result
    assert ("DAX · ссылка добавлена", "[Количество]") in result


def test_semantic_rows_appear_in_measure_diff(sample_result):
    from core.diff import compare

    new = deepcopy(sample_result)
    measure = new.model.measure("Итог")
    measure.expression = "DIVIDE(SUM(Продажи[Сумма]), 2)"
    diff = compare(sample_result, new)
    section = next(item for item in diff.sections if item.name == "Меры")
    fields = [row[2] for row in section.rows]
    assert any(field.startswith("Шаг M") for field in fields) is False
    assert any(field.startswith("DAX") for field in fields)


# --------------------------------------------------------------------------- #
#  Карта переименований
# --------------------------------------------------------------------------- #

def test_rename_map_roundtrip(tmp_path):
    path = tmp_path / DEFAULT_NAME
    mapping = {("Меры", "Итог", "Итог продаж"): False}
    save(str(path), mapping)
    assert load(str(path)) == mapping
    assert "«" not in path.read_text(encoding="utf-8")


def test_rename_map_can_reject_rename(sample_result):
    from core.diff import compare

    new = deepcopy(sample_result)
    new.model.measure("Итог").name = "Итог продаж"
    renamed = compare(sample_result, new)
    kinds = [row[1] for section in renamed.sections for row in section.rows]
    assert "Переименовано" in kinds

    diff = compare(sample_result, new,
                   rename_map={("Меры", "Итог", "Итог продаж"): False})
    kinds = [row[1] for section in diff.sections for row in section.rows]
    assert "Переименовано" not in kinds
    assert "Удалено" in kinds and "Добавлено" in kinds


# --------------------------------------------------------------------------- #
#  CI-гейт
# --------------------------------------------------------------------------- #

def test_ci_check_exit_codes(tmp_path, sample_result):
    old_path = save_snapshot(sample_result, str(tmp_path / "old.json"))
    new = deepcopy(sample_result)
    new.model.table("Продажи").measures = [
        measure for measure in new.model.table("Продажи").measures
        if measure.name != "Итог"]
    new_path = save_snapshot(new, str(tmp_path / "new.json"))

    assert main([old_path, new_path, "--fail-on", "breaking"]) == 2
    assert main([old_path, old_path, "--fail-on", "any"]) == 0


def test_ci_check_reports_bad_source(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    assert main([str(bad), str(bad)]) == 1
    assert "Не удалось сравнить" in capsys.readouterr().err
