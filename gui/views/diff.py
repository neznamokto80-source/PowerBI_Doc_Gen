"""Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух источников (`.pbit`/`.pbix`, HTML или JSON-снапшот) и
запуск сравнения, ниже — вкладки «Что изменилось» и полная документация
версии «стало» — та же, что в разделе «Документировать».
"""
from __future__ import annotations

import os

from PyQt5.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.schema import AnalysisResult
from core.snapshot import default_snapshot_name, save_snapshot
from gui.views.base import (PATH_LABEL_WIDTH, EmptyState, PageHeader,
                            apply_path_width, fill_table)
from gui.views.docs import DocsPanel
from gui.views.export import ExportDialog
from gui.worker import CompareWorker

FILE_FILTER = ("Файлы Power BI, HTML и снапшоты "
               "(*.pbit *.pbix *.html *.htm *.json);;"
               "Шаблоны (*.pbit);;Модели (*.pbix);;"
               "HTML-выгрузки (*.html *.htm);;Снапшоты (*.json)")


class DiffPage(QWidget):
    """Сравнение двух версий отчёта и выгрузка «Что изменилось»."""

    def __init__(self, context, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self._worker = None
        self._diff = None
        self._build_ui()

    # ------------------------------------------------------------------ #
    #  Интерфейс
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)

        layout.addWidget(PageHeader(
            "Сравнение версий",
            "Выберите две версии отчёта (.pbit/.pbix) или HTML-выгрузки — "
            "HTML можно указать и в «Было», и в «Стало», в том числе в паре "
            "с файлом Power BI.",
        ))

        self.current_check = QCheckBox("«Было» — разбор из «Документировать»")
        self.current_check.toggled.connect(self._use_current)
        self.old_edit = self._file_row(layout, "Было:",
                                       trailing=self.current_check)
        self.new_edit = self._file_row(layout, "Стало:")

        self.compare_button = QPushButton("⇄ Сравнить")
        self.compare_button.setObjectName("primary")
        self.compare_button.setMinimumHeight(34)
        self.compare_button.clicked.connect(self.run_compare)

        self.export_button = QPushButton("Выгрузка →")
        self.export_button.setObjectName("secondary")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self.export_result)

        self.snapshot_button = QPushButton("Снапшот JSON…")
        self.snapshot_button.setObjectName("secondary")
        self.snapshot_button.clicked.connect(self.save_current_snapshot)

        self.summary = QLabel("Сравнение не запускалось.")
        self.summary.setObjectName("subtitle")
        self.summary.setWordWrap(True)

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(self.summary, 1)
        controls.addWidget(self.snapshot_button)
        controls.addWidget(self.export_button)
        controls.addWidget(self.compare_button)
        layout.addLayout(controls)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.tabs = QTabWidget()
        self.tabs.setVisible(False)

        self.empty = EmptyState(
            "Пока нечего сравнивать",
            "Укажите старую и новую версию отчёта и нажмите «Сравнить».",
            ["Сопоставление по именам таблиц, столбцов, мер и листов.",
             "Для изменённых объектов — по строке на каждое поле.",
             "«Было» можно взять из уже разобранного отчёта — без повторного разбора.",
             "HTML-выгрузка и JSON-снапшот годятся и как «Было», и как «Стало».",
             "Выгрузка: HTML и Excel с полной документацией «стало»."],
        )

        self.stack_host = QVBoxLayout()
        self.stack_host.setContentsMargins(0, 0, 0, 0)
        self.stack_host.addWidget(self.empty)
        self.stack_host.addWidget(self.tabs, 1)
        layout.addLayout(self.stack_host, 1)

    def _file_row(self, layout: QVBoxLayout, label: str,
                  trailing: QWidget | None = None) -> QLineEdit:
        edit = QLineEdit()
        edit.setPlaceholderText("Путь к файлу .pbit, .pbix, .html или .json")
        browse = QPushButton("Выбрать…")
        browse.setObjectName("secondary")
        browse.clicked.connect(lambda: self._browse(edit))
        caption = QLabel(label)
        caption.setFixedWidth(PATH_LABEL_WIDTH)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(caption)
        row.addWidget(edit)
        row.addWidget(browse)
        if trailing is not None:
            row.addWidget(trailing)
        row.addStretch(1)
        layout.addLayout(row)
        return edit

    # ------------------------------------------------------------------ #
    #  Действия
    # ------------------------------------------------------------------ #

    def resizeEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        """Поля путей — по четверти ширины окна."""
        super().resizeEvent(event)
        if hasattr(self, "old_edit"):
            apply_path_width(self, self.old_edit, self.new_edit)

    def _browse(self, edit: QLineEdit) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите файл Power BI или HTML", self.context.last_dir,
            FILE_FILTER)
        if not path:
            return
        edit.setText(path)
        self.context.set_last_dir(os.path.dirname(path))

    def _use_current(self, checked: bool) -> None:
        """Взять за «Было» уже разобранный отчёт из «Документировать»."""
        result = self.context.result
        if checked and result is None:
            self.current_check.blockSignals(True)
            self.current_check.setChecked(False)
            self.current_check.blockSignals(False)
            self.old_edit.setEnabled(True)
            QMessageBox.information(
                self, "Нет разобранного отчёта",
                "Сначала разберите файл в разделе «Документировать».")
            return
        self.old_edit.setEnabled(not checked)
        if checked:
            self.old_edit.setText(result.source_path)

    def run_compare(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        old = (self.context.result if self.current_check.isChecked()
               else self.old_edit.text().strip())
        new_path = self.new_edit.text().strip()
        if old is None or not new_path:
            QMessageBox.information(
                self, "Нужны две версии",
                "Укажите версию «Стало» и выберите, что брать за «Было».")
            return

        self.compare_button.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.summary.setText("Сравнение…")

        self._worker = CompareWorker(old, new_path, self)
        self._worker.progress.connect(self._on_progress)
        self._worker.failed.connect(self._on_failed)
        self._worker.finishedOk.connect(self._on_done)
        self._worker.start()

    def _on_progress(self, message: str) -> None:
        self.summary.setText(message)
        self.context.status(message)

    def _on_failed(self, message: str) -> None:
        self._reset_progress()
        self.summary.setText("Сравнение не выполнено.")
        self.log(f"Сравнение: {message}", "error")
        QMessageBox.warning(self, "Сравнение не выполнено", message)

    def _on_done(self, diff) -> None:
        self._reset_progress()
        self._diff = diff
        self.tabs.clear()
        for section in diff.sections:
            table = QTableWidget()
            fill_table(table, section)
            self.tabs.addTab(table, section.name)
        if diff.new is not None:
            self.docs_panel = DocsPanel(self.context, self.log, self,
                                        result=diff.new)
            self.tabs.addTab(self.docs_panel, "Документация «стало»")
        self.tabs.setVisible(True)
        self.empty.setVisible(False)
        self.export_button.setEnabled(True)
        self.summary.setText(diff.summary_line())
        self.log(f"Сравнение готово: {diff.summary_line()}", "info")
        self.context.status("Сравнение готово")

    def _reset_progress(self) -> None:
        self.progress.setVisible(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.compare_button.setEnabled(True)

    def save_current_snapshot(self) -> None:
        """Сохранить снапшот разобранного отчёта — его можно сравнивать позже."""
        result = self.context.result
        if not isinstance(result, AnalysisResult):
            QMessageBox.information(
                self, "Нет разобранного отчёта",
                "Сначала разберите файл в разделе «Документировать».")
            return
        default = os.path.join(self.context.last_dir,
                               default_snapshot_name(result))
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить снапшот", default, "Снапшоты (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            save_snapshot(result, path)
        except OSError as error:
            QMessageBox.critical(self, "Не удалось записать снапшот", str(error))
            return
        self.context.set_last_dir(os.path.dirname(path))
        self.log(f"Снапшот: {path}", "ok")
        self.context.status("Снапшот сохранён")
        QMessageBox.information(
            self, "Снапшот сохранён",
            "Файл можно положить в репозиторий и указать в «Было» или "
            "«Стало» — сравнение пройдёт без повторного разбора .pbit.")

    def export_result(self) -> None:
        """То же окно выгрузки, что и у документации, — с полной версией «стало»."""
        if self._diff is None:
            return
        ExportDialog(self.context, self.log, parent=self,
                     diff=self._diff).exec_()

    def refresh(self) -> None:
        """Подхватить новый разбор в режиме «Было — из Документировать»."""
        if not self.current_check.isChecked():
            return
        result = self.context.result
        if result is None:
            self.current_check.setChecked(False)
        else:
            self.old_edit.setText(result.source_path)
