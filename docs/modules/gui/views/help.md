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
- `import urllib.parse`

**Внешние пакеты:**

- `from PyQt5.QtCore import QRectF, Qt, QUrl, pyqtSignal`
- `from PyQt5.QtGui import QDesktopServices, QFont, QPainter, QPainterPath, QPixmap, QTextCursor, QTextOption`
- `from PyQt5.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTabWidget, QTextBrowser, QTextEdit, QVBoxLayout, QWidget`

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

## `resolve_doc_link()`

*Сигнатура:*

```python
def resolve_doc_link(base_file: str, target: str, root: str) -> str
```

Файл документа по относительной ссылке из Markdown.

Ссылки в технической документации относительные (``modules/core/diff.md``,
``../../TECHNICAL.md``), а ссылка на папку означает её ``index.md``.
Возвращается пустая строка, если цели нет или это внешняя ссылка.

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

## Класс `DocBrowser`

*Базовые классы:* `QTextBrowser`

Markdown-документ с переходами по ссылкам и историей назад.

``QTextBrowser`` без базы не открывает относительные ссылки, а с
``setOpenExternalLinks(True)`` отправляет их во внешний браузер — там
получается пустая страница. Здесь ссылки разрешаются относительно
текущего файла и открываются в том же окне.

**Атрибуты класса:**

- `historyChanged = pyqtSignal()`
- `pathChanged = pyqtSignal(str)`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, root: str, parent=None)
```

Вспомогательная функция «init»: инициализирует. Принимает: `root`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: строк: 9.

#### `current_path()`

`@property` — *Сигнатура:*

```python
def current_path(self) -> str
```

Функция «current path». Возвращает `str`. Структура: строк: 2.

#### `can_go_back()`

`@property` — *Сигнатура:*

```python
def can_go_back(self) -> bool
```

Функция «can go back». Возвращает `bool`. Структура: строк: 2.

#### `set_doc_style()`

*Сигнатура:*

```python
def set_doc_style(self, css: str) -> None
```

Стиль документа сохраняется и применяется при каждом переходе.

#### `open_file()`

*Сигнатура:*

```python
def open_file(self, path: str, record: bool=True) -> bool
```

Открыть Markdown-файл; при ``record`` пополнить историю.

#### `back()`

*Сигнатура:*

```python
def back(self) -> None
```

Вернуться к предыдущему документу.

#### `_on_anchor()`

*Сигнатура:*

```python
def _on_anchor(self, url: QUrl) -> None
```

Ссылка внутри документа: файл, якорь или внешний адрес.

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

Вспомогательная функция «build ui»: строит. Что делает: создаёт `QVBoxLayout`, `QLabel`, `QTabWidget`, `DocBrowser`. Возвращает `None`. Вызывает: `_create_browser`, `_style_browser`, `_create_developer_tab`. Действия: добавляет вкладку. Вызывается из: `__init__`. Структура: строк: 59.

#### `_create_browser()`

*Сигнатура:*

```python
def _create_browser(self) -> QTextBrowser
```

Вспомогательная функция «create browser»: создаёт. Что делает: создаёт `QTextBrowser`. Возвращает `QTextBrowser`. Вызывает: `_style_browser`. Вызывается из: `_build_ui`. Структура: строк: 6.

#### `_style_browser()`

`@staticmethod` — *Сигнатура:*

```python
def _style_browser(browser: QTextBrowser) -> None
```

Вспомогательная функция «style browser». Что делает: создаёт `QFont`. Принимает: `browser`. Возвращает `None`. Вызывается из: `_build_ui`, `_create_browser`. Структура: строк: 5.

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

Вспомогательная функция «apply doc style»: применяет. Возвращает `None`. Вызывает: `_is_light`, `set_doc_style`. Вызывается из: `apply_theme`, `refresh`. Структура: ветвлений: 1, циклов: 1, строк: 6.

#### `_update_back_state()`

*Сигнатура:*

```python
def _update_back_state(self) -> None
```

Вспомогательная функция «update back state»: обновляет. Возвращает `None`. Вызывается из: `refresh`. Структура: строк: 2.

#### `_update_doc_path()`

*Сигнатура:*

```python
def _update_doc_path(self, path: str) -> None
```

Показать путь открытого документа — видно, где находишься.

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
- [`tests.test_help_links`](../../tests/test_help_links.md)
