"""Общее состояние приложения: тема, текущий результат, путь к файлу."""
from __future__ import annotations

import os
from typing import Optional

from PyQt5.QtCore import QObject, QSettings, pyqtSignal

from core.schema import AnalysisResult
from gui.themes import DEFAULT_THEME, THEMES

# Папка детального лога по умолчанию.
DEFAULT_LOG_DIR = r"C:\temp"


class AppContext(QObject):
    """Настройки и результат анализа, доступные всем страницам."""

    resultChanged = pyqtSignal()
    themeChanged = pyqtSignal(str)
    statusMessage = pyqtSignal(str)

    def __init__(self, settings: Optional[QSettings] = None, parent=None):
        super().__init__(parent)
        self.settings = settings or QSettings("PowerBI_DocGen", "PowerBI_DocGen")
        self.result: Optional[AnalysisResult] = None
        self.source_path: str = ""
        self.focus: str = ""
        self._theme = str(self.settings.value("theme", DEFAULT_THEME) or DEFAULT_THEME)
        if self._theme not in THEMES:
            self._theme = DEFAULT_THEME

    # ------------------------------------------------------------------ #
    #  Тема
    # ------------------------------------------------------------------ #

    @property
    def theme(self) -> str:
        return self._theme

    @property
    def stylesheet(self) -> str:
        return THEMES.get(self._theme, THEMES[DEFAULT_THEME])

    def set_theme(self, name: str) -> None:
        if name == self._theme or name not in THEMES:
            return
        self._theme = name
        self.settings.setValue("theme", name)
        self.themeChanged.emit(name)

    # ------------------------------------------------------------------ #
    #  Результат и пути
    # ------------------------------------------------------------------ #

    def set_result(self, result: AnalysisResult, source_path: str = "") -> None:
        self.result = result
        self.source_path = source_path or result.source_path
        self.focus = ""
        self.resultChanged.emit()

    def clear_result(self) -> None:
        self.result = None
        self.source_path = ""
        self.focus = ""
        self.resultChanged.emit()

    @property
    def has_result(self) -> bool:
        return self.result is not None

    @property
    def title(self) -> str:
        return str(self.settings.value("html_title", "") or "")

    def set_title(self, value: str) -> None:
        self.settings.setValue("html_title", value or "")

    @property
    def export_dir(self) -> str:
        saved = str(self.settings.value("export_dir", "") or "")
        if saved and os.path.isdir(saved):
            return saved
        if self.source_path:
            return os.path.dirname(os.path.abspath(self.source_path))
        return os.path.expanduser("~")

    def set_export_dir(self, value: str) -> None:
        self.settings.setValue("export_dir", value or "")

    # ------------------------------------------------------------------ #
    #  Настройки выгрузки
    # ------------------------------------------------------------------ #

    def _flag(self, key: str, default: bool = True) -> bool:
        value = self.settings.value(key, "true" if default else "false")
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"1", "true", "yes", "да"}

    @property
    def export_excel(self) -> bool:
        return self._flag("export_excel")

    def set_export_excel(self, value: bool) -> None:
        self.settings.setValue("export_excel", "true" if value else "false")

    @property
    def export_html(self) -> bool:
        return self._flag("export_html")

    def set_export_html(self, value: bool) -> None:
        self.settings.setValue("export_html", "true" if value else "false")

    @property
    def export_markdown(self) -> bool:
        return self._flag("export_markdown", False)

    def set_export_markdown(self, value: bool) -> None:
        self.settings.setValue("export_markdown", "true" if value else "false")

    @property
    def mockup_mode(self) -> str:
        mode = str(self.settings.value("mockup_mode", "both") or "both")
        return mode if mode in {"both", "grid", "positional", "none"} else "both"

    def set_mockup_mode(self, value: str) -> None:
        self.settings.setValue("mockup_mode", value or "both")

    @property
    def detail_log(self) -> bool:
        """Детальный лог: части пакета и все действия в папку выгрузки."""
        return self._flag("detail_log", False)

    def set_detail_log(self, value: bool) -> None:
        self.settings.setValue("detail_log", "true" if value else "false")

    @property
    def detail_dir(self) -> str:
        """Папка детального лога (по умолчанию ``C:\temp``)."""
        saved = str(self.settings.value("detail_dir", "") or "").strip()
        return saved or DEFAULT_LOG_DIR

    def set_detail_dir(self, value: str) -> None:
        self.settings.setValue("detail_dir",
                               (value or "").strip() or DEFAULT_LOG_DIR)

    @property
    def export_focus(self) -> str:
        return str(self.settings.value("export_focus", "") or "")

    def set_export_focus(self, value: str) -> None:
        self.settings.setValue("export_focus", value or "")

    @property
    def last_dir(self) -> str:
        saved = str(self.settings.value("last_dir", "") or "")
        if saved and os.path.isdir(saved):
            return saved
        return os.path.expanduser("~")

    def set_last_dir(self, value: str) -> None:
        self.settings.setValue("last_dir", value or "")

    def status(self, message: str) -> None:
        self.statusMessage.emit(message)
