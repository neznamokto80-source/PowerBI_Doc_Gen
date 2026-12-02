"""Окно «Выгрузка»: сводка настроек и запуск записи документов.

Параметры выгрузки (папка, форматы, макет, фокус lineage, заголовок) задаются
в разделе «Настройки»; окно только показывает их и формирует файлы.
"""
from __future__ import annotations

import os
from typing import List

from PyQt5.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from core.diff import (default_diff_excel_name, default_diff_name,
                       export_diff_html)
from core.export_excel import default_excel_name, export_diff_excel, export_excel
from core.export_html import default_html_name, export_html
from core.export_markdown import default_markdown_name, export_markdown
from core.leaks import risks_for
from core.snapshot import default_snapshot_name, save_snapshot
from gui.views.base import offer_open
from gui.views.editors import ParameterEditor, RiskEditor

MOCKUP_MODES = {
    "Оба макета (структура и расположение)": "both",
    "Только структура": "grid",
    "Только расположение": "positional",
    "Без макета": "none",
}


class ExportDialog(QDialog):
    """Модальное окно выгрузки: показывает настройки и пишет файлы."""

    def __init__(self, context, log, parent=None, diff=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        # С diff окно то же самое, но пишет сравнение и документацию «стало».
        self.diff = diff
        self.setWindowTitle("Выгрузка сравнения" if diff is not None
                            else "Выгрузка документации")
        self.setModal(True)
        self.setMinimumWidth(600)
        self._build_ui()
        self.refresh()
        self._fit_to_content()

    def _fit_to_content(self) -> None:
        """Подогнать окно под содержимое, чтобы не оставалось пустот."""
        layout = self.layout()
        if layout is not None:
            layout.activate()
        hint = self.sizeHint()
        self.resize(max(600, min(hint.width(), 900)), hint.height())

    def showEvent(self, event) -> None:  # noqa: N802 - API Qt
        """При каждом открытии пересчитать высоту под текущую сводку."""
        super().showEvent(event)
        self._fit_to_content()

    # ------------------------------------------------------------------ #
    #  Интерфейс
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        if self.diff is not None:
            hint_text = (
                "Выгрузка сравнения: «Содержание» (документация версии "
                "«стало»: модель, отчёт и макеты листов) и разделы изменений. "
                "Параметры — в «Настройках».")
        else:
            hint_text = (
                "Параметры выгрузки задаются в разделе «Настройки» и "
                "применяются сразу. Здесь — проверка выбранного и запуск "
                "записи.")
        hint = QLabel(hint_text)
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.settings_label = QLabel("")
        self.settings_label.setWordWrap(True)
        layout.addWidget(self.settings_label)

        # Правка перед выгрузкой: параметры M и список рисков.
        self.parameters_button = QPushButton("Параметры M…")
        self.parameters_button.setObjectName("secondary")
        self.parameters_button.setToolTip(
            "Изменить значения параметров — они уйдут в Excel и HTML")
        self.parameters_button.clicked.connect(self.edit_parameters)
        self.risks_button = QPushButton("Риски…")
        self.risks_button.setObjectName("secondary")
        self.risks_button.setToolTip(
            "Изменить или удалить найденные риски перед выгрузкой")
        self.risks_button.clicked.connect(self.edit_risks)
        edit_row = QHBoxLayout()
        edit_row.setSpacing(8)
        edit_row.addWidget(self.parameters_button)
        edit_row.addWidget(self.risks_button)
        edit_row.addStretch(1)
        layout.addLayout(edit_row)

        self.edit_label = QLabel("")
        self.edit_label.setObjectName("tooltip")
        self.edit_label.setWordWrap(True)
        layout.addWidget(self.edit_label)

        self.run_button = QPushButton("Сформировать документы")
        self.run_button.setObjectName("primary")
        self.run_button.setMinimumHeight(40)
        self.run_button.clicked.connect(self.export_documents)
        layout.addWidget(self.run_button)

        self.result_label = QLabel("Файлы ещё не формировались.")
        self.result_label.setObjectName("subtitle")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)
        layout.addStretch()

        close_button = QPushButton("Закрыть")
        close_button.setObjectName("secondary")
        close_button.clicked.connect(self.reject)
        close_row = QHBoxLayout()
        close_row.addStretch()
        close_row.addWidget(close_button)
        layout.addLayout(close_row)

    def _formats(self) -> List[str]:
        formats = []
        if self.context.export_excel:
            formats.append("Excel (.xlsx)")
        if self.context.export_html:
            formats.append("HTML для Confluence")
        if self.context.export_markdown:
            formats.append("Markdown + JSON (docs as code)")
        return formats

    def _summary(self) -> str:
        if self.diff is not None:
            return (
                f"<b>Сравнение:</b> {self.diff.summary_line()}<br>"
                f"<b>Папка:</b> {self.context.export_dir}<br>"
                f"<b>Форматы:</b> "
                f"{', '.join(self._formats()) or 'не выбран ни один'}")
        formats = self._formats()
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
    #  Правка параметров и рисков
    # ------------------------------------------------------------------ #

    def _editable_result(self):
        """Разбор, который можно править (сравнение не редактируется)."""
        if self.diff is not None:
            return None
        return self.context.result

    def edit_parameters(self) -> None:
        result = self._editable_result()
        if result is None:
            return
        dialog = ParameterEditor(result, self)
        if dialog.exec_():
            count = len(result.model.parameters)
            self.log(f"Параметры M обновлены: {count}", "ok")
            self.refresh()

    def edit_risks(self) -> None:
        result = self._editable_result()
        if result is None:
            return
        dialog = RiskEditor(result, self)
        if dialog.exec_():
            count = len(result.risks or [])
            self.log(f"Список рисков обновлён: {count}", "ok")
            self.refresh()

    # ------------------------------------------------------------------ #
    #  Действия
    # ------------------------------------------------------------------ #

    def export_documents(self) -> None:
        result = (self.context.result if self.diff is None
                  else (self.diff.new or self.context.result))
        if self.diff is None and result is None:
            QMessageBox.information(self, "Нет данных",
                                    "Сначала разберите файл Power BI.")
            return
        excel = self.context.export_excel
        html_export = self.context.export_html
        markdown = self.context.export_markdown
        if not excel and not html_export and not markdown:
            QMessageBox.information(self, "Форматы не выбраны",
                                    "Отметьте формат в разделе «Настройки».")
            return
        if self.diff is not None and markdown and self.diff.new is None:
            QMessageBox.information(
                self, "Нет документации «стало»",
                "Markdown строится только по разобранной версии «стало».")
            return

        if result is not None and (excel or html_export):
            # Формулы уходят в файл целиком: о секретах предупреждаем до
            # записи, а не после публикации.
            from core.leaks import HIGH

            risky = [item for item in risks_for(result)
                     if item.level == HIGH]
            if risky:
                preview = "\n".join(
                    f"• {item.rule} · {item.object}" for item in risky[:6])
                answer = QMessageBox.warning(
                    self, "Риски публикации",
                    "В выражениях найдены потенциальные секреты и токены:\n\n"
                    f"{preview}\n\nДокументация содержит формулы целиком. "
                    "Продолжить выгрузку?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if answer != QMessageBox.Yes:
                    self.log("Выгрузка отменена: риски публикации.",
                             "warning")
                    return

        out_dir = self.context.export_dir
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError as error:
            self.log(f"Ошибка папки выгрузки: {error}", "error")
            QMessageBox.critical(self, "Папка недоступна", str(error))
            return

        mode = self.context.mockup_mode
        focus = self.context.export_focus
        graph = result.lineage
        if focus and graph is not None and graph.find_id(focus) is None:
            focus = ""
        title = self.context.title

        files: List[str] = []
        problems: List[str] = []
        try:
            if self.diff is not None:
                # Сравнение выгружает только свои файлы: полный HTML/Markdown
                # версии «стало» включён в документ сравнения, а отдельные
                # копии только путали выбранный набор.
                if excel:
                    path = os.path.join(
                        out_dir, default_diff_excel_name(self.diff, title))
                    export_diff_excel(self.diff, path, mockup=mode != "none",
                                      problems=problems)
                    files.append(path)
                    self.log(f"Сравнение (Excel): {path}", "ok")
                if html_export:
                    path = os.path.join(out_dir,
                                        default_diff_name(self.diff, title))
                    export_diff_html(self.diff, path, mockup=mode,
                                     problems=problems)
                    files.append(path)
                    self.log(f"Сравнение (HTML): {path}", "ok")
            else:
                if excel:
                    path = os.path.join(out_dir,
                                        default_excel_name(result, title))
                    export_excel(result, path, focus=focus,
                                 mockup=mode != "none", problems=problems)
                    files.append(path)
                    self.log(f"Excel: {path}", "ok")
                if html_export:
                    path = os.path.join(out_dir,
                                        default_html_name(result, title))
                    export_html(result, path, focus=focus, mockup=mode,
                                title=title, problems=problems)
                    files.append(path)
                    self.log(f"HTML: {path}", "ok")
                if markdown:
                    path = os.path.join(out_dir, default_markdown_name(result))
                    export_markdown(result, path)
                    files.append(path)
                    self.log(f"Markdown: {path}", "ok")
                    path = os.path.join(out_dir, default_snapshot_name(result))
                    save_snapshot(result, path)
                    files.append(path)
                    self.log(f"Снапшот: {path}", "ok")
        except OSError as error:
            self.log(f"Ошибка записи: {error}", "error")
            QMessageBox.critical(self, "Не удалось записать файл", str(error))
            return
        except Exception as error:  # неожиданный сбой выгрузки — тоже в журнал
            self.log(f"Ошибка выгрузки: {error}", "error")
            QMessageBox.critical(self, "Ошибка выгрузки", str(error))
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
        self._fit_to_content()
        label = ("Сравнение выгружено" if self.diff is not None
                 else "Документы сформированы")
        self.context.status(f"{label}: {len(files)}")
        self._offer_open(files)

    def _offer_open(self, files: List[str]) -> None:
        """Спросить, что открыть: единственный файл или папку с файлами."""
        offer_open(self, files)

    # ------------------------------------------------------------------ #
    #  Обновление
    # ------------------------------------------------------------------ #

    def refresh(self) -> None:
        result = (self.context.result if self.diff is None
                  else (self.diff.new or self.context.result))
        self.settings_label.setText(self._summary())
        editable = self._editable_result()
        self.parameters_button.setEnabled(editable is not None)
        self.risks_button.setEnabled(editable is not None)
        if editable is not None:
            parameters = len(editable.model.parameters)
            risks = len(risks_for(editable))
            suffix = " (правлены)" if editable.risks is not None else ""
            self.edit_label.setText(
                f"Параметров M: {parameters} · рисков: {risks}{suffix}")
        else:
            self.edit_label.setText("")
        self.run_button.setEnabled(
            (self.diff is not None or result is not None)
            and bool(self._formats()))
        if result is None:
            self.result_label.setText(
                "Файлы ещё не формировались: сначала разберите файл.")
            return
        self.result_label.setText(
            f"Готов к выгрузке: {result.file_name} · {result.generated_at}")
