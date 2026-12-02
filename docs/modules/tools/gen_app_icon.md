# `tools/gen_app_icon.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tools](index.md)

**Модуль:** `tools.gen_app_icon`

**Назначение:** Иконки приложения из ``assets/PowerBI_Doc_Gen_icon.svg``.

## Описание

Иконки приложения из ``assets/PowerBI_Doc_Gen_icon.svg``.

SVG рисуется в PNG набора размеров (16–512), затем PNG складываются в
многоразмерный ``PowerBI_Doc_Gen.ico`` для PyInstaller и окна GUI. Внешние
зависимости не нужны: SVG рендерит PyQt5, ICO собирается вручную.

    python tools/gen_app_icon.py

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import struct`
- `import sys`

## Константы

| Имя | Значение |
| --- | --- |
| `PROJECT_ROOT` | `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` |
| `ASSETS` | `os.path.join(PROJECT_ROOT, 'assets')` |
| `SVG_NAME` | `'PowerBI_Doc_Gen_icon.svg'` |
| `ICON_NAME` | `'PowerBI_Doc_Gen.ico'` |
| `PNG_SIZES` | `(16, 24, 32, 48, 64, 128, 256, 512)` |
| `ICO_SIZES` | `(16, 24, 32, 48, 64, 128, 256)` |

## `render_png()`

*Сигнатура:*

```python
def render_png(svg_path: str, size: int) -> bytes
```

Отрисовать SVG в PNG нужного размера и вернуть байты.

## `build_ico()`

*Сигнатура:*

```python
def build_ico(pngs: dict[int, bytes]) -> bytes
```

Собрать ICO из готовых PNG (сжатие PNG поддерживается Vista+).

## `main()`

*Сигнатура:*

```python
def main() -> int
```

Функция «main». Возвращает `int`. Вызывает: `render_png`, `write`, `build_ico`. Действия: работает с файлами. Вызывается из: `test_ci_check_exit_codes`, `test_ci_check_reports_bad_source`. Структура: ветвлений: 1, циклов: 1, строк: 19.

## Кто использует

Модуль не импортируется другими модулями проекта.
