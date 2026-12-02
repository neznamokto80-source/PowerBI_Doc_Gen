"""Страница «Справка»: руководство, README, ChangeLog, техническая документация.

Устроена как справка BO_API: набор вкладок с подробным руководством и
документами проекта. README, ChangeLog и docs/TECHNICAL.md читаются с диска
и показываются свёрстанным HTML, поэтому справка всегда совпадает с
документацией в репозитории.
"""
from __future__ import annotations

import html
import os
import re
import sys
import urllib.parse

from PyQt5.QtCore import QRectF, Qt, QUrl, pyqtSignal
from PyQt5.QtGui import (
    QDesktopServices,
    QFont,
    QPainter,
    QPainterPath,
    QPixmap,
    QTextCursor,
    QTextOption,
)
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from gui.version import APP_DATE, APP_NAME, APP_VERSION

# Данные разработчика — те же, что в BO_API.
DEVELOPER_NAME = "Береговой Д.В."
DEVELOPER_HANDLE = "@BDV_80"
DEVELOPER_EMAIL = "beregovoid80@gmail.com"
DEVELOPMENT_DATE = "ноябрь 2026"
DEVELOPER_AVATAR = "assets/avatr.jpg"
REPOSITORY_URL = "https://github.com/neznamokto80-source/PowerBI_Doc_Gen"
AVATAR_SIZE = 132
AVATAR_RADIUS = 18

# Оформление HTML-документов справки: цвета из палитры Catppuccin, чтобы
# таблицы, код и ссылки не выбивались из окна в обеих темах.
HELP_CSS_DARK = """
body { color: #cdd6f4; }
h1 { color: #89b4fa; font-size: 16px; margin: 16px 0 8px 0; }
h2 { color: #89b4fa; font-size: 14px; margin: 14px 0 6px 0; }
h3 { color: #b4befe; font-size: 13px; margin: 12px 0 4px 0; }
p { margin: 6px 0; }
li { margin: 3px 0; }
code { background-color: #313244; color: #f5e0dc; }
pre { background-color: #11111b; padding: 8px; white-space: pre-wrap; }
th { background-color: #181825; color: #89b4fa; border: 1px solid #313244; padding: 6px; }
td { border: 1px solid #313244; padding: 6px; }
a { color: #89b4fa; }
"""

HELP_CSS_LIGHT = """
body { color: #4c4f69; }
h1 { color: #1e66f5; font-size: 16px; margin: 16px 0 8px 0; }
h2 { color: #1e66f5; font-size: 14px; margin: 14px 0 6px 0; }
h3 { color: #1e66f5; font-size: 13px; margin: 12px 0 4px 0; }
p { margin: 6px 0; }
li { margin: 3px 0; }
code { background-color: #e6e9ef; color: #d20f39; }
pre { background-color: #ffffff; padding: 8px; white-space: pre-wrap; }
th { background-color: #e6e9ef; color: #1e66f5; border: 1px solid #ccd0da; padding: 6px; }
td { border: 1px solid #ccd0da; padding: 6px; }
a { color: #1e66f5; }
"""

README_FILE = "README.md"
CHANGELOG_FILE = "docs/CHANGELOG.md"
TECHNICAL_FILE = "docs/TECHNICAL.md"


def resolve_doc_link(base_file: str, target: str, root: str) -> str:
    """Файл документа по относительной ссылке из Markdown.

    Ссылки в технической документации относительные (``modules/core/diff.md``,
    ``../../TECHNICAL.md``), а ссылка на папку означает её ``index.md``.
    Возвращается пустая строка, если цели нет или это внешняя ссылка.
    """
    text = urllib.parse.unquote(str(target or "")).strip()
    if not text or urllib.parse.urlparse(text).scheme in ("http", "https",
                                                         "mailto"):
        return ""
    base_dir = os.path.dirname(base_file) or root
    path = os.path.normpath(os.path.join(base_dir, text))
    if os.path.isdir(path):
        path = os.path.join(path, "index.md")
    if os.path.isfile(path) and path.lower().endswith((".md", ".markdown")):
        return path
    return ""

