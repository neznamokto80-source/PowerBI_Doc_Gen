from openpyxl import load_workbook

from core.export_excel import default_excel_name, export_excel
from core.export_html import build_html, export_html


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
    assert headers[:4] == ["№ столбца", "№ таблицы", "Таблица", "Столбец"]
    # Три столбца «Продажи» и один «Календарь».
    assert columns.max_row == 5
    assert columns["A2"].value == "A101"


def test_excel_single_dependency_is_hyperlink(sample_result, tmp_path):
    """Одна зависимость столбца в Excel — кликабельная ссылка."""
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    for row in workbook["Столбцы"].iter_rows(min_row=2):
        if row[0].value == "A103":
            assert row[-1].value
            assert row[-1].hyperlink is not None
            return
    raise AssertionError("строка A103 не найдена")


def test_excel_links_between_sections(sample_result, tmp_path):
    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    sheet = workbook["Столбцы"]
    assert sheet.cell(row=2, column=3).hyperlink is not None


def test_column_formula_has_links(sample_result):
    """В формуле вычисляемого столбца — ссылка на используемое поле."""
    from core.document import RichText, build_document

    sections = {section.name: section for section in build_document(sample_result)}
    row = next(item for item in sections["Столбцы"].rows if item[0] == "A103")
    formula = row[10]
    assert isinstance(formula, RichText)
    links = [part for part in formula.parts if hasattr(part, "href")]
    assert [(part.text, part.href) for part in links] == [("[Сумма]", "#row-A102")]


def test_dependencies_skip_relationships(sample_result):
    """Связь модели не попадает в «Зависимости» столбца."""
    from core.document import build_document, cell_text

    sections = {section.name: section for section in build_document(sample_result)}
    row = next(item for item in sections["Столбцы"].rows if item[0] == "A201")
    assert "A101" not in cell_text(row[-1])


def test_dependency_links_are_stacked(sample_result, tmp_path):
    """Зависимости в ячейке идут друг под другом, а не в одну строку."""
    import re

    from core.export_html import build_html

    html = build_html(sample_result)
    assert re.search(r"</a><br><a ", html)
    assert "</a>—" not in html and "—</a>" not in html

    path = export_excel(sample_result, str(tmp_path / "doc.xlsx"))
    workbook = load_workbook(path)
    cells = [cell.value for row in workbook["Меры"].iter_rows()
             for cell in row if isinstance(cell.value, str) and "\n" in cell.value]
    assert cells
    assert all("\n\n" not in value for value in cells)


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
    assert '<div class="pbi-wrap">' in content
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
    # Расположение ведёт в строку структуры, структура — к визуалу, поле — к столбцу.
    assert 'href="#grid-VIS-v1"' in html
    assert 'id="grid-VIS-v1"' in html
    assert 'href="#row-VIS-v1"' in html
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


def test_html_focus_present(sample_result):
    content = build_html(sample_result, focus="M1")
    assert "Lineage_Upstream" in content
    assert "Итог" in content
