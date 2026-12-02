"""Фоновые задачи: анализ файла и сравнение двух версий."""
from __future__ import annotations

import os

from PyQt5.QtCore import QThread, pyqtSignal

from core.analyzer import AnalysisError, analyze
from core.diff import compare
from core.html_diff import compare_sources
from core.snapshot import SnapshotError, load_snapshot


class AnalyzeWorker(QThread):
    """Поток анализа: прогресс, готовый результат или ошибка."""

    progress = pyqtSignal(str)
    finishedOk = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, path: str, on_disk: bool = False, parent=None,
                 detail_dir: str = ""):
        super().__init__(parent)
        self.path = path
        self.on_disk = on_disk
        self.detail_dir = detail_dir

    def run(self) -> None:  # pragma: no cover - требует запуска Qt
        try:
            result = analyze(self.path, progress=self.progress.emit,
                             on_disk=self.on_disk, detail_dir=self.detail_dir)
        except AnalysisError as error:
            self.failed.emit(str(error))
        except Exception as error:  # непредвиденное — показываем, не падаем
            self.failed.emit(f"Неожиданная ошибка: {error}")
        else:
            self.finishedOk.emit(result)


class CompareWorker(QThread):
    """Поток сравнения: разбирает обе версии и считает разницу."""

    progress = pyqtSignal(str)
    finishedOk = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, old, new_path: str, parent=None, rename_map=None):
        super().__init__(parent)
        # «Было» — путь к файлу или уже разобранный отчёт из «Документировать».
        self.old = old
        self.new_path = new_path
        self.rename_map = rename_map

    def run(self) -> None:  # pragma: no cover - требует запуска Qt
        try:
            old_is_html = (isinstance(self.old, str)
                           and self.old.lower().endswith((".html", ".htm")))
            new_is_html = self.new_path.lower().endswith((".html", ".htm"))
            if old_is_html or new_is_html:
                # HTML допускается с любой стороны, в том числе в паре с .pbit:
                # обе стороны сравниваются как документы.
                self.progress.emit("Сравнение документации…")
                self.finishedOk.emit(compare_sources(self.old, self.new_path))
                return
            if isinstance(self.old, str):
                self.progress.emit(
                    f"Разбор «было»: {os.path.basename(self.old)}…")
                old = self._load(self.old)
            else:
                old = self.old
                self.progress.emit("«Было»: уже разобранный отчёт")
            self.progress.emit(
                f"Разбор «стало»: {os.path.basename(self.new_path)}…")
            new = self._load(self.new_path)
            self.progress.emit("Сравнение разделов…")
            diff = compare(old, new, rename_map=self.rename_map)
        except (AnalysisError, SnapshotError) as error:
            self.failed.emit(str(error))
        except Exception as error:  # непредвиденное — показываем, не падаем
            self.failed.emit(f"Неожиданная ошибка: {error}")
        else:
            self.finishedOk.emit(diff)

    def _load(self, path: str):
        """Разобрать источник: снапшот JSON читается без файла Power BI."""
        if path.lower().endswith(".json"):
            self.progress.emit(f"Снапшот: {os.path.basename(path)}…")
            return load_snapshot(path)
        return analyze(path, progress=self.progress.emit)
