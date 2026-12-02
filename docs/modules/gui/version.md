# `gui/version.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.version`

**Назначение:** Версия приложения — единственный источник для pyproject и заголовков.

## Описание

Версия приложения — единственный источник для pyproject и заголовков.

## Что использует

Импортов нет.

## Константы

| Имя | Значение |
| --- | --- |
| `APP_NAME` | `'PowerBI DocGen'` |
| `APP_VERSION` | `'1.05.11'` |
| `APP_VERSION_PEP440` | `'1.05.11'` |
| `APP_DATE` | `'02.12.2026'` |

## `app_title()`

*Сигнатура:*

```python
def app_title(suffix: str='') -> str
```

Заголовок окна: «PowerBI DocGen 1.05.11 — Раздел».

## Кто использует

- [`build_exe`](../build_exe.md)
- [`gui.shell`](shell.md)
- [`gui.views.help`](views/help.md)
