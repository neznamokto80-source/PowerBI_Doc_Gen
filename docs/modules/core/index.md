# Пакет `core`

[Техническая документация](../../TECHNICAL.md) · [Наверх: корень](../index.md)

**Назначение:** Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации.

## Модули (31)

| Модуль | Назначение | Функций | Строк |
| --- | --- | --- | --- |
| [`__init__.py`](__init__.md) | Ядро PowerBI DocGen: разбор файлов Power BI и подготовка документации. | 0 | 1 |
| [`analyzer.py`](analyzer.md) | Фасад анализа: определить формат файла, разобрать его и присвоить ID. | 18 | 490 |
| [`audit.py`](audit.md) | Аудит качества модели: что сделано рискованно или неполно. | 5 | 177 |
| [`ci_check.py`](ci_check.md) | CI-гейт сравнения версий: код возврата при ломающих изменениях. | 4 | 104 |
| [`detail_log.py`](detail_log.md) | Детальный лог: части пакета и журнал действий. | 10 | 254 |
| [`diagram.py`](diagram.md) | Схема модели: расположение таблиц из ``DiagramLayout``. | 22 | 506 |
| [`diff.py`](diff.md) | Сравнение двух версий отчёта: раздел «Что изменилось». | 51 | 752 |
| [`diff_map.py`](diff_map.md) | Карта изменений на макете листа. | 10 | 195 |
| [`document.py`](document.md) | Разделы документации — общий слой для Excel и HTML. | 37 | 1077 |
| [`export_excel.py`](export_excel.md) | Выгрузка документации в Excel. | 19 | 586 |
| [`export_html.py`](export_html.md) | Выгрузка документации в HTML-фрагмент для Confluence. | 23 | 1054 |
| [`export_markdown.py`](export_markdown.md) | Документация как код: Markdown-выгрузка в репозиторий. | 7 | 110 |
| [`fields.py`](fields.md) | Подписи полей визуалов: уровни иерархий, агрегации, поле-параметры. | 4 | 108 |
| [`html_diff.py`](html_diff.md) | Сравнение двух HTML-выгрузок документации. | 14 | 308 |
| [`impact.py`](impact.md) | Анализ влияния изменений: «что сломается» по графу зависимостей. | 5 | 139 |
| [`leaks.py`](leaks.md) | Риски публикации: секреты, токены, локальные пути и PII. | 6 | 147 |
| [`lineage.py`](lineage.md) | Граф зависимостей документации: источники, таблицы, столбцы, меры, визуалы. | 26 | 570 |
| [`linkcheck.py`](linkcheck.md) | Самопроверка ссылок и якорей выгруженного документа. | 3 | 52 |
| [`mockup_grid.py`](mockup_grid.md) | Макет листа отчёта: структурная сетка блоков. | 12 | 270 |
| [`mockup_positional.py`](mockup_positional.md) | Позиционный макет листа: блоки пропорционально координатам Layout. | 51 | 1102 |
| [`pbit_model.py`](pbit_model.md) | Разбор слоя модели ``.pbit`` — ``DataModelSchema``. | 17 | 367 |
| [`pbit_reader.py`](pbit_reader.md) | Чтение пакета ``.pbit``. | 15 | 239 |
| [`pbit_report.py`](pbit_report.md) | Разбор слоя отчёта ``.pbit`` — часть ``Report/Layout``. | 81 | 2165 |
| [`pbix_reader.py`](pbix_reader.md) | Адаптер ``.pbix`` → :class:`ModelDoc` на основе ``pbixray``. | 13 | 282 |
| [`powerbi_icons_data.py`](powerbi_icons_data.md) | SVG-пути значков, снятые с присланной таблицы иконок Power BI. | 0 | 1405 |
| [`rename_map.py`](rename_map.md) | Постоянная карта подтверждённых переименований. | 7 | 129 |
| [`schema.py`](schema.md) | Единый контракт результата анализа Power BI. | 58 | 954 |
| [`severity.py`](severity.md) | Классификация изменений по критичности. | 9 | 161 |
| [`snapshot.py`](snapshot.md) | Снапшот разбора в JSON: хранение модели и сравнение версий по файлам. | 37 | 555 |
| [`textdiff.py`](textdiff.md) | Семантический diff выражений DAX и M. | 10 | 218 |
| [`visual_icons.py`](visual_icons.md) | Иконки визуалов Power BI для макета листа. | 5 | 88 |
