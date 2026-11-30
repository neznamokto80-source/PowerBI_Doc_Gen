# `core/impact.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.impact`

**Назначение:** Анализ влияния изменений: «что сломается» по графу зависимостей.

## Описание

Анализ влияния изменений: «что сломается» по графу зависимостей.

Для каждого удалённого, изменённого или переименованного объекта берутся
зависимые от него меры, столбцы и визуалы. Удалённые объекты ищутся в графе
старой версии (именно там ещё есть связи), изменённые — в новой.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from typing import Any, Dict, List, Optional, Set, Tuple`

**Модули проекта:**

- from [`core.diff`](diff.md) import CHANGED, REMOVED, RENAMED, SUMMARY_NAME
- from [`core.document`](document.md) import Section
- from [`core.lineage`](lineage.md) import RELATION_CONTAINS, RELATION_SUPPLY
- from [`core.schema`](schema.md) import AnalysisResult, section_anchor

## Константы

| Имя | Значение |
| --- | --- |
| `IMPACT_NAME` | `'Влияние изменений'` |
| `HEADERS` | `['Изменённый объект', 'Что затронуто', 'Тип изменения', 'Как проявляется']` |
| `MAX_ROWS` | `300` |

## `_label_index()`

*Сигнатура:*

```python
def _label_index(result: AnalysisResult) -> Dict[str, List[str]]
```

Подписи объектов → ID узлов графа.

Документация подписывает столбцы как ``Таблица[Столбец]``, а в графе имя
узла — только имя столбца, поэтому нужен отдельный индекс.

## `_find_nodes()`

*Сигнатура:*

```python
def _find_nodes(index: Dict[str, List[str]], label: str) -> List[str]
```

Вспомогательная функция «find nodes»: ищет. Принимает: `index`, `label`. Возвращает `List[str]`. Вызывается из: `build_impact_section`. Структура: строк: 3.

## `_affected()`

*Сигнатура:*

```python
def _affected(graph: Any, node_id: str) -> List[Tuple[str, str, str]]
```

Зависимые объекты: ``(ID, подпись, чем связано)``.

## `build_impact_section()`

*Сигнатура:*

```python
def build_impact_section(diff: Any) -> Optional[Section]
```

Раздел «Влияние изменений» или ``None``, если влияния нет.

## Вложенные функции

*Вложена в:* `_label_index`

### `add()`

*Сигнатура:*

```python
def add(label: str, node_id: str) -> None
```

Функция «add»: добавляет. Принимает: `label`, `node_id`. Возвращает `None`. Вызывается из: `_affected`, `_collect_callers`, `_compare_block`, `_compare_section`, `_contents_section`. Структура: ветвлений: 1, строк: 4.

## Кто использует

- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
