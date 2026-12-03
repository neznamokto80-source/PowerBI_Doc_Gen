"""Тема отчёта: пользовательская тема, её фон и палитра диаграмм."""
from __future__ import annotations

from core.mockup_positional import render_html


def test_custom_theme_overrides_base_and_is_named(theme_result):
    """Кастомная тема важнее базовой, но базовые цвета не теряются."""
    report = theme_result.report
    assert report.theme == "Base"
    assert report.custom_theme == "UniCredit Test"
    # Индекс 0 — background: пользовательская тема его не задаёт, поэтому
    # должен остаться белый, а не сдвинуться на foreground.
    assert report.theme_colors[0] == "#FFFFFF"
    assert "#2481C4" in report.theme_colors
    assert report.data_colors == ["#2481C4", "#9B9FA5"]
    rows = dict(theme_result.statistics_rows())
    assert rows["Настраиваемая тема"] == "UniCredit Test"
    assert rows["Базовая тема"] == "Base"


def test_theme_page_background_reaches_mockup(theme_result):
    """Фоновая картинка темы попадает на холст, а визуалы её пропускают."""
    page = theme_result.report.pages[0]
    assert page.background_image.startswith("data:image/png;base64,")
    assert page.background_image_scaling == "Fit"
    html = render_html(page)
    assert "background-image:url('data:image/png;base64," in html
    assert "background-size:contain" in html
    # У диаграммы нет своего фона — она не должна закрывать фон листа.
    assert "background:transparent" in html
