"""Фасад анализа: определить формат файла, разобрать его и присвоить ID.

ID-схема совпадает с принятой в документации:
``s1`` — таблица, ``A101`` — столбец (номер таблицы + номер столбца),
``M1`` — мера. Эти ID связывают разделы документа между собой.
"""
from __future__ import annotations

import os
import time
import zipfile
from typing import Callable, List, Optional

from core import pbit_model, pbit_report
from core.detail_log import ActionLog, dump_details, dump_package
from core.diagram import package_info, parse_diagram
from core.lineage import build_lineage, name_key
from core.pbit_reader import MODEL_PART, PbitReadError, normalize_name, read_package
from core.pbix_reader import PbixReadError, pbix_absent_report_reason, read_pbix
from core.schema import (
    AnalysisResult,
    FILE_KIND_PBIT,
    FILE_KIND_PBIX,
    ModelDoc,
    ReportDoc,
    stable_id,
    theme_color,
)

ProgressCallback = Callable[[str], None]


class AnalysisError(Exception):
    """Ошибка анализа файла (показывается пользователю как есть)."""


def _notify(progress: Optional[ProgressCallback], message: str) -> None:
    if progress is not None:
        progress(message)


def detect_file_kind(path: str) -> str:
    """Определить формат: расширение, затем содержимое ZIP."""
    extension = os.path.splitext(path)[1].lower()
    if extension == ".pbit":
        return FILE_KIND_PBIT
    if extension == ".pbix":
        return FILE_KIND_PBIX

    try:
        with zipfile.ZipFile(path) as archive:
            names = {normalize_name(name) for name in archive.namelist()}
    except (OSError, zipfile.BadZipFile):
        raise AnalysisError(
            f"«{os.path.basename(path)}» — не файл Power BI: ожидается .pbit или .pbix."
        )
    if MODEL_PART in names:
        return FILE_KIND_PBIT
    raise AnalysisError(
        "Файл похож на архив, но это не шаблон .pbit и не модель .pbix."
    )


def assign_ids(model: ModelDoc) -> None:
    """Присвоить сквозные стабильные ID таблицам, столбцам и мерам.

    ID — короткий хеш от типа и имени/пути объекта, поэтому вставка таблицы
    или меры не сдвигает сотни якорей и ссылок между версиями документа.
    """
    for table in model.tables:
        table.table_id = stable_id("table", table.lineage_tag or table.name)
        for column in table.columns:
            column.table_id = table.table_id
            column.column_id = stable_id(
                "column", table.lineage_tag or table.name,
                column.lineage_tag or column.name)
    for measure in model.all_measures:
        measure.measure_id = stable_id("measure",
                                       measure.lineage_tag or measure.name)
        table = model.table(measure.table)
        measure.table_id = table.table_id if table is not None else ""
    for hierarchy in model.hierarchies:
        hierarchy.hierarchy_id = stable_id("hierarchy", hierarchy.table,
                                           hierarchy.name)


def _split_ref(text: str) -> str:
    """Убрать префикс ``measure:`` и кавычки ссылки."""
    value = (text or "").strip()
    if value.lower().startswith("measure:"):
        value = value[len("measure:"):].strip()
    return value.strip("'")


