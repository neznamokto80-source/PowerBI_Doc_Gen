"""Семантический diff выражений DAX и M.

Сравнение по токенам, а не по строкам: переименование переменной, перенос
выражения на другую строку или изменение отступа не считаются изменением
всей формулы. Для изменённых мест возвращаются фрагменты «было → стало»,
а для HTML — подсветка ``<del>``/``<ins>``.
"""
from __future__ import annotations

import difflib
import html
import re
from dataclasses import dataclass
from typing import List, Tuple

FRAGMENT_CHANGED = "Изменено"
FRAGMENT_ADDED = "Добавлено"
FRAGMENT_REMOVED = "Удалено"

# Токены: комментарии, строки, числа, имена и всё остальное по символу.
_TOKEN = re.compile(
    r"//[^\n]*|--[^\n]*|/\*.*?\*/"
    r'|"(?:[^"]|"")*"'
    r"|'(?:[^']|'')*'"
    r"|\d+(?:\.\d+)?"
    r"|[A-Za-zА-Яа-яЁё_][\w.]*"
    r"|\s+"
    r"|.",
    re.S,
)


@dataclass
class Fragment:
    """Изменённый фрагмент выражения."""

    kind: str
    was: str
    now: str


def tokenize(text: str) -> List[str]:
    """Разбить выражение на токены, сохранив пробелы и переводы строк."""
    return _TOKEN.findall(text or "")


def _short(text: str, limit: int = 180) -> str:
    compact = " ".join(str(text or "").split())
    if len(compact) > limit:
        compact = compact[: limit - 1] + "…"
    return compact


def diff_fragments(old: str, new: str, limit: int = 20) -> List[Fragment]:
    """Фрагменты, которые действительно изменились.

    Подряд идущие изменения и изменения, разделённые только пробелами,
    склеиваются в один фрагмент: так таблица читается как «было → стало».
    """
    old_tokens = tokenize(old)
    new_tokens = tokenize(new)
    if old_tokens == new_tokens:
        return []

    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens,
                                      autojunk=False)
    fragments: List[Fragment] = []
    pending: Fragment | None = None

    def flush() -> None:
        nonlocal pending
        if pending is None:
            return
        if _short(pending.was) != _short(pending.now):
            fragments.append(pending)
        pending = None

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        was = "".join(old_tokens[i1:i2])
        now = "".join(new_tokens[j1:j2])
        if tag == "equal":
            # Пробелы между двумя изменениями не разрывают фрагмент.
            if pending is not None and not was.strip():
                pending.was += was
                pending.now += now
                continue
            flush()
            continue
        kind = (FRAGMENT_CHANGED if was.strip() and now.strip()
                else FRAGMENT_ADDED if now.strip() else FRAGMENT_REMOVED)
        if pending is None:
            pending = Fragment(kind, was, now)
        else:
            pending.was += was
            pending.now += now
            if pending.was.strip() and pending.now.strip():
                pending.kind = FRAGMENT_CHANGED
    flush()
    return fragments[:limit]


def semantic_changed(old: str, new: str) -> bool:
    """Отличаются ли выражения по существу (без учёта пробелов и регистра)."""
    left = "".join(token for token in tokenize(old)
                   if not token.isspace()).casefold() if old else ""
    right = "".join(token for token in tokenize(new)
                    if not token.isspace()).casefold() if new else ""
    return left != right


def highlight_html(old: str, new: str) -> Tuple[str, str]:
    """Подсветить изменённые токены: ``(было, стало)`` с ``del``/``ins``.

    Возвращается экранированный HTML без внешней обёртки: вызывающая сторона
    сама решает, ставить ли ``<pre>`` и класс подсветки.
    """
    old_tokens = tokenize(old)
    new_tokens = tokenize(new)
    old_parts: List[str] = []
    new_parts: List[str] = []
    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens,
                                      autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        was = html.escape("".join(old_tokens[i1:i2]), quote=False)
        now = html.escape("".join(new_tokens[j1:j2]), quote=False)
        if tag == "equal":
            old_parts.append(was)
            new_parts.append(now)
        elif tag == "delete":
            old_parts.append(f"<del>{was}</del>")
        elif tag == "insert":
            new_parts.append(f"<ins>{now}</ins>")
        else:
            old_parts.append(f"<del>{was}</del>")
            new_parts.append(f"<ins>{now}</ins>")
    return "".join(old_parts), "".join(new_parts)
