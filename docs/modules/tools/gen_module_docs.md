# `tools/gen_module_docs.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tools](index.md)

**Модуль:** `tools.gen_module_docs`

**Назначение:** Генератор технической документации по всем Python-модулям проекта.

## Описание

Генератор технической документации по всем Python-модулям проекта.

Собирает `docs/TECHNICAL.md` (общий индекс) и `docs/modules/**`:
по файлу на каждый модуль плюс `index.md` в каждой папке-пакете.
Содержимое берётся из AST: назначение, импорты, константы, классы,
функции с сигнатурами и докстрингами, обратные зависимости.

Переходы по ссылкам: в каждом модуле есть навигационная цепочка к индексам
пакетов, внутренние импорты и блок «Кто использует» ведут на страницы
модулей.

Запуск из корня проекта:

    python tools/gen_module_docs.py

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import ast`
- `import inspect`
- `import os`
- `import pathlib`
- `import sys`
- `from collections import defaultdict`

## Константы

| Имя | Значение |
| --- | --- |
| `ROOT` | `pathlib.Path(__file__).resolve().parent.parent` |
| `DOCS` | `ROOT / 'docs'` |
| `MODULES` | `DOCS / 'modules'` |
| `TECHNICAL` | `DOCS / 'TECHNICAL.md'` |
| `ARCHITECTURE` | `DOCS / 'ARCHITECTURE.md'` |
| `EXCLUDE_TOP` | `{'build', 'dist', 'node_modules', '.git', 'docs', '.venv', '.freebuff', '.ruff_c` |
| `INTERNAL_TOP` | `{'core', 'gui', 'tests', 'tools'}` |
| `STDLIB` | `set(sys.stdlib_module_names)` |
| `_VERBS` | `{'get': 'возвращает', 'set': 'устанавливает', 'build': 'строит', 'parse': 'разби` |
| `_CALL_HINTS` | `{'open': 'работает с файлами', 'setText': 'обновляет текст интерфейса', 'setPlai` |
| `_PROJECT_CALLERS` | `defaultdict(set)` |

## `py_files()`

*Сигнатура:*

```python
def py_files() -> list[pathlib.Path]
```

Функция «py files». Возвращает `list[pathlib.Path]`. Вызывается из: `main`. Структура: ветвлений: 1, циклов: 1, строк: 8.

## `rel()`

*Сигнатура:*

```python
def rel(path: pathlib.Path) -> str
```

Функция «rel». Принимает: `path`. Возвращает `str`. Вызывается из: `main`, `render_module`. Структура: строк: 2.

## `module_name()`

*Сигнатура:*

```python
def module_name(path: pathlib.Path) -> str
```

core/lineage.py → core.lineage; core/__init__.py → core.

## `md_path()`

*Сигнатура:*

```python
def md_path(path: pathlib.Path) -> pathlib.Path
```

Функция «md path». Принимает: `path`. Возвращает `pathlib.Path`. Вызывается из: `breadcrumb`, `link`, `main`, `render_index`. Структура: строк: 2.

## `index_path()`

*Сигнатура:*

```python
def index_path(parts: tuple[str, ...]) -> pathlib.Path
```

Функция «index path». Принимает: `parts`. Возвращает `pathlib.Path`. Вызывается из: `breadcrumb`, `main`, `package_tree`, `render_index`. Структура: строк: 2.

## `rel_link()`

*Сигнатура:*

```python
def rel_link(target: pathlib.Path, frm: pathlib.Path) -> str
```

Относительная ссылка из файла frm на файл target.

## `link()`

*Сигнатура:*

```python
def link(path: pathlib.Path, frm: pathlib.Path) -> str
```

Функция «link». Принимает: `path`, `frm`. Возвращает `str`. Вызывает: `rel_link`, `md_path`. Вызывается из: `internal_link`, `render_module`. Структура: строк: 2.

## `internal_link()`

*Сигнатура:*

```python
def internal_link(module: str, frm: pathlib.Path) -> str
```

Ссылка на модуль проекта, если его файл существует.

## `breadcrumb()`

*Сигнатура:*

```python
def breadcrumb(path: pathlib.Path) -> str
```

Навигационная цепочка: индекс документации → пакеты → модуль.

## `is_func()`

*Сигнатура:*

```python
def is_func(node) -> bool
```

Функция «is func»: проверяет. Принимает: `node`. Возвращает `bool`. Вызывается из: `describe_class`, `main`, `module_stats`, `render_class`, `render_module`. Структура: строк: 2.

## `signature()`

*Сигнатура:*

```python
def signature(fn) -> str
```

Функция «signature». Принимает: `fn`. Возвращает `str`. Вызывается из: `render_class`, `render_function`. Структура: ветвлений: 2, строк: 5.

## `decorators()`

*Сигнатура:*

```python
def decorators(fn) -> list[str]
```

Функция «decorators». Что делает: формирует список из `fn.decorator_list`. Принимает: `fn`. Возвращает список. Вызывается из: `render_class`, `render_function`. Структура: строк: 2.

## `clean_doc()`

*Сигнатура:*

```python
def clean_doc(text: str | None) -> str
```

Функция «clean doc». Принимает: `text`. Возвращает `str`. Вызывается из: `doc_block`, `module_doc`, `render_class`, `render_function`. Структура: ветвлений: 1, строк: 2.

## `doc_block()`

*Сигнатура:*

```python
def doc_block(node) -> str
```

Функция «doc block». Принимает: `node`. Возвращает `str`. Вызывает: `clean_doc`. Структура: строк: 3.

## `_walk_own()`

*Сигнатура:*

```python
def _walk_own(node)
```

Обход тела функции без захода во вложенные функции и классы.

## `_collect_callers()`

*Сигнатура:*

```python
def _collect_callers(node, owner: str) -> None
```

Собирает, из каких функций вызывается каждая функция проекта.

## `_return_kind()`

*Сигнатура:*

```python
def _return_kind(fn) -> str
```

Тип результата функции, состоящей из одного return-выражения.

## `_body_actions()`

*Сигнатура:*

```python
def _body_actions(fn) -> list[str]
```

Кратко описывает, что функция делает по своему коду.

## `auto_summary()`

*Сигнатура:*

```python
def auto_summary(fn, known: set[str]) -> str
```

Описание функции по её коду, когда докстринга нет.

## `module_doc()`

*Сигнатура:*

```python
def module_doc(path: pathlib.Path, tree) -> str
```

Назначение модуля: докстринг, для __init__ — описание пакета.

## `top_imports()`

*Сигнатура:*

```python
def top_imports(tree) -> list[tuple[str, str, list[str]]]
```

[(вид, модуль, имена)] для импортов верхнего уровня.

## `classify()`

*Сигнатура:*

```python
def classify(module: str) -> str
```

Функция «classify». Принимает: `module`. Возвращает `str`. Вызывается из: `_compare_section`, `build_usage`, `change_level`, `render_module`, `test_classify_levels`. Структура: ветвлений: 3, строк: 9.

## `constants()`

*Сигнатура:*

```python
def constants(tree) -> list[tuple[str, str]]
```

Функция «constants». Принимает: `tree`. Возвращает `list[tuple[str, str]]`. Вызывается из: `render_module`. Структура: ветвлений: 5, циклов: 2, строк: 13.

## `module_stats()`

*Сигнатура:*

```python
def module_stats(path: pathlib.Path, tree) -> tuple[int, int]
```

(число функций и методов, число строк модуля).

## `render_module()`

*Сигнатура:*

```python
def render_module(path: pathlib.Path, tree, used_by: dict, known: set[str]) -> str
```

Функция «render module»: отрисовывает. Принимает: `path`, `tree`, `used_by`, `known`. Возвращает `str`. Вызывает: `rel`, `module_name`, `module_doc`, `breadcrumb`, `top_imports`, `classify`. Вызывается из: `main`. Структура: ветвлений: 16, циклов: 8, строк: 83.

## `render_function()`

*Сигнатура:*

```python
def render_function(fn, known: set[str], heading: str='##') -> list[str]
```

Функция «render function»: отрисовывает. Принимает: `fn`, `known`, `heading`. Возвращает `list[str]`. Вызывает: `decorators`, `clean_doc`, `auto_summary`, `signature`. Вызывается из: `render_class`, `render_module`. Структура: ветвлений: 1, строк: 10.

## `collect_nested()`

*Сигнатура:*

```python
def collect_nested(fn, parent: str) -> list[tuple[object, str]]
```

Функции внутри функции, включая объявленные в if/for/try/with.

## `describe_class()`

*Сигнатура:*

```python
def describe_class(cls: ast.ClassDef) -> str
```

Описание класса по коду, когда докстринга нет.

## `render_class()`

*Сигнатура:*

```python
def render_class(cls: ast.ClassDef, known: set[str]) -> list[str]
```

Функция «render class»: отрисовывает. Принимает: `known`. Возвращает `list[str]`. Вызывает: `decorators`, `clean_doc`, `describe_class`, `is_func`, `signature`, `auto_summary`. Вызывается из: `render_module`. Структура: ветвлений: 7, циклов: 5, строк: 39.

## `package_doc()`

*Сигнатура:*

```python
def package_doc(parts: tuple[str, ...], trees) -> str
```

Функция «package doc». Принимает: `parts`, `trees`. Возвращает `str`. Вызывает: `module_doc`. Вызывается из: `render_index`. Структура: ветвлений: 3, строк: 7.

## `render_index()`

*Сигнатура:*

```python
def render_index(parts: tuple[str, ...], trees, stats) -> str
```

Функция «render index»: отрисовывает. Принимает: `parts`, `trees`, `stats`. Возвращает `str`. Вызывает: `index_path`, `rel_link`, `package_doc`, `module_doc`, `md_path`. Вызывается из: `main`. Структура: ветвлений: 7, циклов: 2, строк: 42.

## `build_usage()`

*Сигнатура:*

```python
def build_usage(trees) -> dict[str, set[str]]
```

{модуль: кто его импортирует}.

## `package_summary()`

*Сигнатура:*

```python
def package_summary(trees) -> str
```

Пакеты с количеством модулей и назначением из __init__.py.

## `package_tree()`

*Сигнатура:*

```python
def package_tree(trees) -> str
```

Оглавление всех папок с модулями.

## `cleanup()`

*Сигнатура:*

```python
def cleanup() -> None
```

Функция «cleanup». Возвращает `None`. Вызывается из: `main`. Структура: ветвлений: 1, циклов: 1, строк: 5.

## `remove_empty_dirs()`

*Сигнатура:*

```python
def remove_empty_dirs() -> None
```

Функция «remove empty dirs»: удаляет. Возвращает `None`. Вызывается из: `main`. Структура: ветвлений: 1, циклов: 1, строк: 5.

## `main()`

*Сигнатура:*

```python
def main() -> None
```

Функция «main». Возвращает `None`. Вызывает: `py_files`, `rel`, `cleanup`, `build_usage`, `_collect_callers`, `module_stats`. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 3, циклов: 8, строк: 134.

## Вложенные функции

*Вложена в:* `collect_nested`

### `walk()`

*Сигнатура:*

```python
def walk(body, owner: str) -> None
```

Функция «walk». Принимает: `body`, `owner`. Возвращает `None`. Вызывает: `is_func`, `walk`. Вызывается из: `_block_rows`, `_body_actions`, `_condition_field_ref`, `_result_tables`, `collect_nested`. Структура: ветвлений: 3, циклов: 2, строк: 12.

## Кто использует

Модуль не импортируется другими модулями проекта.