def _resolve_field(model: ModelDoc, query_ref: str):
    """Найти объект модели по queryRef визуала.

    Формат ссылок в Layout неоднозначен: ``Таблица.!Мера``, ``Таблица.Мера``,
    ``measure: Таблица.Мера``, а в именах бывают точки. Поэтому сначала
    пробуем известные имена таблиц, затем — разделение по последней точке.
    """
    text = _split_ref(query_ref)
    if not text:
        return None
    lowered = text.casefold()

    candidates = []
    for table in model.tables:
        prefix = table.name.casefold() + "."
        if lowered.startswith(prefix):
            candidates.append((table, text[len(prefix):]))
    if "." in text:
        table_name, field = text.rsplit(".", 1)
        table = model.table(_split_ref(table_name))
        candidates.append((table, field))
    candidates.append((None, text))

    for table, field in candidates:
        name = _split_ref(field)
        # Ведущий «!» — пометка меры в Layout, но у меры может быть своё
        # имя «!!», поэтому сначала пробуем имя как есть.
        variants = [name]
        if len(name) > 1 and name.startswith("!"):
            variants.append(name[1:])
        for variant in variants:
            if not variant:
                continue
            folded = variant.casefold()
            if table is not None:
                for measure in table.measures:
                    if measure.name.casefold() == folded:
                        return table, measure.name, measure.measure_id, measure.table_id
                for column in table.columns:
                    if column.name.casefold() == folded:
                        return table, column.name, column.column_id, column.table_id
            key = name_key(variant)
            for measure in model.all_measures:
                if name_key(measure.name) == key:
                    owner = model.table(measure.table)
                    return owner, measure.name, measure.measure_id, measure.table_id
            for column in model.all_columns:
                if (column.name.casefold() == folded
                        and (table is None or column.table == table.name)):
                    return (model.table(column.table), column.name,
                            column.column_id, column.table_id)

    # queryRef иногда хранит искажённый префикс вместо настоящего имени:
    # «! Меры SQL.100.1 точка безубыточности» при мере «700.1 точка
    # безубыточности». Принимаем только однозначное совпадение по окончанию.
    tail = "." + text.rsplit(".", 1)[-1].casefold()
    if len(tail) > 2:
        found_measures = [measure for measure in model.all_measures
                          if measure.name.casefold().endswith(tail)]
        found_columns = [column for column in model.all_columns
                         if column.name.casefold().endswith(tail)]
        if len(found_measures) == 1:
            measure = found_measures[0]
            return (model.table(measure.table), measure.name,
                    measure.measure_id, measure.table_id)
        if len(found_measures) == 0 and len(found_columns) == 1:
            column = found_columns[0]
            return (model.table(column.table), column.name,
                    column.column_id, column.table_id)
    return None


def _enrich_visual_fields(result: AnalysisResult, warnings: List[str]) -> None:
    """Проставить полям визуалов ID таблиц/мер и столбцов."""
    model = result.model

    for page in result.report.pages:
        for visual in page.visuals:
            for item in visual.fields:
                if item.is_level:
                    # Уровень иерархии — не столбец таблицы: ссылка ведёт на
                    # саму иерархию, а имя уровня показывает документ.
                    continue
                resolved = None
                if item.table and item.field:
                    # Таблица и поле уже разобраны из запроса (уровни иерархий,
                    # неявные агрегации, поле-параметры) — ищем точно.
                    resolved = _resolve_field(model,
                                              f"{item.table}.{item.field}")
                if resolved is None:
                    resolved = _resolve_field(model, item.query_ref)
                if resolved is None:
                    # Агрегат вида «Sum(Таблица.поле)» — не объект модели:
                    # ID у него нет, предупреждать не о чем.
                    aggregated = "(" in item.query_ref and ")" in item.query_ref
                    if item.query_ref and not aggregated:
                        warnings.append(
                            f"Поле «{item.query_ref}» не найдено в модели "
                            f"(лист «{page.name}»).")
                    continue
                table, name, field_id, table_id = resolved
                # У уровня иерархии таблица из запроса (calendar) важнее
                # найденного по имени столбца служебной таблицы дат.
                if not item.is_level:
                    item.table = (table.name if table is not None
                                  else item.table)
                item.field = name
                if not item.display_name:
                    item.display_name = name
                item.field_id = field_id
                item.table_id = table_id


# Порядок структурных цветов темы: на них ссылается ThemeDataColor.ColorId.
# В Layout так заданы фон листа (0) и рамки контейнеров, поэтому без этих
# цветов макет теряет оформление отчёта.
THEME_STRUCTURE = (
    "background", "foreground", "backgroundLight",
    "foregroundNeutralSecondary", "foregroundNeutralTertiary",
    "backgroundNeutral", "tableAccent", "good", "neutral", "bad",
    "maximum", "center", "minimum", "null", "hyperlink",
    "visitedHyperlink",
)


def _theme_palette(theme: dict) -> List[str]:
    """Палитра темы: структурные цвета, затем ``dataColors``."""
    colors: List[str] = []
    for key in THEME_STRUCTURE:
        value = theme.get(key)
        if isinstance(value, str) and value.startswith("#"):
            colors.append(value)
    data = theme.get("dataColors")
    if isinstance(data, list):
        colors.extend(str(color) for color in data
                      if isinstance(color, str) and color.startswith("#"))
    return colors


