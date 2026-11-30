"""Раздел «Документировать»: разбор файла, разделы документации и выгрузка.

Сверху — выбор файла, сводка и кнопка «Выгрузка →», ниже — одна лента вкладок:
разделы документации, макет листов и фокус lineage. Выгрузка открывается
отдельным модальным окном и переиспользует один и тот же экземпляр.
"""
from __future__ import annotations

from PyQt5.QtWidgets import QVBoxLayout, QWidget

from gui.views.analyze import FilePanel
from gui.views.docs import DocsPanel
from gui.views.export import ExportDialog


class WorkPage(QWidget):
    """Единый блок работы с отчётом."""

    def __init__(self, context, log, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)

        self.file_panel = FilePanel(context, log)
        self.export_dialog = None
        self.docs_panel = DocsPanel(context, log)
        self.on_open_settings = None
        self.file_panel.on_export = self.show_export

        layout.addWidget(self.file_panel)
        layout.addWidget(self.docs_panel, 1)

    def show_export(self) -> None:
        """Открыть модальное окно выгрузки документации."""
        self._ensure_export_dialog().exec_()

    def _ensure_export_dialog(self) -> ExportDialog:
        """Создать окно выгрузки один раз и обновлять его при повторном открытии."""
        if self.export_dialog is None:
            self.export_dialog = ExportDialog(self.context, self.log,
                                              on_settings=self.open_settings, parent=self)
        else:
            self.export_dialog.refresh()
        return self.export_dialog

    def open_settings(self) -> None:
        """Перейти в раздел «Настройки» (из окна выгрузки)."""
        if self.on_open_settings is not None:
            self.on_open_settings()
            return
        self.context.status("Настройки выгрузки — в разделе «Настройки»")

    def refresh(self) -> None:
        self.file_panel.refresh()
        self.docs_panel.refresh()
        if self.export_dialog is not None:
            self.export_dialog.refresh()
