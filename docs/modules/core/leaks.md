# `core/leaks.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.leaks`

**Назначение:** Риски публикации: секреты, токены, локальные пути и PII.

## Описание

Риски публикации: секреты, токены, локальные пути и PII.

Документация выгружается целиком, включая выражения M и DAX. Один
``Web.Contents("...?token=...")`` или путь ``C:\Users\...`` в опубликованном
HTML — реальная утечка, поэтому значения проверяются до выгрузки.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from dataclasses import dataclass`
- `from typing import List, Optional`

**Модули проекта:**

- from [`core.schema`](schema.md) import AnalysisResult

## Константы

| Имя | Значение |
| --- | --- |
| `HIGH` | `'Высокий'` |
| `MEDIUM` | `'Средний'` |
| `LOW` | `'Низкий'` |
| `LEVEL_ORDER` | `{HIGH: 0, MEDIUM: 1, LOW: 2}` |
| `_URL_TOKEN` | `re.compile('[?&](?:token\|api_?key\|apikey\|access_token\|id_token\|sig\|signature\|pas` |
| `_CONNECTION` | `re.compile('\\b(?:Server\|Data Source\|Initial Catalog\|User ID\|Uid\|Password\|Pwd\|Ac` |
| `_SECRET_VALUE` | `re.compile('(?i)\\b(?:password\|passwd\|pwd\|secret\|token\|api[_-]?key)\\s*[:=]\\s*[` |
| `_ACCESS_KEY` | `re.compile('\\b(?:ghp\|gho\|ghs\|github_pat\|xox[abprs]\|AKIA\|ASIA)[A-Za-z0-9_\\-]{8,` |
| `_LOCAL_PATH` | `re.compile('\\b[A-Za-z]:[\\\\/](?:Users\|Documents and Settings)[\\\\/][^\\"\'\\s` |
| `_UNC_PATH` | `re.compile('\\\\\\\\[A-Za-z0-9_.\\-]+\\\\[A-Za-z0-9_$.\\-]+')` |
| `_EMAIL` | `re.compile('\\b[\\w.+-]+@[\\w-]+\\.[A-Za-z]{2,}\\b')` |
| `_SERVER` | `re.compile('\\b(?:srv\|server\|sql\|db\|bi)[-_][A-Za-z0-9_-]{2,}\\b', re.IGNORECASE)` |
| `RULES` | `((HIGH, 'Токен в URL', _URL_TOKEN), (HIGH, 'Строка подключения', _CONNECTION), (` |

## Класс `Risk`

*Декораторы:* `@dataclass`

Найденный риск публикации.

### Методы

#### `row()`

*Сигнатура:*

```python
def row(self) -> List[str]
```

Функция «row». Возвращает `List[str]`. Вызывается из: `_focus_row`, `delete_rows`, `rows`. Структура: строк: 2.

## `scan_text()`

*Сигнатура:*

```python
def scan_text(text: str) -> List[tuple]
```

Найденные правила и фрагменты в одном тексте.

## `_expressions_of()`

*Сигнатура:*

```python
def _expressions_of(result: AnalysisResult)
```

Все тексты модели с подписями объектов и ссылками.

## `find_risks()`

*Сигнатура:*

```python
def find_risks(result: AnalysisResult) -> List[Risk]
```

Все риски публикации по текущему разбору.

## `risks_for()`

*Сигнатура:*

```python
def risks_for(result: AnalysisResult) -> List[Risk]
```

Риски для выгрузки: отредактированные в GUI или найденные заново.

## `has_high_risks()`

*Сигнатура:*

```python
def has_high_risks(result: Optional[AnalysisResult]) -> bool
```

Есть ли риски высокого уровня (для предупреждения перед выгрузкой).

## Кто использует

- [`gui.views.editors`](../gui/views/editors.md)
- [`gui.views.export`](../gui/views/export.md)
- [`tests.test_release`](../tests/test_release.md)