def _resolve_theme(value: str, palette: List[str]) -> str:
    """``theme:ColorId:Percent`` → hex; остальное — как есть."""
    text = str(value or "")
    if text.startswith("theme:"):
        return theme_color(text[len("theme:"):], palette)
    return text


def _apply_theme(report: ReportDoc, palette: List[str]) -> None:
    """Разрешить ссылки на цвета темы во всём слое отчёта."""
    if not palette:
        return
    for page in report.pages:
        page.background = _resolve_theme(page.background, palette)
        for visual in page.visuals:
            visual.background = _resolve_theme(visual.background, palette)
            visual.border_color = _resolve_theme(visual.border_color, palette)
            visual.title_color = _resolve_theme(visual.title_color, palette)
            visual.fill_color = _resolve_theme(visual.fill_color, palette)
            visual.outline_color = _resolve_theme(visual.outline_color, palette)
            visual.palette = [_resolve_theme(color, palette)
                              for color in visual.palette]


def analyze(path: str, progress: Optional[ProgressCallback] = None,
            on_disk: bool = False, detail_dir: str = "") -> AnalysisResult:
    """Разобрать файл Power BI и вернуть готовый результат анализа.

    ``detail_dir`` включает детальный лог: распакованные части пакета в
    ``<папка>/_debug/package``; шаги и ошибки пишет журнал приложения.
    """
    if not path or not os.path.isfile(path):
        raise AnalysisError(f"Файл не найден: {path}")

    started = time.perf_counter()
    # Шаги и ошибки в файл пишет журнал приложения; здесь — сами части пакета.
    log = ActionLog(detail_dir)
    log.write(f"Анализ: {path}")

    kind = detect_file_kind(path)
    warnings: List[str] = []
    if log.enabled and kind == FILE_KIND_PBIT:
        saved = dump_package(path, detail_dir)
        log.write(f"Части пакета сохранены: {len(saved)}")

    if kind == FILE_KIND_PBIT:
        _notify(progress, "Чтение пакета .pbit…")
        try:
            package = read_package(path)
        except PbitReadError as error:
            raise AnalysisError(str(error)) from error

        _notify(progress, "Разбор модели данных…")
        model = pbit_model.parse_model(package.model_schema)
        if not model.tables:
            warnings.append("В файле нет таблиц модели — разделы модели будут пустыми.")

        _notify(progress, "Разбор слоя отчёта…")
        report = pbit_report.parse_report(package.layout, model)
        report.dax_queries = list(package.dax_queries.items())
        report.images = dict(package.static_resources)
        report.theme_colors = _theme_palette(package.theme)
        _apply_theme(report, report.theme_colors)
        if not package.layout:
            report.has_report_layer = False
            report.absent_reason = "В пакете нет части Report/Layout."
            warnings.append(report.absent_reason)
    else:
        _notify(progress, "Чтение модели .pbix (pbixray)…")
        try:
            model = read_pbix(path, on_disk=on_disk)
        except PbixReadError as error:
            raise AnalysisError(str(error)) from error
        report = ReportDoc(
            has_report_layer=False,
            absent_reason=pbix_absent_report_reason(),
        )
        if not model.tables:
            warnings.append("Модель пуста или не содержит таблиц.")

    result = AnalysisResult(
        source_path=path,
        file_kind=kind,
        model=model,
        report=report,
        warnings=warnings,
    )
    if kind == FILE_KIND_PBIT:
        result.diagram = parse_diagram(package.diagram)
        result.package_info = package_info(package.metadata,
                                           package.settings, package.version)

    _notify(progress, "Присвоение ID…")
    assign_ids(model)

    _notify(progress, "Проверка полей визуалов…")
    _enrich_visual_fields(result, warnings)

    _notify(progress, "Построение lineage…")
    result.lineage = build_lineage(result)

    if detail_dir:
        details = dump_details(result, detail_dir)
        if details:
            log.write(f"Детали разбора: {details}")

    elapsed = time.perf_counter() - started
    _notify(progress, f"Готово за {elapsed:.2f} с")
    return result


def focus_label(result: AnalysisResult, focus: str) -> str:
    """Подпись фокуса lineage для заголовков документа."""
    graph = result.lineage
    if graph is None or not focus:
        return ""
    node_id = graph.find_id(focus)
    return graph.describe(node_id) if node_id else ""
