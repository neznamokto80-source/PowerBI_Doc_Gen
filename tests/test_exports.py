from openpyxl import load_workbook

from core.export_excel import default_excel_name, export_excel
from core.export_html import build_html, export_html
from core.schema import stable_id

T_SALES = stable_id("table", "Продажи")
COL_SUM = stable_id("column", "Продажи", "Сумма")
COL_MARGIN = stable_id("column", "Продажи", "Маржа")
M_TOTAL = stable_id("measure", "Итог")


def block_row(section, anchor):
    """Строка раздела по якорю группы."""
    stack = list(section.blocks)
    while stack:
        block = stack.pop(0)
        if anchor in block.anchors:
            return block.rows[block.anchors.index(anchor)]
        stack.extend(block.blocks)
    raise AssertionError(f"строка {anchor} не найдена")


def test_excel_sheets_and_headers(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    names = workbook.sheetnames
    assert "Содержание отчета" in names
    assert "Источники" in names
    assert "Столбцы таблиц" in names
    assert "Макет Основная" in names

    columns = workbook["Столбцы таблиц"]
    headers = [cell.value for cell in columns[1]]
    assert headers[:3] == ["Столбец", "Описание", "Тип данных"]
    # Шапка, две группы (заголовок и подпись), три столбца «Продажи» и один «Календарь».
    assert columns.max_row == 9


def test_excel_formula_reference_is_hyperlink(sample_result, tmp_path):
    """Используемое в формуле поле в Excel — кликабельная ссылка."""
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    for row in workbook["Столбцы таблиц"].iter_rows(min_row=2):
        if row[0].value == "Маржа":
            assert row[6].value == "[Сумма] * 0.2"
            assert row[6].hyperlink is not None
            return
    raise AssertionError("строка «Маржа» не найдена")


def test_excel_links_between_sections(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    # «Таблица» в «Источниках» ведёт к группе столбцов.
    assert workbook["Источники"].cell(row=2, column=1).hyperlink is not None
    # Имя раздела в «Содержании отчета» ведёт на лист раздела.
    assert workbook["Содержание отчета"].cell(row=2, column=2).hyperlink is not None


def test_column_formula_has_links(sample_result):
    """В формуле вычисляемого столбца — ссылка на используемое поле."""
    from core.document import RichText, build_document

    sections = {section.name: section for section in build_document(sample_result)}
    row = block_row(sections["Столбцы таблиц"], f"row-{COL_MARGIN}")
    formula = row[6]
    assert isinstance(formula, RichText)
    links = [part for part in formula.parts if hasattr(part, "href")]
    assert [(part.text, part.href) for part in links] == [
        ("[Сумма]", f"#row-{COL_SUM}")]


def test_service_columns_removed(sample_result):
    """Служебных колонок в документе нет: они заменены ссылками и группами."""
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    headers = {header for section in sections.values() for header in section.headers}
    for removed in ("Зависимости", "Тип значения", "№ столбца", "№ таблицы",
                    "№ меры", "ID визуала"):
        assert removed not in headers
    # Раздел есть только в режиме без структуры листа.
    sections = {section.name: section
                for section in build_document(sample_result, mockup="none")}
    assert "Имя листа" not in sections["Визуальные элементы"].headers


def test_html_formula_links_inside_code_block(sample_result):
    """Ссылки формулы остаются внутри блока кода и не разрывают строку."""
    html = build_html(sample_result)
    assert f'<pre class="pbi-code"><a href="#row-{COL_SUM}">[Сумма]</a>' in html
    assert "</a>—" not in html and "—</a>" not in html


def test_excel_mockup_has_grid_and_positional(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    sheet = workbook["Макет Основная"]
    values = [cell.value for row in sheet.iter_rows() for cell in row if cell.value]
    assert "Структура" in values
    assert any(str(value).startswith("Расположение") for value in values)


def test_default_names_use_stem(sample_result):
    assert default_excel_name(sample_result).startswith("FSD_sample_")
    assert default_excel_name(sample_result).endswith(".xlsx")


def test_default_names_use_report_title(sample_result):
    from core.export_html import default_html_name

    assert default_html_name(sample_result, "Profysoft_dds").startswith(
        "FSD_Profysoft_dds_")
    assert default_excel_name(sample_result, "Профи софт").startswith(
        "FSD_Профи_софт_")


def test_html_fragment_structure(sample_result):
    content = build_html(sample_result)
    # Кодировка объявлена первой строкой: иначе браузер с русской локалью
    # читает UTF-8 как cp1251 и показывает «кракозябры».
    assert content.startswith('<meta charset="utf-8">\n<style>')
    assert '<div class="pbi-wrap"' in content
    assert "<html" not in content and "<body" not in content
    assert "<h3>Структура · визуальных элементов: 2</h3>" in content
    assert "<h3>Расположение · визуальных элементов: 2</h3>" in content
    assert "mockup-canvas" in content
    assert f'id="row-src-{T_SALES}"' in content
    # На строку «Источников» ведут ссылки из «Что дополнить».
    assert 'href="#row-src-' in content
    assert "Продажи по датам" in content


def test_html_mockup_last_and_links(sample_result):
    """Макеты — последними; внутри — расположение, затем структура."""
    from core.export_html import build_html

    html = build_html(sample_result)
    assert html.index("<h2>Источники") < html.index("<h2>Макет листа: Основная")
    assert (html.index("<h3>Расположение ·")
            < html.index("<h3>Структура ·"))
    assert "Макет: структура" not in html and "Макет: расположение" not in html
    # Расположение ведёт в строку структуры, поле структуры — к столбцу или мере.
    assert 'href="#grid-' in html and 'id="grid-' in html
    assert 'href="#row-C-' in html or 'href="#row-M-' in html


def test_visuals_section_has_no_placement(sample_result):
    from core.document import build_document

    sections = {section.name: section
                for section in build_document(sample_result, mockup="none")}
    assert "Расположение" not in sections["Визуальные элементы"].headers


def test_deferred_section_has_subitems(sample_result):
    """«Дополнительно» в содержании раскрывается подпунктами разделов."""
    html = build_html(sample_result)
    assert 'id="sec-dopolnitelno-statistika"' in html
    aside = html.split("<aside", 1)[1]
    assert 'href="#sec-dopolnitelno-statistika"' in aside


def test_html_grid_only(sample_result):
    content = build_html(sample_result, mockup="grid")
    assert "<h3>Структура ·" in content
    assert "<h3>Расположение ·" not in content


def test_html_without_mockup(sample_result):
    content = build_html(sample_result, mockup="none")
    assert "Макет листа" not in content


def test_html_file_written(sample_result, tmp_path):
    path = export_html(sample_result, str(tmp_path / "doc.html"))
    with open(path, encoding="utf-8") as handle:
        content = handle.read()
    assert "PowerBI DocGen" in content


def test_html_focus_hides_lineage(sample_result):
    """Служебные разделы lineage в HTML не выводятся."""
    content = build_html(sample_result, focus="Итог")
    assert "Lineage_Upstream" not in content
    assert "Lineage_Downstream" not in content
    assert "Итог" in content


def test_sources_section_merges_catalog(sample_result):
    """«Источники»: справочник таблиц и их источники — один раздел."""
    from core.document import Link, build_document

    sections = {section.name: section for section in build_document(sample_result)}
    assert "Справочник таблиц" not in sections
    assert "Вычисляемые таблицы" not in sections
    row = sections["Источники"].rows[0]
    assert isinstance(row[0], Link)
    assert row[0].href == f"#cols-{T_SALES}"
    # Описание — отдельной колонкой, тип источника — из раздела таблицы.
    assert row[1] == "Факты продаж"
    assert row[2] == "Power Query (M)"


def test_excel_catalog_link_resolves(sample_result, tmp_path):
    """В Excel ссылка из «Источников» ведёт на лист «Столбцы»."""
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    cell = workbook["Источники"].cell(row=2, column=1)
    assert cell.value == "Продажи"
    assert cell.hyperlink is not None


def test_html_sections_are_collapsible(sample_result):
    """Группы таблиц и визуалов раскрываются, название не повторяется."""
    content = build_html(sample_result)
    assert '<details class="pbi-group"' in content
    # Описание таблицы — в скобках и приглушённым цветом.
    assert ('<summary>Продажи <span class="pbi-group-desc">(Факты продаж)'
            "</span></summary>") in content
    assert "<summary>Календарь</summary>" in content


def test_table_description_is_muted(sample_result):
    """Описание таблицы не выглядит как её название."""
    html = build_html(sample_result)
    assert "<td>Факты продаж</td>" in html
    assert ".pbi-muted{color:#6b7280}" in html
    assert ".pbi-group-desc{color:#6b7280;font-weight:400}" in html
    assert "<summary>Лист: Основная</summary>" in html
    # Визуал и его поля — в структуре листа, название идёт первым.
    assert "Продажи по датам (columnChart · 1)" in html


def test_html_visibility_is_yes_no(sample_result):
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    assert sections["Листы"].rows[0][3] == "Да"
    assert "Видимость: Да" in build_html(sample_result)


def test_contents_links_to_sections(sample_result):
    """«Содержание отчета»: без количества, имя раздела — ссылка."""
    from core.document import Link, build_document

    contents = build_document(sample_result)[0]
    assert contents.headers == ["№ раздела", "Имя раздела"]
    title = contents.rows[0][1]
    assert isinstance(title, Link) and title.href.startswith("#sec-")


def test_gaps_list_objects_without_description(sample_result):
    """«Что дополнить»: в списке только объекты без описания."""
    from core.document import build_document, cell_text

    sections = {section.name: section for section in build_document(sample_result)}
    texts = " ".join(cell_text(row[0]) for row in sections["Что дополнить"].rows)
    assert "Календарь" in texts
    assert "Продажи[Сумма]" in texts
    assert "Маржа %" in texts
    assert "Факты продаж" not in texts


def test_all_objects_are_used_by_default(sample_result):
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    rows = sections["Неиспользуемые объекты"].rows
    assert rows[0][0] == "Все объекты модели используются"


def test_unused_objects_are_listed(sample_result):
    from copy import deepcopy

    from core.document import build_document, cell_text
    from core.schema import ColumnDoc

    result = deepcopy(sample_result)
    result.model.table("Продажи").columns.append(
        ColumnDoc(name="Скидка", table="Продажи",
                  column_id=stable_id("column", "Продажи", "Скидка"),
                  table_id=T_SALES))
    sections = {section.name: section for section in build_document(result)}
    rows = sections["Неиспользуемые объекты"].rows
    assert any("Скидка" in cell_text(row[0]) for row in rows)


def test_section_anchors_are_stable(sample_result):
    """Якоря разделов — по названию, а не по номеру раздела."""
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    assert sections["Столбцы таблиц"].anchor == "sec-stolbcy-tablic"
    assert sections["Содержание отчета"].anchor == "sec-soderzhanie-otcheta"
    html = build_html(sample_result)
    assert 'id="sec-stolbcy-tablic"' in html
    assert 'href="#sec-stolbcy-tablic"' in html


def test_html_has_structure_controls(sample_result):
    """Поиска по документу нет, но есть кнопки раскрытия и возврата наверх."""
    html = build_html(sample_result)
    assert 'id="pbi-filter"' not in html
    assert 'id="pbi-expand"' in html
    assert 'id="pbi-collapse"' in html
    assert "Развернуть всё" in html and "Свернуть всё" in html
    assert 'href="#pbi-top"' in html
    assert "@media print" in html


def test_html_opens_group_and_highlights_title(sample_result):
    """Переход по якорю группы раскрывает её и подсвечивает название."""
    html = build_html(sample_result)
    assert "summary.pbi-target" in html
    assert "function reveal" in html
    assert "hashchange" in html


def test_html_highlights_formulas(sample_result):
    html = build_html(sample_result)
    assert 'class="pbi-c-fn">SUM<' in html
    assert 'class="pbi-c-num">0.2<' in html
