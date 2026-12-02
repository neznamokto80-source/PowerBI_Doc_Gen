# `build_exe.py`

*Навигация:* [Техническая документация](../TECHNICAL.md)

**Модуль:** `build_exe`

**Назначение:** Скрипт сборки EXE-файла приложения через PyInstaller.

## Описание

Скрипт сборки EXE-файла приложения через PyInstaller.

Установка зависимостей сборки (один раз):

    pip install pyinstaller

Сборка:

    python build_exe.py              # одномодульный GUI-файл (по умолчанию)
    python build_exe.py --dir        # папка с файлами (быстрее запуск)
    python build_exe.py --clean      # только очистка

Результаты попадают в папку ``dist/``.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import importlib`
- `import os`
- `import subprocess`
- `import sys`

**Модули проекта:**

- from [`gui.version`](gui/version.md) import APP_VERSION

## Константы

| Имя | Значение |
| --- | --- |
| `PROJECT_ROOT` | `os.path.dirname(os.path.abspath(__file__))` |
| `DIST_DIR` | `os.path.join(PROJECT_ROOT, 'dist')` |
| `BUILD_DIR` | `os.path.join(PROJECT_ROOT, 'build')` |
| `DIST_NAME` | `f'PowerBI_DocGen_GUI_v{APP_VERSION}'` |
| `ICON_PATH` | `os.path.join(PROJECT_ROOT, 'assets', 'PowerBI_Doc_Gen.ico')` |
| `HIDDEN_IMPORTS` | `['PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets', 'PyQt5.sip', 'openpy` |
| `DATAS` | `[('README.md', '.'), ('docs', 'docs'), ('assets', 'assets')]` |

## `_collect_hn()`

*Сигнатура:*

```python
def _collect_hn(name: str) -> bool
```

Вспомогательная функция «collect hn»: собирает. Принимает: `name`. Возвращает `bool`. Вызывается из: `_available_mods`, `_command_gui`. Структура: строк: 2.

## `_available_mods()`

*Сигнатура:*

```python
def _available_mods(names: list[str]) -> list[str]
```

Возвращает только те модули из списка, которые реально установлены.

## `_filter_datas()`

*Сигнатура:*

```python
def _filter_datas(items: list[tuple[str, str]]) -> list[tuple[str, str]]
```

Вспомогательная функция «filter datas». Принимает: `items`. Возвращает `list[tuple[str, str]]`. Структура: ветвлений: 1, циклов: 1, строк: 8.

## `_command_gui()`

*Сигнатура:*

```python
def _command_gui(onefile: bool) -> list[str]
```

Вспомогательная функция «command gui». Принимает: `onefile`. Возвращает `list[str]`. Вызывает: `_collect_hn`. Вызывается из: `_build_gui`. Структура: ветвлений: 3, строк: 22.

## `_name_orig()`

*Сигнатура:*

```python
def _name_orig() -> str
```

Имя начальной точки сборки (скрипт). Не используется в шорт-линках.

## `clean()`

*Сигнатура:*

```python
def clean() -> None
```

Удаляет директории сборки.

## `_ensure_pyinstaller()`

*Сигнатура:*

```python
def _ensure_pyinstaller() -> None
```

Вспомогательная функция «ensure pyinstaller»: обеспечивает. Возвращает `None`. Вызывается из: `main`. Структура: строк: 11.

## `_build_gui()`

*Сигнатура:*

```python
def _build_gui(onefile: bool) -> bool
```

Вспомогательная функция «build gui»: строит. Принимает: `onefile`. Возвращает `bool`. Вызывает: `_command_gui`, `run`. Вызывается из: `main`. Структура: циклов: 1, строк: 8.

## `main()`

*Сигнатура:*

```python
def main() -> None
```

Функция «main». Возвращает `None`. Вызывает: `clean`, `_ensure_pyinstaller`, `_build_gui`, `_after`. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 3, строк: 21.

## `_after()`

*Сигнатура:*

```python
def _after()
```

Вспомогательная функция «after». Ничего не возвращает. Вызывается из: `main`. Структура: ветвлений: 1, циклов: 1, строк: 7.

## Кто использует

Модуль не импортируется другими модулями проекта.
