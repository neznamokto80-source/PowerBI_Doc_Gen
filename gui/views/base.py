"""Общие элементы страниц: заголовок, пустое состояние, таблица раздела."""
from __future__ import annotations

from typing import Sequence

from PyQt5.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.document import Section, cell_text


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

