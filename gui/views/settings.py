"""Страница «Настройки»: тема и все параметры выгрузки документов."""
from __future__ import annotations

from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from gui.themes import THEMES
from gui.views.base import PageHeader
from gui.views.export import MOCKUP_MODES


class SettingsPage(QWidget):
    """Настройки сохраняются в QSettings и применяются сразу, без кнопки."""

    def __init__(self, context, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self._loading = False
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)

        layout.addWidget(PageHeader(
            "Настройки",
            "Все изменения применяются сразу и запоминаются; отдельного "
            "сохранения нет.",
        ))

        appearance = QGroupBox("Оформление")
        appearance_layout = QVBoxLayout(appearance)
        appearance_layout.setSpacing(8)
        theme_row = QHBoxLayout()
        theme_row.setSpacing(8)
        theme_row.addWidget(QLabel("Тема:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES))
        self.theme_combo.currentTextChanged.connect(self.context.set_theme)
        theme_row.addWidget(self.theme_combo, 1)
        appearance_layout.addLayout(theme_row)
        layout.addWidget(appearance)

        output = QGroupBox("Выгрузка")
        output_layout = QVBoxLayout(output)
        output_layout.setSpacing(8)

        dir_row = QHBoxLayout()
        dir_row.setSpacing(8)
        dir_row.addWidget(QLabel("Папка по умолчанию:"))
        self.dir_edit = QLineEdit()
        self.dir_edit.textChanged.connect(self._apply_dir)
        dir_row.addWidget(self.dir_edit, 1)
        browse = QPushButton("Выбрать…")
        browse.setObjectName("secondary")
        browse.clicked.connect(self.browse_dir)
        dir_row.addWidget(browse)
        output_layout.addLayout(dir_row)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        title_row.addWidget(QLabel("Заголовок документа:"))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Пусто — заголовок по имени файла")
        self.title_edit.textChanged.connect(self._apply_title)
        title_row.addWidget(self.title_edit, 1)
        output_layout.addLayout(title_row)

        formats_row = QHBoxLayout()
        formats_row.setSpacing(16)
        formats_row.addWidget(QLabel("Форматы:"))
        self.excel_check = QCheckBox("Excel (.xlsx)")
        self.excel_check.toggled.connect(self._apply_excel)
        self.html_check = QCheckBox("HTML для Confluence")
        self.html_check.toggled.connect(self._apply_html)
        self.markdown_check = QCheckBox("Markdown / JSON (docs as code)")
        self.markdown_check.toggled.connect(self._apply_markdown)
        formats_row.addWidget(self.excel_check)
        formats_row.addWidget(self.html_check)
        formats_row.addWidget(self.markdown_check)
        formats_row.addStretch()
        output_layout.addLayout(formats_row)

        mockup_row = QHBoxLayout()
        mockup_row.setSpacing(8)
        mockup_row.addWidget(QLabel("Макет в HTML:"))
        self.mockup_combo = QComboBox()
        self.mockup_combo.addItems(list(MOCKUP_MODES))
        self.mockup_combo.currentIndexChanged.connect(self._apply_mockup)
        mockup_row.addWidget(self.mockup_combo, 1)
        output_layout.addLayout(mockup_row)

        layout.addWidget(output)

        diagnostics = QGroupBox("Диагностика")
        diagnostics_layout = QVBoxLayout(diagnostics)
        diagnostics_layout.setSpacing(8)
        self.detail_check = QCheckBox(
            "Детальный лог: файлы пакета (Layout и другие) и все действия")
        self.detail_check.toggled.connect(self._apply_detail)
        diagnostics_layout.addWidget(self.detail_check)

        log_dir_row = QHBoxLayout()
        log_dir_row.setSpacing(8)
        log_dir_row.addWidget(QLabel("Папка логов:"))
        self.detail_dir_edit = QLineEdit()
        self.detail_dir_edit.textChanged.connect(self._apply_detail_dir)
        log_dir_row.addWidget(self.detail_dir_edit, 1)
        self.detail_browse = QPushButton("Выбрать…")
        self.detail_browse.setObjectName("secondary")
        self.detail_browse.clicked.connect(self.browse_detail_dir)
        log_dir_row.addWidget(self.detail_browse)
        diagnostics_layout.addLayout(log_dir_row)

        self.detail_hint = QLabel("")
        self.detail_hint.setObjectName("tooltip")
        self.detail_hint.setWordWrap(True)
        diagnostics_layout.addWidget(self.detail_hint)
        layout.addWidget(diagnostics)

        note = QLabel("Настройки хранятся в профиле пользователя и не попадают в репозиторий.")
        note.setObjectName("tooltip")
        layout.addWidget(note)
        layout.addStretch()

    def browse_dir(self) -> None:
        path = QFileDialog.getExistingDirectory(
            self, "Папка по умолчанию", self.dir_edit.text() or self.context.export_dir)
        if path:
            self.dir_edit.setText(path)

    def browse_detail_dir(self) -> None:
        path = QFileDialog.getExistingDirectory(
            self, "Папка детального лога",
            self.detail_dir_edit.text() or self.context.detail_dir)
        if path:
            self.detail_dir_edit.setText(path)

    # ------------------------------------------------------------------ #
    #  Немедленное применение
    # ------------------------------------------------------------------ #

    def _applied(self) -> None:
        self.context.status("Настройки применены")

    def _apply_dir(self, value: str) -> None:
        if self._loading:
            return
        self.context.set_export_dir(value.strip())

    def _apply_title(self, value: str) -> None:
        if self._loading:
            return
        self.context.set_title(value.strip())

    def _apply_excel(self, checked: bool) -> None:
        if self._loading:
            return
        self.context.set_export_excel(checked)
        self._applied()

    def _apply_html(self, checked: bool) -> None:
        if self._loading:
            return
        self.context.set_export_html(checked)
        self._applied()

    def _apply_markdown(self, checked: bool) -> None:
        if self._loading:
            return
        self.context.set_export_markdown(checked)
        self._applied()

    def _apply_mockup(self, _index: int) -> None:
        if self._loading:
            return
        self.context.set_mockup_mode(
            MOCKUP_MODES.get(self.mockup_combo.currentText(), "both"))
        self._applied()

    def _apply_detail(self, checked: bool) -> None:
        if self._loading:
            return
        self.context.set_detail_log(checked)
        self._update_detail_state()
        self._applied()

    def _apply_detail_dir(self, value: str) -> None:
        if self._loading:
            return
        self.context.set_detail_dir(value.strip())
        self._update_detail_hint()

    def _update_detail_state(self) -> None:
        """Папка логов доступна только при включённом логе."""
        enabled = self.context.detail_log
        self.detail_dir_edit.setEnabled(enabled)
        self.detail_browse.setEnabled(enabled)
        self._update_detail_hint()

    def _update_detail_hint(self) -> None:
        """Куда пишется лог и что в нём будет."""
        path = self.detail_dir_edit.text().strip() or self.context.detail_dir
        if self.context.detail_log:
            self.detail_hint.setText(
                f"Пишется в «{path}»: package/ — части .pbit, "
                "actions.log — действия и ошибки.")
        else:
            self.detail_hint.setText(
                "Включите лог, чтобы выбрать папку сохранения.")

    def refresh(self) -> None:
        self._loading = True
        try:
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentText(self.context.theme)
            self.theme_combo.blockSignals(False)
            self.dir_edit.setText(self.context.export_dir)
            self.title_edit.setText(self.context.title)
            self.excel_check.setChecked(self.context.export_excel)
            self.html_check.setChecked(self.context.export_html)
            self.markdown_check.setChecked(self.context.export_markdown)
            self.detail_check.setChecked(self.context.detail_log)
            self.detail_dir_edit.setText(self.context.detail_dir)
            self._update_detail_state()
            mode = self.context.mockup_mode
            for title, value in MOCKUP_MODES.items():
                if value == mode:
                    self.mockup_combo.setCurrentText(title)
                    break
        finally:
            self._loading = False
