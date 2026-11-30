from core.mockup_grid import KIND_ROW, KIND_ZONE, build_grid
from core.mockup_positional import family_label, page_boxes, render_excel_blocks, render_html, visual_family


def test_grid_starts_with_zone(sample_result):
    page = sample_result.report.pages[0]
    rows = build_grid(page)
    assert rows[0].kind == KIND_ZONE
    assert "Основная" in rows[0].cells[0]
    assert any(row.kind == KIND_ROW for row in rows)
    assert any("Итог" in " ".join(row.cells) for row in rows)


def test_grid_marks_filters(sample_result):
    page = sample_result.report.pages[0]
    rows = build_grid(page)
    assert any("Фильтр" in row.cells for row in rows)


def test_grid_links_visual_and_field(sample_result):
    """Строка визуала ведёт к нему, поле — к мере или столбцу."""
    page = sample_result.report.pages[0]
    rows = build_grid(page)
    section = next(row for row in rows if row.kind == "section")
    assert section.links[0].startswith("#") and section.links[2].startswith("#")

    measure_row = next(row for row in rows
                       if any("Итог" in cell for cell in row.cells))
    assert "мера" in measure_row.cells[2]
    assert measure_row.links[2].startswith("#row-M")


def test_boxes_are_percentages(sample_result):
    page = sample_result.report.pages[0]
    boxes = page_boxes(page)
    assert len(boxes) == 2
    first = boxes[0]
    assert 0 <= first.left <= 100
    assert first.left + first.width <= 100.1
    assert first.family == "chart"
    assert boxes[1].family == "table"


def test_families():
    assert visual_family("columnChart") == "chart"
    assert visual_family("pivotTable") == "table"
    assert visual_family("slicer") == "slicer"
    assert visual_family("textbox") == "text"
    assert family_label("chart") == "Диаграмма"


def test_positional_html_and_excel(sample_result):
    page = sample_result.report.pages[0]
    html = render_html(page)
    assert 'class="mockup-canvas"' in html
    assert 'class="mockup-box"' in html
    blocks = render_excel_blocks(page)
    assert len(blocks) == 2
    row, column, height, width, label, color = blocks[0]
    assert row >= 1 and column >= 1 and height >= 1 and width >= 2
    assert label
