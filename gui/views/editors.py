"""Диалоги правки перед выгрузкой: параметры M и риски публикации.

Значения правятся прямо в разборе (``AnalysisResult``), поэтому Excel и HTML
выгружают уже изменённые данные. Риски можно поправить или удалить: тогда
в документ попадает отредактированный список, а не найденный автоматически.
"""
from __future__ import annotations

from typing import List

from PyQt5.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from core.leaks import Risk, risks_for


class _TableDialog(QDialog):
    """Общая основа: подсказка, таблица, удаление строк и кнопки."""

    def __init__(self, title: str, hint: str, headers: List[str],
                 parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.resize(880, 460)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        label = QLabel(hint)
        label.setObjectName("subtitle")
        label.setWordWrap(True)
        layout.addWidget(label)

        self.table = QTableWidget(0, len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table, 1)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self.delete_button = QPushButton("Удалить строку")
        self.delete_button.setObjectName("secondary")
        self.delete_button.clicked.connect(self.delete_rows)
        buttons.addWidget(self.delete_button)
        buttons.addStretch(1)
        cancel = QPushButton("Отмена")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        apply_button = QPushButton("Применить")
        apply_button.setObjectName("primary")
        apply_button.clicked.connect(self.apply)
        buttons.addWidget(apply_button)
        layout.addLayout(buttons)

    def _fill(self, rows: List[List[str]]) -> None:
        self.table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column, value in enumerate(row):
                self.table.setItem(row_index, column,
                                   QTableWidgetItem(str(value or "")))

    @staticmethod
    def _text(table: QTableWidget, row: int, column: int) -> str:
        item = table.item(row, column)
        return "" if item is None else item.text().strip()

    def delete_rows(self) -> None:
        rows = sorted({index.row() for index in self.table.selectedIndexes()},
                      reverse=True)
        for row in rows:
            self.table.removeRow(row)

    def apply(self) -> None:
        raise NotImplementedError


class ParameterEditor(_TableDialog):
    """Правка параметров M: тип, значение по умолчанию, описание."""

    def __init__(self, result, parent=None):
        super().__init__(
            "Параметры M",
            "Значения параметров попадут в Excel и HTML как есть. Тип и "
            "описание можно изменить — это тоже часть документации.",
            ["Имя параметра", "Тип", "Значение по умолчанию", "Описание"],
            parent)
        self.result = result
        self.parameters = list(result.model.parameters)
        self._fill([[item.name, item.param_type, item.default_value,
                     item.description] for item in self.parameters])
        self.table.setEditTriggers(QAbstractItemView.DoubleClicked
                                   | QAbstractItemView.EditKeyPressed)

    def apply(self) -> None:
        for row, expression in enumerate(self.parameters):
            expression.param_type = self._text(self.table, row, 1)
            expression.default_value = self._text(self.table, row, 2)
            expression.description = self._text(self.table, row, 3)
        self.accept()


class RiskEditor(_TableDialog):
    """Правка списка рисков: изменить текст или удалить строку."""

    def __init__(self, result, parent=None):
        super().__init__(
            "Риски публикации",
            "Строки можно править и удалять: в выгрузку попадёт именно этот "
            "список. Пустой список — раздел «Рисков не найдено».",
            ["Уровень", "Правило", "Объект", "Фрагмент"], parent)
        self.result = result
        self.items: List[Risk] = list(risks_for(result))
        self._fill([[item.level, item.rule, item.object, item.fragment]
                    for item in self.items])
        self.table.setEditTriggers(QAbstractItemView.DoubleClicked
                                   | QAbstractItemView.EditKeyPressed)

    def apply(self) -> None:
        edited: List[Risk] = []
        for row in range(self.table.rowCount()):
            source = self.items[row] if row < len(self.items) else None
            object_name = self._text(self.table, row, 2)
            fragment = self._text(self.table, row, 3)
            if not (object_name or fragment):
                continue
            edited.append(Risk(
                level=self._text(self.table, row, 0),
                rule=self._text(self.table, row, 1),
                object=object_name,
                fragment=fragment,
                href=source.href if source is not None else "",
            ))
        self.result.risks = edited
        self.accept()
