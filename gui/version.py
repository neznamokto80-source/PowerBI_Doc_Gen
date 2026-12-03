"""Версия приложения — единственный источник для pyproject и заголовков."""

APP_NAME = "PowerBI DocGen"
APP_VERSION = "1.08.11"
# Для метаданных пакета: PEP 440 нормализует ведущие нули до 1.0.0.
APP_VERSION_PEP440 = "1.08.11"
APP_DATE = "03.12.2026"


def app_title(suffix: str = "") -> str:
    """Заголовок окна: только название приложения и, при необходимости, раздел."""
    return f"{APP_NAME} — {suffix}" if suffix else APP_NAME
