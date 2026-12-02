"""Детальный лог: части пакета и журнал действий.

Включается в настройках. Пишет в ``<папка выгрузки>/_debug``: распакованные
части ``.pbit`` (Report/Layout, DataModelSchema, DiagramLayout и остальные) и
общий журнал действий и ошибок. Без папки все записи игнорируются.
"""
from __future__ import annotations

import os
import zipfile
from datetime import datetime
from typing import List

LOG_NAME = "actions.log"
PACKAGE_DIR = "package"


class ActionLog:
    """Журнал действий; без папки ничего не делает."""

    def __init__(self, directory: str = ""):
        self.directory = directory or ""
        self.path = (os.path.join(self.directory, LOG_NAME)
                     if self.directory else "")
        if self.directory:
            try:
                os.makedirs(self.directory, exist_ok=True)
            except OSError:
                # Лог не должен мешать работе: без папки просто не пишем.
                self.directory = ""
                self.path = ""

    @property
    def enabled(self) -> bool:
        return bool(self.path)

    def write(self, message: str, level: str = "info") -> None:
        """Дописать строку; сбой записи не должен ломать анализ."""
        if not self.path:
            return
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        text = " ".join(str(message).splitlines())
        try:
            with open(self.path, "a", encoding="utf-8") as file:
                file.write(f"{stamp} [{level}] {text}\n")
        except OSError:
            pass


def _safe_name(name: str) -> str:
    """Имя части ZIP без переходов вверх по каталогам."""
    parts = [part for part in name.replace("\\", "/").split("/")
             if part not in {"", ".", ".."}]
    return "/".join(parts)


def dump_package(path: str, directory: str) -> List[str]:
    """Распаковать все части пакета в ``directory/package``."""
    target_root = os.path.join(directory, PACKAGE_DIR)
    saved: List[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                name = _safe_name(info.filename)
                if not name or info.is_dir():
                    continue
                target = os.path.join(target_root, *name.split("/"))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with archive.open(info) as source, open(target, "wb") as file:
                    file.write(source.read())
                saved.append(name)
    except (OSError, zipfile.BadZipFile):
        return saved
    return saved
