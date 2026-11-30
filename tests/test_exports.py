from openpyxl import load_workbook

from core.export_excel import default_excel_name, export_excel
from core.export_html import build_html, export_html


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
    assert "Справочник таблиц" in names
    assert "Столбцы" in names
    assert "Макет Основная" in names

    columns = workbook["Столбцы"]
    headers = [cell.value for cell in columns[1]]
    assert headers[:3] == ["Столбец", "Описание", "Тип данных"]
    # Шапка, две группы (заголовок и подпись), три столбца «Продажи» и один «Календарь».
    assert columns.max_row == 9


def test_excel_formula_reference_is_hyperlink(sample_result, tmp_path):
    """Используемое в формуле поле в Excel — кликабельная ссылка."""
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    for row in workbook["Столбцы"].iter_rows(min_row=2):
        if row[0].value == "Маржа":
            assert row[6].value == "[Сумма] * 0.2"
            assert row[6].hyperlink is not None
            return
    raise AssertionError("строка «Маржа» не найдена")


def test_excel_links_between_sections(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    # «Таблица» в «Источниках» ведёт к строке «Справочника таблиц».
    assert workbook["Источники"].cell(row=2, column=1).hyperlink is not None
    # Имя раздела в «Содержании отчета» ведёт на лист раздела.
    assert workbook["Содержание отчета"].cell(row=2, column=2).hyperlink is not None


def test_column_formula_has_links(sample_result):
    """В формуле вычисляемого столбца — ссылка на используемое поле."""
    from core.document import RichText, build_document

    sections = {section.name: section for section in build_document(sample_result)}
    row = block_row(sections["Столбцы"], "row-A103")
    formula = row[6]
    assert isinstance(formula, RichText)
    links = [part for part in formula.parts if hasattr(part, "href")]
    assert [(part.text, part.href) for part in links] == [("[Сумма]", "#row-A102")]


def test_service_columns_removed(sample_result):
    """Служебных колонок в документе нет: они заменены ссылками и группами."""
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    headers = {header for section in sections.values() for header in section.headers}
    for removed in ("Зависимости", "Тип значения", "№ столбца", "№ таблицы",
                    "№ меры", "ID визуала"):
        assert removed not in headers
    assert "Имя листа" not in sections["Визуальные элементы"].headers


def test_html_formula_links_inside_code_block(sample_result):
    """Ссылки формулы остаются внутри блока кода и не разрывают строку."""
    html = build_html(sample_result)
    assert '<pre class="pbi-code"><a href="#row-A102">[Сумма]</a>' in html
    assert "</a>—" not in html and "—</a>" not in html


def test_excel_mockup_has_grid_and_positional(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    sheet = workbook["Макет Основная"]
    values = [cell.value for row in sheet.iter_rows() for cell in row if cell.value]
    assert "Структура" in values
    assert any(str(value).startswith("Расположение") for value in values)


def test_default_names_use_stem(sample_result):
    assert default_excel_name(sample_result).startswith("pbi_report_sample_")
    assert default_excel_name(sample_result).endswith(".xlsx")


def test_html_fragment_structure(sample_result):
    content = build_html(sample_result)
    assert content.startswith("<style>")
    assert '<div class="pbi-wrap"' in content
    assert "<html" not in content and "<body" not in content
    assert "<h3>Структура</h3>" in content
    assert "<h3>Расположение</h3>" in content
    assert "mockup-canvas" in content
    assert 'id="row-s1"' in content
    assert 'href="#row-s1"' in content
    assert "Продажи по датам" in content


def test_html_mockup_last_and_links(sample_result):
    """Макеты — последними; внутри — расположение, затем структура."""
    from core.export_html import build_html

    html = build_html(sample_result)
    assert html.index("<h2>Справочник таблиц") < html.index("<h2>Макет листа: Основная")
    assert html.index("<h3>Расположение</h3>") < html.index("<h3>Структура</h3>")
    assert "Макет: структура" not in html and "Макет: расположение" not in html
    # Расположение ведёт в строку структуры, поле структуры — к столбцу или мере.
    assert 'href="#grid-' in html and 'id="grid-' in html
    assert 'href="#row-A' in html


def test_visuals_section_has_no_placement(sample_result):
    from core.document import build_document

    sections = {section.name: section for section in build_document(sample_result)}
    assert "Расположение" not in sections["Визуальные элементы"].headers


def test_html_grid_only(sample_result):
    content = build_html(sample_result, mockup="grid")
    assert "<h3>Структура</h3>" in content
    assert "<h3>Расположение</h3>" not in content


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
    content = build_html(sample_result, focus="M1")
    assert "Lineage_Upstream" not in content
    assert "Lineage_Downstream" not in content
    assert "Итог" in content


def test_html_sections_are_collapsible(sample_result):
    """Группы таблиц и визуалов раскрываются, название не повторяется."""
    content = build_html(sample_result)
    assert '<details class="pbi-group"' in content
    assert "<summary>Продажи</summary>" in content
    assert "<summary>Лист: Основная</summary>" in content
    assert "<summary>Продажи по датам</summary>" in content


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
