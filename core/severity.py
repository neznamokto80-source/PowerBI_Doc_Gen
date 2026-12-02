"""Классификация изменений по критичности.

Сравнение отвечает «что изменилось», но не «можно ли это катить». Правила
здесь отвечают на второй вопрос: ломающее, потенциально ломающее, безопасное.
Учитывается использование объекта в отчёте: удаление используемого столбца
опаснее удаления описания.

Модуль не зависит от ``core.diff`` (чтобы не было цикла импортов): изменениe
приходит строками «Добавлено / Удалено / Изменено / Переименовано».
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Set

from core.lineage import RELATION_SHOWS, RELATION_USES, TYPE_VISUAL
from core.schema import AnalysisResult

BREAKING = "Ломающее"
POTENTIAL = "Потенциально ломающее"
SAFE = "Безопасное"

LEVELS = (BREAKING, POTENTIAL, SAFE)
LEVEL_ORDER = {BREAKING: 0, POTENTIAL: 1, SAFE: 2}

# Разделы, где изменение формулы/правил действительно может сломать отчёт.
MODEL_SECTIONS = {"Таблицы", "Столбцы таблиц", "Меры", "Источники M", "Связи",
                  "Роли безопасности"}

# Поля, изменение которых меняет смысл данных.
SEMANTIC_FIELDS = {"Формула", "Выражение", "Правила", "Тип данных",
                   "Связь", "Состояние", "Направление фильтра"}

ADDED = "Добавлено"
REMOVED = "Удалено"
CHANGED = "Изменено"
RENAMED = "Переименовано"


def visual_usage(result: Optional[AnalysisResult]) -> Set[str]:
    """ID объектов, которые используются в визуалах (или в их фильтрах)."""
    used: Set[str] = set()
    if result is None or result.lineage is None:
        return used
    for edge in result.lineage.edges:
        if edge.target_type != TYPE_VISUAL:
            continue
        if edge.relation in (RELATION_SHOWS, RELATION_USES):
            used.add(edge.source_id)
    return used


def label_node_ids(result: Optional[AnalysisResult], label: str) -> List[str]:
    """ID узлов графа по подписи объекта документации."""
    if result is None:
        return []
    key = (label or "").strip().casefold()
    if not key:
        return []
    found: List[str] = []
    for table in result.model.tables:
        if table.name.casefold() == key:
            found.append(table.table_id)
        for column in table.columns:
            if (f"{table.name}[{column.name}]".casefold() == key
                    or column.name.casefold() == key):
                found.append(column.column_id)
        for measure in table.measures:
            if measure.name.casefold() == key:
                found.append(measure.measure_id)
    return found


def is_used(result: Optional[AnalysisResult], label: str,
            used: Set[str]) -> bool:
    """Используется ли объект с такой подписью в визуалах."""
    return any(node_id in used for node_id in label_node_ids(result, label))


def classify(change: str, section: str, field_name: str,
             used_before: bool = False, used_after: bool = False) -> str:
    """Уровень критичности одной строки изменения."""
    if not change:
        return SAFE
    if change == ADDED:
        return SAFE
    if section not in MODEL_SECTIONS:
        return SAFE

    used = used_before or used_after

    if section in ("Связи", "Роли безопасности"):
        # Деактивация связи и изменение RLS меняют цифры в отчёте.
        return BREAKING if change in (REMOVED, CHANGED) else SAFE

    if change == REMOVED:
        return BREAKING if used else POTENTIAL

    if change == RENAMED:
        # Эвристика склеивает переименование, но ссылки в отчёте могли
        # остаться старыми — это проверяют глазами.
        return POTENTIAL if used else SAFE

    field = field_name or ""
    if field.startswith("Фрагмент") or field.startswith("Зависимость"):
        return POTENTIAL
    if field.startswith("Шаг M") or field.startswith("DAX"):
        return POTENTIAL
    if field == "Тип данных":
        return BREAKING if used else POTENTIAL
    if field in SEMANTIC_FIELDS:
        return POTENTIAL
    if field in ("Скрыт", "Скрыта"):
        return POTENTIAL if used else SAFE
    return SAFE


def levels_for_row(row: Sequence[Any]) -> str:
    """Уровень из строки изменения (шестая колонка), если он есть."""
    if len(row) > 5 and row[5] in LEVELS:
        return str(row[5])
    return ""


def summarize(levels: Iterable[str]) -> Dict[str, int]:
    """Счётчики по уровням."""
    counts = {level: 0 for level in LEVELS}
    for level in levels:
        if level in counts:
            counts[level] += 1
    return counts


def worst(levels: Iterable[str]) -> str:
    """Самый опасный уровень набора."""
    values = [level for level in levels if level in LEVEL_ORDER]
    if not values:
        return SAFE
    return min(values, key=lambda item: LEVEL_ORDER[item])


def labels_for_summary(levels: Iterable[str]) -> str:
    counts = summarize(levels)
    return (f"ломающих — {counts[BREAKING]}, потенциально ломающих — "
            f"{counts[POTENTIAL]}, безопасных — {counts[SAFE]}")


def change_level(result_old: Optional[AnalysisResult],
                 result_new: Optional[AnalysisResult],
                 change: str, section: str, field_name: str,
                 label: str, old_used: Optional[Set[str]] = None,
                 new_used: Optional[Set[str]] = None) -> str:
    """Уровень с учётом того, где искать использование объекта."""
    if change == REMOVED:
        if old_used is None:
            old_used = visual_usage(result_old)
        return classify(change, section, field_name,
                        is_used(result_old, label, old_used), False)
    if new_used is None:
        new_used = visual_usage(result_new)
    used = is_used(result_new, label, new_used)
    return classify(change, section, field_name, False, used)
