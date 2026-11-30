# `gui/views/help.py`

*Навигация:* [Техническая документация](../../../TECHNICAL.md) · [gui](../index.md) · [views](index.md)

**Модуль:** `gui.views.help`

**Назначение:** Страница «Справка»: руководство, README, ChangeLog, техническая документация.

## Описание

Страница «Справка»: руководство, README, ChangeLog, техническая документация.

Устроена как справка BO_API: набор вкладок с подробным руководством и
документами проекта. README, ChangeLog и docs/TECHNICAL.md читаются с диска
и показываются свёрстанным HTML, поэтому справка всегда совпадает с
документацией в репозитории.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
- `import os`
- `import re`
- `import sys`

**Внешние пакеты:**

- `from PyQt5.QtCore import QRectF, Qt`
- `from PyQt5.QtGui import QFont, QPainter, QPainterPath, QPixmap, QTextCursor, QTextOption`
- `from PyQt5.QtWidgets import QHBoxLayout, QLabel, QTabWidget, QTextBrowser, QTextEdit, QVBoxLayout, QWidget`

**Модули проекта:**

- from [`gui.version`](../version.md) import APP_DATE, APP_NAME, APP_VERSION

## Константы

| Имя | Значение |
| --- | --- |
| `DEVELOPER_NAME` | `'Береговой Д.В.'` |
| `DEVELOPER_HANDLE` | `'@BDV_80'` |
| `DEVELOPER_EMAIL` | `'beregovoid80@gmail.com'` |
| `DEVELOPMENT_DATE` | `'ноябрь 2026'` |
| `DEVELOPER_AVATAR` | `'assets/avatr.jpg'` |
| `REPOSITORY_URL` | `'https://github.com/neznamokto80-source/PowerBI_Doc_Gen'` |
| `AVATAR_SIZE` | `132` |
| `AVATAR_RADIUS` | `18` |
| `HELP_CSS_DARK` | `'\nbody { color: #cdd6f4; }\nh1 { color: #89b4fa; font-size: 16px; margin: 16px ` |
| `HELP_CSS_LIGHT` | `'\nbody { color: #4c4f69; }\nh1 { color: #1e66f5; font-size: 16px; margin: 16px ` |
| `README_FILE` | `'README.md'` |
| `CHANGELOG_FILE` | `'docs/CHANGELOG.md'` |
| `TECHNICAL_FILE` | `'docs/TECHNICAL.md'` |
| `GUIDE_HTML` | `'\n<h1>Руководство пользователя</h1>\n<p><b>PowerBI DocGen</b> — настольное прил` |
| `DEVELOPER_MODULES` | `'Технологии и библиотеки, на которых построен PowerBI DocGen\n\nPyQt5          —` |

## `_inline_markdown()`

*Сигнатура:*

```python
def _inline_markdown(text: str) -> str
```

Инлайн-разметка Markdown → HTML: жирный, код, ссылки.

## `_table_html()`

*Сигнатура:*

```python
def _table_html(rows: list[str]) -> str
```

Markdown-таблица → HTML-таблица для QTextBrowser.

## `markdown_to_html()`

*Сигнатура:*

```python
def markdown_to_html(text: str) -> str
```

Минимальный конвертер Markdown для вкладок справки.

Поддерживает заголовки, абзацы, списки, таблицы, блоки кода и
инлайн-разметку — этого достаточно для README, ChangeLog и
docs/TECHNICAL.md.

## Класс `HelpPage`

*Базовые классы:* `QWidget`

Справка по приложению: руководство и документы проекта.

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, context=None, log=None, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `context`, `log`, `parent`. Ничего не возвращает. Вызывает: `__init__`, `_find_root`, `_build_ui`, `refresh`, `apply_theme`. Структура: ветвлений: 1, строк: 10.

#### `_find_root()`

`@staticmethod` — *Сигнатура:*

```python
def _find_root() -> str
```

Корень проекта: рядом с пакетом gui (или _MEIPASS у EXE).

#### `_build_ui()`

*Сигнатура:*

```python
def _build_ui(self) -> None
```

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QTabWidget`. Возвращает `None`. Вызывает: `_create_browser`, `_create_developer_tab`. Действия: добавляет вкладку. Вызывается из: `__init__`. Структура: строк: 38.

#### `_create_browser()`

*Сигнатура:*

```python
def _create_browser(self) -> QTextBrowser
```

Вспомогательная функция «create browser»: создаёт. Что делает: создаёт `QTextBrowser`, `QFont`. Возвращает `QTextBrowser`. Вызывается из: `_build_ui`. Структура: строк: 8.

#### `_rounded_pixmap()`

*Сигнатура:*

```python
def _rounded_pixmap(self, rel_path: str) -> QPixmap
```

Аватар со скруглёнными углами; отсутствующий файл — пустой.

#### `_developer_info_html()`

*Сигнатура:*

```python
def _developer_info_html(self) -> str
```

Подписи и значения одной таблицей — как в BO_API.

#### `_create_developer_tab()`

*Сигнатура:*

```python
def _create_developer_tab(self) -> QWidget
```

Вкладка «Разработчик»: автор, репозиторий, версия, библиотеки.

Вёрстка и цвета повторяют BO_API: карточка с аватаром, имя,
handle и таблица подписей; ниже — блок модулей моноширинным
текстом в рамке.

#### `_is_light()`

*Сигнатура:*

```python
def _is_light(self) -> bool
```

Вспомогательная функция «is light»: проверяет. Возвращает `bool`. Вызывается из: `_apply_doc_style`, `_developer_info_html`. Структура: строк: 2.

#### `_apply_doc_style()`

*Сигнатура:*

```python
def _apply_doc_style(self) -> None
```

Вспомогательная функция «apply doc style»: применяет. Возвращает `None`. Вызывает: `_is_light`. Вызывается из: `apply_theme`, `refresh`. Структура: ветвлений: 1, циклов: 1, строк: 5.

#### `apply_theme()`

*Сигнатура:*

```python
def apply_theme(self, theme_name: str) -> None
```

Перекрасить HTML-документы под выбранную тему.

#### `_show_file()`

*Сигнатура:*

```python
def _show_file(self, browser: QTextBrowser, rel_path: str) -> None
```

Показать Markdown-файл проекта в браузере вкладки.

#### `refresh()`

*Сигнатура:*

```python
def refresh(self) -> None
```

Перечитать README, ChangeLog и техническую документацию.

## Вложенные функции

*Вложена в:* `markdown_to_html`

### `flush_paragraph()`

*Сигнатура:*

```python
def flush_paragraph() -> None
```

Функция «flush paragraph». Возвращает `None`. Вызывает: `_inline_markdown`. Вызывается из: `markdown_to_html`. Структура: ветвлений: 1, строк: 5.

*Вложена в:* `markdown_to_html`

### `flush_table()`

*Сигнатура:*

```python
def flush_table() -> None
```

Функция «flush table». Возвращает `None`. Вызывает: `_table_html`. Вызывается из: `markdown_to_html`. Структура: ветвлений: 1, строк: 4.

*Вложена в:* `markdown_to_html`

### `flush_list()`

*Сигнатура:*

```python
def flush_list() -> None
```

Функция «flush list». Возвращает `None`. Вызывается из: `markdown_to_html`. Структура: ветвлений: 1, строк: 5.

## Кто использует

- [`gui.shell`](../shell.md)
