# `core/analyzer.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.analyzer`

**Назначение:** Фасад анализа: определить формат файла, разобрать его и присвоить ID.

## Описание

Фасад анализа: определить формат файла, разобрать его и присвоить ID.

ID-схема совпадает с принятой в документации:
``s1`` — таблица, ``A101`` — столбец (номер таблицы + номер столбца),
``M1`` — мера. Эти ID связывают разделы документа между собой.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import os`
- `import time`
- `import zipfile`
- `from typing import Any, Callable, Dict, List, Optional, Tuple`

**Модули проекта:**

- from [`core`](__init__.md) import pbit_model, pbit_report
- from [`core.detail_log`](detail_log.md) import ActionLog, dump_details, dump_package
- from [`core.diagram`](diagram.md) import package_info, parse_diagram
- from [`core.lineage`](lineage.md) import build_lineage, name_key
- from [`core.pbit_reader`](pbit_reader.md) import MODEL_PART, PbitReadError, normalize_name, read_package
- from [`core.pbix_reader`](pbix_reader.md) import PbixReadError, pbix_absent_report_reason, read_pbix
- from [`core.schema`](schema.md) import AnalysisResult, FILE_KIND_PBIT, FILE_KIND_PBIX, ModelDoc, ReportDoc, stable_id, theme_color

## Константы

| Имя | Значение |
| --- | --- |
| `THEME_STRUCTURE` | `('background', 'foreground', 'backgroundLight', 'foregroundNeutralSecondary', 'f` |
| `THEME_DEFAULTS` | `{'background': '#FFFFFF', 'foreground': '#252423', 'backgroundLight': '#F3F2F1',` |

## Класс `AnalysisError`

*Базовые классы:* `Exception`

Ошибка анализа файла (показывается пользователю как есть).

## `_notify()`

*Сигнатура:*

```python
def _notify(progress: Optional[ProgressCallback], message: str) -> None
```

Вспомогательная функция «notify». Принимает: `progress`, `message`. Возвращает `None`. Вызывается из: `analyze`. Структура: ветвлений: 1, строк: 3.

## `detect_file_kind()`

*Сигнатура:*

```python
def detect_file_kind(path: str) -> str
```

Определить формат: расширение, затем содержимое ZIP.

## `assign_ids()`

*Сигнатура:*

```python
def assign_ids(model: ModelDoc) -> None
```

Присвоить сквозные стабильные ID таблицам, столбцам и мерам.

ID — короткий хеш от типа и имени/пути объекта, поэтому вставка таблицы
или меры не сдвигает сотни якорей и ссылок между версиями документа.

## `_split_ref()`

*Сигнатура:*

```python
def _split_ref(text: str) -> str
```

Убрать префикс ``measure:`` и кавычки ссылки.

## `_resolve_field()`

*Сигнатура:*

```python
def _resolve_field(model: ModelDoc, query_ref: str)
```

Найти объект модели по queryRef визуала.

Формат ссылок в Layout неоднозначен: ``Таблица.!Мера``, ``Таблица.Мера``,
``measure: Таблица.Мера``, а в именах бывают точки. Поэтому сначала
пробуем известные имена таблиц, затем — разделение по последней точке.

## `_enrich_visual_fields()`

*Сигнатура:*

```python
def _enrich_visual_fields(result: AnalysisResult, warnings: List[str]) -> None
```

Проставить полям визуалов ID таблиц/мер и столбцов.

## `_merge_themes()`

*Сигнатура:*

```python
def _merge_themes(base: dict, custom: dict) -> Dict[str, Any]
```

Пользовательская тема поверх базовой: цвета и стили отчёта.

## `_theme_palette()`

*Сигнатура:*

```python
def _theme_palette(theme: dict) -> List[str]
```

Палитра темы: структурные цвета, затем ``dataColors``.

Структурные цвета всегда идут в одном порядке и с запасными
значениями: ``ThemeDataColor.ColorId`` — это индекс, а не имя.

## `_theme_data_colors()`

*Сигнатура:*

```python
def _theme_data_colors(theme: dict) -> List[str]
```

``dataColors`` темы — палитра диаграмм.

## `_solid_color()`

*Сигнатура:*

```python
def _solid_color(node: Any) -> str
```

Цвет из ``{"solid": {"color": "#..."}}`` или строки.

## `_first_style()`

*Сигнатура:*

```python
def _first_style(node: Any) -> Dict[str, Any]
```

Первый элемент списка объектов оформления темы.

## `_theme_page_background()`

*Сигнатура:*

```python
def _theme_page_background(theme: dict) -> Tuple[str, float, str, float, str]
```

Фон листа из темы: цвет, прозрачность, картинка и её масштаб.

## `_theme_visual_background()`

*Сигнатура:*

```python
def _theme_visual_background(theme: dict) -> Tuple[str, float]
```

Фон визуалов по умолчанию из ``visualStyles.*.*.background``.

## `_apply_theme_background()`

*Сигнатура:*

```python
def _apply_theme_background(report: ReportDoc, base: dict, custom: dict) -> None
```

Перенести фон темы на листы; пользовательская тема важнее базовой.

## `_resolve_theme()`

*Сигнатура:*

```python
def _resolve_theme(value: str, palette: List[str]) -> str
```

``theme:ColorId:Percent`` → hex; остальное — как есть.

## `_apply_theme()`

*Сигнатура:*

```python
def _apply_theme(report: ReportDoc, palette: List[str]) -> None
```

Разрешить ссылки на цвета темы во всём слое отчёта.

## `analyze()`

*Сигнатура:*

```python
def analyze(path: str, progress: Optional[ProgressCallback]=None, on_disk: bool=False, detail_dir: str='') -> AnalysisResult
```

Разобрать файл Power BI и вернуть готовый результат анализа.

``detail_dir`` включает детальный лог: распакованные части пакета в
``<папка>/_debug/package``; шаги и ошибки пишет журнал приложения.

## `focus_label()`

*Сигнатура:*

```python
def focus_label(result: AnalysisResult, focus: str) -> str
```

Подпись фокуса lineage для заголовков документа.

## Кто использует

- [`gui.worker`](../gui/worker.md)
- [`tests.conftest`](../tests/conftest.md)
- [`tests.test_analyzer`](../tests/test_analyzer.md)
- [`tests.test_lineage`](../tests/test_lineage.md)
- [`tests.test_pbix_reader`](../tests/test_pbix_reader.md)
- [`tests.test_sample_integration`](../tests/test_sample_integration.md)
- [`tests.test_sections`](../tests/test_sections.md)
- [`tools.preview_mockup_icons`](../tools/preview_mockup_icons.md)
