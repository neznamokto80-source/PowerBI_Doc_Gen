"""Единое окно PowerBI DocGen.

Слева — рельс разделов: сверху «Документировать» и «Сравнение», внизу —
«Настройки» и «Справка». Внизу окна — общий журнал, в статус-баре — текущее
состояние.
"""
from __future__ import annotations

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from core.detail_log import ActionLog
from gui.context import AppContext
from gui.log_panel import LogPanel
from gui.version import APP_VERSION, app_title
from gui.views.diff import DiffPage
from gui.views.help import HelpPage
from gui.views.settings import SettingsPage
from gui.views.work import WorkPage


class ShellWindow(QMainWindow):
    """Главное окно приложения."""

    SECTIONS = [
        ("work", "Документировать"),
        ("diff", "Сравнение"),
        ("settings", "Настройки"),
        ("help", "Справка"),
    ]

    # Верхний блок рельса — работа с отчётом; нижний, после разделителя —
    # «Настройки» и «Справка», как в BO_API.
    TOP_SECTIONS = ("work", "diff")
    BOTTOM_SECTIONS = ("settings", "help")

    def __init__(self, context: AppContext | None = None, parent=None):
        super().__init__(parent)
        self.context = context or AppContext(parent=self)
        self.setWindowTitle(app_title())
        self.setMinimumSize(1180, 740)
        self.resize(1320, 860)

        self._build_pages()
        self._build_ui()
        self._apply_theme(self.context.theme)
        self.context.themeChanged.connect(self._apply_theme)
        self.context.statusMessage.connect(self._show_status)
        self._show_page("work")

    # ------------------------------------------------------------------ #
    #  Страницы
    # ------------------------------------------------------------------ #

    def _build_pages(self) -> None:
        self.pages = {
            "work": WorkPage(self.context, self.log_panel_log),
            "diff": DiffPage(self.context, self.log_panel_log),
            "settings": SettingsPage(self.context, self.log_panel_log),
            "help": HelpPage(self.context, self.log_panel_log),
        }
        self.context.resultChanged.connect(self.pages["work"].refresh)

    def _build_ui(self) -> None:
        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._build_sidebar())

        right = QWidget()
        right.setObjectName("content_area")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.stack = QStackedWidget()
        for key, _label in self.SECTIONS:
            self.stack.addWidget(self.pages[key])
        right_layout.addWidget(self.stack, 1)

        self.log_panel = LogPanel(self.context.theme,
                                  sink=self._write_detail_log)
        right_layout.addWidget(self.log_panel)
        layout.addWidget(right, 1)

        self.setCentralWidget(central)
        self.setStatusBar(QStatusBar())
        self._show_status("Готов к работе")

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(8, 0, 8, 8)
        layout.setSpacing(2)

        title = QLabel("PowerBI DocGen")
        title.setObjectName("sidebar_title")
        layout.addWidget(title)

        version = QLabel(f"версия {APP_VERSION}")
        version.setObjectName("sidebar_version")
        layout.addWidget(version)

        separator = QFrame()
        separator.setObjectName("sidebar_separator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons = {}
        labels = dict(self.SECTIONS)
        index = 0
        for key in self.TOP_SECTIONS:
            index = self._add_nav_button(layout, labels.get(key, key), key, index)

        layout.addStretch()

        separator = QFrame()
        separator.setObjectName("sidebar_separator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        for key in self.BOTTOM_SECTIONS:
            index = self._add_nav_button(layout, labels.get(key, key), key, index)
        return sidebar

    def _add_nav_button(self, layout: QVBoxLayout, label: str, key: str,
                        index: int) -> int:
        """Добавить кнопку раздела в рельс; вернуть следующий номер группы."""
        button = QPushButton(label)
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(lambda _checked, name=key: self._show_page(name))
        self._group.addButton(button, index)
        self._buttons[key] = button
        layout.addWidget(button)
        return index + 1

    # ------------------------------------------------------------------ #
    #  Поведение
    # ------------------------------------------------------------------ #

    def _show_page(self, key: str) -> None:
        page = self.pages.get(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)
        button = self._buttons.get(key)
        if button is not None and not button.isChecked():
            button.setChecked(True)
        refresh = getattr(page, "refresh", None)
        if callable(refresh):
            refresh()

    def _apply_theme(self, name: str) -> None:
        self.setStyleSheet(self.context.stylesheet)
        if getattr(self, "log_panel", None) is not None:
            self.log_panel.set_theme(name)
        help_page = self.pages.get("help")
        if help_page is not None:
            help_page.apply_theme(name)

    def _show_status(self, message: str) -> None:
        if self.statusBar() is not None:
            self.statusBar().showMessage(message)

    def log_panel_log(self, message: str, level: str = "info") -> None:
        """Запись в журнал (передаётся страницам как callable)."""
        panel = getattr(self, "log_panel", None)
        if panel is not None:
            panel.log(message, level)
        else:
            self._write_detail_log(message, level)

    def _write_detail_log(self, message: str, level: str = "info") -> None:
        """Дубль строки журнала в детальный лог, если он включён."""
        if self.context.detail_log:
            ActionLog(self.context.detail_dir).write(message, level)
