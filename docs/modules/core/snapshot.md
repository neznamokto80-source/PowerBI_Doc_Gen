# `core/snapshot.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.snapshot`

**Назначение:** Снапшот разбора в JSON: хранение модели и сравнение версий по файлам.

## Описание

Снапшот разбора в JSON: хранение модели и сравнение версий по файлам.

Снапшот — стабильный текстовый снимок уже разобранного отчёта: модель, слой
отчёта и предупреждения. Его можно положить в репозиторий и ревьюить через
``git diff``, а также сравнивать с новым разбором — без повторного чтения
``.pbit``/``.pbix``.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import json`
- `import os`
- `from datetime import datetime`
- `from typing import Any, Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import AnalysisResult, ColumnDoc, ConditionalFormatDoc, ExpressionDoc, MeasureDoc, ModelDoc, PageDoc, PartitionDoc, RelationshipDoc, ReportDoc, RoleDoc, StorageStatDoc, TableDoc, TablePermissionDoc, VisualDoc, VisualFieldDoc, VisualFilterDoc

## Константы

| Имя | Значение |
| --- | --- |
| `FORMAT` | `'powerbi-docgen-snapshot'` |
| `VERSION` | `1` |

## Класс `SnapshotError`

*Базовые классы:* `ValueError`

Файл не является снапшотом PowerBI DocGen.

## `_partition()`

*Сигнатура:*

```python
def _partition(part: PartitionDoc) -> Dict[str, Any]
```

Вспомогательная функция «partition». Принимает: `part`. Возвращает `Dict[str, Any]`. Вызывается из: `_table`. Структура: строк: 3.

## `_column()`

*Сигнатура:*

```python
def _column(column: ColumnDoc) -> Dict[str, Any]
```

Вспомогательная функция «column». Принимает: `column`. Возвращает `Dict[str, Any]`. Вызывается из: `_table`. Структура: строк: 15.

## `_measure()`

*Сигнатура:*

```python
def _measure(measure: MeasureDoc) -> Dict[str, Any]
```

Вспомогательная функция «measure». Принимает: `measure`. Возвращает `Dict[str, Any]`. Вызывается из: `_table`. Структура: строк: 12.

## `_table()`

*Сигнатура:*

```python
def _table(table: TableDoc) -> Dict[str, Any]
```

Вспомогательная функция «table». Принимает: `table`. Возвращает `Dict[str, Any]`. Вызывает: `_column`, `_measure`, `_partition`. Вызывается из: `_block`, `to_dict`. Структура: строк: 11.

## `_relationship()`

*Сигнатура:*

```python
def _relationship(relation: RelationshipDoc) -> Dict[str, Any]
```

Вспомогательная функция «relationship». Принимает: `relation`. Возвращает `Dict[str, Any]`. Вызывается из: `to_dict`. Структура: строк: 12.

## `_expression()`

*Сигнатура:*

```python
def _expression(expression: ExpressionDoc) -> Dict[str, Any]
```

Вспомогательная функция «expression». Принимает: `expression`. Возвращает `Dict[str, Any]`. Вызывается из: `to_dict`. Структура: строк: 10.

## `_role()`

*Сигнатура:*

```python
def _role(role: RoleDoc) -> Dict[str, Any]
```

Вспомогательная функция «role». Принимает: `role`. Возвращает `Dict[str, Any]`. Вызывается из: `to_dict`. Структура: строк: 10.

## `_storage()`

*Сигнатура:*

```python
def _storage(item: StorageStatDoc) -> Dict[str, Any]
```

Вспомогательная функция «storage». Принимает: `item`. Возвращает `Dict[str, Any]`. Вызывается из: `to_dict`. Структура: строк: 9.

## `_visual_field()`

*Сигнатура:*

```python
def _visual_field(item: VisualFieldDoc) -> Dict[str, Any]
```

Вспомогательная функция «visual field». Принимает: `item`. Возвращает `Dict[str, Any]`. Вызывается из: `_visual`. Структура: строк: 11.

## `_visual_filter()`

*Сигнатура:*

```python
def _visual_filter(item: VisualFilterDoc) -> Dict[str, Any]
```

Вспомогательная функция «visual filter». Принимает: `item`. Возвращает `Dict[str, Any]`. Вызывается из: `_page`, `_visual`. Структура: строк: 7.

## `_visual()`

*Сигнатура:*

```python
def _visual(visual: VisualDoc) -> Dict[str, Any]
```

Вспомогательная функция «visual». Принимает: `visual`. Возвращает `Dict[str, Any]`. Вызывает: `_visual_field`, `_visual_filter`. Вызывается из: `_page`. Структура: строк: 16.

