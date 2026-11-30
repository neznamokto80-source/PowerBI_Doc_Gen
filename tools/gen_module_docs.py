# -*- coding: utf-8 -*-
"""Генератор технической документации по всем Python-модулям проекта.

Собирает `docs/TECHNICAL.md` (общий индекс) и `docs/modules/**`:
по файлу на каждый модуль плюс `index.md` в каждой папке-пакете.
Содержимое берётся из AST: назначение, импорты, константы, классы,
функции с сигнатурами и докстрингами, обратные зависимости.

Переходы по ссылкам: в каждом модуле есть навигационная цепочка к индексам
пакетов, внутренние импорты и блок «Кто использует» ведут на страницы
модулей.

Запуск из корня проекта:

    python tools/gen_module_docs.py
"""
from __future__ import annotations

import ast
import inspect
import os
import pathlib
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
MODULES = DOCS / "modules"
TECHNICAL = DOCS / "TECHNICAL.md"
ARCHITECTURE = DOCS / "ARCHITECTURE.md"

# Исключаются только папки сборки и сама документация.
EXCLUDE_TOP = {"build", "dist", "node_modules", ".git", "docs", ".venv",
               ".freebuff", ".ruff_cache", ".pytest_cache"}
INTERNAL_TOP = {"core", "gui", "tests", "tools"}
STDLIB = set(sys.stdlib_module_names)


# --------------------------------------------------------------------------- #
#  Пути
# --------------------------------------------------------------------------- #

def py_files() -> list[pathlib.Path]:
    files = []
    for path in ROOT.rglob("*.py"):
        parts = path.relative_to(ROOT).parts
        if parts[0] in EXCLUDE_TOP or "__pycache__" in parts:
            continue
        files.append(path)
    return sorted(files)


def rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def module_name(path: pathlib.Path) -> str:
    """core/lineage.py → core.lineage; core/__init__.py → core."""
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else path.stem


def md_path(path: pathlib.Path) -> pathlib.Path:
    return MODULES / path.relative_to(ROOT).with_suffix(".md")


def index_path(parts: tuple[str, ...]) -> pathlib.Path:
    return MODULES.joinpath(*parts) / "index.md"


def rel_link(target: pathlib.Path, frm: pathlib.Path) -> str:
    """Относительная ссылка из файла frm на файл target."""
    return os.path.relpath(target, frm.parent).replace(os.sep, "/")


def link(path: pathlib.Path, frm: pathlib.Path) -> str:
    return rel_link(md_path(path), md_path(frm))


def internal_link(module: str, frm: pathlib.Path) -> str:
    """Ссылка на модуль проекта, если его файл существует."""
    base = ROOT / module.replace(".", "/")
    for candidate in (base.with_suffix(".py"), base / "__init__.py"):
        if candidate.exists():
            return f"[`{module}`]({link(candidate, frm)})"
    return f"`{module}`"


def breadcrumb(path: pathlib.Path) -> str:
    """Навигационная цепочка: индекс документации → пакеты → модуль."""
    md = md_path(path)
    crumbs = [f"[Техническая документация]({rel_link(TECHNICAL, md)})"]
    parts = path.relative_to(ROOT).parent.parts
    for index in range(len(parts)):
        sub = parts[: index + 1]
        crumbs.append(f"[{parts[index]}]({rel_link(index_path(sub), md)})")
    return " · ".join(crumbs)


# --------------------------------------------------------------------------- #
#  Разбор AST
# --------------------------------------------------------------------------- #

def is_func(node) -> bool:
    return isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))


def signature(fn) -> str:
    prefix = "async def" if isinstance(fn, ast.AsyncFunctionDef) else "def"
    args = ast.unparse(fn.args)
    returns = f" -> {ast.unparse(fn.returns)}" if fn.returns else ""
    return f"{prefix} {fn.name}({args}){returns}"


def decorators(fn) -> list[str]:
    return [f"@{ast.unparse(d)}" for d in fn.decorator_list]


