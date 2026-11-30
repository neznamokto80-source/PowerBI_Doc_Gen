"""Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух файлов .pbit/.pbix и запуск сравнения, ниже — вкладки
разделов «Что изменилось». Сравнение выполняется в фоне, результат можно
выгрузить отдельным HTML-фрагментом.
"""
from __future__ import annotations

import os

from PyQt5.QtWidgets import (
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

from core.diff import default_diff_name, export_diff_html
from gui.views.base import EmptyState, PageHeader, fill_table
from gui.worker import CompareWorker

FILE_FILTER = ("Файлы Power BI (*.pbit *.pbix);;Шаблоны (*.pbit);;"
               "Модели (*.pbix)")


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
            "Выберите две версии отчёта — приложение покажет, что добавлено, "
            "удалено и изменено, и выгрузит это отдельным HTML-фрагментом.",
        ))

        self.old_edit = self._file_row(layout, "Было:")
        self.new_edit = self._file_row(layout, "Стало:")

        self.compare_button = QPushButton("⇄ Сравнить")
        self.compare_button.setObjectName("primary")
        self.compare_button.setMinimumHeight(34)
        self.compare_button.clicked.connect(self.run_compare)

        self.export_button = QPushButton("Выгрузить HTML…")
        self.export_button.setObjectName("secondary")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self.export_result)

        self.summary = QLabel("Сравнение не запускалось.")
        self.summary.setObjectName("subtitle")
        self.summary.setWordWrap(True)

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(self.summary, 1)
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
             "Результат выгружается отдельным HTML для Confluence."],
        )

        self.stack_host = QVBoxLayout()
        self.stack_host.setContentsMargins(0, 0, 0, 0)
        self.stack_host.addWidget(self.empty)
        self.stack_host.addWidget(self.tabs, 1)
        layout.addLayout(self.stack_host, 1)

    def _file_row(self, layout: QVBoxLayout, label: str) -> QLineEdit:
        edit = QLineEdit()
        edit.setPlaceholderText("Путь к файлу .pbit или .pbix")
        browse = QPushButton("Выбрать…")
        browse.setObjectName("secondary")
        browse.clicked.connect(lambda: self._browse(edit))
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(QLabel(label))
        row.addWidget(edit, 1)
        row.addWidget(browse)
        layout.addLayout(row)
        return edit

    # ------------------------------------------------------------------ #
    #  Действия
    # ------------------------------------------------------------------ #

    def _browse(self, edit: QLineEdit) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите файл Power BI", self.context.last_dir, FILE_FILTER)
        if not path:
            return
        edit.setText(path)
        self.context.set_last_dir(os.path.dirname(path))

    def run_compare(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        old_path = self.old_edit.text().strip()
        new_path = self.new_edit.text().strip()
        if not old_path or not new_path:
            QMessageBox.information(self, "Нужны два файла",
                                    "Укажите обе версии отчёта: «Было» и «Стало».")
            return

        self.compare_button.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.summary.setText("Сравнение…")

        self._worker = CompareWorker(old_path, new_path, self)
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

    def export_result(self) -> None:
        if self._diff is None:
            return
        suggested = os.path.join(self.context.export_dir,
                                 default_diff_name(self._diff))
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить сравнение", suggested, "HTML-фрагмент (*.html)")
        if not path:
            return
        export_diff_html(self._diff, path)
        self.log(f"Сравнение записано: {path}", "info")
        self.context.status("Сравнение выгружено в HTML")

    def refresh(self) -> None:
        """Ничего не пересчитывает: сравнение запускается вручную."""