GUIDE_HTML = """
<h1>Руководство пользователя</h1>
<p><b>PowerBI DocGen</b> — настольное приложение для документации отчётов
Power BI. Оно разбирает файл <code>.pbit</code> (модель и слой отчёта) или
<code>.pbix</code> (только модель), показывает результат во вкладках и
выгружает документ в <b>Excel</b> и <b>HTML-фрагмент для Confluence</b>
с макетом листов.</p>

<h2>1. Установка и запуск</h2>
<ul>
  <li>Требуется Python 3.10+ (проверено на 3.14) и Windows.</li>
  <li>Зависимости: PyQt5, pbixray, openpyxl, pandas.</li>
</ul>
<pre>python -m venv .venv
.venv\\Scripts\\python -m pip install -r requirements.txt
.venv\\Scripts\\python run_gui.py</pre>
<p>Командной строки у приложения нет: вся работа идёт через интерфейс.
Отдельный пункт меню запуска установленной версии —
<code>pbi-docgen-gui</code> (консольный скрипт пакета).</p>

<h2>2. Какие файлы поддерживаются</h2>
<table border="1" cellspacing="0" cellpadding="6" width="100%">
  <tr><th width="110">Формат</th><th>Что внутри и что доступно</th></tr>
  <tr>
    <td><b>.pbit</b></td>
    <td>Шаблон с отчётом. В ZIP лежат <code>DataModelSchema</code> (модель,
        JSON UTF-16) и <code>Report/Layout</code> (листы и визуалы).
        Доступно всё: таблицы, столбцы, меры DAX, вычисляемые таблицы,
        связи, источники Power Query (M), параметры M, RLS/OLS, листы,
        визуалы, фильтры, условное форматирование, макет.</td>
  </tr>
  <tr>
    <td><b>.pbix</b></td>
    <td>Семантическая модель, читается через <code>pbixray</code>.
        Доступны разделы модели; листы, визуалы и макет помечаются как
        «недоступно в PBIX» — слоя отчёта в файле нет. Файл без встроенной
        модели (Live Connection) не читается.</td>
  </tr>
</table>

<h2>3. Разделы окна</h2>
<ul>
  <li><b>Документировать</b> — выбор файла, разбор, сводка, вкладки
      документации, макет листов, lineage по фокусу и кнопка
      «Выгрузка →».</li>
  <li><b>Сравнение</b> — две версии отчёта: разделы «Что изменилось»
      (добавлено / удалено / изменено) и выгрузка сравнения в HTML.</li>
  <li><b>Настройки</b> — тема и все параметры выгрузки.</li>
  <li><b>Справка</b> — это руководство, README, ChangeLog, техническая
      документация и сведения о разработчике.</li>
</ul>
<p>Внизу окна — общий журнал (время, уровень, сообщение) и строка
состояния. Разбор идёт в фоновом потоке: интерфейс не замирает, прогресс
и ошибки пишутся в журнал.</p>

<h2>4. Порядок работы</h2>
<ol>
  <li>В разделе «Документировать» нажмите «Выбрать файл…» и укажите
      <code>.pbit</code> или <code>.pbix</code>.</li>
  <li>Нажмите «Разобрать». После завершения появится строка сводки
      (файл, версия, дата, счётчики) и вкладки документа.</li>
  <li>Просмотрите разделы. Вкладки таблиц поддерживают сортировку,
      выделение строк и переходы по ссылкам.</li>
  <li>Откройте «Макет листов» и «Lineage по фокусу», если нужен разрез
      по визуалам или зависимостям.</li>
  <li>Нажмите «Выгрузка →», проверьте сводку и сформируйте файлы. После
      записи приложение спросит, что открыть: единственный файл — его
      самого, несколько (Excel и HTML) — папку с файлами.</li>
</ol>

<h2>5. Разделы документа</h2>
<ul>
  <li><b>Содержание отчета</b> — файл, версия и совместимость, дата
      формирования, счётчики объектов.</li>
  <li><b>Параметры M</b> — имя, тип, значение, выражение; значения
      правятся в окне «Выгрузка» кнопкой «Параметры M…».</li>
  <li><b>Источники</b> — объединённый справочник таблиц: имя (ссылка на
      столбцы), описание, тип источника и «Как создается» со ссылками.</li>
  <li><b>Столбцы таблиц</b> — группа на таблицу (название и описание), внутри —
      имя, описание, тип данных (у вычисляемых — с пометкой «(DAX)»),
      формат, сортировка, агрегация, формула со ссылками на используемые
      поля, «Скрыт» и «Пометки» из аннотаций (<code>PBI_FormatHint</code>,
      «итог задан вручную» и т. п.).</li>
  <li><b>Меры</b> — группа на таблицу, внутри — имя, описание, DAX со
      ссылками на используемые поля и меры, формат, папка отображения.</li>
  <li><b>Связи</b> — откуда/куда (со ссылками на столбцы), состояние,
      тип связи (<code>1:1</code>, <code>1:*</code>, <code>*:1</code>,
      <code>*:*</code>) и направление фильтра. В файл Power BI пишет только
      кардинальности, отличные от обычной связи <code>*:1</code>, поэтому
      отсутствующая сторона читается как сторона по умолчанию.</li>
  <li><b>Схема модели</b> — таблицы на диаграмме (<code>DiagramLayout</code>):
      координаты и связи как в окне «Модель»; в HTML — схема блоками
      в натуральном размере, поля, участвующие в связях, выделены заливкой
      и жирным шрифтом, у линий связи — подсказки с парой полей,
      состоянием, типом и направлением фильтра.</li>
  <li><b>Фильтры</b> — выбор срезов и фильтры отчёта/листа/визуала с полем,
      условием и значениями. Фильтр скрытого среза (без шапки и ползунка)
      остаётся у среза с пометкой «скрытый срез».</li>
  <li><b>Листы</b> — номер, имя (ссылка на макет листа), ID, видимость
      (Да/Нет), число визуалов, размеры.</li>
  <li><b>Визуальные элементы</b> — только в режиме макета без структуры:
      группа на лист, внутри — группа на визуал, в ней роль, порядок, поле
      (ссылка на столбец или меру) и отображаемое имя. Когда структура есть,
      визуалы и поля перечислены в ней (сетка «Структура» на макете листа).</li>
  <li><b>Условное форматирование</b> — группа на лист: поле, элемент,
      правило, цвет; правило видно и в строке визуала в структуре листа.</li>
  <li><b>Безопасность (RLS/OLS)</b> — роли, разрешения, фильтры таблиц.</li>
  <li><b>Линейдж</b> — все рёбра графа зависимостей (только в Excel).</li>
  <li><b>Статистика</b> — файл, версия, счётчики объектов.</li>
  <li><b>Что дополнить</b> — таблицы, столбцы и меры без описания:
      список того, что стоит заполнить в Power BI.</li>
  <li><b>Неиспользуемые объекты</b> — столбцы и меры, на которые не
      ссылается ни одна формула, визуал или привязка оформления (включая
      текст фигуры и Style → Text).</li>
</ul>
<p>Порядок разделов одинаков в Excel, HTML и интерфейсе; в конце документа
идут макеты листов.</p>

<h2>6. ID и переходы</h2>
<table border="1" cellspacing="0" cellpadding="6" width="100%">
  <tr><th width="130">ID</th><th>Объект</th><th width="180">Пример</th></tr>
  <tr><td><code>T-xxxxxxxx</code></td><td>таблица</td><td><code>T-813998e9</code></td></tr>
  <tr><td><code>C-xxxxxxxx</code></td><td>столбец</td><td><code>C-a957db5e</code></td></tr>
  <tr><td><code>M-xxxxxxxx</code></td><td>мера</td><td><code>M-85f3a69e</code></td></tr>
  <tr><td><code>V-xxxxxxxx</code></td><td>визуальный элемент листа</td><td><code>V-0f3a…</code></td></tr>
</table>
<p>ID — короткий хеш от <code>lineageTag</code> объекта (у старых файлов —
от имени), поэтому переименование не меняет ID таблицы или столбца;
уровень иерархии в структуре читается как
<code>calendar[Иерархия дат → Год]</code>, неявная агрегация —
<code>Sum(Продажи[Прибыль])</code>.</p>
<p>Ссылки в ячейках («📊 T-…», «📋 C-…», «📐 M-…») ведут к строке нужного
раздела: в Excel это гиперссылка, в HTML — якорь, в интерфейсе — переход
на вкладку с выделением строки. В формулах ссылки стоят прямо на
используемых полях и мерах — отдельных колонок зависимостей больше нет;
имена сравниваются без учёта регистра, как в Power BI.</p>

<h2>7. Макет листов</h2>
<ul>
  <li><b>Расположение</b> — блоки в контейнере листа: позиция и размер
      пропорциональны <code>x/y/width/height</code>, цвет — семейство
      визуала (диаграмма, таблица, срез, KPI, текст, фильтр).</li>
  <li><b>Структура</b> — табличная сетка: полоса листа, блоки визуалов,
      строки полей и фильтров; читается как оглавление листа.</li>
</ul>
<p>В интерфейсе вкладка открывается режимом «Расположение»; клик по блоку
переключает режим на «Структуру» и выделяет строку этого визуала, клик по
строке структуры открывает визуал в «Визуальных элементах», клик по
полю — столбец или меру. В документе макеты идут последними разделами:
сначала «Расположение», затем «Структура». В Excel макет — отдельный лист
«Макет &lt;лист&gt;».</p>

<h2>8. Lineage и фокус</h2>
<p>Линейдж — направленный граф: источники → таблицы → столбцы и меры →
визуалы, плюс связи между столбцами и зависимости DAX. На вкладке
«Lineage по фокусу» выберите объект и направление — «вверх» показывает,
что влияет на объект, «вниз» — на что влияет он. В Excel те же данные
лежат в листах <code>Lineage_Upstream</code> и
<code>Lineage_Downstream</code>.</p>

<h2>9. Настройки</h2>
<ul>
  <li><b>Тема</b> — Catppuccin Mocha (тёмная) или Latte (светлая),
      применяется сразу.</li>
  <li><b>Папка по умолчанию</b> — куда писать файлы; пусто — папка
      исходного отчёта.</li>
  <li><b>Заголовок документа</b> — подпись в шапке; пусто — по имени
      файла.</li>
  <li><b>Форматы</b> — Excel и (или) HTML; можно оба.</li>
  <li><b>Макет в HTML</b> — оба макета, только структура, только
      расположение, без макета.</li>
  <li><b>Фокус lineage</b> — объект для листов
      <code>Lineage_Upstream</code>/<code>Lineage_Downstream</code> или
      «без фокуса».</li>
</ul>
<p>Настройки хранятся в профиле пользователя (QSettings) и не попадают
в репозиторий. Окно «Выгрузка документации» параметры не меняет — только
показывает и пишет файлы.</p>

<h2>10. Выгрузка</h2>
<p><b>Excel</b> (<code>.xlsx</code>): «Содержание отчета», все разделы,
«Линейдж», листы фокуса, «Статистика» и листы макета. Тёмно-синяя шапка,
зебра, границы, автофильтр, закрепление шапки, ширины по содержимому;
ячейки-ссылки — гиперссылки.</p>
<p><b>HTML</b> (<code>.html</code>): фрагмент для Confluence из
<code>&lt;style&gt;</code> и одного <code>&lt;div class="pbi-wrap"&gt;</code>
без <code>&lt;html&gt;/&lt;head&gt;/&lt;body&gt;</code> и без JavaScript и
внешних ресурсов: шапка с градиентом, закреплённое «Содержание» справа,
таблицы с якорями, блоки макета. Тот же файл открывается локально
в браузере.</p>
<p>Имена файлов по умолчанию:
<code>pbi_report_&lt;имя&gt;_&lt;дата_время&gt;.xlsx</code> и
<code>.html</code>.</p>

<h2>11. Ограничения</h2>
<ul>
  <li>PBIX без встроенной модели (Live Connection) не читается;</li>
  <li>строки данных VertiPaq не выгружаются — только метаданные;</li>
  <li>оператор в правилах условного форматирования восстанавливается
      по AST и может отличаться для экзотических условий;</li>
  <li>в Excel у ячейки может быть одна гиперссылка: список зависимостей
      остаётся текстом, а кликабельны все ссылки в HTML;</li>
  <li>сборка EXE — файл в ``dist/`` через ``build_exe.py`` (см. «Установка»).</li>
</ul>

<h2>12. Проверка</h2>
<pre>.venv\\Scripts\\python -m pytest -q
.venv\\Scripts\\python -m ruff check .</pre>
<p>Проверка на реальном шаблоне включается переменной
<code>PBI_DOCGEN_SAMPLE</code> и пропускается, если файла нет.</p>

<h2>13. Версия</h2>
<p>Версия {version} от {date}. История изменений — на вкладке
«ChangeLog», устройство приложения — в «Технической документации».</p>
""".format(version=APP_VERSION, date=APP_DATE)

