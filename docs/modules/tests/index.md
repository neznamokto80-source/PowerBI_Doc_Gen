# Пакет `tests`

[Техническая документация](../../TECHNICAL.md) · [Наверх: корень](../index.md)

**Назначение:** Тесты PowerBI DocGen.

## Модули (19)

| Модуль | Назначение | Функций | Строк |
| --- | --- | --- | --- |
| [`__init__.py`](__init__.md) | Тесты PowerBI DocGen. | 0 | 1 |
| [`conftest.py`](conftest.md) | Тестовые фикстуры: синтетический ``.pbit`` по документированной схеме. | 16 | 391 |
| [`test_advanced_diff.py`](test_advanced_diff.md) | Новые возможности сравнения: снапшоты, семантика, переименования, | 9 | 145 |
| [`test_analyzer.py`](test_analyzer.md) | Модуль без описания. | 12 | 119 |
| [`test_bookmarks.py`](test_bookmarks.md) | Закладки отчёта: разбор ``config.bookmarks`` и раздел документа. | 8 | 119 |
| [`test_diff.py`](test_diff.md) | Сравнение версий отчёта: «Что изменилось» и HTML-выгрузка. | 10 | 180 |
| [`test_exports.py`](test_exports.md) | Модуль без описания. | 31 | 324 |
| [`test_help_links.py`](test_help_links.md) | Ссылки в «Технической документации»: относительные пути и папки. | 4 | 36 |
| [`test_html_diff.py`](test_html_diff.md) | Сравнение двух HTML-выгрузок документации (без .pbit). | 6 | 78 |
| [`test_lineage.py`](test_lineage.md) | Модуль без описания. | 13 | 166 |
| [`test_linkcheck.py`](test_linkcheck.md) | Самопроверка ссылок и якорей: дубликаты id и переходы без цели. | 5 | 51 |
| [`test_mockup.py`](test_mockup.md) | Модуль без описания. | 9 | 116 |
| [`test_pbit_model.py`](test_pbit_model.md) | Модуль без описания. | 7 | 68 |
| [`test_pbit_report.py`](test_pbit_report.md) | Модуль без описания. | 25 | 422 |
| [`test_pbix_reader.py`](test_pbix_reader.md) | Проверки адаптера .pbix: понятные ошибки вместо падений. | 4 | 37 |
| [`test_release.py`](test_release.md) | Критичность, риски публикации, аудит, карта переименований и CI-гейт. | 13 | 183 |
| [`test_sample_integration.py`](test_sample_integration.md) | Проверка на реальном шаблоне Power BI. | 6 | 74 |
| [`test_sections.py`](test_sections.md) | Разделы документа после объединения источников и связей. | 16 | 263 |
| [`test_theme.py`](test_theme.md) | Тема отчёта: пользовательская тема, её фон и палитра диаграмм. | 2 | 31 |
