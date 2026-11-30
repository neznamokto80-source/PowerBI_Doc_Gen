"""Анализ влияния изменений: «что сломается» по графу зависимостей.

Для каждого удалённого, изменённого или переименованного объекта берутся
зависимые от него меры, столбцы и визуалы. Удалённые объекты ищутся в графе
старой версии (именно там ещё есть связи), изменённые — в новой.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

from core.diff import CHANGED, REMOVED, RENAMED, SUMMARY_NAME
from core.document import Section
from core.lineage import RELATION_CONTAINS, RELATION_SUPPLY
from core.schema import AnalysisResult, section_anchor

IMPACT_NAME = "Влияние изменений"
HEADERS = ["Изменённый объект", "Что затронуто", "Тип изменения",
           "Как проявляется"]
MAX_ROWS = 300


def _label_index(result: AnalysisResult) -> Dict[str, List[str]]:
    """Подписи объектов → ID узлов графа.

    Документация подписывает столбцы как ``Таблица[Столбец]``, а в графе имя
    узла — только имя столбца, поэтому нужен отдельный индекс.
    """
    index: Dict[str, List[str]] = {}

    def add(label: str, node_id: str) -> None:
        key = (label or "").strip().casefold()
        if key and node_id:
            index.setdefault(key, []).append(node_id)

    for table in result.model.tables:
        add(table.name, table.table_id)
        for column in table.columns:
            add(f"{table.name}[{column.name}]", column.column_id)
            add(column.name, column.column_id)
        for measure in table.measures:
            add(measure.name, measure.measure_id)
    for page in result.report.pages:
        add(page.name, f"page:{page.page_id or page.name}")
        for visual in page.visuals:
            name = visual.title or visual.visual_type or "визуал"
            add(f"{page.name} · {name}", f"VIS:{page.name}:{visual.visual_id}")
            add(name, f"VIS:{page.name}:{visual.visual_id}")
    return index


def _find_nodes(index: Dict[str, List[str]], label: str) -> List[str]:
    key = (label or "").strip().casefold()
    return index.get(key, [])


def _affected(graph: Any, node_id: str) -> List[Tuple[str, str, str]]:
    """Зависимые объекты: ``(ID, подпись, чем связано)``."""
    if graph is None or node_id not in graph.nodes:
        return []
    found: List[Tuple[str, str, str]] = []
    seen: Set[str] = set()
    for edge in graph.downstream(node_id):
        if edge.relation in (RELATION_CONTAINS, RELATION_SUPPLY):
            continue
        if edge.target_id in seen:
            continue
        seen.add(edge.target_id)
        node = graph.nodes.get(edge.target_id)
        name = node.name if node else edge.target_name
        kind = node.node_type if node else edge.target_type
        detail = edge.relation
        if edge.context:
            detail += f" · {edge.context}"
        found.append((edge.target_id, f"{kind}: {name}", detail))
    return found


def build_impact_section(diff: Any) -> Optional[Section]:
    """Раздел «Влияние изменений» или ``None``, если влияния нет."""
    old = getattr(diff, "old", None)
    new = getattr(diff, "new", None)
    if old is None and new is None:
        return None

    old_index = _label_index(old) if old is not None else {}
    new_index = _label_index(new) if new is not None else {}
    old_graph = old.lineage if old is not None else None
    new_graph = new.lineage if new is not None else None

    rows: List[List[Any]] = []
    seen: Set[Tuple[str, str, str]] = set()
    truncated = False

    for section in diff.sections:
        if section.name in (SUMMARY_NAME, IMPACT_NAME):
            continue
        for row in section.rows:
            if len(row) < 2:
                continue
            change = row[1]
            if change not in (REMOVED, CHANGED, RENAMED):
                continue
            label = str(row[0])
            if change == REMOVED:
                nodes, graph = _find_nodes(old_index, label), old_graph
            elif change == RENAMED:
                old_label = str(row[3]) if len(row) > 3 else label
                nodes = (_find_nodes(old_index, old_label)
                         or _find_nodes(new_index, label))
                graph = old_graph if _find_nodes(old_index, old_label) else new_graph
            else:
                nodes, graph = _find_nodes(new_index, label), new_graph
            for node_id in nodes:
                for _target_id, target, detail in _affected(graph, node_id):
                    key = (label, change, target)
                    if key in seen:
                        continue
                    seen.add(key)
                    if len(rows) >= MAX_ROWS:
                        truncated = True
                        break
                    rows.append([label, target, change, detail])
                if truncated:
                    break
            if truncated:
                break
        if truncated:
            break

    if not rows:
        return None
    section = Section(IMPACT_NAME, HEADERS)
    section.anchor = section_anchor(IMPACT_NAME)
    block = section.add_block(title=f"{IMPACT_NAME} · {len(rows)}")
    for row in rows:
        block.add(row)
    if truncated:
        block.add(["…", f"Показаны первые {MAX_ROWS} связей", "", ""])
    return section
