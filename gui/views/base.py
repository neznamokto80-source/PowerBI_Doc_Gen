"""Общие элементы страниц: заголовок, пустое состояние, таблица раздела."""
from __future__ import annotations

import os
from typing import List, Sequence

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QLabel,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.document import Section, cell_text

# Поле пути занимает четверть ширины окна.
PATH_WIDTH_DIVISOR = 4
MIN_PATH_WIDTH = 160
# Общая ширина подписей «Было:»/«Стало:» — поля начинаются в одной колонке.
PATH_LABEL_WIDTH = 64


def path_field_width(widget) -> int:
    """Четверть ширины окна — общая мера для полей путей."""
    window = widget.window()
    width = window.width() if window is not None else widget.width()
    return max(MIN_PATH_WIDTH, int(width / PATH_WIDTH_DIVISOR))


def apply_path_width(widget, *edits) -> None:
    """Подогнать поля путей под четверть окна без лишних перестроек."""
    width = path_field_width(widget)
    for edit in edits:
        if edit.maximumWidth() != width:
            edit.setFixedWidth(width)


def offer_open(parent, files: List[str]) -> None:
    """Спросить, что открыть: единственный файл или папку с файлами.

    Один файл — открываем его самого; несколько форматов — папку, чтобы
    не выбирать между Excel и HTML. Общий вариант для всех выгрузок.
    """
    if not files:
        return
    if len(files) == 1:
        answer = QMessageBox.question(
            parent, "Готово",
            f"Файл сформирован:\n{files[0]}\n\nОткрыть его?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
        if answer == QMessageBox.Yes:
            QDesktopServices.openUrl(QUrl.fromLocalFile(files[0]))
        return
    answer = QMessageBox.question(
        parent, "Готово",
        "Сформированы файлы:\n" + "\n".join(files)
        + "\n\nОткрыть папку с ними?",
        QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
    if answer == QMessageBox.Yes:
        QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(files[0])))


class PageHeader(QWidget):
    """Заголовок страницы с подписью."""

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName("section_title")
        layout.addWidget(title_label)

        if subtitle:
            note = QLabel(subtitle)
            note.setObjectName("subtitle")
            note.setWordWrap(True)
            layout.addWidget(note)


class EmptyState(QFrame):
    """Пустое состояние: описание и подсказки, пока файл не разобран."""

    def __init__(self, title: str, description: str,
                 bullets: Sequence[str] = (), note: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)

        heading = QLabel(title)
        heading.setObjectName("section_title")
        layout.addWidget(heading)

        text = QLabel(description)
        text.setObjectName("subtitle")
        text.setWordWrap(True)
        layout.addWidget(text)

        for bullet in bullets:
            item = QLabel(f"• {bullet}")
            item.setWordWrap(True)
            layout.addWidget(item)

        if note:
            hint = QLabel(note)
            hint.setObjectName("tooltip")
            hint.setWordWrap(True)
            layout.addWidget(hint)
        layout.addStretch()


def fill_table(table: QTableWidget, section: Section,
               max_rows: int = 3000) -> None:
    """Заполнить таблицу разделом документа (с ограничением строк)."""
    rows = list(section.rows)[:max_rows]
    table.clear()
    table.setColumnCount(len(section.headers))
    table.setRowCount(len(rows))
    table.setHorizontalHeaderLabels([str(header) for header in section.headers])
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)

    for row_index, row in enumerate(rows):
        for column_index in range(len(section.headers)):
            value = row[column_index] if column_index < len(row) else ""
            item = QTableWidgetItem(cell_text(value))
            item.setToolTip(cell_text(value))
            table.setItem(row_index, column_index, item)

    table.resizeColumnsToContents()
    for column_index in range(table.columnCount()):
        width = table.columnWidth(column_index)
        table.setColumnWidth(column_index, min(max(width, 90), 420))

