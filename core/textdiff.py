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

# Шаг запроса M: имя в начале строки и знак «=».
_M_STEP = re.compile(r"(?m)^\s*([A-Za-zА-Яа-яЁё_][\w.]*)\s*=(?!=)")
_DAX_FUNC = re.compile(r"\b([A-Za-z_][\w.]*)\s*\(")
_DAX_REF = re.compile(r"\[([^\]]+)\]")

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


def m_steps(expression: str) -> dict:
    """Шаги ``let`` запроса M: имя → тело шага.

    Сравнение по шагам читается как обычный diff кода: видно, какой шаг
    переписан, а не какой кусок текста сдвинулся.
    """
    text = (expression or "").strip()
    if not text:
        return {}
    body = text
    lowered = text.casefold()
    start = lowered.find("let")
    end = lowered.rfind("\nin")
    if start >= 0 and end > start:
        body = text[start + 3:end]

    steps: dict = {}
    current = None
    buffer = []
    for line in body.splitlines():
        match = _M_STEP.match(line)
        if match and not line.lstrip().startswith("//"):
            if current:
                steps[current] = "\n".join(buffer).strip().rstrip(",")
            current = match.group(1)
            buffer = [line[match.end():].strip()]
            continue
        if current is not None:
            buffer.append(line)
    if current:
        steps[current] = "\n".join(buffer).strip().rstrip(",")
    return steps


def diff_m_steps(old: str, new: str) -> List[Tuple[str, str]]:
    """Добавленные, удалённые и изменённые шаги M."""
    old_steps = m_steps(old)
    new_steps = m_steps(new)
    if not old_steps and not new_steps:
        return []
    result: List[Tuple[str, str]] = []
    order = list(old_steps) + [name for name in new_steps
                               if name not in old_steps]
    for name in order:
        if name not in old_steps:
            result.append(("Шаг M добавлен", name))
        elif name not in new_steps:
            result.append(("Шаг M удалён", name))
        elif "".join(old_steps[name].split()) != "".join(new_steps[name].split()):
            result.append(("Шаг M изменён", name))
    return result


def dax_elements(text: str) -> Tuple[set, set]:
    """Функции и ссылки DAX: ``{sum, divide}`` и ``{Сумма, Итог}``."""
    functions = {match.group(1).casefold()
                 for match in _DAX_FUNC.finditer(text or "")}
    references = {match.group(1) for match in _DAX_REF.finditer(text or "")}
    return functions, references


def diff_dax(old: str, new: str) -> List[Tuple[str, str]]:
    """Изменения дерева DAX: функции и ссылки, а не сырые токены."""
    old_functions, old_refs = dax_elements(old)
    new_functions, new_refs = dax_elements(new)
    result: List[Tuple[str, str]] = []
    for name in sorted(new_functions - old_functions):
        result.append(("DAX · функция добавлена", name))
    for name in sorted(old_functions - new_functions):
        result.append(("DAX · функция удалена", name))
    for name in sorted(new_refs - old_refs):
        result.append(("DAX · ссылка добавлена", f"[{name}]"))
    for name in sorted(old_refs - new_refs):
        result.append(("DAX · ссылка удалена", f"[{name}]"))
    return result[:8]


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
