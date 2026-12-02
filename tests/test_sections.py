"""Разделы документа после объединения источников и связей.

Проверяется то, что видно в выгрузке: порядок разделов, справочник таблиц
внутри «Источников», тип и направление связи, ссылки листов и визуалов на
макет, нумерация блоков и правка рисков перед выгрузкой.
"""
import json
from copy import deepcopy

from core.analyzer import analyze
from core.document import Link, build_document, build_sections, cell_text
from core.export_html import build_html
from core.mockup_grid import build_grid
from core.mockup_positional import page_boxes
from core.schema import RelationshipDoc, mockup_box_id
from tests.conftest import layout, model_schema, write_pbit


def test_parameters_go_before_sources(sample_result):
    names = [section.name for section in build_sections(sample_result)]
    assert names.index("Параметры M") < names.index("Источники")
    assert "Справочник таблиц" not in names
    assert "Вычисляемые таблицы" not in names


def test_relationship_type_and_direction_are_filled(sample_result):
    """«Связи»: откуда, куда, состояние, тип и направление — без пустот."""
    result = deepcopy(sample_result)
    relation = result.model.relationships[0]
    relation.from_table = "Продажи"
    relation.from_column = "Дата"
    relation.to_table = "Календарь"
    relation.to_column = "Дата"
    relation.from_cardinality = "many"
    relation.to_cardinality = "one"
    relation.cross_filter = "oneDirection"

    sections = {section.name: section for section in build_document(result)}
    section = sections["Связи"]
    assert section.headers == ["Откуда", "Куда", "Состояние", "Тип связи",
                               "Направление фильтра"]
    row = section.rows[0]
    assert row[2] == "Активна"
    assert row[3] == "*:1"
    assert row[4] == "Односторонняя"


def test_relationship_labels_default_when_missing():
    # Power BI не пишет кардинальности связи «многие к 1»: они по умолчанию.
    assert RelationshipDoc().type_label == "*:1"
    assert RelationshipDoc(from_cardinality="one",
                           to_cardinality="one").type_label == "1:1"
    assert RelationshipDoc(to_cardinality="many").type_label == "*:*"
    assert RelationshipDoc(from_cardinality="one",
                           to_cardinality="many").type_label == "1:*"
    assert RelationshipDoc().direction_label == "Односторонняя"
    assert RelationshipDoc(cross_filter="bothDirections").direction_label \
        == "Двунаправленная"


def test_pages_link_to_mockup(sample_result):
    sections = {section.name: section for section in build_sections(sample_result)}
    name_cell = sections["Листы"].rows[0][1]
    assert isinstance(name_cell, Link)
    assert name_cell.href == "#mockup-osnovnaya"
    html = build_html(sample_result)
    assert 'href="#mockup-osnovnaya"' in html
    assert 'id="mockup-osnovnaya"' in html


def test_pages_do_not_link_without_mockup(sample_result):
    sections = {section.name: section
                for section in build_sections(sample_result, mockup="none")}
    assert not isinstance(sections["Листы"].rows[0][1], Link)


def test_grid_numbering_and_link_to_positional(sample_result):
    """Структура: «Название (тип · №)» и переход на блок расположения."""
    page = sample_result.report.pages[0]
    rows = build_grid(page)
    section_row = next(row for row in rows if row.kind == "section")
    assert section_row.cells[0] == "1"
    assert section_row.cells[2] == "Продажи по датам (columnChart · 1)"
    assert section_row.links[0] == f"#{mockup_box_id(page.visuals[0])}"

    titled = next(row for row in rows if row.kind == "section" and row.cells[0] == "2")
    assert titled.cells[2].startswith("(")
    assert " · 2)" in titled.cells[2]


def test_positional_boxes_are_numbered_like_grid(sample_result):
    page = sample_result.report.pages[0]
    boxes = page_boxes(page)
    assert boxes[0].label == "Продажи по датам (columnChart · 1)"
    assert boxes[1].label.startswith("(")


def test_structure_replaces_visual_section(sample_result):
    """Раздел «Визуальные элементы» не дублирует сетку «Структура»."""
    names = [section.name for section in build_sections(sample_result)]
    assert "Визуальные элементы" not in names
    # Без структуры листа раздел остаётся — иначе визуалы негде смотреть.
    names = [section.name
             for section in build_sections(sample_result, mockup="none")]
    assert "Визуальные элементы" in names
    html = build_html(sample_result)
    assert "<h2>Визуальные элементы" not in html
    assert 'href="#grid-' in html and 'id="grid-' in html
    assert ".mockup-box:target{" in html


def test_visual_caption_starts_with_name():
    """В документе подпись — «Название (тип)», а не «тип (Название)»."""
    from core.document import visual_label
    from core.schema import VisualDoc

    visual = VisualDoc(visual_id="v1", visual_type="columnChart",
                       title="Прибыль по месяцам")
    assert visual_label(visual) == "Прибыль по месяцам (columnChart)"
    assert visual_label(VisualDoc(visual_type="slicer")) == "slicer"


def test_grid_field_shows_table_and_field(sample_result):
    """Поле в структуре записано как в модели: ``Таблица[Поле]``."""
    rows = build_grid(sample_result.report.pages[0])
    texts = [row.cells[2] for row in rows if row.kind == "row"]
    # Вид поля — значок, а не слово «· столбец».
    assert "Календарь[Дата] ▦" in texts
    assert "Продажи[Итог] Σ" in texts


