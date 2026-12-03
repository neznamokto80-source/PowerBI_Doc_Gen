# Техническая документация PowerBI DocGen

Документация по каждому Python-модулю проекта: назначение, импорты,
константы, классы и все функции с сигнатурами и описаниями.
Подробное описание архитектуры — в
[`ARCHITECTURE.md`](ARCHITECTURE.md).

Модулей: **72**, функций и методов: **1030**, из них без докстринга в коде (описание строится по коду): **494**.

## Как обновлять

Документация генерируется из исходников:

```bash
python tools/gen_module_docs.py
```

Скрипт заново собирает этот файл и `docs/modules/**` (включая
индексы пакетов `index.md`). Ручные правки в сгенерированных
файлах перезаписываются — текст описаний берётся из докстрингов
в коде.

## Как читать

- [`modules/`](modules/) — по одному файлу на модуль, путь повторяет
  структуру проекта: `docs/modules/core/lineage.md` для
  `core/lineage.py`.
- В каждой папке — `index.md` с оглавлением её модулей и подпакетов.
- В каждом модуле есть навигационная цепочка к индексам пакетов.
- Внутренние импорты и связи «кто использует» — ссылками на md.

## Оглавление по пакетам

- [`(корень)`](modules/index.md) — 2
- [`core/`](modules/core/index.md) — 31
- [`gui/`](modules/gui/index.md) — 7
  - [`gui/views/`](modules/gui/views/index.md) — 10
- [`tests/`](modules/tests/index.md) — 19
- [`tools/`](modules/tools/index.md) — 3

## Архитектура

- `run_gui.py` — точка входа: запуск настольного приложения (PyQt5).
- `core/` — разбор `.pbit`/`.pbix` (`pbit_reader`, `pbit_model`,
  `pbit_report`, `pbix_reader`), контракт результата (`schema.py`),
  граф зависимостей (`lineage.py`), разделы документации
  (`document.py`), макеты (`mockup_grid`, `mockup_positional`) и
  выгрузка (`export_excel`, `export_html`).
- `gui/` — окно (`shell.py`), страницы вкладок (`views/`), темы,
  фоновый анализ (`worker.py`), панель журнала, `version.py`
  (единственный источник версии).
- `tests/` — pytest: синтетический `.pbit` (`conftest.py`), модель,
  отчёт, lineage, макеты, выгрузки и интеграционный тест на
  реальном шаблоне.
- `tools/` — служебные скрипты (генератор этой документации).

## Пакеты

| Пакет | Файлов | Назначение |
| --- | --- | --- |
| `(корень)` | 2 | Точка входа интерфейса: `run_gui.py`. |
| `core` | 31 | Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации. |
| `gui` | 17 | Интерфейс PowerBI DocGen (PyQt5). |
| `tests` | 19 | Тесты PowerBI DocGen. |
| `tools` | 3 | Пакет проекта |

## Покрытие докстрингами

Модули с наибольшим числом функций без описания в коде:

| Модуль | Без описания | Всего функций |
| --- | --- | --- |
| `core/schema.py` | 32 | 58 |
| `core/diff.py` | 31 | 51 |
| `core/snapshot.py` | 30 | 37 |
| `gui/context.py` | 27 | 29 |
| `core/mockup_positional.py` | 26 | 51 |
| `tools/gen_module_docs.py` | 21 | 38 |
| `gui/views/docs.py` | 17 | 33 |
| `gui/views/diff.py` | 15 | 25 |
| `gui/views/settings.py` | 14 | 16 |
| `tests/test_exports.py` | 14 | 31 |

## Все модули

