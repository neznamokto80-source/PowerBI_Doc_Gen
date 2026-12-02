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
    assert any(any(str(cell).startswith("Фильтр") for cell in row.cells)
               for row in rows)


def test_grid_links_visual_and_field(sample_result):
    """Строка визуала ведёт к нему, поле — к мере или столбцу."""
    page = sample_result.report.pages[0]
    rows = build_grid(page)
    section = next(row for row in rows if row.kind == "section")
    assert section.links[0].startswith("#") and section.links[2].startswith("#")

    measure_row = next(row for row in rows
                       if any("Итог" in cell for cell in row.cells))
    assert "Σ" in measure_row.cells[2]  # значок меры вместо слова «мера»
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


def test_group_is_expanded_into_children():
    """Группа не рисуется; дети стоят по абсолютным координатам группы."""
    from core.schema import PageDoc, VisualDoc

    page = PageDoc(page_id="p1", display_name="Лист", width=1000, height=500)
    page.visuals = [
        VisualDoc(visual_id="g1", visual_type="group", title="Доход",
                  is_group=True, x=100, y=50, width=400, height=200, z=10),
        VisualDoc(visual_id="c1", visual_type="multiRowCard", title="Доход",
                  x=0, y=0, width=400, height=100, z=0,
                  parent_group_id="g1"),
        VisualDoc(visual_id="c2", visual_type="multiRowCard",
                  x=0, y=100, width=400, height=100, z=1,
                  parent_group_id="g1"),
    ]
    boxes = page_boxes(page)
    assert [box.visual_id for box in boxes] == ["c1", "c2"]
    assert (boxes[0].left, boxes[0].top) == (10.0, 10.0)
    assert boxes[1].top == 30.0
    assert boxes[0].box_id == "mockup-box-c1"


def test_families():
    assert visual_family("columnChart") == "chart"
    assert visual_family("pivotTable") == "table"
    assert visual_family("slicer") == "slicer"
    assert visual_family("textbox") == "text"
    assert family_label("chart") == "Диаграмма"


def test_mockup_uses_layout_style_and_content():
    """Фон, рамка и заголовок из Layout попадают в макет; диаграмма рисуется."""
    from core.schema import PageDoc, VisualDoc, VisualFieldDoc

    page = PageDoc(page_id="p1", display_name="Лист", width=1000,
                   height=500, background="#eef7f5")
    page.visuals = [VisualDoc(
        visual_id="v1", visual_type="columnChart", title="Выручка по месяцам",
        x=10, y=10, width=600, height=300, z=1,
        background="#ffffff", border_color="#cccccc", border_radius=8,
        title_color="#333333", palette=["#118dff", "#e66c37"],
        fields=[VisualFieldDoc(role="Category", display_name="Месяц"),
                VisualFieldDoc(role="Y", display_name="Выручка")],
    )]
    html = render_html(page)
    assert "background:rgba(238,247,245,1)" in html
    assert "background:rgba(255,255,255,1)" in html
    assert "border-radius:8px" in html
    assert '<div class="mockup-title" style="color:#333333">' in html
    assert 'class="mockup-bars"' in html
    assert "#118dff" in html


def test_theme_color_resolves():
    from core.schema import theme_color

    assert theme_color("0:0", ["#118dff"]) == "#118dff"
    assert theme_color("0:-0.2", ["#ffffff"]) == "#cccccc"
    assert theme_color("0:0.2", ["#000000"]) == "#333333"


def test_positional_html_and_excel(sample_result):
    page = sample_result.report.pages[0]
    html = render_html(page)
    assert 'class="mockup-canvas"' in html
    assert 'class="mockup-box' in html
    blocks = render_excel_blocks(page)
    assert len(blocks) == 2
    row, column, height, width, label, color, box_id = blocks[0]
    assert box_id.startswith("mockup-box-")
    assert row >= 1 and column >= 1 and height >= 1 and width >= 2
    assert label
