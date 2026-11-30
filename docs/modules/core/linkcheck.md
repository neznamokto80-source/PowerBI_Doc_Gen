# `core/linkcheck.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.linkcheck`

**Назначение:** Самопроверка ссылок и якорей выгруженного документа.

## Описание

Самопроверка ссылок и якорей выгруженного документа.

Битые переходы в документации находились только на реальных файлах: пустой
``id`` визуала в ``Report/Layout`` и служебный ``field_id = "field"``. Здесь
проверяется весь класс дефектов сразу — пустой id, дубликат id и ссылка без
цели, — чтобы экспортёр сообщал о них, а не отдавал молча документ с
неработающими переходами.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import re`
- `from collections import Counter`
- `from typing import Iterable, List, Sequence`

## Константы

| Имя | Значение |
| --- | --- |
| `MAX_REPORTED` | `10` |
| `HTML_ID` | `re.compile('\\bid="([^"]*)"')` |
| `HTML_HREF` | `re.compile('\\bhref="#([^"]*)"')` |

## `_unique()`

*Сигнатура:*

```python
def _unique(items: Iterable[str]) -> List[str]
```

Вспомогательная функция «unique». Принимает: `items`. Возвращает `List[str]`. Вызывается из: `check_targets`. Структура: ветвлений: 1, циклов: 1, строк: 6.

## `check_targets()`

*Сигнатура:*

```python
def check_targets(ids: Sequence[str], hrefs: Sequence[str]) -> List[str]
```

Проблемы набора якорей и ссылок на них (``hrefs`` — без «#»).

## `check_html()`

*Сигнатура:*

```python
def check_html(html: str) -> List[str]
```

Проблемы ссылок в готовом HTML-фрагменте.

## Кто использует

- [`core.diff`](diff.md)
- [`core.export_html`](export_html.md)
- [`tests.test_linkcheck`](../tests/test_linkcheck.md)
