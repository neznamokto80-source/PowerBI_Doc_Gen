"""Панель выбора и разбора файла — верхняя часть раздела «Документировать»."""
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
    QVBoxLayout,
    QWidget,
)

from gui.views.base import apply_path_width
from gui.worker import AnalyzeWorker


class FilePanel(QWidget):
    """Выбор файла .pbit/.pbix, разбор в фоне и краткая сводка."""

    def __init__(self, context, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self._worker = None
        self.on_export = None
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------ #
    #  Интерфейс
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Путь к файлу .pbit или .pbix")
        self.path_edit.returnPressed.connect(self.run_analysis)

        browse = QPushButton("Выбрать файл…")
        browse.setObjectName("secondary")
        browse.clicked.connect(self.browse)

        self.run_button = QPushButton("▶ Анализировать")
        self.run_button.setObjectName("primary")
        self.run_button.setMinimumHeight(34)
        self.run_button.clicked.connect(self.run_analysis)

        self.export_button = QPushButton("Выгрузка →")
        self.export_button.setObjectName("secondary")
        self.export_button.setToolTip("Перейти к формированию Excel и HTML")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self._request_export)

        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(QLabel("Файл:"))
        row.addWidget(self.path_edit)
        row.addWidget(browse)
        row.addWidget(self.run_button)
        row.addWidget(self.export_button)
        row.addStretch(1)
        layout.addLayout(row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.summary = QLabel("Файл не выбран.")
        self.summary.setObjectName("subtitle")
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)

        self.warnings = QLabel("")
        self.warnings.setObjectName("tooltip")
        self.warnings.setWordWrap(True)
        self.warnings.setVisible(False)
        layout.addWidget(self.warnings)

    def resizeEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        """Поле пути — четверть ширины окна, в том числе после растягивания."""
        super().resizeEvent(event)
        if hasattr(self, "path_edit"):
            apply_path_width(self, self.path_edit)

    # ------------------------------------------------------------------ #
    #  Действия
    # ------------------------------------------------------------------ #

    def browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите файл Power BI", self.context.last_dir,
            "Файлы Power BI (*.pbit *.pbix);;Шаблоны (*.pbit);;Модели (*.pbix)")
        if not path:
            return
        self.path_edit.setText(path)
        self.context.set_last_dir(os.path.dirname(path))

    def run_analysis(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        path = self.path_edit.text().strip()
        if not path:
            QMessageBox.information(self, "Файл не выбран",
                                    "Укажите путь к файлу .pbit или .pbix.")
            return
        if not os.path.isfile(path):
            QMessageBox.warning(self, "Файл не найден",
                                f"По пути «{path}» файла нет.")
            return

        self.log(f"Старт анализа: {os.path.basename(path)}", "info")
        self.run_button.setEnabled(False)
        self.run_button.setText("Анализ…")
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.warnings.setVisible(False)

        self._worker = AnalyzeWorker(
            path, parent=self,
            detail_dir=(self.context.detail_dir
                        if self.context.detail_log else ""))
        self._worker.progress.connect(lambda text: self.log(text, "info"))
        self._worker.finishedOk.connect(lambda result: self._on_finished(path, result))
        self._worker.failed.connect(self._on_failed)
        self._worker.finished.connect(self._on_thread_finished)
        self._worker.start()

    def _on_thread_finished(self) -> None:
        self.run_button.setEnabled(True)
        self.run_button.setText("▶ Анализировать")
        self.progress.setVisible(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)

    def _request_export(self) -> None:
        if self.on_export is not None:
            self.on_export()

    def _on_finished(self, path: str, result) -> None:
        self.context.set_result(result, path)
        self.context.set_last_dir(os.path.dirname(path))
        counters = result.counters()
        self.log(
            f"Готово: таблиц {counters['tables']}, столбцов {counters['columns']}, "
            f"мер {counters['measures']}, листов {counters['pages']}, "
            f"визуалов {counters['visuals']}", "ok")
        self.context.status(f"Разобран файл: {os.path.basename(path)}")
        self.refresh()

        if result.warnings:
            shown = result.warnings[:5]
            self.warnings.setText("Замечания: " + " · ".join(shown))
            self.warnings.setVisible(True)
            for warning in shown:
                self.log(warning, "warning")

    def _on_failed(self, message: str) -> None:
        self.log(f"Ошибка анализа: {message}", "error")
        self.context.status("Ошибка анализа")
        QMessageBox.critical(self, "Ошибка анализа", message)

    # ------------------------------------------------------------------ #
    #  Обновление
    # ------------------------------------------------------------------ #

    def refresh(self) -> None:
        result = self.context.result
        if result is None:
            self.summary.setText("Файл не выбран: укажите .pbit или .pbix и нажмите «Анализировать».")
            self.export_button.setEnabled(False)
            return

        self.path_edit.setText(result.source_path)
        self.export_button.setEnabled(True)
        counters = result.counters()
        kind = "шаблон .pbit" if result.file_kind == "PBIT" else "модель .pbix"
        self.summary.setText(
            f"{result.file_name} · {kind} · таблиц {counters['tables']} · "
            f"столбцов {counters['columns']} · мер {counters['measures']} · "
            f"листов {counters['pages']} · визуалов {counters['visuals']} · "
            f"сформировано {result.generated_at}"
            + ("" if result.report.has_report_layer
               else f" · {result.report.absent_reason}"))
