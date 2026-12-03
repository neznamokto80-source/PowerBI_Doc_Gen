# `tests/test_theme.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_theme`

**Назначение:** Тема отчёта: пользовательская тема, её фон и палитра диаграмм.

## Описание

Тема отчёта: пользовательская тема, её фон и палитра диаграмм.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Модули проекта:**

- from [`core.mockup_positional`](../core/mockup_positional.md) import render_html

## `test_custom_theme_overrides_base_and_is_named()`

*Сигнатура:*

```python
def test_custom_theme_overrides_base_and_is_named(theme_result)
```

Кастомная тема важнее базовой, но базовые цвета не теряются.

## `test_theme_page_background_reaches_mockup()`

*Сигнатура:*

```python
def test_theme_page_background_reaches_mockup(theme_result)
```

Фоновая картинка темы попадает на холст, а визуалы её пропускают.

## Кто использует

Модуль не импортируется другими модулями проекта.
