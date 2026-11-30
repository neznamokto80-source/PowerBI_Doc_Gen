"""Точка входа GUI: ``python run_gui.py``."""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PyQt5.QtCore import Qt  # noqa: E402
from PyQt5.QtGui import QFont  # noqa: E402
from PyQt5.QtWidgets import QApplication  # noqa: E402

from gui.context import AppContext  # noqa: E402
from gui.shell import ShellWindow  # noqa: E402


def main() -> int:
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setApplicationName("PowerBI DocGen")
    app.setApplicationDisplayName("PowerBI DocGen")
    app.setFont(QFont("Segoe UI", 10))

    context = AppContext()
    window = ShellWindow(context)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
