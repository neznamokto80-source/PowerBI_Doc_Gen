# `gui/context.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.context`

**Назначение:** Общее состояние приложения: тема, текущий результат, путь к файлу.

## Описание

Общее состояние приложения: тема, текущий результат, путь к файлу.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `from typing import Optional`

**Внешние пакеты:**

- `from PyQt5.QtCore import QObject, QSettings, pyqtSignal`

**Модули проекта:**

- from [`core.schema`](../core/schema.md) import AnalysisResult
- from [`gui.themes`](themes.md) import DEFAULT_THEME, THEMES

## Константы

| Имя | Значение |
| --- | --- |
| `DEFAULT_LOG_DIR` | `'C:\\temp'` |

## Класс `AppContext`

*Базовые классы:* `QObject`

Настройки и результат анализа, доступные всем страницам.

**Атрибуты класса:**

- `resultChanged = pyqtSignal()`
- `themeChanged = pyqtSignal(str)`
- `statusMessage = pyqtSignal(str)`

### Методы

#### `__init__()`

*Сигнатура:*

```python
def __init__(self, settings: Optional[QSettings]=None, parent=None)
```

Вспомогательная функция «init»: инициализирует. Что делает: создаёт `QSettings`. Принимает: `settings`, `parent`. Ничего не возвращает. Вызывает: `__init__`. Структура: ветвлений: 1, строк: 9.

#### `theme()`

`@property` — *Сигнатура:*

```python
def theme(self) -> str
```

Функция «theme». Возвращает `str`. Структура: строк: 2.

#### `stylesheet()`

`@property` — *Сигнатура:*

```python
def stylesheet(self) -> str
```

Функция «stylesheet». Возвращает `str`. Структура: строк: 2.

#### `set_theme()`

*Сигнатура:*

```python
def set_theme(self, name: str) -> None
```

Функция «set theme»: устанавливает. Принимает: `name`. Возвращает `None`. Вызывается из: `_apply_theme`. Структура: ветвлений: 1, строк: 6.

#### `set_result()`

*Сигнатура:*

```python
def set_result(self, result: AnalysisResult, source_path: str='') -> None
```

Функция «set result»: устанавливает. Принимает: `result`, `source_path`. Возвращает `None`. Вызывается из: `_on_finished`. Структура: строк: 5.

#### `clear_result()`

*Сигнатура:*

```python
def clear_result(self) -> None
```

Функция «clear result»: очищает. Возвращает `None`. Структура: строк: 5.

#### `has_result()`

`@property` — *Сигнатура:*

```python
def has_result(self) -> bool
```

Функция «has result»: проверяет. Возвращает `bool`. Структура: строк: 2.

#### `title()`

`@property` — *Сигнатура:*

```python
def title(self) -> str
```

Функция «title». Возвращает `str`. Вызывается из: `direction_label`. Структура: строк: 2.

#### `set_title()`

*Сигнатура:*

```python
def set_title(self, value: str) -> None
```

Функция «set title»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_title`. Структура: строк: 2.

#### `export_dir()`

`@property` — *Сигнатура:*

```python
def export_dir(self) -> str
```

Функция «export dir»: выгружает. Возвращает `str`. Структура: ветвлений: 2, строк: 7.

#### `set_export_dir()`

*Сигнатура:*

```python
def set_export_dir(self, value: str) -> None
```

Функция «set export dir»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_dir`. Структура: строк: 2.

#### `_flag()`

*Сигнатура:*

```python
def _flag(self, key: str, default: bool=True) -> bool
```

Вспомогательная функция «flag». Принимает: `key`, `default`. Возвращает `bool`. Вызывается из: `compare`, `detail_log`, `export_excel`, `export_html`, `export_markdown`. Структура: ветвлений: 2, строк: 5.

#### `export_excel()`

`@property` — *Сигнатура:*

```python
def export_excel(self) -> bool
```

