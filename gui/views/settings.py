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
    """Настройки сохраняются в QSettings и применяются сразу."""

    def __init__(self, context, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)

        layout.addWidget(PageHeader(
            "Настройки",
            "Тема применяется сразу; настройки выгрузки используются окном "
            "«Выгрузка документации».",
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
        title_row.addWidget(self.title_edit, 1)
        output_layout.addLayout(title_row)

        formats_row = QHBoxLayout()
        formats_row.setSpacing(16)
        formats_row.addWidget(QLabel("Форматы:"))
        self.excel_check = QCheckBox("Excel (.xlsx)")
        self.html_check = QCheckBox("HTML для Confluence")
        formats_row.addWidget(self.excel_check)
        formats_row.addWidget(self.html_check)
        formats_row.addStretch()
        output_layout.addLayout(formats_row)

        mockup_row = QHBoxLayout()
        mockup_row.setSpacing(8)
        mockup_row.addWidget(QLabel("Макет в HTML:"))
        self.mockup_combo = QComboBox()
        self.mockup_combo.addItems(list(MOCKUP_MODES))
        mockup_row.addWidget(self.mockup_combo, 1)
        output_layout.addLayout(mockup_row)

        focus_row = QHBoxLayout()
        focus_row.setSpacing(8)
        focus_row.addWidget(QLabel("Фокус lineage:"))
        self.focus_combo = QComboBox()
        focus_row.addWidget(self.focus_combo, 1)
        output_layout.addLayout(focus_row)

        layout.addWidget(output)

        save = QPushButton("Сохранить настройки")
        save.setObjectName("primary")
        save.clicked.connect(self.save)
        row = QHBoxLayout()
        row.addWidget(save)
        row.addStretch()
        layout.addLayout(row)

        note = QLabel("Настройки хранятся в профиле пользователя и не попадают в репозиторий.")
        note.setObjectName("tooltip")
        layout.addWidget(note)
        layout.addStretch()

    def browse_dir(self) -> None:
        path = QFileDialog.getExistingDirectory(
            self, "Папка по умолчанию", self.dir_edit.text() or self.context.export_dir)
        if path:
            self.dir_edit.setText(path)

    def save(self) -> None:
        self.context.set_export_dir(self.dir_edit.text().strip())
        self.context.set_title(self.title_edit.text().strip())
        self.context.set_export_excel(self.excel_check.isChecked())
        self.context.set_export_html(self.html_check.isChecked())
        self.context.set_mockup_mode(
            MOCKUP_MODES.get(self.mockup_combo.currentText(), "both"))
        self.context.set_export_focus(str(self.focus_combo.currentData() or ""))
        self.context.status("Настройки сохранены")
        self.log("Настройки сохранены", "ok")

    def refresh(self) -> None:
        self.theme_combo.blockSignals(True)
        self.theme_combo.setCurrentText(self.context.theme)
        self.theme_combo.blockSignals(False)
        self.dir_edit.setText(self.context.export_dir)
        self.title_edit.setText(self.context.title)
        self.excel_check.setChecked(self.context.export_excel)
        self.html_check.setChecked(self.context.export_html)
        mode = self.context.mockup_mode
        for title, value in MOCKUP_MODES.items():
            if value == mode:
                self.mockup_combo.setCurrentText(title)
                break

        self.focus_combo.clear()
        self.focus_combo.addItem("Без фокуса (весь граф)", "")
        result = self.context.result
        if result is not None and result.lineage is not None:
            for node_id, node_type, name in result.lineage.focus_options():
                self.focus_combo.addItem(f"{node_id} · {node_type} · {name}", node_id)
        saved = self.context.export_focus
        index = self.focus_combo.findData(saved)
        if index >= 0:
            self.focus_combo.setCurrentIndex(index)
