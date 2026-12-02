"""Версия приложения — единственный источник для pyproject и заголовков."""

APP_NAME = "PowerBI DocGen"
APP_VERSION = "1.04.10"
# Для метаданных пакета: PEP 440 нормализует ведущие нули до 1.0.0.
APP_VERSION_PEP440 = "1.04.10"
APP_DATE = "02.12.2026"


def app_title(suffix: str = "") -> str:
    """Заголовок окна: «PowerBI DocGen 1.04.10 — Раздел»."""
    title = f"{APP_NAME} {APP_VERSION}"
    return f"{title} — {suffix}" if suffix else title
