# Пакет `core`

[Техническая документация](../../TECHNICAL.md) · [Наверх: корень](../index.md)

**Назначение:** Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации.

## Модули (21)

| Модуль | Назначение | Функций | Строк |
| --- | --- | --- | --- |
| [`__init__.py`](__init__.md) | Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации. | 0 | 1 |
| [`analyzer.py`](analyzer.md) | Фасад анализа: определить формат файла, разобрать его и присвоить ID. | 8 | 238 |
| [`diff.py`](diff.md) | Сравнение двух версий отчёта: раздел «Что изменилось». | 48 | 637 |
| [`diff_map.py`](diff_map.md) | Карта изменений на макете листа. | 10 | 195 |
| [`document.py`](document.md) | Разделы документации — общий слой для Excel и HTML. | 26 | 661 |
| [`export_excel.py`](export_excel.md) | Выгрузка документации в Excel. | 12 | 408 |
| [`export_html.py`](export_html.md) | Выгрузка документации в HTML-фрагмент для Confluence. | 17 | 508 |
| [`export_markdown.py`](export_markdown.md) | Документация как код: Markdown-выгрузка в репозиторий. | 7 | 108 |
| [`html_diff.py`](html_diff.md) | Сравнение двух HTML-выгрузок документации. | 14 | 304 |
| [`impact.py`](impact.md) | Анализ влияния изменений: «что сломается» по графу зависимостей. | 5 | 139 |
| [`lineage.py`](lineage.md) | Граф зависимостей документации: источники, таблицы, столбцы, меры, визуалы. | 19 | 399 |
| [`linkcheck.py`](linkcheck.md) | Самопроверка ссылок и якорей выгруженного документа. | 3 | 52 |
| [`mockup_grid.py`](mockup_grid.md) | Макет листа отчёта: структурная сетка блоков. | 5 | 112 |
| [`mockup_positional.py`](mockup_positional.md) | Позиционный макет листа: блоки пропорционально координатам Layout. | 9 | 173 |
| [`pbit_model.py`](pbit_model.md) | Разбор слоя модели ``.pbit`` — ``DataModelSchema``. | 13 | 282 |
| [`pbit_reader.py`](pbit_reader.md) | Чтение пакета ``.pbit``. | 8 | 121 |
| [`pbit_report.py`](pbit_report.md) | Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``. | 24 | 541 |
| [`pbix_reader.py`](pbix_reader.md) | Адаптер ``.pbix`` → :class:`ModelDoc` на основе ``pbixray``. | 13 | 282 |
| [`schema.py`](schema.md) | Единый контракт результата анализа Power BI. | 43 | 560 |
| [`snapshot.py`](snapshot.md) | Снапшот разбора в JSON: хранение модели и сравнение версий по файлам. | 37 | 548 |
| [`textdiff.py`](textdiff.md) | Семантический diff выражений DAX и M. | 6 | 136 |
