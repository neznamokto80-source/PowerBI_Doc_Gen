"""Раздел «Сравнение»: что изменилось между двумя версиями отчёта.

Выше — выбор двух источников (`.pbit`/`.pbix`, HTML или JSON-снапшот) и
запуск сравнения, ниже — вкладки «Что изменилось» и полная документация
версии «стало» — та же, что в разделе «Документировать».
"""
from __future__ import annotations

import os

from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QColor, QPainter, QPen
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.diff import ADDED, CHANGED, REMOVED, RENAMED
from core.rename_map import (default_path as default_rename_path, load as load_rename_map,
                             pairs_from_diff, save as save_rename_map)
from core.diff_map import STATUS_COLORS, has_changes, page_changes
from core.schema import AnalysisResult
from core.severity import BREAKING, POTENTIAL, SAFE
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


class RenameDialog(QDialog):
    """Подтверждение переименований и сохранение карты соответствий."""

    def __init__(self, diff, mapping, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Подтверждение переименований")
        self.setMinimumWidth(680)
        self._pairs = pairs_from_diff(diff)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        hint = QLabel(
            "Подтверждённые пары склеиваются в «Переименовано», отклонённые "
            "остаются «Удалено» и «Добавлено». Карта сохраняется и "
            "применяется в следующих сравнениях.")
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Раздел", "Было", "Стало", "Переименование"])
        self.table.setRowCount(len(self._pairs))
        for row, (section, old, new, _accepted) in enumerate(self._pairs):
            self.table.setItem(row, 0, QTableWidgetItem(section))
            self.table.setItem(row, 1, QTableWidgetItem(old))
            self.table.setItem(row, 2, QTableWidgetItem(new))
            check = QCheckBox()
            check.setChecked(mapping.get((section, old, new), True))
            self.table.setCellWidget(row, 3, check)
        self.table.resizeColumnsToContents()
        layout.addWidget(self.table, 1)
        if not self._pairs:
            note = QLabel("Пары переименований не найдены.")
            note.setObjectName("tooltip")
            layout.addWidget(note)

        buttons = QHBoxLayout()
        cancel = QPushButton("Отмена")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        accept = QPushButton("Сохранить карту")
        accept.setObjectName("primary")
        accept.clicked.connect(self.accept)
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(accept)
        layout.addLayout(buttons)

    def mapping(self):
        """Текущее состояние: (раздел, было, стало) → подтверждено."""
        result = {}
        for row, (section, old, new, _accepted) in enumerate(self._pairs):
            widget = self.table.cellWidget(row, 3)
            result[(section, old, new)] = bool(widget and widget.isChecked())
        return result


class DiffMapCanvas(QWidget):
    """Карта изменений на макете листа: блоки подсвечены по статусу."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pages = []
        self._index = 0
        self.setMinimumHeight(420)

    def set_diff(self, diff) -> None:
        self._pages = page_changes(diff)
        self._index = 0
        self.update()

    def page_names(self):
        return [page.name for page, _ in self._pages]

    def set_page_index(self, index: int) -> None:
        self._index = max(0, min(index, len(self._pages) - 1))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))
        if not self._pages:
            painter.setPen(QColor("#6b7280"))
            painter.drawText(self.rect(), Qt.AlignCenter,
                             "Изменений на макете нет")
            return
        _page, changes = self._pages[self._index]
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        painter.setPen(QColor("#c9ced6"))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
        font = painter.font()
        font.setPointSize(7)
        painter.setFont(font)
        for change in changes:
            box = change.box
            rect = QRectF(box.left / 100 * width, box.top / 100 * height,
                          max(box.width / 100 * width, 8),
                          max(box.height / 100 * height, 6))
            fill, border = STATUS_COLORS.get(change.status,
                                            ("#f2f2f2", "#c9ced6"))
            painter.fillRect(rect, QColor(fill))
            painter.setPen(QPen(QColor(border), 2))
            painter.drawRect(rect)
            painter.setPen(QColor("#1f2430"))
            painter.drawText(rect.toRect().adjusted(3, 2, -3, -2),
                             Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap,
                             change.label)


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

        self.rename_button = QPushButton("Переименования…")
        self.rename_button.setObjectName("secondary")
        self.rename_button.setEnabled(False)
        self.rename_button.clicked.connect(self.review_renames)

        self.summary = QLabel("Сравнение не запускалось.")
        self.summary.setObjectName("subtitle")
        self.summary.setWordWrap(True)

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(self.summary, 1)
        controls.addWidget(self.rename_button)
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

        # Фильтры рабочего списка ревью: вид изменения, критичность, поиск.
        self.filters_row = QWidget()
        filters = QHBoxLayout(self.filters_row)
        filters.setContentsMargins(0, 0, 0, 0)
        filters.setSpacing(8)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Все изменения", ADDED, REMOVED, CHANGED,
                                  RENAMED])
        self.severity_combo = QComboBox()
        self.severity_combo.addItems(["Любая критичность", BREAKING,
                                      POTENTIAL, SAFE])
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск по объекту или полю…")
        filters.addWidget(QLabel("Вид:"))
        filters.addWidget(self.type_combo)
        filters.addWidget(QLabel("Критичность:"))
        filters.addWidget(self.severity_combo)
        filters.addWidget(self.search_edit, 1)
        self.filters_row.setVisible(False)
        layout.addWidget(self.filters_row)
        self.type_combo.currentIndexChanged.connect(self._apply_filters)
        self.severity_combo.currentIndexChanged.connect(self._apply_filters)
        self.search_edit.textChanged.connect(self._apply_filters)
        self._diff_tables = []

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

        self._rename_map = load_rename_map(
            default_rename_path(self.context.export_dir))
        self._worker = CompareWorker(old, new_path, self,
                                     rename_map=self._rename_map)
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
        self._diff_tables = []
        # Сначала «Содержание» версии «стало», ниже — блок изменений.
        if diff.new is not None:
            self.docs_panel = DocsPanel(self.context, self.log, self,
                                        result=diff.new)
            self.tabs.addTab(self.docs_panel, "Содержание")
        for section in diff.sections:
            table = QTableWidget()
            fill_table(table, section)
            table.cellDoubleClicked.connect(
                lambda row, column, widget=table: self._open_in_docs(widget, row))
            self._diff_tables.append((table, section))
            self.tabs.addTab(table, section.name)
        if has_changes(diff):
            self._add_map_tab(diff)
        self.tabs.setVisible(True)
        self.filters_row.setVisible(True)
        self.empty.setVisible(False)
        self.export_button.setEnabled(True)
        # Карта нужна только для сравнения разборов: HTML-сравнение
        # строится по готовым разделам и переименований не знает.
        self.rename_button.setEnabled(diff.new is not None)
        self.summary.setText(diff.summary_line())
        self._apply_filters()
        self.log(f"Сравнение готово: {diff.summary_line()}", "info")
        self.context.status("Сравнение готово")

    def _add_map_tab(self, diff) -> None:
        """Карта изменений на макете — только когда изменения есть."""
        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        caption = QLabel(
            "Подсвечены добавленные (зелёные), изменённые (жёлтые) и "
            "удалённые (красные) визуалы.")
        caption.setObjectName("subtitle")
        caption.setWordWrap(True)
        layout.addWidget(caption)

        combo = QComboBox()
        canvas = DiffMapCanvas()
        canvas.set_diff(diff)
        for name in canvas.page_names():
            combo.addItem(name)
        combo.currentIndexChanged.connect(canvas.set_page_index)
        layout.addWidget(combo)
        layout.addWidget(canvas, 1)
        self.tabs.addTab(wrapper, "Карта изменений на макете")

    def _open_in_docs(self, table: QTableWidget, row: int) -> None:
        """Двойной клик по изменению — строка в «Содержании»."""
        item = table.item(row, 0)
        if item is None or not hasattr(self, "docs_panel"):
            return
        self.tabs.setCurrentWidget(self.docs_panel)
        self.docs_panel.focus_text(item.text())

    def _apply_filters(self) -> None:
        """Скрыть строки, не подходящие под выбранные фильтры."""
        change = self.type_combo.currentText()
        severity = self.severity_combo.currentText()
        text = self.search_edit.text().strip().casefold()
        for table, section in self._diff_tables:
            if len(section.headers) < 6:
                continue
            for row in range(table.rowCount()):
                values = [table.item(row, column).text()
                          if table.item(row, column) is not None else ""
                          for column in range(table.columnCount())]
                kind = values[1] if len(values) > 1 else ""
                level = values[5] if len(values) > 5 else ""
                visible = True
                if change != "Все изменения" and kind != change:
                    visible = False
                if severity != "Любая критичность" and level != severity:
                    visible = False
                if text and not any(text in value.casefold()
                                    for value in values):
                    visible = False
                table.setRowHidden(row, not visible)

    def _reset_progress(self) -> None:
        self.progress.setVisible(False)
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.compare_button.setEnabled(True)

    def review_renames(self) -> None:
        """Подтвердить пары переименований и пересчитать сравнение."""
        if self._diff is None:
            return
        dialog = RenameDialog(self._diff, self._rename_map or {}, self)
        if dialog.exec_() != QDialog.Accepted:
            return
        mapping = dialog.mapping()
        self._rename_map = mapping
        try:
            path = save_rename_map(default_rename_path(self.context.export_dir),
                                   mapping)
        except OSError as error:
            QMessageBox.critical(self, "Не удалось сохранить карту", str(error))
            return
        self.log(f"Карта переименований: {path}", "ok")
        self.run_compare()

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
