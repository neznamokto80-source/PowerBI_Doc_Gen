"""Страница «Документация»: разделы, макет листов и lineage по фокусу."""
from __future__ import annotations

import base64
from typing import Dict

from PyQt5.QtCore import QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QImage, QPainter, QPen
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.document import Block, Link, RichText, Section, build_document
from core.mockup_grid import GRID_HEADERS, KIND_SECTION, build_grid
from core.mockup_positional import page_boxes
from core.schema import mockup_page_anchor
from gui.views.base import EmptyState, fill_table

MAX_ROWS = 1200


class MockupCanvas(QWidget):
    """Позиционный макет листа: блоки в масштабе координат.

    Клик по блоку сообщает ID визуала, чтобы раздел мог открыть его строку
    в структуре листа (там же перечислены поля визуала).
    """

    visualClicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._page = None
        self._boxes = []
        self._rects = []
        self._highlight = ""
        # Слой, изменённый кнопками ⤒/⤓: ID блока → новое значение z.
        self._z: Dict[str, float] = {}
        self.setMinimumHeight(420)

    def set_page(self, page) -> None:
        self._page = page
        self._boxes = page_boxes(page) if page is not None else []
        self._z = {}
        self._layout_rects()
        self.update()

    def highlight(self, visual_id: str) -> None:
        """Выделить блок элемента (переход из структуры на расположение)."""
        self._highlight = visual_id or ""
        self.update()

    def _layout_rects(self) -> None:
        """Пересчитать прямоугольники блоков под текущий размер виджета."""
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        self._rects = []
        for box in self._boxes:
            rect = QRectF(box.left / 100 * width, box.top / 100 * height,
                          max(box.width / 100 * width, 8),
                          max(box.height / 100 * height, 6))
            self._rects.append((rect, box.visual_id))

    def resizeEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        self._layout_rects()
        super().resizeEvent(event)

    def _effective_z(self, visual_id: str, box) -> float:
        return self._z.get(visual_id, box.z)

    def _ordered(self):
        """Пары (прямоугольник, ID) снизу вверх с учётом кнопок слоя."""
        pairs = list(zip(self._rects, self._boxes))
        pairs.sort(key=lambda pair: self._effective_z(pair[0][1], pair[1]))
        return pairs

    @staticmethod
    def _button_rects(rect: QRectF):
        """Кнопки ⤒ и ⤓ в правом верхнем и нижнем углах блока."""
        size = 11.0
        top = QRectF(rect.right() - size, rect.top(), size, size)
        bottom = QRectF(rect.right() - size, rect.bottom() - size,
                        size, size)
        return top, bottom

    def mousePressEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        for (rect, visual_id), box in reversed(self._ordered()):
            if not visual_id or not rect.contains(event.pos()):
                continue
            raise_rect, back_rect = self._button_rects(rect)
            if raise_rect.contains(event.pos()):
                top = max(self._effective_z(vid, item)
                          for (_, vid), item in zip(self._rects, self._boxes))
                self._z[visual_id] = top + 1
                self.update()
                return
            if back_rect.contains(event.pos()):
                bottom = min(self._effective_z(vid, item)
                             for (_, vid), item in zip(self._rects, self._boxes))
                self._z[visual_id] = bottom - 1
                self.update()
                return
            self.visualClicked.emit(visual_id)
            return
        super().mousePressEvent(event)

    def _paint_page_background(self, painter: QPainter) -> None:
        """Цвет и картинка фона листа из темы — как в HTML-макете."""
        page = self._page
        if page is None:
            painter.fillRect(self.rect(), QColor("#ffffff"))
            return
        color = QColor(page.background or "#ffffff")
        color.setAlphaF(max(0.0, min(1.0, page.background_alpha)))
        painter.fillRect(self.rect(), color)
        image_data = page.background_image or ""
        if not image_data:
            return
        if image_data.startswith("data:") and "," in image_data:
            image_data = image_data.split(",", 1)[1]
        try:
            image = QImage.fromData(base64.b64decode(image_data))
        except (ValueError, TypeError):
            return
        if image.isNull():
            return
        target = self.rect()
        scaling = (page.background_image_scaling or "").casefold()
        if scaling == "stretch":
            image = image.scaled(target.size(), Qt.IgnoreAspectRatio,
                                 Qt.SmoothTransformation)
        elif scaling == "fill":
            image = image.scaled(target.size(), Qt.KeepAspectRatioByExpanding,
                                 Qt.SmoothTransformation)
        else:
            image = image.scaled(target.size(), Qt.KeepAspectRatio,
                                 Qt.SmoothTransformation)
        alpha = max(0.0, min(1.0, page.background_image_alpha))
        painter.setOpacity(alpha)
        left = target.left() + (target.width() - image.width()) // 2
        top = target.top() + (target.height() - image.height()) // 2
        painter.drawImage(left, top, image)
        painter.setOpacity(1.0)

    def paintEvent(self, event) -> None:  # noqa: N802 - имя из Qt
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self._paint_page_background(painter)
        self._layout_rects()
        if not self._boxes:
            painter.setPen(QColor("#6b7280"))
            painter.drawText(self.rect(), Qt.AlignCenter,
                             "На листе нет визуальных элементов")
            return

        font = painter.font()
        font.setPointSize(7)
        painter.setFont(font)
        # Выделенный блок рисуется последним: он оказывается на переднем
        # плане, даже если по слою должен быть ниже соседей. Без выделения
        # порядок прежний — по слою элемента.
        pairs = self._ordered()
        # Выделенный блок рисуется последним поверх остальных.
        pairs.sort(key=lambda pair: bool(pair[0][1])
                   and pair[0][1] == self._highlight)
        for (rect, visual_id), box in pairs:
            fill = QColor(box.fill)
            if box.page_background and not box.background:
                # Как в HTML: визуал без своего фона пропускает фон листа.
                fill = QColor(0, 0, 0, 0)
            else:
                fill.setAlphaF(max(0.0, min(1.0, box.background_alpha)))
            painter.fillRect(rect, fill)
            active = bool(visual_id) and visual_id == self._highlight
            if active:
                painter.setPen(QPen(QColor("#0078d4"), 3))
            else:
                painter.setPen(QPen(QColor(box.border), 1))
            painter.drawRect(rect)
            painter.setPen(QColor("#1f2430"))
            painter.drawText(rect.toRect().adjusted(2, 1, -2, -1),
                             Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap,
                             box.label)
            # Кнопки смены слоя — как на макете в HTML.
            if rect.width() >= 24 and rect.height() >= 20:
                raise_rect, back_rect = self._button_rects(rect)
                painter.save()
                small = painter.font()
                small.setPointSize(6)
                small.setBold(True)
                painter.setFont(small)
                painter.fillRect(raise_rect, QColor("#0078d4"))
                painter.setPen(QColor("#ffffff"))
                painter.drawText(raise_rect, Qt.AlignCenter, "⤒")
                painter.fillRect(back_rect, QColor("#5b6472"))
                painter.drawText(back_rect, Qt.AlignCenter, "⤓")
                painter.restore()


