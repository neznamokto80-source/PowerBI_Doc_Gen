"""Фоновый анализ файла: тяжёлая работа не блокирует интерфейс."""
from __future__ import annotations

from PyQt5.QtCore import QThread, pyqtSignal

from core.analyzer import AnalysisError, analyze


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
