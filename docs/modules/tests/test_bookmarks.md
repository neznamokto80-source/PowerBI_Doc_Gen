# `tests/test_bookmarks.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_bookmarks`

**Назначение:** Закладки отчёта: разбор ``config.bookmarks`` и раздел документа.

## Описание

Закладки отчёта: разбор ``config.bookmarks`` и раздел документа.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`

**Модули проекта:**

- from [`core.document`](../core/document.md) import build_sections
- from [`core.mockup_positional`](../core/mockup_positional.md) import _apply_alternative_groups, render_html
- from [`core.schema`](../core/schema.md) import BookmarkDoc, PageDoc, VisualDoc

## `test_bookmark_parsed_with_page_visibility_and_filters()`

*Сигнатура:*

```python
def test_bookmark_parsed_with_page_visibility_and_filters(bookmark_result)
```

Закладка: лист, скрытые/показанные визуалы, фильтры и цели.

## `test_bookmark_is_linked_to_page_and_visuals()`

*Сигнатура:*

```python
def test_bookmark_is_linked_to_page_and_visuals(bookmark_result)
```

Закладка видна у листа и у обоих визуалов, чью видимость меняет.

## `test_bookmark_section_in_document()`

*Сигнатура:*

```python
def test_bookmark_section_in_document(bookmark_result)
```

Раздел «Закладки» есть и перечисляет, что меняет закладка.

## `test_no_bookmark_section_without_bookmarks()`

*Сигнатура:*

```python
def test_no_bookmark_section_without_bookmarks(sample_result)
```

У отчёта без закладок раздела нет.

## `test_bookmark_group_and_children_are_parsed()`

*Сигнатура:*

```python
def test_bookmark_group_and_children_are_parsed(grouped_bookmark_result)
```

Группа без своего состояния не теряется, а получает детей.

## `test_mockup_shows_only_group_control()`

*Сигнатура:*

```python
def test_mockup_shows_only_group_control(grouped_bookmark_result)
```

На макете один переключатель группы, без дочерних кнопок.

## `test_alternative_groups_switch_by_layer()`

*Сигнатура:*

```python
def test_alternative_groups_switch_by_layer()
```

Закладка с несколькими группами переключает их, не трогая остальное.

## `test_bookmark_group_in_document_has_children()`

*Сигнатура:*

```python
def test_bookmark_group_in_document_has_children(grouped_bookmark_result)
```

В разделе документа группа стоит над своими составляющими.

## Кто использует

Модуль не импортируется другими модулями проекта.
