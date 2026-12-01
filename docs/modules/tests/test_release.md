# `tests/test_release.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [tests](index.md)

**Модуль:** `tests.test_release`

**Назначение:** Критичность, риски публикации, аудит, карта переименований и CI-гейт.

## Описание

Критичность, риски публикации, аудит, карта переименований и CI-гейт.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `from copy import deepcopy`

**Модули проекта:**

- from [`core.audit`](../core/audit.md) import ADVICE, WARNING, audit_model
- from [`core.ci_check`](../core/ci_check.md) import main
- from [`core.leaks`](../core/leaks.md) import HIGH, MEDIUM, find_risks, has_high_risks, scan_text
- from [`core.rename_map`](../core/rename_map.md) import DEFAULT_NAME, load, save
- from [`core.schema`](../core/schema.md) import MeasureDoc, stable_id
- from [`core.severity`](../core/severity.md) import BREAKING, POTENTIAL, SAFE, classify, summarize, worst
- from [`core.snapshot`](../core/snapshot.md) import save_snapshot
- from [`core.textdiff`](../core/textdiff.md) import diff_dax, diff_m_steps, m_steps

## Константы

| Имя | Значение |
| --- | --- |
| `M_OLD` | `'let\n    Источник = Sql.Database("srv", "db"),\n    Отбор = Table.SelectRows(Ис` |
| `M_NEW` | `'let\n    Источник = Sql.Database("srv", "db"),\n    Отбор = Table.SelectRows(Ис` |

## `test_scan_text_flags_token_and_local_path()`

*Сигнатура:*

```python
def test_scan_text_flags_token_and_local_path()
```

Тест-функция: проверяет сценарий «scan text flags token and local path». Ничего не возвращает. Вызывает: `scan_text`. Структура: строк: 7.

## `test_scan_text_ignores_plain_query()`

*Сигнатура:*

```python
def test_scan_text_ignores_plain_query()
```

Тест-функция: проверяет сценарий «scan text ignores plain query». Ничего не возвращает. Вызывает: `scan_text`. Структура: строк: 2.

## `test_find_risks_links_to_object()`

*Сигнатура:*

```python
def test_find_risks_links_to_object(sample_result)
```

Тест-функция: проверяет сценарий «find risks links to object». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `find_risks`, `has_high_risks`. Структура: строк: 7.

## `test_audit_finds_hidden_field_and_duplicate_dax()`

*Сигнатура:*

```python
def test_audit_finds_hidden_field_and_duplicate_dax(sample_result)
```

Тест-функция: проверяет сценарий «audit finds hidden field and duplicate dax». Что делает: создаёт `MeasureDoc`. Принимает: `sample_result`. Ничего не возвращает. Вызывает: `table`, `stable_id`, `audit_model`. Структура: строк: 17.

## `test_audit_reports_uncovered_rls()`

*Сигнатура:*

```python
def test_audit_reports_uncovered_rls(sample_result)
```

Тест-функция: проверяет сценарий «audit reports uncovered rls». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `audit_model`. Структура: строк: 4.

## `test_classify_levels()`

*Сигнатура:*

```python
def test_classify_levels()
```

Тест-функция: проверяет сценарий «classify levels». Ничего не возвращает. Вызывает: `classify`, `worst`, `summarize`. Структура: строк: 12.

## `test_m_steps_and_diff()`

*Сигнатура:*

```python
def test_m_steps_and_diff()
```

Тест-функция: проверяет сценарий «m steps and diff». Ничего не возвращает. Вызывает: `m_steps`, `diff_m_steps`. Структура: строк: 8.

## `test_dax_diff_uses_functions_and_references()`

*Сигнатура:*

```python
def test_dax_diff_uses_functions_and_references()
```

Тест-функция: проверяет сценарий «dax diff uses functions and references». Ничего не возвращает. Вызывает: `diff_dax`. Структура: строк: 6.

## `test_semantic_rows_appear_in_measure_diff()`

*Сигнатура:*

```python
def test_semantic_rows_appear_in_measure_diff(sample_result)
```

Тест-функция: проверяет сценарий «semantic rows appear in measure diff». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `compare`. Структура: строк: 11.

## `test_rename_map_roundtrip()`

*Сигнатура:*

```python
def test_rename_map_roundtrip(tmp_path)
```

Тест-функция: проверяет сценарий «rename map roundtrip». Принимает: `tmp_path`. Ничего не возвращает. Вызывает: `save`, `load`. Структура: строк: 6.

## `test_rename_map_can_reject_rename()`

*Сигнатура:*

```python
def test_rename_map_can_reject_rename(sample_result)
```

Тест-функция: проверяет сценарий «rename map can reject rename». Принимает: `sample_result`. Ничего не возвращает. Вызывает: `measure`, `compare`. Структура: строк: 14.

## `test_ci_check_exit_codes()`

*Сигнатура:*

```python
def test_ci_check_exit_codes(tmp_path, sample_result)
```

Тест-функция: проверяет сценарий «ci check exit codes». Принимает: `tmp_path`, `sample_result`. Ничего не возвращает. Вызывает: `save_snapshot`, `table`, `main`. Структура: строк: 10.

## `test_ci_check_reports_bad_source()`

*Сигнатура:*

```python
def test_ci_check_reports_bad_source(tmp_path, capsys)
```

Тест-функция: проверяет сценарий «ci check reports bad source». Принимает: `tmp_path`, `capsys`. Ничего не возвращает. Вызывает: `main`. Структура: строк: 5.

## Кто использует

Модуль не импортируется другими модулями проекта.