class DocsPanel(QWidget):
    """Разделы документации, макет листов и фокус lineage одной лентой вкладок."""

    def __init__(self, context, log, parent=None, result=None):
        super().__init__(parent)
        self.context = context
        self.log = log
        # Своя версия отчёта: сравнение показывает документацию «стало».
        self._result = result
        self._tables: Dict[int, QTableWidget] = {}
        self._section_tabs: Dict[str, int] = {}
        self._row_index: Dict[str, Dict[str, int]] = {}
        self._section_rows: Dict[str, list] = {}
        self._mockup_mode = None
        self._mockup_grid = None
        self._mockup_rows = None
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------ #
    #  Интерфейс
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Фильтр по строкам текущего раздела…")
        self.filter_edit.textChanged.connect(self._apply_filter)
        layout.addWidget(self.filter_edit)

        self.tabs = QTabWidget()
        self.tabs.setUsesScrollButtons(True)
        self.tabs.currentChanged.connect(self._apply_filter)
        layout.addWidget(self.tabs, 1)

    # ------------------------------------------------------------------ #
    #  Наполнение
    # ------------------------------------------------------------------ #

    def refresh(self) -> None:
        self.tabs.clear()
        self._tables.clear()
        self._section_tabs.clear()
        self._row_index.clear()
        self._section_rows.clear()
        self._mockup_mode = None
        self._mockup_grid = None
        self._mockup_rows = None
        self._mockup_page_combo = None
        self._mockup_canvas = None
        self._mockup_stack = None
        self._mockup_tab = None

        result = self._result if self._result is not None else self.context.result
        if result is None:
            self.tabs.addTab(EmptyState(
                "Документации пока нет",
                "Выберите файл .pbit или .pbix вверху и нажмите «Анализировать» — "
                "здесь появятся разделы модели, листы, визуалы и макет.",
                ["Модель: таблицы, столбцы, меры, связи, источники.",
                 "Отчёт: листы, визуалы, фильтры, условное форматирование.",
                 "Макет: структурная сетка и расположение по координатам."],
            ), "Документация")
            self.filter_edit.setEnabled(False)
            return

        self.filter_edit.setEnabled(True)
        for section in build_document(result):
            self._add_section_tab(section)

        self._add_mockup_tab(result)
        self._add_lineage_tab(result)

    def set_result(self, result) -> None:
        """Показать документацию другого отчёта (версия «стало»)."""
        self._result = result
        self.refresh()

    def focus_text(self, text: str) -> None:
        """Перейти к строкам с указанным текстом (изменение → документация)."""
        value = (text or "").strip()
        if not value:
            return
        self.filter_edit.setText(value)
        lowered = value.casefold()
        for index in range(self.tabs.count()):
            table = self._tables.get(id(self.tabs.widget(index)))
            if table is None:
                continue
            for row in range(table.rowCount()):
                for column in range(table.columnCount()):
                    item = table.item(row, column)
                    if item is None or lowered not in item.text().casefold():
                        continue
                    self.tabs.setCurrentIndex(index)
                    table.setCurrentCell(row, 0)
                    table.selectRow(row)
                    table.scrollToItem(item)
                    return

    def _add_section_tab(self, section: Section) -> None:
        table = QTableWidget()
        fill_table(table, section, max_rows=MAX_ROWS)
        self._row_index[section.name] = self._block_rows(section)
        self._section_rows[section.name] = section.rows

        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.addWidget(table)

        if not section.rows:
            note = QLabel("Нет строк")
            note.setObjectName("subtitle")
            layout.addWidget(note)
        elif section.count > MAX_ROWS:
            note = QLabel(f"Показаны первые {MAX_ROWS} из {section.count} строк — "
                          f"полный раздел есть в выгруженном документе.")
            note.setObjectName("tooltip")
            layout.addWidget(note)

        self.tabs.addTab(wrapper, section.name)
        self._tables[id(wrapper)] = table
        self._section_tabs[section.name] = self.tabs.count() - 1
        # Ссылки в ячейках работают во всех разделах: название таблицы
        # в «Справочнике таблиц» ведёт к её группе в «Столбцах»/«Мерах».
        table.cellClicked.connect(self._on_cell_link)

    @staticmethod
    def _block_rows(section: Section) -> Dict[str, int]:
        """Якорь блока → номер его первой строки в плоской таблице раздела."""
        mapping: Dict[str, int] = {}
        position = 0

        def walk(block: Block) -> None:
            nonlocal position
            if block.anchor:
                mapping[block.anchor] = position
            position += len(block.rows)
            for child in block.blocks:
                walk(child)

        for block in section.blocks:
            walk(block)
        return mapping

    def _add_mockup_tab(self, result) -> None:
        if not result.report.has_report_layer:
            self.tabs.addTab(EmptyState(
                "Макет недоступен",
                result.report.absent_reason,
                ["Макет листов строится по Report/Layout, которого в .pbix нет.",
                 "Модель .pbix документируется разделами модели."],
            ), "Макет листов")
            return

        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        page_combo = QComboBox()
        for page in result.report.pages:
            page_combo.addItem(f"{page.name} · {page.size}", page.name)
        mode_combo = QComboBox()
        # Сначала визуал макета, затем табличная сетка блоков.
        mode_combo.addItems(["Расположение", "Структура"])

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(QLabel("Лист:"))
        controls.addWidget(page_combo)
        controls.addWidget(QLabel("Режим:"))
        controls.addWidget(mode_combo)
        controls.addStretch()
        layout.addLayout(controls)

        stack = QStackedWidget()
        grid_table = QTableWidget()
        canvas = MockupCanvas()
        stack.addWidget(canvas)
        stack.addWidget(grid_table)
        layout.addWidget(stack, 1)
        page_rows: Dict[str, list] = {"rows": []}

        def show_page() -> None:
            page = result.report.page(page_combo.currentData())
            if page is None:
                return
            rows = build_grid(page)
            grid_table.clear()
            grid_table.setColumnCount(len(GRID_HEADERS))
            grid_table.setRowCount(len(rows))
            grid_table.setHorizontalHeaderLabels(list(GRID_HEADERS))
            for row_index, row in enumerate(rows):
                for column_index in range(len(GRID_HEADERS)):
                    value = row.cells[column_index] if column_index < len(row.cells) else ""
                    grid_table.setItem(row_index, column_index,
                                       QTableWidgetItem(str(value)))
            grid_table.resizeColumnsToContents()
            page_rows["rows"] = rows
            canvas.set_page(page)

        def open_from_grid(row: int, column: int) -> None:
            rows = page_rows["rows"]
            if not (0 <= row < len(rows)):
                return
            grid_row = rows[row]
            href = (grid_row.links[column]
                    if column < len(grid_row.links) else "")
            if href.startswith("#mockup-box-"):
                self._show_layout(grid_row.visual_id)
                return
            if href and self._goto_anchor(href):
                self.context.status("Поле: строка в документации")
                return
            self._open_visual(grid_row.anchor)

        grid_table.cellClicked.connect(open_from_grid)
        canvas.visualClicked.connect(self._show_structure)
        self._mockup_mode = mode_combo
        self._mockup_grid = grid_table
        self._mockup_rows = page_rows
        self._mockup_page_combo = page_combo
        self._mockup_canvas = canvas
        self._mockup_stack = stack

        page_combo.currentIndexChanged.connect(show_page)
        mode_combo.currentIndexChanged.connect(stack.setCurrentIndex)
        show_page()

        self._mockup_tab = self.tabs.addTab(wrapper, "Макет листов")

    def _add_lineage_tab(self, result) -> None:
        graph = result.lineage
        if graph is None:
            return

        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        focus_combo = QComboBox()
        for node_id, node_type, name in graph.focus_options():
            focus_combo.addItem(f"{node_id} · {node_type} · {name}", node_id)
        direction = QComboBox()
        direction.addItems(["Оба направления", "Только вверх (влияет)",
                            "Только вниз (влияние)"])
        run = QPushButton("Показать зависимости")
        run.setObjectName("secondary")

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(QLabel("Фокус:"))
        controls.addWidget(focus_combo, 1)
        controls.addWidget(direction)
        controls.addWidget(run)
        layout.addLayout(controls)

        table = QTableWidget()
        layout.addWidget(table, 1)

        def show() -> None:
            node_id = focus_combo.currentData()
            mode = {0: "both", 1: "up", 2: "down"}[direction.currentIndex()]
            headers = ["ID фокуса", "Тип фокуса", "Имя фокуса",
                       "Тип источника", "ID источника", "Имя источника",
                       "Тип приемника", "ID приемника", "Имя приемника",
                       "Тип связи", "Контекст"]
            rows = graph.rows(str(node_id), mode) if node_id else []
            table.clear()
            table.setColumnCount(len(headers))
            table.setRowCount(min(len(rows), MAX_ROWS))
            table.setHorizontalHeaderLabels(headers)
            for row_index, row in enumerate(rows[:MAX_ROWS]):
                for column_index, value in enumerate(row):
                    table.setItem(row_index, column_index,
                                  QTableWidgetItem(str(value)))
            table.resizeColumnsToContents()
            self.context.focus = str(node_id or "")
            self.log(f"Lineage: {graph.describe(str(node_id))} — связей: {len(rows)}",
                     "info")

        run.clicked.connect(show)
        self.tabs.addTab(wrapper, "Lineage по фокусу")
        show()

    # ------------------------------------------------------------------ #
    #  Переходы между макетом, визуалами и полями
    # ------------------------------------------------------------------ #

    def _focus_row(self, tab_name: str, column: int, value: str) -> bool:
        """Перейти на вкладку и выделить строку с указанным значением."""
        index = self._section_tabs.get(tab_name)
        if index is None:
            return False
        self.tabs.setCurrentIndex(index)
        table = self._tables.get(id(self.tabs.widget(index)))
        if table is None:
            return False
        for row in range(table.rowCount()):
            item = table.item(row, column)
            if item is not None and item.text() == value:
                table.setCurrentCell(row, 0)
                table.selectRow(row)
                table.scrollToItem(item)
                return True
        return False

    def _show_layout(self, visual_id: str) -> None:
        """Клик по строке структуры: элемент на расположении и его подсветка."""
        canvas = getattr(self, "_mockup_canvas", None)
        if canvas is None or not visual_id:
            return
        canvas.highlight(visual_id)
        if self._mockup_mode is not None:
            self._mockup_mode.setCurrentIndex(0)  # режим «Расположение»
        self.context.status("Элемент выделен на расположении")

    def _show_structure(self, visual_id: str) -> None:
        """Клик по блоку расположения: строка этого визуала в структуре листа."""
        if not visual_id or self._mockup_grid is None or self._mockup_mode is None:
            return
        self._mockup_mode.setCurrentIndex(1)  # режим «Структура»
        table = self._mockup_grid
        rows = (self._mockup_rows or {}).get("rows", [])
        for index, row in enumerate(rows):
            if row.kind == KIND_SECTION and row.visual_id == visual_id:
                table.setCurrentCell(index, 0)
                table.selectRow(index)
                item = table.item(index, 0)
                if item is not None:
                    table.scrollToItem(item)
                self.context.status(
                    f"Визуал {visual_id}: строка в структуре листа")
                return

    def _open_visual(self, anchor: str) -> None:
        """Клик по визуалу макета: его строка в структуре листа.

        Отдельного раздела «Визуальные элементы» в документе больше нет:
        визуалы перечислены в сетке «Структура», а раздел остался только в
        режимах без структуры.
        """
        if not anchor:
            return
        name = "Визуальные элементы"
        target = anchor[5:] if anchor.startswith("grid-") else anchor
        tab = self._section_tabs.get(name)
        row = self._row_index.get(name, {}).get(target)
        if tab is None or row is None:
            self._open_in_structure(anchor, target)
            return
        self.tabs.setCurrentIndex(tab)
        table = self._tables.get(id(self.tabs.widget(tab)))
        if table is None or row >= table.rowCount():
            return
        table.setCurrentCell(row, 0)
        table.selectRow(row)
        item = table.item(row, 0)
        if item is not None:
            table.scrollToItem(item)
        self.context.status("Визуал: строка в «Визуальные элементы»")

    def _open_in_structure(self, anchor: str, target: str) -> None:
        """Найти визуал по якорю строки сетки и открыть его в «Структуре»."""
        rows = (self._mockup_rows or {}).get("rows", [])
        for row in rows:
            if row.anchor and row.anchor in (anchor.lstrip("#"), target):
                self._show_structure(row.visual_id)
                return

    def _goto_anchor(self, href: str) -> bool:
        """Перейти к строке по якорю ссылки документа.

        Ссылка листа ведёт на его макет («Расположение»), поэтому сначала
        проверяются якоря листов, затем — якоря строк разделов.
        """
        anchor = str(href or "").lstrip("#")
        if not anchor:
            return False
        if anchor.startswith("mockup-") and self._goto_mockup_page(anchor):
            return True
        for name, mapping in self._row_index.items():
            row = mapping.get(anchor)
            if row is None:
                continue
            tab = self._section_tabs.get(name)
            table = (self._tables.get(id(self.tabs.widget(tab)))
                     if tab is not None else None)
            if table is None or row >= table.rowCount():
                continue
            self.tabs.setCurrentIndex(tab)
            table.setCurrentCell(row, 0)
            table.selectRow(row)
            item = table.item(row, 0)
            if item is not None:
                table.scrollToItem(item)
            return True
        return False

    def _goto_mockup_page(self, anchor: str) -> bool:
        """Открыть макет листа по якорю «mockup-…» в режиме «Расположение»."""
        combo = self._mockup_page_combo
        if combo is None or self._mockup_tab is None:
            return False
        result = self._result if self._result is not None else self.context.result
        if result is None:
            return False
        for index, page in enumerate(result.report.pages):
            if mockup_page_anchor(page) != anchor:
                continue
            self.tabs.setCurrentIndex(self._mockup_tab)
            combo.setCurrentIndex(index)
            if self._mockup_mode is not None:
                self._mockup_mode.setCurrentIndex(0)
            return True
        return False

    def _on_cell_link(self, row: int, column: int) -> None:
        """Клик по ячейке со ссылкой: переход к её якорю."""
        name = self.tabs.tabText(self.tabs.currentIndex())
        values = self._section_rows.get(name) or []
        if not (0 <= row < len(values)):
            return
        cells = values[row]
        value = cells[column] if column < len(cells) else None
        if isinstance(value, RichText):
            value = next((part for part in value.parts
                          if isinstance(part, Link)), None)
        if isinstance(value, Link):
            self._goto_anchor(value.href)

    # ------------------------------------------------------------------ #
    #  Фильтр
    # ------------------------------------------------------------------ #

    def _apply_filter(self) -> None:
        current = self.tabs.currentWidget()
        if current is None:
            return
        table = self._tables.get(id(current))
        if table is None:
            return
        text = self.filter_edit.text().strip().casefold()
        for row in range(table.rowCount()):
            if not text:
                table.setRowHidden(row, False)
                continue
            match = False
            for column in range(table.columnCount()):
                item = table.item(row, column)
                if item is not None and text in item.text().casefold():
                    match = True
                    break
            table.setRowHidden(row, not match)