Функция «export excel»: выгружает. Возвращает `bool`. Вызывает: `_flag`. Вызывается из: `export_documents`, `test_excel_catalog_link_resolves`, `test_excel_formula_reference_is_hyperlink`, `test_excel_links_between_sections`, `test_excel_mockup_has_grid_and_positional`. Структура: строк: 2.

#### `set_export_excel()`

*Сигнатура:*

```python
def set_export_excel(self, value: bool) -> None
```

Функция «set export excel»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_excel`. Структура: ветвлений: 1, строк: 2.

#### `export_html()`

`@property` — *Сигнатура:*

```python
def export_html(self) -> bool
```

Функция «export html»: выгружает. Возвращает `bool`. Вызывает: `_flag`. Вызывается из: `export_documents`, `test_html_file_written`, `test_html_is_a_source_on_either_side`, `test_html_versions_compare_by_sections`, `test_identical_html_documents_have_no_changes`. Структура: строк: 2.

#### `set_export_html()`

*Сигнатура:*

```python
def set_export_html(self, value: bool) -> None
```

Функция «set export html»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_html`. Структура: ветвлений: 1, строк: 2.

#### `export_markdown()`

`@property` — *Сигнатура:*

```python
def export_markdown(self) -> bool
```

Функция «export markdown»: выгружает. Возвращает `bool`. Вызывает: `_flag`. Вызывается из: `export_documents`, `test_markdown_documentation_export`. Структура: строк: 2.

#### `set_export_markdown()`

*Сигнатура:*

```python
def set_export_markdown(self, value: bool) -> None
```

Функция «set export markdown»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_markdown`. Структура: ветвлений: 1, строк: 2.

#### `mockup_mode()`

`@property` — *Сигнатура:*

```python
def mockup_mode(self) -> str
```

Функция «mockup mode». Возвращает `str`. Структура: ветвлений: 1, строк: 3.

#### `set_mockup_mode()`

*Сигнатура:*

```python
def set_mockup_mode(self, value: str) -> None
```

Функция «set mockup mode»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_mockup`. Структура: строк: 2.

#### `detail_log()`

`@property` — *Сигнатура:*

```python
def detail_log(self) -> bool
```

Детальный лог: части пакета и все действия в папку выгрузки.

#### `set_detail_log()`

*Сигнатура:*

```python
def set_detail_log(self, value: bool) -> None
```

Функция «set detail log»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_detail`. Структура: ветвлений: 1, строк: 2.

#### `detail_dir()`

`@property` — *Сигнатура:*

```python
def detail_dir(self) -> str
```

Папка детального лога (по умолчанию ``C:        emp``).

#### `set_detail_dir()`

*Сигнатура:*

```python
def set_detail_dir(self, value: str) -> None
```

Функция «set detail dir»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_apply_detail_dir`. Структура: строк: 3.

#### `export_focus()`

`@property` — *Сигнатура:*

```python
def export_focus(self) -> str
```

Функция «export focus»: выгружает. Возвращает `str`. Структура: строк: 2.

#### `set_export_focus()`

*Сигнатура:*

```python
def set_export_focus(self, value: str) -> None
```

Функция «set export focus»: устанавливает. Принимает: `value`. Возвращает `None`. Структура: строк: 2.

#### `last_dir()`

`@property` — *Сигнатура:*

```python
def last_dir(self) -> str
```

Функция «last dir». Возвращает `str`. Структура: ветвлений: 1, строк: 5.

#### `set_last_dir()`

*Сигнатура:*

```python
def set_last_dir(self, value: str) -> None
```

Функция «set last dir»: устанавливает. Принимает: `value`. Возвращает `None`. Вызывается из: `_browse`, `_on_finished`, `browse`, `save_current_snapshot`. Структура: строк: 2.

#### `status()`

*Сигнатура:*

```python
def status(self, message: str) -> None
```

Функция «status». Принимает: `message`. Возвращает `None`. Вызывается из: `_applied`, `_on_done`, `_on_failed`, `_on_finished`, `_on_progress`. Структура: строк: 2.

## Кто использует

- [`gui.shell`](shell.md)
- [`run_gui`](../run_gui.md)
