"""Постоянная карта подтверждённых переименований.

Эвристика по содержимому иногда ошибается: принимает удаление за
переименование или склеивает похожие меры. Карта фиксирует решение
пользователя и применяется в следующих сравнениях: подтверждённые пары
склеиваются, отклонённые — нет.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, Iterable, List, Optional, Tuple

FORMAT = "powerbi-docgen-rename-map"
VERSION = 1
DEFAULT_NAME = "rename_map.json"

# Ключ карты: (раздел, «было», «стало») → подтверждено ли переименование.
RenameKey = Tuple[str, str, str]


def _key(section: str, old: str, new: str) -> RenameKey:
    return (section, old.strip(), new.strip())


def load(path: str) -> Dict[RenameKey, bool]:
    """Прочитать карту; пустой словарь, если файла нет или он повреждён."""
    if not path or not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    mapping: Dict[RenameKey, bool] = {}
    entries = data.get("renames") if isinstance(data, dict) else data
    if not isinstance(entries, list):
        return mapping
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        section = str(entry.get("section") or "")
        old = str(entry.get("old") or "")
        new = str(entry.get("new") or "")
        if section and old and new:
            mapping[_key(section, old, new)] = bool(entry.get("accepted", True))
    return mapping


def save(path: str, mapping: Dict[RenameKey, bool]) -> str:
    """Записать карту в UTF-8 JSON и вернуть путь."""
    entries: List[Dict[str, Any]] = [
        {"section": section, "old": old, "new": new, "accepted": accepted}
        for (section, old, new), accepted in sorted(mapping.items())
    ]
    payload = {"format": FORMAT, "version": VERSION, "renames": entries}
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return path


def default_path(directory: str) -> str:
    """Путь карты по умолчанию рядом с выгрузкой."""
    return os.path.join(directory or ".", DEFAULT_NAME)


def pairs_from_diff(diff: Any) -> List[Tuple[str, str, str, bool]]:
    """Найденные пары переименований: ``(раздел, было, стало, принято)``.

    Пары берутся из строк «Переименовано»; подтверждёнными считаются те,
    что уже есть в карте.
    """
    pairs: List[Tuple[str, str, str, bool]] = []
    for section in getattr(diff, "sections", []):
        for row in section.rows:
            if len(row) < 5 or str(row[1]) != "Переименовано":
                continue
            pairs.append((section.name, str(row[3]), str(row[4]), True))
    return pairs


def apply_to_renames(section: str, renames: Iterable[Tuple[Any, Any]],
                     mapping: Optional[Dict[RenameKey, bool]],
                     labels: Dict[Any, str]) -> List[Tuple[Any, Any]]:
    """Отфильтровать пары эвристики по карте (отклонённые — убрать)."""
    if not mapping:
        return list(renames)
    result: List[Tuple[Any, Any]] = []
    for old_key, new_key in renames:
        key = _key(section, labels.get(old_key, str(old_key)),
                   labels.get(new_key, str(new_key)))
        if mapping.get(key) is False:
            continue
        result.append((old_key, new_key))
    return result


def manual_renames(section: str, old_items: Dict[Any, Any],
                   new_items: Dict[Any, Any],
                   labels: Dict[Any, str],
                   mapping: Optional[Dict[RenameKey, bool]],
                   known: Iterable[Tuple[Any, Any]]) -> List[Tuple[Any, Any]]:
    """Пары, подтверждённые вручную и ещё не найденные эвристикой."""
    if not mapping:
        return list(known)
    pairs = list(known)
    used_old = {old for old, _ in pairs}
    used_new = {new for _, new in pairs}
    by_label_old = {labels.get(key, str(key)).casefold(): key
                    for key in old_items}
    by_label_new = {labels.get(key, str(key)).casefold(): key
                    for key in new_items}
    for (map_section, old, new), accepted in mapping.items():
        if map_section != section or not accepted:
            continue
        old_key = by_label_old.get(old.casefold())
        new_key = by_label_new.get(new.casefold())
        if old_key is None or new_key is None:
            continue
        if old_key in used_old or new_key in used_new:
            continue
        pairs.append((old_key, new_key))
        used_old.add(old_key)
        used_new.add(new_key)
    return pairs