def test_parameter_field_in_y_is_shown(tmp_path):
    """Поле-параметр в роли Y видно в структуре как «Параметр[Параметр]»."""
    report = layout()
    config = {"singleVisual": {
        "visualType": "columnChart",
        "projections": {
            "Category": [{"queryRef": "Календарь.Дата"}],
            "Y": [{"queryRef": "Параметр.Параметр"}],
        },
    }}
    report["sections"][0]["visualContainers"].append(
        {"id": "v4", "x": 10, "y": 320, "z": 2, "width": 400,
         "height": 200, "config": json.dumps(config)})
    result = analyze(str(write_pbit(tmp_path / "param.pbit",
                                   model_schema(), report)))

    rows = build_grid(result.report.pages[0])
    roles = {row.cells[1]: row.cells[2] for row in rows
             if row.visual_id == "v4" and row.kind == "row"}
    assert roles["Y"] == "Параметр[Параметр] •"


def test_dax_number_suffix_removed(tmp_path):
    """Литерал DAX читается по-человечески: ``0L`` → ``0``."""
    report = layout()
    container = report["sections"][0]["visualContainers"][1]
    config = json.loads(container["config"])
    back_color = config["singleVisual"]["objects"]["values"][0][
        "properties"]["backColor"]
    back_color["solid"]["color"]["expr"]["Conditional"]["Cases"][0]["Value"] = {
        "Comparison": {
            "ComparisonKind": 1,
            "Left": {"Measure": {"Property": "Прибыль"}},
            "Right": {"Literal": {"Value": "0L"}},
        }
    }
    container["config"] = json.dumps(config)
    result = analyze(str(write_pbit(tmp_path / "lit.pbit",
                                   model_schema(), report)))

    rule = result.report.conditional_formats[0].rule
    assert rule == "Прибыль > 0"
    assert "L" not in rule


def test_tooltip_fields_are_shown(tmp_path):
    """Поля роли Tooltips попадают в карточку визуала и в карточку макета."""
    report = layout()
    container = report["sections"][0]["visualContainers"][0]
    config = json.loads(container["config"])
    config["singleVisual"]["projections"]["Tooltips"] = [
        {"queryRef": "measure: Продажи.Маржа %"}]
    container["config"] = json.dumps(config)
    result = analyze(str(write_pbit(tmp_path / "tip.pbit",
                                    model_schema(), report)))

    sections = {section.name: section
                for section in build_document(result, mockup="none")}
    block = next(block for block in sections["Визуальные элементы"].blocks[0].blocks
                 if block.title.startswith("Продажи по датам"))
    assert "Тултипы" in block.note
    assert "Маржа %" in block.note

    # В структуре листа тултипы — в колонке «Примечание».
    rows = build_grid(result.report.pages[0])
    notes = [row.cells[-1] for row in rows if row.kind == "section"]
    assert any("Тултипы" in note and "Маржа %" in note for note in notes)


def test_measure_in_shape_text_is_used(tmp_path):
    """Мера, привязанная к тексту фигуры (Style → Text), не «неиспользуемая»."""
    schema = model_schema()
    schema["model"]["tables"][0]["measures"].append(
        {"name": "Подпись фигуры", "expression": ["1"]})
    schema["model"]["tables"][0]["measures"].append(
        {"name": "Никем не используется", "expression": ["2"]})
    report = layout()
    shape_config = {"singleVisual": {
        "visualType": "shape",
        "objects": {"text": [{"properties": {"text": {"expr": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": "Продажи"}},
                "Property": "Подпись фигуры",
            }}}}}]},
    }}
    report["sections"][0]["visualContainers"].append(
        {"id": "v3", "x": 10, "y": 320, "z": 2, "width": 300,
         "height": 100, "config": json.dumps(shape_config)})
    result = analyze(str(write_pbit(tmp_path / "shape.pbit", schema, report)))

    sections = {section.name: section for section in build_document(result)}
    texts = " ".join(cell_text(row[0])
                     for row in sections["Неиспользуемые объекты"].rows)
    assert "Подпись фигуры" not in texts
    assert "Никем не используется" in texts
    assert any("Style → Text" in (block.note or "")
               for block in sections["Неиспользуемые объекты"].blocks)


def test_conditional_format_links_to_visual(sample_result):
    """Поле УФ ведёт к визуалу, а примечание стоит у поля в структуре."""
    result = deepcopy(sample_result)
    sections = {section.name: section for section in build_document(result)}
    cell = sections["Условное форматирование"].rows[0][0]
    assert isinstance(cell, Link)
    assert cell.href.startswith("#mockup-box-")
    assert any(icon in cell.text for icon in ("▦", "Σ"))

    rows = build_grid(result.report.pages[0])
    marked = [row for row in rows
              if row.kind == "row" and "Условное форматирование" in row.cells[-1]]
    assert marked


def test_risks_override_from_gui(sample_result):
    """Отредактированный список рисков заменяет найденный автоматически."""
    result = deepcopy(sample_result)
    sections = {section.name: section for section in build_document(result)}
    assert sections["Риски публикации"].rows[0][:2] != []

    from core.leaks import Risk

    result.risks = [Risk(level="Высокий", rule="Своё правило",
                         object="Моя таблица", fragment="фрагмент")]
    sections = {section.name: section for section in build_document(result)}
    row = sections["Риски публикации"].rows[0]
    assert cell_text(row[1]) == "Своё правило"
    assert cell_text(row[2]) == "Моя таблица"

    result.risks = []
    sections = {section.name: section for section in build_document(result)}
    assert sections["Риски публикации"].rows[0][1] == "Рисков не найдено"