def clean_doc(text: str | None) -> str:
    return inspect.cleandoc(text) if text else ""


def doc_block(node) -> str:
    text = clean_doc(ast.get_docstring(node))
    return text or "Описание в коде отсутствует."


_VERBS = {
    "get": "возвращает", "set": "устанавливает", "build": "строит",
    "parse": "разбирает", "load": "загружает", "save": "сохраняет",
    "check": "проверяет", "is": "проверяет", "has": "проверяет",
    "collect": "собирает", "export": "выгружает", "write": "записывает",
    "read": "читает", "update": "обновляет", "find": "ищет",
    "search": "ищет", "create": "создаёт", "make": "создаёт",
    "close": "закрывает", "open": "открывает", "init": "инициализирует",
    "render": "отрисовывает", "draw": "отрисовывает", "apply": "применяет",
    "ensure": "обеспечивает", "prepare": "подготавливает",
    "convert": "преобразует", "normalize": "нормализует",
    "validate": "проверяет", "handle": "обрабатывает",
    "show": "показывает", "hide": "скрывает", "fill": "заполняет",
    "clear": "очищает", "reset": "сбрасывает", "run": "выполняет",
    "start": "запускает", "stop": "останавливает", "add": "добавляет",
    "remove": "удаляет", "delete": "удаляет", "insert": "вставляет",
    "select": "выбирает", "extract": "извлекает", "resolve": "разрешает",
    "split": "разбивает", "merge": "объединяет", "map": "сопоставляет",
    "format": "форматирует",
}

_CALL_HINTS = {
    "open": "работает с файлами",
    "setText": "обновляет текст интерфейса",
    "setPlainText": "обновляет текст интерфейса",
    "addTab": "добавляет вкладку",
    "QMessageBox": "показывает диалог",
    "log": "пишет в лог",
    "console": "пишет в лог",
}


def _walk_own(node):
    """Обход тела функции без захода во вложенные функции и классы."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef,
                              ast.ClassDef, ast.Lambda)):
            continue
        yield child
        yield from _walk_own(child)


_PROJECT_CALLERS: dict[str, set[str]] = defaultdict(set)


def _collect_callers(node, owner: str) -> None:
    """Собирает, из каких функций вызывается каждая функция проекта."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef,
                              ast.ClassDef)):
            _collect_callers(child, child.name)
            continue
        if isinstance(child, ast.Call) and owner:
            func = child.func
            if isinstance(func, ast.Name):
                target = func.id
            elif isinstance(func, ast.Attribute):
                target = func.attr
            else:
                target = ""
            if target:
                _PROJECT_CALLERS[target].add(owner)
        _collect_callers(child, owner)


def _return_kind(fn) -> str:
    """Тип результата функции, состоящей из одного return-выражения."""
    body = [node for node in fn.body
            if not (isinstance(node, ast.Expr)
                    and isinstance(node.value, ast.Constant))]
    if len(body) != 1 or not isinstance(body[0], ast.Return):
        return ""
    return {ast.ListComp: "список", ast.DictComp: "словарь",
            ast.SetComp: "множество",
            ast.GeneratorExp: "генератор"}.get(type(body[0].value), "")


