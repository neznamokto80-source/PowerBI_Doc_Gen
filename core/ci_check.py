"""CI-гейт сравнения версий: код возврата при ломающих изменениях.

Пример:

    python -m core.ci_check old.pbit new.pbit --fail-on breaking
    python -m core.ci_check old.html new.html --fail-on potential

Коды возврата: 0 — изменений выбранного уровня нет, 2 — есть, 1 — ошибка
чтения источников.
"""
from __future__ import annotations

import argparse
import sys
from typing import Any, List, Optional, Sequence

from core.diff import SUMMARY_NAME, compare
from core.severity import BREAKING, POTENTIAL, summarize

FAIL_CHOICES = ("breaking", "potential", "any")


def _as_result(source: str) -> Optional[Any]:
    """Разбор для файлов Power BI и снапшотов; ``None`` для HTML."""
    lower = str(source).lower()
    if lower.endswith((".html", ".htm")):
        return None
    if lower.endswith(".json"):
        from core.snapshot import load_snapshot

        return load_snapshot(source)
    from core.analyzer import analyze

    return analyze(source)


def build_diff(old: str, new: str):
    """Сравнить источники: разборы — точно, HTML — по разделам."""
    old_result = _as_result(old)
    new_result = _as_result(new)
    if old_result is not None and new_result is not None:
        return compare(old_result, new_result)
    from core.html_diff import compare_sources

    return compare_sources(old, new)


def levels_of(diff) -> List[str]:
    """Уровни критичности всех строк изменений."""
    levels: List[str] = []
    for section in diff.sections:
        if section.name == SUMMARY_NAME:
            continue
        for row in section.rows:
            if len(row) > 5:
                levels.append(str(row[5]))
    return levels


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m core.ci_check",
        description="Проверка изменений модели: ненулевой код при "
                    "ломающих изменениях.")
    parser.add_argument("old", help="версия «было» (.pbit/.pbix/.json/.html)")
    parser.add_argument("new", help="версия «стало» (.pbit/.pbix/.json/.html)")
    parser.add_argument("--fail-on", choices=FAIL_CHOICES, default="breaking",
                        help="порог отказа (по умолчанию breaking)")
    args = parser.parse_args(argv)

    try:
        diff = build_diff(args.old, args.new)
    except Exception as error:  # noqa: BLE001 - сообщение для CI
        print(f"Не удалось сравнить версии: {error}", file=sys.stderr)
        return 1

    counts = summarize(levels_of(diff))
    print(f"Изменений: {diff.total} (ломающих — {counts[BREAKING]}, "
          f"потенциально ломающих — {counts[POTENTIAL]})")
    for section in diff.sections:
        if section.name == SUMMARY_NAME:
            continue
        for row in section.rows:
            if len(row) <= 5 or row[5] not in (BREAKING, POTENTIAL):
                continue
            print(f"  [{row[5]}] {row[0]} · {row[1]} · {row[2]}")

    failed = False
    if args.fail_on == "breaking":
        failed = counts[BREAKING] > 0
    elif args.fail_on == "potential":
        failed = counts[BREAKING] + counts[POTENTIAL] > 0
    else:
        failed = diff.total > 0
    if failed:
        print("Проверка не пройдена: изменения выше выбранного порога.",
              file=sys.stderr)
        return 2
    print("Проверка пройдена.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
