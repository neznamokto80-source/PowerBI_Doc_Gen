"""Окно «Выгрузка»: сводка настроек и запуск записи документов.

Параметры выгрузки (папка, форматы, макет, фокус lineage, заголовок) задаются
в разделе «Настройки»; окно только показывает их и формирует файлы.
"""
from __future__ import annotations

import os
from typing import List

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from core.export_excel import default_excel_name, export_excel
from core.export_html import default_html_name, export_html

MOCKUP_MODES = {
    "Оба макета (структура и расположение)": "both",
    "Только структура": "grid",
    "Только расположение": "positional",
    "Без макета": "none",
}


class ExportDialog(QDialog):
    """Модальное окно выгрузки: показывает настройки и пишет файлы."""

    def __init__(self, context, log, on_settings=None, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self.on_settings = on_settings
        self._last_files: List[str] = []
        self.setWindowTitle("Выгрузка документации")
        self.setModal(True)
        self.setMinimumSize(640, 420)
        self.resize(780, 500)
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------ #
    #  Интерфейс
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        hint = QLabel(
            "Параметры выгрузки задаются в разделе «Настройки». Здесь — "
            "проверка выбранного и запуск записи.")
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.settings_label = QLabel("")
        self.settings_label.setWordWrap(True)
        layout.addWidget(self.settings_label)

        settings_button = QPushButton("Изменить настройки…")
        settings_button.setObjectName("secondary")
        settings_button.clicked.connect(self.open_settings)
        settings_row = QHBoxLayout()
        settings_row.addWidget(settings_button)
        settings_row.addStretch()
        layout.addLayout(settings_row)

        self.run_button = QPushButton("Сформировать документы")
        self.run_button.setObjectName("primary")
        self.run_button.setMinimumHeight(40)
        self.run_button.clicked.connect(self.export_documents)
        layout.addWidget(self.run_button)

        self.result_label = QLabel("Файлы ещё не формировались.")
        self.result_label.setObjectName("subtitle")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.open_folder_button = QPushButton("Открыть папку")
        self.open_folder_button.setObjectName("secondary")
        self.open_folder_button.clicked.connect(self.open_folder)
        self.open_excel_button = QPushButton("Открыть Excel")
        self.open_excel_button.setObjectName("secondary")
        self.open_excel_button.clicked.connect(lambda: self.open_file(".xlsx"))
        self.open_html_button = QPushButton("Открыть HTML")
        self.open_html_button.setObjectName("secondary")
        self.open_html_button.clicked.connect(lambda: self.open_file(".html"))
        for button in (self.open_folder_button, self.open_excel_button,
                       self.open_html_button):
            button.setEnabled(False)
            actions.addWidget(button)
        actions.addStretch()
        layout.addLayout(actions)
        layout.addStretch()

        close_button = QPushButton("Закрыть")
        close_button.setObjectName("secondary")
        close_button.clicked.connect(self.reject)
        close_row = QHBoxLayout()
        close_row.addStretch()
        close_row.addWidget(close_button)
        layout.addLayout(close_row)

    def _summary(self) -> str:
        formats = []
        if self.context.export_excel:
            formats.append("Excel (.xlsx)")
        if self.context.export_html:
            formats.append("HTML для Confluence")
        mode = self.context.mockup_mode
        mockup = "без макета"
        for title, value in MOCKUP_MODES.items():
            if value == mode:
                mockup = title.casefold()
                break
        focus = self.context.export_focus or "весь граф"
        title = self.context.title or "по имени файла"
        return (
            f"<b>Папка:</b> {self.context.export_dir}<br>"
            f"<b>Форматы:</b> {', '.join(formats) if formats else 'не выбран ни один'}<br>"
            f"<b>Макет в HTML:</b> {mockup}<br>"
            f"<b>Фокус lineage:</b> {focus}<br>"
            f"<b>Заголовок:</b> {title}"
        )

    # ------------------------------------------------------------------ #
    #  Действия
    # ------------------------------------------------------------------ #

    def open_settings(self) -> None:
        self.accept()
        if self.on_settings is not None:
            self.on_settings()

    def export_documents(self) -> None:
        result = self.context.result
        if result is None:
            QMessageBox.information(self, "Нет данных",
                                    "Сначала разберите файл Power BI.")
            return
        excel = self.context.export_excel
        html_export = self.context.export_html
        if not excel and not html_export:
            QMessageBox.information(self, "Форматы не выбраны",
                                    "Отметьте Excel и (или) HTML в разделе «Настройки».")
            return

        out_dir = self.context.export_dir
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError as error:
            QMessageBox.critical(self, "Папка недоступна", str(error))
            return

        mode = self.context.mockup_mode
        focus = self.context.export_focus
        graph = result.lineage
        if focus and graph is not None and graph.find_id(focus) is None:
            focus = ""
        title = self.context.title

        files: List[str] = []
        try:
            if excel:
                path = os.path.join(out_dir, default_excel_name(result))
                export_excel(result, path, focus=focus, mockup=mode != "none")
                files.append(path)
                self.log(f"Excel: {path}", "ok")
            if html_export:
                path = os.path.join(out_dir, default_html_name(result))
                export_html(result, path, focus=focus, mockup=mode, title=title)
                files.append(path)
                self.log(f"HTML: {path}", "ok")
        except OSError as error:
            self.log(f"Ошибка записи: {error}", "error")
            QMessageBox.critical(self, "Не удалось записать файл", str(error))
            return

        self._last_files = files
        self.result_label.setText("Готово:\n" + "\n".join(files))
        self.open_folder_button.setEnabled(True)
        self.open_excel_button.setEnabled(any(path.endswith(".xlsx") for path in files))
        self.open_html_button.setEnabled(any(path.endswith(".html") for path in files))
        self.context.status(f"Документы сформированы: {len(files)}")
        QMessageBox.information(self, "Готово",
                                "Сформированы файлы:\n" + "\n".join(files))

    def open_folder(self) -> None:
        folder = self.context.export_dir
        if folder:
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    def open_file(self, extension: str) -> None:
        for path in self._last_files:
            if path.endswith(extension) and os.path.isfile(path):
                QDesktopServices.openUrl(QUrl.fromLocalFile(path))
                return

    # ------------------------------------------------------------------ #
    #  Обновление
    # ------------------------------------------------------------------ #

    def refresh(self) -> None:
        result = self.context.result
        self.settings_label.setText(self._summary())
        self.run_button.setEnabled(result is not None
                                   and (self.context.export_excel or self.context.export_html))
        if result is None:
            self.result_label.setText("Файлы ещё не формировались: сначала разберите файл.")
            return
        self.result_label.setText(
            f"Готов к выгрузке: {result.file_name} · {result.generated_at}")