def _body_actions(fn) -> list[str]:
    """Кратко описывает, что функция делает по своему коду."""
    actions: list[str] = []
    body = [node for node in fn.body
            if not (isinstance(node, ast.Expr)
                    and isinstance(node.value, ast.Constant))]
    if len(body) == 1 and isinstance(body[0], ast.Return):
        value = body[0].value
        kind = {ast.ListComp: "список", ast.DictComp: "словарь",
                ast.SetComp: "множество",
                ast.GeneratorExp: "генератор"}.get(type(value))
        if kind:
            generators = getattr(value, "generators", None)
            source = ast.unparse(generators[0].iter) if generators else "данные"
            keys = sorted({node.slice.value for node in ast.walk(value)
                           if isinstance(node, ast.Subscript)
                           and isinstance(node.slice, ast.Constant)
                           and isinstance(node.slice.value, str)})
            text = f"формирует {kind} из `{source}`"
            if keys:
                text += ", используя поля " + ", ".join(
                    f"`{key}`" for key in keys[:6])
            actions.append(text)
    if any(isinstance(node, ast.Raise) for node in _walk_own(fn)):
        actions.append("выбрасывает исключение")

    created: list[str] = []
    for node in _walk_own(fn):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name[:1].isupper() and func_name not in created:
                created.append(func_name)
    if created and not actions:
        actions.append("создаёт " + ", ".join(f"`{c}`" for c in created[:4]))
    return actions


def auto_summary(fn, known: set[str]) -> str:
    """Описание функции по её коду, когда докстринга нет."""
    name = fn.name
    human = name.strip("_").replace("_", " ")
    parts: list[str] = []

    if name.startswith("test_"):
        parts.append(f"Тест-функция: проверяет сценарий «{human[5:]}».")
    elif name.startswith(("_on_", "on_")):
        parts.append(f"Обработчик события «{human}».")
    else:
        verb = _VERBS.get(name.lstrip("_").split("_")[0])
        prefix = "Вспомогательная функция" if name.startswith("_") else "Функция"
        parts.append(f"{prefix} «{human}»" + (f": {verb}." if verb else "."))

    actions = _body_actions(fn)
    if actions:
        parts.append("Что делает: " + "; ".join(actions) + ".")

    args = [arg.arg for arg in fn.args.args if arg.arg not in ("self", "cls")]
    args += [arg.arg for arg in fn.args.kwonlyargs]
    if fn.args.vararg:
        args.append("*" + fn.args.vararg.arg)
    if fn.args.kwarg:
        args.append("**" + fn.args.kwarg.arg)
    if args:
        parts.append("Принимает: " + ", ".join(f"`{a}`" for a in args) + ".")

    kind = _return_kind(fn)
    returns = None
    computed = False
    if kind:
        pass
    elif fn.returns:
        returns = f"`{ast.unparse(fn.returns)}`"
    else:
        for node in _walk_own(fn):
            if isinstance(node, ast.Return) and node.value is not None:
                value = ast.unparse(node.value).replace("\n", " ")
                if len(value) <= 40:
                    returns = f"`{value}`"
                else:
                    computed = True
                break
    if kind:
        parts.append(f"Возвращает {kind}.")
    elif returns:
        parts.append(f"Возвращает {returns}.")
    elif computed:
        parts.append("Возвращает вычисленное значение.")
    else:
        parts.append("Ничего не возвращает.")

    calls: list[str] = []
    hints: list[str] = []
    for node in _walk_own(fn):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Name):
            key = func.id
        elif isinstance(func, ast.Attribute):
            key = func.attr
        else:
            continue
        if key in known and key not in calls:
            calls.append(key)
        if key in _CALL_HINTS and _CALL_HINTS[key] not in hints:
            hints.append(_CALL_HINTS[key])
    if calls:
        parts.append("Вызывает: " + ", ".join(f"`{c}`" for c in calls[:6]) + ".")
    if hints:
        parts.append("Действия: " + ", ".join(hints) + ".")

    callers = sorted(_PROJECT_CALLERS.get(fn.name, set()) - {fn.name})
    if callers:
        parts.append("Вызывается из: "
                     + ", ".join(f"`{c}`" for c in callers[:5]) + ".")

    branches = sum(isinstance(n, (ast.If, ast.IfExp)) for n in _walk_own(fn))
    loops = sum(isinstance(n, (ast.For, ast.While, ast.AsyncFor))
                for n in _walk_own(fn))
    details = []
    if branches:
        details.append(f"ветвлений: {branches}")
    if loops:
        details.append(f"циклов: {loops}")
    details.append(f"строк: {fn.end_lineno - fn.lineno + 1}")
    parts.append("Структура: " + ", ".join(details) + ".")

    return " ".join(parts)


