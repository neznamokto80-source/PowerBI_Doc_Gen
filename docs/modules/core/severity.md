# `core/severity.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.severity`

**Назначение:** Классификация изменений по критичности.

## Описание

Классификация изменений по критичности.

Сравнение отвечает «что изменилось», но не «можно ли это катить». Правила
здесь отвечают на второй вопрос: ломающее, потенциально ломающее, безопасное.
Учитывается использование объекта в отчёте: удаление используемого столбца
опаснее удаления описания.

Модуль не зависит от ``core.diff`` (чтобы не было цикла импортов): изменениe
приходит строками «Добавлено / Удалено / Изменено / Переименовано».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from typing import Any, Dict, Iterable, List, Optional, Sequence, Set`

**Модули проекта:**

- from [`core.lineage`](lineage.md) import RELATION_SHOWS, RELATION_USES, TYPE_VISUAL
- from [`core.schema`](schema.md) import AnalysisResult

## Константы

| Имя | Значение |
| --- | --- |
| `BREAKING` | `'Ломающее'` |
| `POTENTIAL` | `'Потенциально ломающее'` |
| `SAFE` | `'Безопасное'` |
| `LEVELS` | `(BREAKING, POTENTIAL, SAFE)` |
| `LEVEL_ORDER` | `{BREAKING: 0, POTENTIAL: 1, SAFE: 2}` |
| `MODEL_SECTIONS` | `{'Таблицы', 'Столбцы таблиц', 'Меры', 'Источники M', 'Связи', 'Роли безопасности` |
| `SEMANTIC_FIELDS` | `{'Формула', 'Выражение', 'Правила', 'Тип данных', 'Связь', 'Состояние', 'Направл` |
| `ADDED` | `'Добавлено'` |
| `REMOVED` | `'Удалено'` |
| `CHANGED` | `'Изменено'` |
| `RENAMED` | `'Переименовано'` |

## `visual_usage()`

*Сигнатура:*

```python
def visual_usage(result: Optional[AnalysisResult]) -> Set[str]
```

ID объектов, которые используются в визуалах (или в их фильтрах).

## `label_node_ids()`

*Сигнатура:*

```python
def label_node_ids(result: Optional[AnalysisResult], label: str) -> List[str]
```

ID узлов графа по подписи объекта документации.

## `is_used()`

*Сигнатура:*

```python
def is_used(result: Optional[AnalysisResult], label: str, used: Set[str]) -> bool
```

Используется ли объект с такой подписью в визуалах.

## `classify()`

*Сигнатура:*

```python
def classify(change: str, section: str, field_name: str, used_before: bool=False, used_after: bool=False) -> str
```

Уровень критичности одной строки изменения.

## `levels_for_row()`

*Сигнатура:*

```python
def levels_for_row(row: Sequence[Any]) -> str
```

Уровень из строки изменения (шестая колонка), если он есть.

## `summarize()`

*Сигнатура:*

```python
def summarize(levels: Iterable[str]) -> Dict[str, int]
```

Счётчики по уровням.

## `worst()`

*Сигнатура:*

```python
def worst(levels: Iterable[str]) -> str
```

Самый опасный уровень набора.

## `labels_for_summary()`

*Сигнатура:*

```python
def labels_for_summary(levels: Iterable[str]) -> str
```

Функция «labels for summary». Принимает: `levels`. Возвращает `str`. Вызывает: `summarize`. Структура: строк: 4.

## `change_level()`

*Сигнатура:*

```python
def change_level(result_old: Optional[AnalysisResult], result_new: Optional[AnalysisResult], change: str, section: str, field_name: str, label: str, old_used: Optional[Set[str]]=None, new_used: Optional[Set[str]]=None) -> str
```

Уровень с учётом того, где искать использование объекта.

## Кто использует

- [`core.ci_check`](ci_check.md)
- [`core.diff`](diff.md)
- [`core.html_diff`](html_diff.md)
- [`gui.views.diff`](../gui/views/diff.md)
- [`tests.test_release`](../tests/test_release.md)
