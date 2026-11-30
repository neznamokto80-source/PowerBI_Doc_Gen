# `core/pbix_reader.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.pbix_reader`

**Назначение:** Адаптер ``.pbix`` → :class:`ModelDoc` на основе ``pbixray``.

## Описание

Адаптер ``.pbix`` → :class:`ModelDoc` на основе ``pbixray``.

PBIX — это архив с семантической моделью, слоя отчёта в нём нет: страницы,
визуалы и макет недоступны. Поэтому адаптер наполняет только модель, а
отчёт помечается как отсутствующий.

``pbixray`` меняет наборы колонок между версиями, поэтому все обращения к
таблицам идут через ``_field`` с несколькими вариантами имени.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from typing import Any, Dict, List`

**Модули проекта:**

- from [`core.schema`](schema.md) import ColumnDoc, ExpressionDoc, MeasureDoc, ModelDoc, RelationshipDoc, RoleDoc, StorageStatDoc, TableDoc, TablePermissionDoc, as_multiline

## Класс `PbixReadError`

*Базовые классы:* `Exception`

Не удалось прочитать модель .pbix.

## `_field()`

*Сигнатура:*

```python
def _field(row: Dict[str, Any], *names: str, default: Any='') -> Any
```

Первое непустое поле строки из списка вариантов имени.

## `_records()`

*Сигнатура:*

```python
def _records(frame: Any) -> List[Dict[str, Any]]
```

DataFrame (или None) в список словарей.

## `_text()`

*Сигнатура:*

```python
def _text(value: Any) -> str
```

Вспомогательная функция «text». Принимает: `value`. Возвращает `str`. Вызывает: `as_multiline`. Вызывается из: `_fill_expressions`, `_fill_measures`, `_fill_roles`, `_fill_tables`, `_read_column`. Структура: строк: 2.

## `_number()`

*Сигнатура:*

```python
def _number(value: Any) -> int
```

Вспомогательная функция «number». Принимает: `value`. Возвращает `int`. Вызывается из: `_fill_storage`, `_read_page`, `_read_storage`, `_read_visual`, `_read_visual_field`. Структура: строк: 5.

## `read_pbix()`

*Сигнатура:*

```python
def read_pbix(path: str, on_disk: bool=False) -> ModelDoc
```

Прочитать модель ``.pbix`` через ``pbixray``.

## `_fill_metadata()`

*Сигнатура:*

```python
def _fill_metadata(model: ModelDoc, reader: Any) -> None
```

Совместимость и культура из ``metadata``.

## `_fill_tables()`

*Сигнатура:*

```python
def _fill_tables(model: ModelDoc, reader: Any) -> None
```

Таблицы и столбцы из ``schema``/``metadata``.

## `_fill_measures()`

*Сигнатура:*

```python
def _fill_measures(model: ModelDoc, reader: Any) -> None
```

Меры с DAX.

## `_fill_relationships()`

*Сигнатура:*

```python
def _fill_relationships(model: ModelDoc, reader: Any) -> None
```

Связи модели.

## `_fill_expressions()`

*Сигнатура:*

```python
def _fill_expressions(model: ModelDoc, reader: Any) -> None
```

Power Query (M) и M-параметры.

## `_fill_roles()`

*Сигнатура:*

```python
def _fill_roles(model: ModelDoc, reader: Any) -> None
```

RLS и OLS.

## `_fill_storage()`

*Сигнатура:*

```python
def _fill_storage(model: ModelDoc, reader: Any) -> None
```

Статистика хранения VertiPaq.

## `pbix_absent_report_reason()`

*Сигнатура:*

```python
def pbix_absent_report_reason() -> str
```

Текст-объяснение для разделов отчёта в PBIX.

## Кто использует

- [`core.analyzer`](analyzer.md)
- [`tests.test_pbix_reader`](../tests/test_pbix_reader.md)
