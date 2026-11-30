# Пакет `gui`

[Техническая документация](../../TECHNICAL.md) · [Наверх: корень](../index.md)

**Назначение:** Интерфейс PowerBI DocGen (PyQt5).

## Модули (7)

| Модуль | Назначение | Функций | Строк |
| --- | --- | --- | --- |
| [`__init__.py`](__init__.md) | Интерфейс PowerBI DocGen (PyQt5). | 0 | 1 |
| [`context.py`](context.md) | Общее состояние приложения: тема, текущий результат, путь к файлу. | 23 | 138 |
| [`log_panel.py`](log_panel.md) | Журнал работы: общая панель внизу окна. | 4 | 51 |
| [`shell.py`](shell.md) | Единое окно PowerBI DocGen. | 9 | 182 |
| [`themes.py`](themes.md) | Темы GUI: тёмная (Catppuccin Mocha) и светлая (Catppuccin Latte). | 1 | 176 |
| [`version.py`](version.md) | Версия приложения — единственный источник для pyproject и заголовков. | 1 | 13 |
| [`worker.py`](worker.md) | Фоновый анализ файла: тяжёлая работа не блокирует интерфейс. | 2 | 30 |

## Подпакеты

- [`views/`](views/index.md) — 8 модулей