def module_doc(path: pathlib.Path, tree) -> str:
    """Назначение модуля: докстринг, для __init__ — описание пакета."""
    text = clean_doc(ast.get_docstring(tree))
    if text:
        return text
    if path.name == "__init__.py":
        name = module_name(path) or path.parent.name
        exports = []
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "__all__":
                        try:
                            exports = list(ast.literal_eval(node.value))
                        except Exception:
                            exports = []
        tail = (f"; реэкспортирует: {', '.join(f'`{e}`' for e in exports)}"
                if exports else " (своего кода нет)")
        return f"Пакет `{name}`: файл-маркер пакета{tail}."
    return "Модуль без описания."


def top_imports(tree) -> list[tuple[str, str, list[str]]]:
    """[(вид, модуль, имена)] для импортов верхнего уровня."""
    result = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                result.append(("import", alias.name, []))
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                prefix = "." * node.level
                base = f"{prefix}{base}" if base else prefix
            names = [a.name + (f" as {a.asname}" if a.asname else "")
                     for a in node.names]
            result.append(("from", base, names))
    return result


def classify(module: str) -> str:
    if module.startswith("."):
        return "internal"
    top = module.split(".")[0]
    if top in STDLIB:
        return "stdlib"
    if top in INTERNAL_TOP:
        return "internal"
    return "external"


def constants(tree) -> list[tuple[str, str]]:
    items = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id.isupper():
                    items.append((target.id, ast.unparse(node.value)[:80]))
        elif isinstance(node, ast.AnnAssign):
            target = node.target
            if isinstance(target, ast.Name) and target.id.isupper():
                value = ast.unparse(node.value)[:80] if node.value else ""
                items.append((target.id, value))
    return items


def module_stats(path: pathlib.Path, tree) -> tuple[int, int]:
    """(число функций и методов, число строк модуля)."""
    funcs = sum(1 for node in ast.walk(tree) if is_func(node))
    lines = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
    return funcs, lines


# --------------------------------------------------------------------------- #
#  Страница модуля
# --------------------------------------------------------------------------- #

def render_module(path: pathlib.Path, tree, used_by: dict,
                  known: set[str]) -> str:
    name = rel(path)
    mod = module_name(path)
    doc = module_doc(path, tree)
    first = doc.splitlines()[0]
    lines: list[str] = [f"# `{name}`", "",
                        f"*Навигация:* {breadcrumb(path)}", "",
                        "**Модуль:** " + (f"`{mod}`" if mod else "—"), "",
                        "**Назначение:** " + first, ""]

    if doc:
        lines += ["## Описание", "", doc, ""]

    imports = top_imports(tree)
    groups = defaultdict(list)
    for kind, module, names in imports:
        groups[classify(module)].append((kind, module, names))

    lines += ["## Что использует", ""]
    if not imports:
        lines += ["Импортов нет.", ""]
    for key, title in (("stdlib", "Стандартная библиотека"),
                       ("external", "Внешние пакеты"),
                       ("internal", "Модули проекта")):
        items = groups.get(key)
        if not items:
            continue
        lines += [f"**{title}:**", ""]
        for kind, module, names in items:
            names_text = ", ".join(names) if names else "..."
            if key == "internal" and not module.startswith("."):
                target = internal_link(module, path)
                if kind == "import":
                    lines.append(f"- import {target}")
                else:
                    lines.append(f"- from {target} import {names_text}")
            elif kind == "import":
                lines.append(f"- `import {module}`")
            else:
                lines.append(f"- `from {module} import {names_text}`")
        lines.append("")

    consts = constants(tree)
    if consts:
        lines += ["## Константы", "", "| Имя | Значение |", "| --- | --- |"]
        for cname, value in consts:
            escaped = value.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| `{cname}` | `{escaped}` |")
        lines.append("")

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            lines += render_class(node, known)
        elif is_func(node):
            lines += render_function(node, known)

    nested: list[tuple[object, str]] = []
    for node in tree.body:
        if is_func(node):
            nested.extend(collect_nested(node, node.name))
    if nested:
        lines += ["## Вложенные функции", ""]
        for fn, parent in nested:
            lines += [f"*Вложена в:* `{parent}`", ""]
            lines += render_function(fn, known, heading="###")

    users = sorted(used_by.get(mod, set()))
    lines += ["## Кто использует", ""]
    if users:
        for user in users:
            target = ROOT / (user.replace(".", "/") + ".py")
            init = ROOT / user.replace(".", "/") / "__init__.py"
            if target.exists():
                lines.append(f"- [`{user}`]({link(target, path)})")
            elif init.exists():
                lines.append(f"- [`{user}`]({link(init, path)})")
            else:
                lines.append(f"- `{user}`")
    else:
        lines.append("Модуль не импортируется другими модулями проекта.")
    lines.append("")
    return "\n".join(lines)