## `_page()`

*Сигнатура:*

```python
def _page(page: PageDoc) -> Dict[str, Any]
```

Вспомогательная функция «page». Принимает: `page`. Возвращает `Dict[str, Any]`. Вызывает: `_visual`, `_visual_filter`. Вызывается из: `to_dict`. Структура: строк: 12.

## `_conditional_format()`

*Сигнатура:*

```python
def _conditional_format(item: ConditionalFormatDoc) -> Dict[str, Any]
```

Вспомогательная функция «conditional format». Принимает: `item`. Возвращает `Dict[str, Any]`. Вызывается из: `to_dict`. Структура: строк: 9.

## `to_dict()`

*Сигнатура:*

```python
def to_dict(result: AnalysisResult) -> Dict[str, Any]
```

Снимок разбора в виде, пригодном для ``json.dump``.

## `_text()`

*Сигнатура:*

```python
def _text(value: Any) -> str
```

Вспомогательная функция «text». Принимает: `value`. Возвращает `str`. Вызывается из: `_fill_expressions`, `_fill_measures`, `_fill_roles`, `_fill_tables`, `_read_column`. Структура: ветвлений: 1, строк: 2.

## `_number()`

*Сигнатура:*

```python
def _number(value: Any, default: float=0.0) -> float
```

Вспомогательная функция «number». Принимает: `value`, `default`. Возвращает `float`. Вызывается из: `_fill_storage`, `_read_page`, `_read_storage`, `_read_visual`, `_read_visual_field`. Структура: строк: 5.

## `_as_dict()`

*Сигнатура:*

```python
def _as_dict(value: Any) -> Dict[str, Any]
```

Вспомогательная функция «as dict». Принимает: `value`. Возвращает `Dict[str, Any]`. Вызывается из: `_read_page`, `_read_role`, `_read_table`, `_read_visual`, `from_dict`. Структура: ветвлений: 1, строк: 2.

## `_as_list()`

*Сигнатура:*

```python
def _as_list(value: Any) -> List[Any]
```

Вспомогательная функция «as list». Принимает: `value`. Возвращает `List[Any]`. Вызывается из: `_read_page`, `_read_role`, `_read_table`, `_read_visual`, `from_dict`. Структура: ветвлений: 1, строк: 2.

## `_read_partition()`

*Сигнатура:*

```python
def _read_partition(data: Dict[str, Any]) -> PartitionDoc
```

Вспомогательная функция «read partition»: читает. Что делает: создаёт `PartitionDoc`. Принимает: `data`. Возвращает `PartitionDoc`. Вызывает: `_text`. Вызывается из: `_read_table`. Структура: строк: 7.

## `_read_column()`

*Сигнатура:*

```python
def _read_column(data: Dict[str, Any]) -> ColumnDoc
```

Вспомогательная функция «read column»: читает. Что делает: создаёт `ColumnDoc`. Принимает: `data`. Возвращает `ColumnDoc`. Вызывает: `_text`. Вызывается из: `_read_table`. Структура: строк: 15.

## `_read_measure()`

*Сигнатура:*

```python
def _read_measure(data: Dict[str, Any]) -> MeasureDoc
```

Вспомогательная функция «read measure»: читает. Что делает: создаёт `MeasureDoc`. Принимает: `data`. Возвращает `MeasureDoc`. Вызывает: `_text`. Вызывается из: `_read_table`. Структура: строк: 12.

## `_read_table()`

*Сигнатура:*

```python
def _read_table(data: Dict[str, Any]) -> TableDoc
```

Вспомогательная функция «read table»: читает. Что делает: создаёт `TableDoc`. Принимает: `data`. Возвращает `TableDoc`. Вызывает: `_text`, `_read_column`, `_as_dict`, `_as_list`, `_read_measure`, `_read_partition`. Вызывается из: `from_dict`. Структура: строк: 14.

## `_read_relationship()`

*Сигнатура:*

```python
def _read_relationship(data: Dict[str, Any]) -> RelationshipDoc
```

Вспомогательная функция «read relationship»: читает. Что делает: создаёт `RelationshipDoc`. Принимает: `data`. Возвращает `RelationshipDoc`. Вызывает: `_text`. Вызывается из: `from_dict`. Структура: строк: 12.

## `_read_expression()`

*Сигнатура:*

```python
def _read_expression(data: Dict[str, Any]) -> ExpressionDoc
```

Вспомогательная функция «read expression»: читает. Что делает: создаёт `ExpressionDoc`. Принимает: `data`. Возвращает `ExpressionDoc`. Вызывает: `_text`. Вызывается из: `from_dict`. Структура: строк: 10.

