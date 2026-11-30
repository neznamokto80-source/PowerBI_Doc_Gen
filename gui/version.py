"""Версия приложения — единственный источник для pyproject и заголовков."""

APP_NAME = "PowerBI DocGen"
APP_VERSION = "1.01.06"
# Для метаданных пакета: PEP 440 нормализует ведущие нули до 1.0.0.
APP_VERSION_PEP440 = "1.01.06"
APP_DATE = "30.11.2026"


def app_title(suffix: str = "") -> str:
    """Заголовок окна: «PowerBI DocGen 1.01.06 — Раздел»."""
    title = f"{APP_NAME} {APP_VERSION}"
    return f"{title} — {suffix}" if suffix else title