def render_function(fn, known: set[str], heading: str = "##") -> list[str]:
    lines = [f"{heading} `{fn.name}()`", ""]
    decos = decorators(fn)
    if decos:
        lines += [f"*Декораторы:* {', '.join(f'`{d}`' for d in decos)}", ""]
    doc = clean_doc(ast.get_docstring(fn))
    text = doc or auto_summary(fn, known)
    lines += ["*Сигнатура:*", "",
              "```python", signature(fn), "```", "", text, ""]
    return lines


def collect_nested(fn, parent: str) -> list[tuple[object, str]]:
    """Функции внутри функции, включая объявленные в if/for/try/with."""
    found: list[tuple[object, str]] = []

    def walk(body, owner: str) -> None:
        for node in body:
            if is_func(node):
                found.append((node, owner))
                walk(node.body, node.name)
                continue
            if isinstance(node, ast.ClassDef):
                continue
            for field in ("body", "orelse", "finalbody", "handlers", "cases"):
                block = getattr(node, field, None)
                if isinstance(block, list):
                    walk(block, owner)

    walk(fn.body, parent)
    return found


def describe_class(cls: ast.ClassDef) -> str:
    """Описание класса по коду, когда докстринга нет."""
    methods = [n for n in cls.body if is_func(n)]
    parts = [f"Класс `{cls.name}` (описание построено по коду)."]
    bases = ", ".join(ast.unparse(b) for b in cls.bases)
    if bases:
        parts.append(f"Базовые классы: {bases}.")
    if methods:
        names = ", ".join(f"`{m.name}`" for m in methods[:8])
        parts.append(f"Методов: {len(methods)} ({names}).")
    else:
        parts.append("Собственных методов нет.")
    attrs = [target.id for node in cls.body if isinstance(node, ast.Assign)
             for target in node.targets if isinstance(target, ast.Name)]
    if attrs:
        parts.append("Атрибуты: " + ", ".join(f"`{a}`" for a in attrs[:8]) + ".")
    return " ".join(parts)