## `_read_role()`

*Сигнатура:*

```python
def _read_role(data: Dict[str, Any]) -> RoleDoc
```

Вспомогательная функция «read role»: читает. Что делает: создаёт `TablePermissionDoc`, `RoleDoc`. Принимает: `data`. Возвращает `RoleDoc`. Вызывает: `_text`, `_as_dict`, `_as_list`. Вызывается из: `from_dict`. Структура: строк: 13.

## `_read_storage()`

*Сигнатура:*

```python
def _read_storage(data: Dict[str, Any]) -> StorageStatDoc
```

Вспомогательная функция «read storage»: читает. Что делает: создаёт `StorageStatDoc`. Принимает: `data`. Возвращает `StorageStatDoc`. Вызывает: `_text`, `_number`. Вызывается из: `from_dict`. Структура: строк: 9.

## `_read_visual_field()`

*Сигнатура:*

```python
def _read_visual_field(data: Dict[str, Any]) -> VisualFieldDoc
```

Вспомогательная функция «read visual field»: читает. Что делает: создаёт `VisualFieldDoc`. Принимает: `data`. Возвращает `VisualFieldDoc`. Вызывает: `_text`, `_number`. Вызывается из: `_read_visual`. Структура: строк: 11.

## `_read_visual_filter()`

*Сигнатура:*

```python
def _read_visual_filter(data: Dict[str, Any]) -> VisualFilterDoc
```

Вспомогательная функция «read visual filter»: читает. Что делает: создаёт `VisualFilterDoc`. Принимает: `data`. Возвращает `VisualFilterDoc`. Вызывает: `_text`. Вызывается из: `_read_page`, `_read_visual`. Структура: строк: 7.

## `_read_visual()`

*Сигнатура:*

```python
def _read_visual(data: Dict[str, Any]) -> VisualDoc
```

Вспомогательная функция «read visual»: читает. Что делает: создаёт `VisualDoc`. Принимает: `data`. Возвращает `VisualDoc`. Вызывает: `_text`, `_number`, `_read_visual_field`, `_as_dict`, `_as_list`, `_read_visual_filter`. Вызывается из: `_read_page`. Структура: строк: 18.

## `_read_page()`

*Сигнатура:*

```python
def _read_page(data: Dict[str, Any]) -> PageDoc
```

Вспомогательная функция «read page»: читает. Что делает: создаёт `PageDoc`. Принимает: `data`. Возвращает `PageDoc`. Вызывает: `_text`, `_number`, `_read_visual`, `_as_dict`, `_as_list`, `_read_visual_filter`. Вызывается из: `from_dict`. Структура: строк: 14.

## `_read_conditional_format()`

*Сигнатура:*

```python
def _read_conditional_format(data: Dict[str, Any]) -> ConditionalFormatDoc
```

Вспомогательная функция «read conditional format»: читает. Что делает: создаёт `ConditionalFormatDoc`. Принимает: `data`. Возвращает `ConditionalFormatDoc`. Вызывает: `_text`. Вызывается из: `from_dict`. Структура: строк: 9.

## `from_dict()`

*Сигнатура:*

```python
def from_dict(data: Dict[str, Any]) -> AnalysisResult
```

Собрать результат анализа из снапшота.

Если в снимке нет ID (например, он собран вручную), они присваиваются
заново; граф lineage всегда строится по модели, чтобы сравнение и
анализ влияния работали так же, как для исходного файла.

## `save_snapshot()`

*Сигнатура:*

```python
def save_snapshot(result: AnalysisResult, path: str) -> str
```

Записать снапшот в UTF-8 JSON и вернуть путь.

## `load_snapshot()`

*Сигнатура:*

```python
def load_snapshot(path: str) -> AnalysisResult
```

Прочитать снапшот; ``SnapshotError`` — если это не снапшот.

## `is_snapshot()`

*Сигнатура:*

```python
def is_snapshot(path: str) -> bool
```

Похож ли файл на снапшот (по расширению и полю ``format``).

## `default_snapshot_name()`

*Сигнатура:*

```python
def default_snapshot_name(result: AnalysisResult) -> str
```

Стабильное имя снапшота — удобно для репозитория и ``git diff``.

## `snapshot_stamp()`

*Сигнатура:*

```python
def snapshot_stamp() -> str
```

Отметка времени для ручных снимков.

## Кто использует

- [`gui.views.diff`](../gui/views/diff.md)
- [`gui.views.export`](../gui/views/export.md)
- [`gui.worker`](../gui/worker.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
- [`tests.test_release`](../tests/test_release.md)