DEVELOPER_MODULES = """Технологии и библиотеки, на которых построен PowerBI DocGen

PyQt5          — интерфейс: единое окно, вкладки, таблицы, макет
openpyxl       — книга Excel и гиперссылки между разделами
pandas         — табличные данные модели .pbix
pbixray        — разбор семантической модели .pbix
json/zipfile   — чтение пакета .pbit (JSON в UTF-16)

pytest         — автотесты
ruff           — линтер
"""


def _inline_markdown(text: str) -> str:
    """Инлайн-разметка Markdown → HTML: жирный, код, ссылки."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    return text


def _table_html(rows: list[str]) -> str:
    """Markdown-таблица → HTML-таблица для QTextBrowser."""
    cells = []
    for row in rows:
        if re.fullmatch(r"\|[\s:|-]+\|", row.strip()):
            continue
        parts = re.split(r"(?<!\\)\|", row.strip().strip("|"))
        cells.append([part.strip().replace("\\|", "|") for part in parts])
    if not cells:
        return ""
    parts = ['<table border="1" cellspacing="0" cellpadding="4" width="100%">']
    head, *body = cells
    parts.append("<tr>" + "".join(
        f"<th>{_inline_markdown(cell)}</th>" for cell in head) + "</tr>")
    for row in body:
        parts.append("<tr>" + "".join(
            f"<td>{_inline_markdown(cell)}</td>" for cell in row) + "</tr>")
    parts.append("</table>")
    return "".join(parts)


def markdown_to_html(text: str) -> str:
    """Минимальный конвертер Markdown для вкладок справки.

    Поддерживает заголовки, абзацы, списки, таблицы, блоки кода и
    инлайн-разметку — этого достаточно для README, ChangeLog и
    docs/TECHNICAL.md.
    """
    out: list[str] = []
    paragraph: list[str] = []
    table: list[str] = []
    code: list[str] = []
    in_code = False
    in_list = False

    def flush_paragraph() -> None:
        if paragraph:
            line = " ".join(item.strip() for item in paragraph)
            out.append("<p>" + _inline_markdown(line) + "</p>")
            paragraph.clear()

    def flush_table() -> None:
        if table:
            out.append(_table_html(table))
            table.clear()

    def flush_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_paragraph()
            flush_table()
            flush_list()
            if in_code:
                out.append('<pre style="white-space: pre-wrap;">'
                           + html.escape("\n".join(code)) + "</pre>")
                code.clear()
            in_code = not in_code
            continue
        if in_code:
            code.append(line)
            continue
        if not stripped:
            flush_paragraph()
            flush_table()
            flush_list()
            continue
        # Продолжение пункта списка — строки с отступом после «- ...»
        if in_list and line[:1].isspace() and not stripped.startswith("- "):
            if out and out[-1].startswith("<li>"):
                out[-1] = (out[-1][:-len("</li>")] + " "
                           + _inline_markdown(stripped) + "</li>")
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            flush_paragraph()
            flush_list()
            table.append(stripped)
            continue
        flush_table()
        if stripped.startswith(">"):
            flush_list()
            paragraph.append(stripped.lstrip(">").strip())
            continue
        if stripped.startswith("#"):
            flush_paragraph()
            flush_list()
            level = min(len(stripped) - len(stripped.lstrip("#")), 3)
            out.append(f"<h{level}>{_inline_markdown(stripped[level:].strip())}"
                       f"</h{level}>")
            continue
        if stripped.startswith("- "):
            flush_paragraph()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{_inline_markdown(stripped[2:])}</li>")
            continue
        flush_list()
        paragraph.append(stripped)

    flush_paragraph()
    flush_table()
    flush_list()
    if in_code:
        out.append('<pre style="white-space: pre-wrap;">'
                   + html.escape("\n".join(code)) + "</pre>")
    return "\n".join(out)


class DocBrowser(QTextBrowser):
    """Markdown-документ с переходами по ссылкам и историей назад.

    ``QTextBrowser`` без базы не открывает относительные ссылки, а с
    ``setOpenExternalLinks(True)`` отправляет их во внешний браузер — там
    получается пустая страница. Здесь ссылки разрешаются относительно
    текущего файла и открываются в том же окне.
    """

    historyChanged = pyqtSignal()
    pathChanged = pyqtSignal(str)

    def __init__(self, root: str, parent=None):
        super().__init__(parent)
        self._root = root
        self._current = ""
        self._history: list[str] = []
        self._css = ""
        self.setOpenLinks(False)
        self.setOpenExternalLinks(False)
        self.anchorClicked.connect(self._on_anchor)

    @property
    def current_path(self) -> str:
        return self._current

    @property
    def can_go_back(self) -> bool:
        return bool(self._history)

    def set_doc_style(self, css: str) -> None:
        """Стиль документа сохраняется и применяется при каждом переходе."""
        self._css = css or ""
        self.document().setDefaultStyleSheet(self._css)

    def open_file(self, path: str, record: bool = True) -> bool:
        """Открыть Markdown-файл; при ``record`` пополнить историю."""
        path = os.path.normpath(path)
        if not os.path.isfile(path):
            return False
        if record and self._current and self._current != path:
            self._history.append(self._current)
        try:
            with open(path, "r", encoding="utf-8") as handle:
                content = handle.read()
        except OSError:
            return False
        self._current = path
        self.document().setDefaultStyleSheet(self._css)
        self.setHtml(markdown_to_html(content))
        self.document().setBaseUrl(QUrl.fromLocalFile(path))
        self.moveCursor(QTextCursor.Start)
        self.historyChanged.emit()
        self.pathChanged.emit(path)
        return True

    def back(self) -> None:
        """Вернуться к предыдущему документу."""
        if not self._history:
            return
        path = self._history.pop()
        self.open_file(path, record=False)
        self.historyChanged.emit()

    def _on_anchor(self, url: QUrl) -> None:
        """Ссылка внутри документа: файл, якорь или внешний адрес."""
        if url.scheme() in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)
            return
        if not url.path() and url.hasFragment():
            self.scrollToAnchor(url.fragment())
            return
        target = url.toLocalFile() if url.scheme() == "file" else url.path()
        path = resolve_doc_link(self._current, target, self._root)
        if path:
            self.open_file(path)


class HelpPage(QWidget):
    """Справка по приложению: руководство и документы проекта."""

    def __init__(self, context=None, log=None, parent=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        self._theme_name = ""
        self._project_root = self._find_root()
        self._build_ui()
        self.refresh()
        if context is not None:
            self.apply_theme(context.theme)

    # ------------------------------------------------------------------ #
    #  Построение
    # ------------------------------------------------------------------ #

    @staticmethod
    def _find_root() -> str:
        """Корень проекта: рядом с пакетом gui (или _MEIPASS у EXE)."""
        if getattr(sys, "frozen", False):
            return sys._MEIPASS
        return os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(10)

        title = QLabel(f"Справка — {APP_NAME} {APP_VERSION}")
        title.setObjectName("section_title")
        layout.addWidget(title)

        note = QLabel(
            f"Руководство, документы проекта и техническое описание. "
            f"Версия {APP_VERSION} от {APP_DATE}.")
        note.setObjectName("subtitle")
        note.setWordWrap(True)
        layout.addWidget(note)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        bar = self.tabs.tabBar()
        bar.setElideMode(Qt.ElideNone)
        bar.setUsesScrollButtons(True)
        bar.setExpanding(True)

        self.guide_text = self._create_browser()
        self.guide_text.setHtml(GUIDE_HTML)
        self.tabs.addTab(self.guide_text, "Справка")

        self.readme_text = self._create_browser()
        self.tabs.addTab(self.readme_text, "README")

        self.changelog_text = self._create_browser()
        self.tabs.addTab(self.changelog_text, "ChangeLog")

        self.technical_text = DocBrowser(self._project_root)
        self._style_browser(self.technical_text)
        technical_page = QWidget()
        technical_layout = QVBoxLayout(technical_page)
        technical_layout.setContentsMargins(0, 0, 0, 0)
        technical_layout.setSpacing(6)

        nav = QHBoxLayout()
        nav.setSpacing(8)
        self.back_button = QPushButton("← Назад")
        self.back_button.setObjectName("secondary")
        self.back_button.setEnabled(False)
        self.back_button.clicked.connect(self.technical_text.back)
        self.doc_path = QLabel("")
        self.doc_path.setObjectName("tooltip")
        nav.addWidget(self.back_button)
        nav.addWidget(self.doc_path, 1)
        technical_layout.addLayout(nav)
        technical_layout.addWidget(self.technical_text, 1)

        self.technical_text.historyChanged.connect(self._update_back_state)
        self.technical_text.pathChanged.connect(self._update_doc_path)
        self.tabs.addTab(technical_page, "Техническая документация")

        self.tabs.addTab(self._create_developer_tab(), "Разработчик")
        layout.addWidget(self.tabs, 1)

    def _create_browser(self) -> QTextBrowser:
        browser = QTextBrowser()
        browser.setObjectName("help_text")
        browser.setOpenExternalLinks(True)
        self._style_browser(browser)
        return browser

    @staticmethod
    def _style_browser(browser: QTextBrowser) -> None:
        browser.setObjectName("help_text")
        browser.setLineWrapMode(QTextBrowser.WidgetWidth)
        browser.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        browser.setFont(QFont("Cascadia Code", 11))

    def _rounded_pixmap(self, rel_path: str) -> QPixmap:
        """Аватар со скруглёнными углами; отсутствующий файл — пустой."""
        path = os.path.join(self._project_root, rel_path)
        pixmap = QPixmap(path)
        if pixmap.isNull():
            pixmap = QPixmap(AVATAR_SIZE, AVATAR_SIZE)
            pixmap.fill(Qt.transparent)
        scaled = pixmap.scaled(AVATAR_SIZE, AVATAR_SIZE,
                               Qt.KeepAspectRatioByExpanding,
                               Qt.SmoothTransformation)
        result = QPixmap(AVATAR_SIZE, AVATAR_SIZE)
        result.fill(Qt.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.Antialiasing, True)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, AVATAR_SIZE, AVATAR_SIZE),
                            AVATAR_RADIUS, AVATAR_RADIUS)
        painter.setClipPath(clip)
        painter.drawPixmap(0, 0, scaled)
        painter.end()
        return result

    def _developer_info_html(self) -> str:
        """Подписи и значения одной таблицей — как в BO_API."""
        link = "#1e66f5" if self._is_light() else "#89b4fa"
        caption = "#7c7f93" if self._is_light() else "#9399b2"
        rows = [
            ("Репозиторий:",
             f'<a href="{REPOSITORY_URL}" style="color:{link};">'
             f"{REPOSITORY_URL}</a>"),
            ("E-mail:",
             f'<a href="mailto:{DEVELOPER_EMAIL}" style="color:{link};">'
             f"{DEVELOPER_EMAIL}</a>"),
            ("Дата разработки:", DEVELOPMENT_DATE),
            ("Версия:", f"{APP_NAME} {APP_VERSION} ({APP_DATE})"),
        ]
        cells = "".join(
            f'<tr><td align="right" style="color:{caption};">{label}</td>'
            f'<td style="padding-left:10px;">{value}</td></tr>'
            for label, value in rows)
        return f'<table cellspacing="0" cellpadding="2">{cells}</table>'

    def _create_developer_tab(self) -> QWidget:
        """Вкладка «Разработчик»: автор, репозиторий, версия, библиотеки.

        Вёрстка и цвета повторяют BO_API: карточка с аватаром, имя,
        handle и таблица подписей; ниже — блок модулей моноширинным
        текстом в рамке.
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        card = QHBoxLayout()
        card.setSpacing(20)
        avatar = QLabel()
        avatar.setObjectName("developer_avatar")
        avatar.setPixmap(self._rounded_pixmap(DEVELOPER_AVATAR))
        card.addWidget(avatar, 0, Qt.AlignTop)

        info = QVBoxLayout()
        info.setSpacing(6)
        name = QLabel(DEVELOPER_NAME)
        name.setObjectName("section_title")
        info.addWidget(name)
        handle = QLabel(DEVELOPER_HANDLE)
        handle.setObjectName("subtitle")
        info.addWidget(handle)

        self.developer_info_text = QLabel()
        self.developer_info_text.setObjectName("subtitle")
        self.developer_info_text.setTextFormat(Qt.RichText)
        self.developer_info_text.setOpenExternalLinks(True)
        self.developer_info_text.setTextInteractionFlags(
            Qt.TextBrowserInteraction)
        self.developer_info_text.setWordWrap(True)
        self.developer_info_text.setText(self._developer_info_html())
        info.addWidget(self.developer_info_text)

        card.addLayout(info, 1)
        layout.addLayout(card)

        title = QLabel("Использованные модули")
        title.setObjectName("section_title")
        layout.addWidget(title)

        self.developer_modules_text = QTextEdit()
        self.developer_modules_text.setObjectName("help_text")
        self.developer_modules_text.setReadOnly(True)
        self.developer_modules_text.setFont(QFont("Cascadia Code", 11))
        self.developer_modules_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.developer_modules_text.setPlainText(DEVELOPER_MODULES)
        layout.addWidget(self.developer_modules_text, 1)
        return page

    # ------------------------------------------------------------------ #
    #  Документы и тема
    # ------------------------------------------------------------------ #

    def _is_light(self) -> bool:
        return str(self._theme_name).startswith("Светлая")

    def _apply_doc_style(self) -> None:
        css = HELP_CSS_LIGHT if self._is_light() else HELP_CSS_DARK
        for browser in (self.guide_text, self.readme_text,
                        self.changelog_text):
            browser.document().setDefaultStyleSheet(css)
        self.technical_text.set_doc_style(css)

    def _update_back_state(self) -> None:
        self.back_button.setEnabled(self.technical_text.can_go_back)

    def _update_doc_path(self, path: str) -> None:
        """Показать путь открытого документа — видно, где находишься."""
        try:
            relative = os.path.relpath(path, self._project_root)
        except ValueError:
            relative = path
        self.doc_path.setText(relative.replace(os.sep, "/"))

    def apply_theme(self, theme_name: str) -> None:
        """Перекрасить HTML-документы под выбранную тему."""
        if not theme_name:
            return
        self._theme_name = theme_name
        self._apply_doc_style()
        if getattr(self, "developer_info_text", None) is not None:
            self.developer_info_text.setText(self._developer_info_html())
        self.refresh()

    def _show_file(self, browser: QTextBrowser, rel_path: str) -> None:
        """Показать Markdown-файл проекта в браузере вкладки."""
        path = os.path.normpath(os.path.join(self._project_root, rel_path))
        try:
            with open(path, "r", encoding="utf-8") as handle:
                content = handle.read()
        except OSError:
            browser.setPlainText(f"Файл документации не найден: {rel_path}")
            return
        browser.setHtml(markdown_to_html(content))
        browser.moveCursor(QTextCursor.Start)

    def refresh(self) -> None:
        """Перечитать README, ChangeLog и техническую документацию."""
        if not hasattr(self, "readme_text"):
            return
        self._apply_doc_style()
        self._show_file(self.readme_text, README_FILE)
        self._show_file(self.changelog_text, CHANGELOG_FILE)
        technical = (self.technical_text.current_path
                     or os.path.join(self._project_root, TECHNICAL_FILE))
        self.technical_text.open_file(technical, record=False)
        self._update_back_state()