def render_class(cls: ast.ClassDef, known: set[str]) -> list[str]:
    bases = ", ".join(ast.unparse(b) for b in cls.bases)
    lines = [f"## Класс `{cls.name}`", ""]
    if bases:
        lines += [f"*Базовые классы:* `{bases}`", ""]
    decos = decorators(cls)
    if decos:
        lines += [f"*Декораторы:* {', '.join(f'`{d}`' for d in decos)}", ""]
    lines += [clean_doc(ast.get_docstring(cls)) or describe_class(cls), ""]

    methods = [n for n in cls.body if is_func(n)]
    attrs = [n for n in cls.body if isinstance(n, ast.Assign)]
    if attrs:
        lines += ["**Атрибуты класса:**", ""]
        for node in attrs:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    lines.append(f"- `{target.id} = {ast.unparse(node.value)[:60]}`")
        lines.append("")
    if methods:
        lines += ["### Методы", ""]
        for fn in methods:
            decos = decorators(fn)
            prefix = f"{', '.join(f'`{d}`' for d in decos)} — " if decos else ""
            lines += [f"#### `{fn.name}()`", "",
                      prefix + "*Сигнатура:*", "",
                      "```python", signature(fn), "```", "",
                      clean_doc(ast.get_docstring(fn))
                      or auto_summary(fn, known), ""]

    nested: list[tuple[object, str]] = []
    for fn in methods:
        nested.extend(collect_nested(fn, f"{cls.name}.{fn.name}"))
    if nested:
        lines += ["#### Вложенные функции", ""]
        for fn, parent in nested:
            lines += [f"*Вложена в:* `{parent}`", ""]
            lines += render_function(fn, known, heading="####")
    return lines


# --------------------------------------------------------------------------- #
#  Индексы папок-пакетов
# --------------------------------------------------------------------------- #

def package_doc(parts: tuple[str, ...], trees) -> str:
    init = ROOT.joinpath(*parts, "__init__.py") if parts else None
    if init is not None and init in trees:
        return module_doc(init, trees[init])
    if not parts:
        return "Корневые модули: точка входа интерфейса — `run_gui.py`."
    return f"Пакет `{'.'.join(parts)}`."


def render_index(parts: tuple[str, ...], trees, stats) -> str:
    here = index_path(parts)
    title = ("# Корневые модули" if not parts
             else f"# Пакет `{'.'.join(parts)}`")
    links = [f"[Техническая документация]({rel_link(TECHNICAL, here)})"]
    if parts:
        parent = index_path(parts[:-1]) if len(parts) > 1 else index_path(())
        links.append(f"[Наверх: {'корень' if len(parts) == 1 else parts[-2]}]"
                     f"({rel_link(parent, here)})")
    if len(parts) > 1:
        links.append(f"[Все модули]({rel_link(index_path(()), here)})")

    lines = [title, "", " · ".join(links), "",
             "**Назначение:** " + package_doc(parts, trees).splitlines()[0], ""]

    own = [p for p in trees if p.relative_to(ROOT).parent.parts == parts]
    if own:
        lines += [f"## Модули ({len(own)})", "",
                  "| Модуль | Назначение | Функций | Строк |",
                  "| --- | --- | --- | --- |"]
        for path in sorted(own):
            funcs, size = stats[path]
            desc = module_doc(path, trees[path]).splitlines()[0]
            target = rel_link(md_path(path), here)
            lines.append(f"| [`{path.name}`]({target}) | {desc} "
                         f"| {funcs} | {size} |")
        lines.append("")

    children = sorted({p.relative_to(ROOT).parent.parts
                       for p in trees
                       if len(p.relative_to(ROOT).parent.parts) == len(parts) + 1
                       and p.relative_to(ROOT).parent.parts[:len(parts)] == parts})
    if children:
        lines += ["## Подпакеты", ""]
        for child in children:
            count = sum(1 for p in trees
                        if p.relative_to(ROOT).parent.parts[:len(child)] == child)
            target = rel_link(index_path(child), here)
            lines.append(f"- [`{child[-1]}/`]({target}) — {count} модулей")
        lines.append("")

    return "\n".join(lines)


# --------------------------------------------------------------------------- #
#  Связи и сводки
# --------------------------------------------------------------------------- #

def build_usage(trees) -> dict[str, set[str]]:
    """{модуль: кто его импортирует}."""
    used_by: dict[str, set[str]] = defaultdict(set)
    for path, tree in trees.items():
        owner = module_name(path)
        for _kind, module, _names in top_imports(tree):
            if module.startswith("."):
                base_parts = list(path.relative_to(ROOT).parent.parts)
                level = len(module) - len(module.lstrip("."))
                rest = module.lstrip(".")
                base_parts = base_parts[:len(base_parts) - (level - 1)]
                target = ".".join(base_parts + ([rest] if rest else []))
                used_by[target].add(owner)
            elif classify(module) == "internal":
                used_by[module].add(owner)
    return used_by