| Модуль | Назначение |
| --- | --- |
| [`build_exe.py`](modules/build_exe.md) | Скрипт сборки EXE-файла приложения через PyInstaller. |
| [`core/__init__.py`](modules/core/__init__.md) | Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации. |
| [`core/analyzer.py`](modules/core/analyzer.md) | Фасад анализа: определить формат файла, разобрать его и присвоить ID. |
| [`core/audit.py`](modules/core/audit.md) | Аудит качества модели: что сделано рискованно или неполно. |
| [`core/ci_check.py`](modules/core/ci_check.md) | CI-гейт сравнения версий: код возврата при ломающих изменениях. |
| [`core/detail_log.py`](modules/core/detail_log.md) | Детальный лог: части пакета и журнал действий. |
| [`core/diagram.py`](modules/core/diagram.md) | Схема модели: расположение таблиц из ``DiagramLayout``. |
| [`core/diff.py`](modules/core/diff.md) | Сравнение двух версий отчёта: раздел «Что изменилось». |
| [`core/diff_map.py`](modules/core/diff_map.md) | Карта изменений на макете листа. |
| [`core/document.py`](modules/core/document.md) | Разделы документации — общий слой для Excel и HTML. |
| [`core/export_excel.py`](modules/core/export_excel.md) | Выгрузка документации в Excel. |
| [`core/export_html.py`](modules/core/export_html.md) | Выгрузка документации в HTML-фрагмент для Confluence. |
| [`core/export_markdown.py`](modules/core/export_markdown.md) | Документация как код: Markdown-выгрузка в репозиторий. |
| [`core/fields.py`](modules/core/fields.md) | Подписи полей визуалов: уровни иерархий, агрегации, поле-параметры. |
| [`core/html_diff.py`](modules/core/html_diff.md) | Сравнение двух HTML-выгрузок документации. |
| [`core/impact.py`](modules/core/impact.md) | Анализ влияния изменений: «что сломается» по графу зависимостей. |
| [`core/leaks.py`](modules/core/leaks.md) | Риски публикации: секреты, токены, локальные пути и PII. |
| [`core/lineage.py`](modules/core/lineage.md) | Граф зависимостей документации: источники, таблицы, столбцы, меры, визуалы. |
| [`core/linkcheck.py`](modules/core/linkcheck.md) | Самопроверка ссылок и якорей выгруженного документа. |
| [`core/mockup_grid.py`](modules/core/mockup_grid.md) | Макет листа отчёта: структурная сетка блоков. |
| [`core/mockup_positional.py`](modules/core/mockup_positional.md) | Позиционный макет листа: блоки пропорционально координатам Layout. |
| [`core/pbit_model.py`](modules/core/pbit_model.md) | Разбор слоя модели ``.pbit`` — ``DataModelSchema``. |
| [`core/pbit_reader.py`](modules/core/pbit_reader.md) | Чтение пакета ``.pbit``. |
| [`core/pbit_report.py`](modules/core/pbit_report.md) | Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``. |
| [`core/pbix_reader.py`](modules/core/pbix_reader.md) | Адаптер ``.pbix`` → :class:`ModelDoc` на основе ``pbixray``. |
| [`core/powerbi_icons_data.py`](modules/core/powerbi_icons_data.md) | SVG-пути значков, снятые с присланной таблицы иконок Power BI. |
| [`core/rename_map.py`](modules/core/rename_map.md) | Постоянная карта подтверждённых переименований. |
| [`core/schema.py`](modules/core/schema.md) | Единый контракт результата анализа Power BI. |
| [`core/severity.py`](modules/core/severity.md) | Классификация изменений по критичности. |
| [`core/snapshot.py`](modules/core/snapshot.md) | Снапшот разбора в JSON: хранение модели и сравнение версий по файлам. |
| [`core/textdiff.py`](modules/core/textdiff.md) | Семантический diff выражений DAX и M. |
| [`core/visual_icons.py`](modules/core/visual_icons.md) | Иконки визуалов Power BI для макета листа. |
| [`gui/__init__.py`](modules/gui/__init__.md) | Интерфейс PowerBI DocGen (PyQt5). |
| [`gui/context.py`](modules/gui/context.md) | Общее состояние приложения: тема, текущий результат, путь к файлу. |
| [`gui/log_panel.py`](modules/gui/log_panel.md) | Журнал работы: общая панель внизу окна. |
| [`gui/shell.py`](modules/gui/shell.md) | Единое окно PowerBI DocGen. |
| [`gui/themes.py`](modules/gui/themes.md) | Темы GUI: тёмная (Catppuccin Mocha) и светлая (Catppuccin Latte). |
| [`gui/version.py`](modules/gui/version.md) | Версия приложения — единственный источник для pyproject и заголовков. |
| [`gui/views/__init__.py`](modules/gui/views/__init__.md) | Страницы основного окна. |
| [`gui/views/analyze.py`](modules/gui/views/analyze.md) | Панель выбора и разбора файла — верхняя часть раздела «Документировать». |
| [`gui/views/base.py`](modules/gui/views/base.md) | Общие элементы страниц: заголовок, пустое состояние, таблица раздела. |
| [`gui/views/diff.py`](modules/gui/views/diff.md) | Раздел «Сравнение»: что изменилось между двумя версиями отчёта. |
| [`gui/views/docs.py`](modules/gui/views/docs.md) | Страница «Документация»: разделы, макет листов и lineage по фокусу. |
| [`gui/views/editors.py`](modules/gui/views/editors.md) | Диалоги правки перед выгрузкой: параметры M и риски публикации. |
| [`gui/views/export.py`](modules/gui/views/export.md) | Окно «Выгрузка»: сводка настроек и запуск записи документов. |
| [`gui/views/help.py`](modules/gui/views/help.md) | Страница «Справка»: руководство, README, ChangeLog, техническая документация. |
| [`gui/views/settings.py`](modules/gui/views/settings.md) | Страница «Настройки»: тема и все параметры выгрузки документов. |
| [`gui/views/work.py`](modules/gui/views/work.md) | Раздел «Документировать»: разбор файла, разделы документации и выгрузка. |
| [`gui/worker.py`](modules/gui/worker.md) | Фоновые задачи: анализ файла и сравнение двух версий. |
| [`run_gui.py`](modules/run_gui.md) | Точка входа GUI: ``python run_gui.py``. |
| [`tests/__init__.py`](modules/tests/__init__.md) | Тесты PowerBI DocGen. |
| [`tests/conftest.py`](modules/tests/conftest.md) | Тестовые фикстуры: синтетический ``.pbit`` по документированной схеме. |
| [`tests/test_advanced_diff.py`](modules/tests/test_advanced_diff.md) | Новые возможности сравнения: снапшоты, семантика, переименования, |
| [`tests/test_analyzer.py`](modules/tests/test_analyzer.md) | Модуль без описания. |
| [`tests/test_bookmarks.py`](modules/tests/test_bookmarks.md) | Закладки отчёта: разбор ``config.bookmarks`` и раздел документа. |
| [`tests/test_diff.py`](modules/tests/test_diff.md) | Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка. |
| [`tests/test_exports.py`](modules/tests/test_exports.md) | Модуль без описания. |
| [`tests/test_help_links.py`](modules/tests/test_help_links.md) | Ссылки в «Технической документации»: относительные пути и папки. |
| [`tests/test_html_diff.py`](modules/tests/test_html_diff.md) | Сравнение двух HTML-выгрузок документации (без .pbit). |
| [`tests/test_lineage.py`](modules/tests/test_lineage.md) | Модуль без описания. |
| [`tests/test_linkcheck.py`](modules/tests/test_linkcheck.md) | Самопроверка ссылок и якорей: дубликаты id и переходы без цели. |
| [`tests/test_mockup.py`](modules/tests/test_mockup.md) | Модуль без описания. |
| [`tests/test_pbit_model.py`](modules/tests/test_pbit_model.md) | Модуль без описания. |
| [`tests/test_pbit_report.py`](modules/tests/test_pbit_report.md) | Модуль без описания. |
| [`tests/test_pbix_reader.py`](modules/tests/test_pbix_reader.md) | Проверки адаптера .pbix: понятные ошибки вместо падений. |
| [`tests/test_release.py`](modules/tests/test_release.md) | Критичность, риски публикации, аудит, карта переименований и CI-гейт. |
| [`tests/test_sample_integration.py`](modules/tests/test_sample_integration.md) | Проверка на реальном шаблоне Power BI. |
| [`tests/test_sections.py`](modules/tests/test_sections.md) | Разделы документа после объединения источников и связей. |
| [`tests/test_theme.py`](modules/tests/test_theme.md) | Тема отчёта: пользовательская тема, её фон и палитра диаграмм. |
| [`tools/gen_app_icon.py`](modules/tools/gen_app_icon.md) | Иконки приложения из ``assets/PowerBI_Doc_Gen_icon.svg``. |
| [`tools/gen_module_docs.py`](modules/tools/gen_module_docs.md) | Генератор технической документации по всем Python-модулям проекта. |
| [`tools/preview_mockup_icons.py`](modules/tools/preview_mockup_icons.md) | Предпросмотр макета с иконками визуалов Power BI. |
