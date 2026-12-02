"""Журнал работы: общая панель внизу окна."""
from __future__ import annotations

from datetime import datetime

from PyQt5.QtWidgets import QFrame, QLabel, QTextEdit, QVBoxLayout

from gui.themes import LOG_COLORS, is_dark


class LogPanel(QFrame):
    """Панель журнала с цветными уровнями сообщений."""

    def __init__(self, theme_name: str = "", parent=None, sink=None):
        super().__init__(parent)
        self.setObjectName("log_frame")
        self._theme = theme_name
        # Необязательный приёмник строк: детальный лог в файл.
        self._sink = sink
        self.setMinimumHeight(120)
        self.setMaximumHeight(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("Журнал")
        title.setObjectName("log_title")
        layout.addWidget(title)

        self._text = QTextEdit()
        self._text.setObjectName("log_area")
        self._text.setReadOnly(True)
        layout.addWidget(self._text)

        self.log("Готов к работе. Выберите файл .pbit или .pbix.", "info")

    def set_theme(self, theme_name: str) -> None:
        self._theme = theme_name

    def _colors(self):
        return LOG_COLORS["dark" if is_dark(self._theme) else "light"]

    def log(self, message: str, level: str = "info") -> None:
        """Добавить строку: info / ok / warning / error."""
        color = self._colors().get(level, self._colors()["info"])
        stamp = datetime.now().strftime("%H:%M:%S")
        safe = (str(message).replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace("\n", "<br>"))
        self._text.append(
            f'<span style="color:{color}">[{stamp}] {safe}</span>')
        self._text.verticalScrollBar().setValue(
            self._text.verticalScrollBar().maximum())
        if self._sink is not None:
            self._sink(message, level)
