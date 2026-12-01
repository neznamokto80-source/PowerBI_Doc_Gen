# `core/audit.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.audit`

**Назначение:** Аудит качества модели: что сделано рискованно или неполно.

## Описание

Аудит качества модели: что сделано рискованно или неполно.

Документация показывает «что дополнить»; аудит отвечает на вопрос «что
сделано рискованно»: меры без формата, скрытые поля в визуалах,
двунаправленные связи, дубли DAX, отсутствие таблицы дат, RLS без покрытия,
«сиротские» связи.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from collections import defaultdict`
- `from dataclasses import dataclass`
- `from typing import Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import AnalysisResult

## Константы

| Имя | Значение |
| --- | --- |
| `CRITICAL` | `'Критично'` |
| `WARNING` | `'Предупреждение'` |
| `ADVICE` | `'Совет'` |
| `LEVEL_ORDER` | `{CRITICAL: 0, WARNING: 1, ADVICE: 2}` |
| `_DATE_TABLE` | `re.compile('(date\|дата\|calendar\|календар)', re.IGNORECASE)` |

## Класс `Finding`

*Декораторы:* `@dataclass`

Замечание аудита.

### Методы

#### `row()`

*Сигнатура:*

```python
def row(self) -> List[str]
```

Функция «row». Возвращает `List[str]`. Вызывается из: `_focus_row`, `delete_rows`, `rows`. Структура: строк: 2.

## `_norm_dax()`

*Сигнатура:*

```python
def _norm_dax(expression: str) -> str
```

Выражение без пробелов и регистра — для поиска дублей.

## `_hidden_index()`

*Сигнатура:*

```python
def _hidden_index(result: AnalysisResult) -> Dict[str, bool]
```

Вспомогательная функция «hidden index». Принимает: `result`. Возвращает `Dict[str, bool]`. Вызывается из: `audit_model`. Структура: циклов: 3, строк: 8.

## `audit_model()`

*Сигнатура:*

```python
def audit_model(result: AnalysisResult) -> List[Finding]
```

Полный аудит модели.

## Вложенные функции

*Вложена в:* `audit_model`

### `_is_calculated()`

*Сигнатура:*

```python
def _is_calculated(item) -> bool
```

Вспомогательная функция «is calculated»: проверяет. Принимает: `item`. Возвращает `bool`. Вызывается из: `audit_model`. Структура: ветвлений: 1, строк: 5.

## Кто использует

- [`tests.test_release`](../tests/test_release.md)
