"""Скрипт сборки EXE-файла приложения через PyInstaller.

Установка зависимостей сборки (один раз):

    pip install pyinstaller

Сборка:

    python build_exe.py              # одномодульный GUI-файл (по умолчанию)
    python build_exe.py --dir        # папка с файлами (быстрее запуск)
    python build_exe.py --clean      # только очистка

Результаты попадают в папку ``dist/``.
"""
from __future__ import annotations

import importlib
import os
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(PROJECT_ROOT, "dist")
BUILD_DIR = os.path.join(PROJECT_ROOT, "build")

# Версия берётся из gui/version.py — то же, что в имени EXE-файла.
sys.path.insert(0, PROJECT_ROOT)
from gui.version import APP_VERSION  # noqa: E402

DIST_NAME = f"PowerBI_DocGen_GUI_v{APP_VERSION}"
# Иконка EXE и окна: собирается из assets/PowerBI_Doc_Gen_icon.svg
# скриптом tools/gen_app_icon.py.
ICON_PATH = os.path.join(PROJECT_ROOT, "assets", "PowerBI_Doc_Gen.ico")


# Подключаемые модули; скрытый импорт нужен только если модуль установлен.
def _collect_hn(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


HIDDEN_IMPORTS = [
    "PyQt5",
    "PyQt5.QtCore",
    "PyQt5.QtGui",
    "PyQt5.QtWidgets",
    "PyQt5.sip",
    "openpyxl",
    "openpyxl.styles",
    "openpyxl.utils",
    "pandas",
    "pandas._libs",
    "pandas.core",
    "pbixray",
    "package_analyzer",
    "package_surface",
]


# Файлы и папки, копируемые внутрь EXE для работы справки.
DATAS = [
    ("README.md", "."),
    ("docs", "docs"),
    ("assets", "assets"),
]


def _available_mods(names: list[str]) -> list[str]:
    """Возвращает только те модули из списка, которые реально установлены."""
    kept: list[str] = []
    for name in names:
        if _collect_hn(name):
            kept.append(name)
        else:
            print(f"  [пропуск hidden-import] {name} — не установлен")
    return kept


def _filter_datas(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    kept: list[tuple[str, str]] = []
    for src, dst in items:
        if os.path.exists(src):
            kept.append((src, dst))
        else:
            print(f"  [пропуск данное] {src} — нет файла/папки")
    return kept


def _command_gui(onefile: bool) -> list[str]:
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", DIST_NAME,
        "--windowed",
        "--noconfirm",
        "--clean",
        "--onefile" if onefile else "--onedir",
        "--add-data", "README.md;.",
        "--add-data", "docs;docs",
        "--add-data", "assets;assets",
    ]
    if _collect_hn("PyQt5.sip"):
        cmd.extend(["--collect-all", "PyQt5"])
    if _collect_hn("pbixray"):
        cmd.extend(["--collect-all pbixray"])
    if os.path.exists(ICON_PATH):
        cmd.extend(["--icon", ICON_PATH])
    else:
        print(f"  [пропуск иконки] {ICON_PATH} — нет файла")
    cmd.extend(["--add-data", "run_gui.py;."])
    cmd.extend(["run_gui.py"])
    return cmd


def _name_orig() -> str:
    """Имя начальной точки сборки (скрипт). Не используется в шорт-линках."""
    return os.path.join(PROJECT_ROOT, "run_gui.py")


def clean() -> None:
    """Удаляет директории сборки."""
    for d in (DIST_DIR, BUILD_DIR):
        if os.path.exists(d):
            import shutil
            shutil.rmtree(d)
            print(f"  удалено {d}")
    print("Очистка завершена")


def _ensure_pyinstaller() -> None:
    try:
        import PyInstaller
        print(f"PyInstaller: {PyInstaller.__version__}")
        return
    except ImportError:
        print("PyInstaller не установлен — установка через pip...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "pyinstaller", "--quiet"]
        )
        print("PyInstaller установлен")


def _build_gui(onefile: bool) -> bool:
    print("\n=== Сборка GUI ===\n")
    private = _command_gui(onefile)
    print("Команда:")
    for part in private:
        print("  ", part)
    res = subprocess.run(private, cwd=PROJECT_ROOT)  # noqa: S603
    return res.returncode == 0


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Сборка EXE-файла приложения")
    parser.add_argument("--dir", action="store_true", help="папка с файлами (быстрее запуск)")
    parser.add_argument("--clean", action="store_true", help="только очистка")
    args = parser.parse_args()

    if args.clean:
        clean()
        return

    _ensure_pyinstaller()
    onefile = not args.dir

    print(f"\nРежим: {'onefile' if onefile else 'onedir'}\n")
    success = _build_gui(onefile)
    print()
    _after()
    if not success:
        sys.exit(1)
    expected = (os.path.join(DIST_DIR, DIST_NAME + ".exe")
                if onefile else os.path.join(DIST_DIR, DIST_NAME))
    if not os.path.exists(expected):
        print(f"Ожидаемый результат не найден: {expected}")
        sys.exit(1)


def _after():
    if os.path.exists(DIST_DIR):
        print(f"Результаты в: {DIST_DIR}")
        for f in sorted(os.listdir(DIST_DIR)):
            print(f"  {f}")
    else:
        print("Папка dist/ не создана — сборка не выполнена.")


if __name__ == "__main__":
    main()
