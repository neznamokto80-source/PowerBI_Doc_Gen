# `core/diff_map.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.diff_map`

**Назначение:** Карта изменений на макете листа.

## Описание

Карта изменений на макете листа.

Поверх позиционного макета подсвечиваются изменённые визуалы: добавленные —
зелёным, изменённые — жёлтым, удалённые — красным. Для Excel — таблица
«Лист · Статус · Визуал · Что изменилось · Положение».

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import html`
- `from dataclasses import dataclass`
- `from typing import Any, Dict, List, Tuple`

**Модули проекта:**

- from [`core.diff`](diff.md) import ADDED, CHANGED, REMOVED
- from [`core.mockup_positional`](mockup_positional.md) import Box, page_boxes
- from [`core.schema`](schema.md) import PageDoc

## Константы

| Имя | Значение |
| --- | --- |
| `MAP_NAME` | `'Карта изменений'` |
| `STATUS_COLORS` | `{ADDED: ('#e2efda', '#548235'), CHANGED: ('#fff2cc', '#bf9000'), REMOVED: ('#fce` |

## Класс `VisualChange`

*Декораторы:* `@dataclass`

Изменение визуала на листе.

## `_visual_key()`

*Сигнатура:*

```python
def _visual_key(page: PageDoc, visual: Any) -> Tuple[Any, ...]
```

Ключ визуала — тот же, что в сравнении: заголовок или место.

## `_fields_signature()`

*Сигнатура:*

```python
def _fields_signature(visual: Any) -> str
```

Вспомогательная функция «fields signature». Принимает: `visual`. Возвращает `str`. Вызывается из: `_diff_detail`. Структура: строк: 2.

## `_diff_detail()`

*Сигнатура:*

```python
def _diff_detail(old: Any, new: Any) -> str
```

Вспомогательная функция «diff detail». Принимает: `old`, `new`. Возвращает `str`. Вызывает: `_fields_signature`. Вызывается из: `page_changes`. Структура: ветвлений: 4, строк: 11.

## `_indexed()`

*Сигнатура:*

```python
def _indexed(page: PageDoc) -> Dict[Tuple[Any, ...], Tuple[Any, Box]]
```

Визуалы листа с блоками макета: ключ → (визуал, блок).

## `page_changes()`

*Сигнатура:*

```python
def page_changes(diff: Any) -> List[Tuple[PageDoc, List[VisualChange]]]
```

Изменения по листам: ``(лист, изменения)``.

Лист берётся из новой версии; полностью удалённый лист — из старой,
чтобы его визуалы тоже попали на карту.

## `has_changes()`

*Сигнатура:*

```python
def has_changes(diff: Any) -> bool
```

Функция «has changes»: проверяет. Принимает: `diff`. Возвращает `bool`. Вызывает: `page_changes`. Вызывается из: `_on_done`. Структура: строк: 2.

## `_escape()`

*Сигнатура:*

```python
def _escape(text: Any) -> str
```

Вспомогательная функция «escape». Принимает: `text`. Возвращает `str`. Вызывается из: `_block_html`, `_bookmark_badge`, `_bookmark_chips`, `_button_body`, `_cell_html`. Структура: строк: 2.

## `render_html()`

*Сигнатура:*

```python
def render_html(diff: Any) -> str
```

HTML карты изменений: контейнеры листов с подсвеченными блоками.

## `excel_rows()`

*Сигнатура:*

```python
def excel_rows(diff: Any) -> List[List[Any]]
```

Строки листа «Карта изменений» для Excel.

## `build_section()`

*Сигнатура:*

```python
def build_section(diff: Any)
```

Раздел карты изменений для Excel-книги сравнения.

## Кто использует

- [`core.export_excel`](export_excel.md)
- [`gui.views.diff`](../gui/views/diff.md)
- [`tests.test_advanced_diff`](../tests/test_advanced_diff.md)