def package_summary(trees) -> str:
    """Пакеты с количеством модулей и назначением из __init__.py."""
    groups: dict[str, list[pathlib.Path]] = defaultdict(list)
    for path in trees:
        parts = path.relative_to(ROOT).parts
        group = parts[0] if len(parts) > 1 else "(корень)"
        groups[group].append(path)
    lines = ["| Пакет | Файлов | Назначение |", "| --- | --- | --- |"]
    for group in sorted(groups):
        if group == "(корень)":
            desc = "Точка входа интерфейса: `run_gui.py`."
        else:
            desc = ""
            init = ROOT / group / "__init__.py"
            if init in trees:
                desc = module_doc(init, trees[init]).splitlines()[0]
        lines.append(f"| `{group}` | {len(groups[group])} | "
                     f"{desc or 'Пакет проекта'} |")
    return "\n".join(lines)


def package_tree(trees) -> str:
    """Оглавление всех папок с модулями."""
    dirs = {p.relative_to(ROOT).parent.parts for p in trees}
    lines = []
    for parts in sorted(dirs):
        if not parts:
            continue
        count = sum(1 for p in trees if p.relative_to(ROOT).parent.parts == parts)
        indent = "  " * (len(parts) - 1)
        target = rel_link(index_path(parts), TECHNICAL)
        lines.append(f"{indent}- [`{'/'.join(parts)}/`]({target}) — {count}")
    root_count = sum(1 for p in trees if not p.relative_to(ROOT).parent.parts)
    lines.insert(0, f"- [`(корень)`]({rel_link(index_path(()), TECHNICAL)}) — "
                    f"{root_count}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
#  Главная функция
# --------------------------------------------------------------------------- #

def cleanup() -> None:
    if MODULES.exists():
        for old in MODULES.rglob("*.md"):
            old.unlink()
    MODULES.mkdir(parents=True, exist_ok=True)


def remove_empty_dirs() -> None:
    for folder in sorted(MODULES.rglob("*"), key=lambda p: len(p.parts),
                         reverse=True):
        if folder.is_dir() and folder != MODULES and not any(folder.iterdir()):
            folder.rmdir()


def main() -> None:
    trees = {}
    for path in py_files():
        try:
            trees[path] = ast.parse(path.read_text(encoding="utf-8",
                                                   errors="replace"))
        except SyntaxError as exc:
            print("ПРОПУСК (синтаксис):", rel(path), exc)

    cleanup()
    used_by = build_usage(trees)
    _PROJECT_CALLERS.clear()
    for _tree in trees.values():
        _collect_callers(_tree, "")
    stats = {path: module_stats(path, tree) for path, tree in trees.items()}
    known = {n.name for t in trees.values() for n in ast.walk(t) if is_func(n)}

    for path, tree in trees.items():
        target = md_path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_module(path, tree, used_by, known),
                          encoding="utf-8", newline="\n")

    dirs = {p.relative_to(ROOT).parent.parts for p in trees}
    for parts in dirs:
        target = index_path(parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_index(parts, trees, stats),
                          encoding="utf-8", newline="\n")

    rows = ["| Модуль | Назначение |", "| --- | --- |"]
    for path in sorted(trees):
        first = module_doc(path, trees[path]).splitlines()[0]
        rows.append(f"| [`{rel(path)}`](modules/"
                    f"{md_path(path).relative_to(MODULES).as_posix()}) | {first} |")

    total_funcs = 0
    undocumented = 0
    for tree in trees.values():
        for node in ast.walk(tree):
            if is_func(node):
                total_funcs += 1
                if not ast.get_docstring(node):
                    undocumented += 1

    gaps = []
    for path, tree in trees.items():
        funcs = [n for n in ast.walk(tree) if is_func(n)]
        missing = sum(1 for n in funcs if not ast.get_docstring(n))
        if missing:
            gaps.append((missing, len(funcs), rel(path)))
    gaps.sort(key=lambda item: (-item[0], item[2]))
    gap_table = "\n".join(
        ["| Модуль | Без описания | Всего функций |", "| --- | --- | --- |"]
        + [f"| `{path}` | {missing} | {total} |"
           for missing, total, path in gaps[:10]])

    readme = "\n".join([
        "# Техническая документация PowerBI DocGen",
        "",
        "Документация по каждому Python-модулю проекта: назначение, импорты,",
        "константы, классы и все функции с сигнатурами и описаниями.",
        "Подробное описание архитектуры — в",
        f"[`ARCHITECTURE.md`]({rel_link(ARCHITECTURE, TECHNICAL)}).",
        "",
        f"Модулей: **{len(trees)}**, функций и методов: **{total_funcs}**, "
        f"из них без докстринга в коде (описание строится по коду): "
        f"**{undocumented}**.",
        "",
        "## Как обновлять",
        "",
        "Документация генерируется из исходников:",
        "",
        "```bash",
        "python tools/gen_module_docs.py",
        "```",
        "",
        "Скрипт заново собирает этот файл и `docs/modules/**` (включая",
        "индексы пакетов `index.md`). Ручные правки в сгенерированных",
        "файлах перезаписываются — текст описаний берётся из докстрингов",
        "в коде.",
        "",
        "## Как читать",
        "",
        "- [`modules/`](modules/) — по одному файлу на модуль, путь повторяет",
        "  структуру проекта: `docs/modules/core/lineage.md` для",
        "  `core/lineage.py`.",
        "- В каждой папке — `index.md` с оглавлением её модулей и подпакетов.",
        "- В каждом модуле есть навигационная цепочка к индексам пакетов.",
        "- Внутренние импорты и связи «кто использует» — ссылками на md.",
        "",
        "## Оглавление по пакетам",
        "",
        package_tree(trees),
        "",
        "## Архитектура",
        "",
        "- `run_gui.py` — точка входа: запуск настольного приложения (PyQt5).",
        "- `core/` — разбор `.pbit`/`.pbix` (`pbit_reader`, `pbit_model`,",
        "  `pbit_report`, `pbix_reader`), контракт результата (`schema.py`),",
        "  граф зависимостей (`lineage.py`), разделы документации",
        "  (`document.py`), макеты (`mockup_grid`, `mockup_positional`) и",
        "  выгрузка (`export_excel`, `export_html`).",
        "- `gui/` — окно (`shell.py`), страницы вкладок (`views/`), темы,",
        "  фоновый анализ (`worker.py`), панель журнала, `version.py`",
        "  (единственный источник версии).",
        "- `tests/` — pytest: синтетический `.pbit` (`conftest.py`), модель,",
        "  отчёт, lineage, макеты, выгрузки и интеграционный тест на",
        "  реальном шаблоне.",
        "- `tools/` — служебные скрипты (генератор этой документации).",
        "",
        "## Пакеты",
        "",
        package_summary(trees),
        "",
        "## Покрытие докстрингами",
        "",
        "Модули с наибольшим числом функций без описания в коде:",
        "",
        gap_table,
        "",
        "## Все модули",
        "",
        "\n".join(rows),
        "",
    ])
    TECHNICAL.write_text(readme, encoding="utf-8", newline="\n")
    remove_empty_dirs()

    md_count = len(list(MODULES.rglob("*.md")))
    print(f"файлов .py: {len(trees)}; страниц модулей: {md_count}")
    print(f"индексов пакетов: {len(dirs)}")
    print(f"функций/методов: {total_funcs}; без докстринга: {undocumented}")
    print(f"индекс: {TECHNICAL}")


if __name__ == "__main__":
    main()
