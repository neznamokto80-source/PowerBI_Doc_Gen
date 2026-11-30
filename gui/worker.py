"""Фоновые задачи: анализ файла и сравнение двух версий."""
from __future__ import annotations

import os

from PyQt5.QtCore import QThread, pyqtSignal

from core.analyzer import AnalysisError, analyze
from core.diff import compare


class AnalyzeWorker(QThread):
    """Поток анализа: прогресс, готовый результат или ошибка."""

    progress = pyqtSignal(str)
    finishedOk = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, path: str, on_disk: bool = False, parent=None):
        super().__init__(parent)
        self.path = path
        self.on_disk = on_disk

    def run(self) -> None:  # pragma: no cover - требует запуска Qt
        try:
            result = analyze(self.path, progress=self.progress.emit,
                             on_disk=self.on_disk)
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

    def __init__(self, old_path: str, new_path: str, parent=None):
        super().__init__(parent)
        self.old_path = old_path
        self.new_path = new_path

    def run(self) -> None:  # pragma: no cover - требует запуска Qt
        try:
            self.progress.emit(
                f"Разбор «было»: {os.path.basename(self.old_path)}…")
            old = analyze(self.old_path, progress=self.progress.emit)
            self.progress.emit(
                f"Разбор «стало»: {os.path.basename(self.new_path)}…")
            new = analyze(self.new_path, progress=self.progress.emit)
            self.progress.emit("Сравнение разделов…")
            diff = compare(old, new)
        except AnalysisError as error:
            self.failed.emit(str(error))
        except Exception as error:  # непредвиденное — показываем, не падаем
            self.failed.emit(f"Неожиданная ошибка: {error}")
        else:
            self.finishedOk.emit(diff)
