# `core/pbit_reader.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [core](index.md)

**Модуль:** `core.pbit_reader`

**Назначение:** Чтение пакета ``.pbit``.

## Описание

Чтение пакета ``.pbit``.

Файл ``.pbit`` — это ZIP, внутри которого лежат JSON-части без расширений.
``DataModelSchema`` и ``Report/Layout`` записаны в UTF-16 без BOM (иногда с
BOM или в UTF-8), поэтому кодировка определяется по содержимому, а не по имени.

## Что использует

**Стандартная библиотека:**

- `from __future__ import annotations`
- `import base64`
- `import json`
- `import zipfile`
- `from dataclasses import dataclass`
- `from urllib.parse import unquote`
- `from typing import Any, Dict, Optional`

## Константы

| Имя | Значение |
| --- | --- |
| `MODEL_PART` | `'datamodelschema'` |
| `LAYOUT_PART` | `'report/layout'` |
| `VERSION_PART` | `'version'` |
| `DAX_PREFIX` | `'daxqueries/'` |
| `DIAGRAM_PART` | `'diagramlayout'` |
| `THEME_PREFIX` | `'report/staticresources/sharedresources/basethemes/'` |
| `RESOURCE_PREFIX` | `'report/staticresources/registeredresources/'` |

## Класс `PbitReadError`

*Базовые классы:* `Exception`

Файл не является пакетом Power BI или повреждён.

## Класс `PbitPackage`

*Декораторы:* `@dataclass`

Разобранные части пакета.

### Методы

#### `model_schema()`

`@property` — *Сигнатура:*

```python
def model_schema(self) -> Dict[str, Any]
```

Функция «model schema». Возвращает `Dict[str, Any]`. Вызывается из: `bookmark_pbit`, `grouped_bookmark_pbit`, `quirk_result`, `sample_pbit`, `test_calculated_table_detected`. Структура: строк: 2.

#### `layout()`

`@property` — *Сигнатура:*

```python
def layout(self) -> Dict[str, Any]
```

Функция «layout». Возвращает `Dict[str, Any]`. Вызывается из: `_fit_to_content`, `bookmark_layout`, `grouped_bookmark_layout`, `sample_pbit`, `test_conditional_format_marked_on_visual`. Структура: строк: 2.

#### `version()`

`@property` — *Сигнатура:*

```python
def version(self) -> str
```

Функция «version». Возвращает `str`. Структура: строк: 2.

#### `dax_queries()`

`@property` — *Сигнатура:*

```python
def dax_queries(self) -> Dict[str, str]
```

Сохранённые в отчёте DAX-запросы: имя файла → текст.

#### `diagram()`

`@property` — *Сигнатура:*

```python
def diagram(self) -> Dict[str, Any]
```

``DiagramLayout`` — расположение таблиц на диаграмме модели.

#### `theme()`

`@property` — *Сигнатура:*

```python
def theme(self) -> Dict[str, Any]
```

JSON базовой темы отчёта (``BaseThemes/<имя>.json``).

#### `custom_theme()`

`@property` — *Сигнатура:*

```python
def custom_theme(self) -> Dict[str, Any]
```

Пользовательская тема из ``RegisteredResources`` (если есть).

#### `static_resources()`

`@property` — *Сигнатура:*

```python
def static_resources(self) -> Dict[str, str]
```

Встроенные изображения отчёта: имя → data URI.

#### `metadata()`

`@property` — *Сигнатура:*

```python
def metadata(self) -> Dict[str, Any]
```

``Metadata`` — признак создания файла и версия релиза.

#### `settings()`

`@property` — *Сигнатура:*

```python
def settings(self) -> Dict[str, Any]
```

``Settings`` — настройки запросов и версия Power BI Desktop.

## `decode_text()`

*Сигнатура:*

```python
def decode_text(raw: bytes) -> str
```

Декодирование части пакета: UTF-16 (BOM/без), UTF-8, затем cp1251.

## `decode_json()`

*Сигнатура:*

```python
def decode_json(raw: bytes) -> Dict[str, Any]
```

JSON-объект из части пакета; пустой словарь, если часть не JSON.

## `normalize_name()`

*Сигнатура:*

```python
def normalize_name(name: str) -> str
```

Имя части ZIP в нижнем регистре с прямыми слэшами.

## `read_package()`

*Сигнатура:*

```python
def read_package(path: str) -> PbitPackage
```

Открыть ``.pbit`` и разобрать нужные части.

Отсутствие ``DataModelSchema`` — не ошибка сама по себе: у отчёта с живым
подключением модели в файле нет. Решение принимает вызывающий код.

## `read_package_safe()`

*Сигнатура:*

```python
def read_package_safe(path: str) -> Optional[PbitPackage]
```

Как :func:`read_package`, но возвращает ``None`` вместо исключения.

## Кто использует

- [`core.analyzer`](analyzer.md)
