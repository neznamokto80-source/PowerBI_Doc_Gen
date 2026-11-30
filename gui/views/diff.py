"""Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух источников (`.pbit`/`.pbix` или HTML-выгрузки) и запуск
сравнения, ниже — вкладки разделов «Что изменилось». Результат выгружается
в HTML и (или) Excel вместе с полной документацией версии «стало».
"""
from __future__ import annotations

import os

from PyQt5.QtWidgets import (
    QCheckBox,
    QDialog,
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

from core.diff import (default_diff_excel_name, default_diff_name,
                       export_diff_html)
from core.document import build_document
from core.export_excel import export_diff_excel
from gui.views.base import (PATH_MAX_WIDTH, EmptyState, PageHeader, fill_table,
                            offer_open)
from gui.worker import CompareWorker

FILE_FILTER = ("Файлы Power BI и HTML (*.pbit *.pbix *.html *.htm);;"
               "Шаблоны (*.pbit);;Модели (*.pbix);;"
               "HTML-выгрузки (*.html *.htm)")


class DiffExportDialog(QDialog):
    """Окно выгрузки сравнения: форматы, полная документация «стало»."""

    def __init__(self, context, diff, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.diff = diff
        self.log = log
        self.setWindowTitle("Выгрузка сравнения")
        self.setModal(True)
        self.setMinimumWidth(640)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        hint = QLabel(
            "Выгрузка содержит разделы «Что изменилось» и полную документацию "
            "версии «стало»: модель, отчёт и макеты листов.")
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.html_check = QCheckBox("HTML для Confluence")
        self.html_check.setChecked(self.context.export_html)
        self.excel_check = QCheckBox("Excel (.xlsx)")
        self.excel_check.setChecked(self.context.export_excel)
        formats = QHBoxLayout()
        formats.setSpacing(16)
        formats.addWidget(QLabel("Форматы:"))
        formats.addWidget(self.html_check)
        formats.addWidget(self.excel_check)
        formats.addStretch()
        layout.addLayout(formats)

        self.summary = QLabel(self._summary())
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)

        self.run_button = QPushButton("Сформировать файлы")
        self.run_button.setObjectName("primary")
        self.run_button.setMinimumHeight(40)
        self.run_button.clicked.connect(self.export_result)
        layout.addWidget(self.run_button)

        self.result_label = QLabel("Файлы ещё не формировались.")
        self.result_label.setObjectName("subtitle")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        close_button = QPushButton("Закрыть")
        close_button.setObjectName("secondary")
        close_button.clicked.connect(self.reject)
        close_row = QHBoxLayout()
        close_row.addStretch()
        close_row.addWidget(close_button)
        layout.addLayout(close_row)

    def _summary(self) -> str:
        line = self.diff.summary_line()
        folder = self.context.export_dir
        sections = (f" · разделов документации «стало»: "
                    f"{len(build_document(self.diff.new))}"
                    if self.diff.new is not None else "")
        return f"<b>Изменения:</b> {line}{sections}<br><b>Папка:</b> {folder}"

    def export_result(self) -> None:
        html_export = self.html_check.isChecked()
        excel = self.excel_check.isChecked()
        if not html_export and not excel:
            QMessageBox.information(self, "Форматы не выбраны",
                                    "Отметьте HTML и (или) Excel.")
            return
        out_dir = self.context.export_dir
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError as error:
            QMessageBox.critical(self, "Папка недоступна", str(error))
            return

        mode = self.context.mockup_mode
        files = []
        problems: list = []
        try:
            if html_export:
                path = os.path.join(out_dir, default_diff_name(self.diff))
                export_diff_html(self.diff, path, mockup=mode,
                                 problems=problems)
                files.append(path)
                self.log(f"Сравнение (HTML): {path}", "ok")
            if excel:
                path = os.path.join(out_dir,
                                    default_diff_excel_name(self.diff))
                export_diff_excel(self.diff, path, mockup=mode != "none",
                                  problems=problems)
                files.append(path)
                self.log(f"Сравнение (Excel): {path}", "ok")
        except OSError as error:
            self.log(f"Ошибка записи: {error}", "error")
            QMessageBox.critical(self, "Не удалось записать файл", str(error))
            return

        self.result_label.setText("Готово:\n" + "\n".join(files))
        if problems:
            self.result_label.setText(
                self.result_label.text()
                + f"\n\nПроверка ссылок: проблем — {len(problems)}.")
            for problem in problems:
                self.log(f"Проверка ссылок: {problem}", "warning")
            QMessageBox.warning(
                self, "Проверка ссылок",
                "В документе есть проблемы со ссылками:\n\n"
                + "\n".join(f"• {item}" for item in problems[:10])
                + "\n\nФайлы записаны, но переходы стоит проверить.")
        self.context.status(f"Сравнение выгружено: {len(files)}")
        offer_open(self, files)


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
             "«Было» можно взять из уже разобранного отчёта — без повторного разбора.",
             "HTML-выгрузка годится и как «Было», и как «Стало» — даже в паре с .pbit.",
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
        edit.setPlaceholderText("Путь к файлу .pbit, .pbix или .html")
        edit.setMaximumWidth(PATH_MAX_WIDTH)
        browse = QPushButton("Выбрать…")
        browse.setObjectName("secondary")
        browse.clicked.connect(lambda: self._browse(edit))
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(QLabel(label))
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
        DiffExportDialog(self.context, self._diff, self.log, parent=self).exec_()

    def refresh(self) -> None:
        """Подхватить новый разбор в режиме «Было — из Документировать»."""
        if not self.current_check.isChecked():
            return
        result = self.context.result
        if result is None:
            self.current_check.setChecked(False)
        else:
            self.old_edit.setText(result.source_path)
