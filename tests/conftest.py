"""Тестовые фикстуры: синтетический ``.pbit`` по документированной схеме."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any, Dict

import pytest

from core.analyzer import analyze


def model_schema() -> Dict[str, Any]:
    """Модель: две таблицы, вычисляемая таблица, меры, связь, параметр, роль."""
    return {
        "name": "TestModel",
        "compatibilityLevel": 1601,
        "model": {
            "culture": "ru-RU",
            "tables": [
                {
                    "name": "Продажи",
                    "description": "Факты продаж",
                    "columns": [
                        {"name": "Дата", "dataType": "dateTime", "type": "data"},
                        {"name": "Сумма", "dataType": "double", "type": "data",
                         "formatString": "#,##0", "summarizeBy": "sum"},
                        {"name": "Маржа", "dataType": "double", "type": "calculated",
                         "expression": "[Сумма] * 0.2"},
                    ],
                    "measures": [
                        {"name": "Итог", "expression": ["SUM(Продажи[Сумма])"],
                         "formatString": "#,##0", "displayFolder": "Базовые"},
                        {"name": "Маржа %",
                         "expression": ["DIVIDE([Маржа], [Итог])"]},
                    ],
                    "partitions": [{
                        "name": "Продажи",
                        "source": {"type": "m",
                                   "expression": ["let Источник = Sql.Database(\"srv\", \"db\") in Источник"]},
                        "mode": "import",
                    }],
                },
                {
                    "name": "Календарь",
                    "columns": [{"name": "Дата", "dataType": "dateTime", "type": "data"}],
                    "partitions": [{
                        "name": "Календарь",
                        "source": {"type": "calculated",
                                   "expression": ["CALENDAR (DATE (2024,1,1), DATE (2024,12,31))"]},
                    }],
                },
            ],
            "relationships": [{
                "name": "rel-1",
                "fromTable": "Продажи", "fromColumn": "Дата",
                "toTable": "Календарь", "toColumn": "Дата",
                "isActive": True,
                "crossFilteringBehavior": "oneDirection",
            }],
            "expressions": [
                {"name": "server", "kind": "m",
                 "expression": ["\"srv\" meta [IsParameterQuery=true, Type=\"Text\"]"],
                 "annotations": [{"name": "PBI_ResultType", "value": "Text"}]},
                {"name": "Запрос", "kind": "m",
                 "expression": ["let Источник = Sql.Database(server, \"db\") in Источник"]},
            ],
            "roles": [{
                "name": "Роль продаж",
                "modelPermission": "read",
                "tablePermissions": [{"name": "Продажи",
                                      "filterExpression": "[Сумма] > 0"}],
            }],
        },
    }


def layout() -> Dict[str, Any]:
    """Отчёт: один лист, диаграмма и таблица с условным форматированием."""
    chart_config = {
        "singleVisual": {
            "visualType": "columnChart",
            "projections": {
                "Category": [{"queryRef": "Календарь.Дата"}],
                "Y": [{"queryRef": "measure: Продажи.Итог"}],
            },
            "vcObjects": {
                "title": [
                    {
                        "properties": {
                            "text": {
                                "expr": {
                                    "Literal": {"Value": '"Продажи по датам"'}
                                }
                            }
                        }
                    }
                ]
            },
        }
    }
    table_config = {
        "singleVisual": {
            "visualType": "tableEx",
            "projections": {
                "Values": [
                    {"queryRef": "Продажи.Сумма"},
                    {"queryRef": "measure: Продажи.Маржа %"},
                ],
            },
            "objects": {
                "values": [
                    {
                        "properties": {
                            "backColor": {
                                "solid": {
                                    "color": {
                                        "expr": {
                                            "Conditional": {
                                                "Cases": [
                                                    {
                                                        "Value": {
                                                            "Comparison": {
                                                                "ComparisonKind": 3,
                                                                "Left": {"Measure": {"Property": "Маржа %"}},
                                                                "Right": {"Literal": {"Value": "0"}},
                                                            }
                                                        },
                                                        "Color": {"Literal": {"Value": "'#e7bdb1'"}},
                                                    }
                                                ]
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                ]
            },
        }
    }
    visual_filters = {
        "name": "filterConfig",
        "filter": {"Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {
                "Expression": {"SourceRef": {"Entity": "Календарь"}},
                "Property": "Дата",
            }}],
            "Values": [1, 2],
        }}}]},
    }
    return {
        "id": 0,
        "sections": [{
            "id": 0,
            "name": "ReportSection1",
            "displayName": "Основная",
            "ordinal": 0,
            "width": 1280,
            "height": 720,
            "config": json.dumps({"visibility": 0}),
            "visualContainers": [
                {"id": "v1", "x": 10, "y": 10, "z": 0, "width": 600, "height": 300,
                 "config": json.dumps(chart_config),
                 "filters": json.dumps(visual_filters)},
                {"id": "v2", "x": 620, "y": 10, "z": 1, "width": 600, "height": 300,
                 "config": json.dumps(table_config)},
            ],
        }],
    }


def write_pbit(path: Path, schema: Dict[str, Any], report: Dict[str, Any]) -> Path:
    """Записать пакет .pbit: JSON в UTF-16-LE без BOM, как у Power BI."""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("DataModelSchema",
                         json.dumps(schema, ensure_ascii=False).encode("utf-16-le"))
        archive.writestr("Report/Layout",
                         json.dumps(report, ensure_ascii=False).encode("utf-16-le"))
        archive.writestr("Version", "1.3".encode("utf-16-le"))
    return path


def bookmark_layout() -> Dict[str, Any]:
    """Отчёт с закладкой: скрывает таблицу, показывает скрытую диаграмму."""
    report = layout()
    containers = report["sections"][0]["visualContainers"]
    chart = json.loads(containers[0]["config"])
    chart["name"] = "v1"
    chart["singleVisual"]["display"] = {"mode": "hidden"}
    containers[0]["config"] = json.dumps(chart)
    table = json.loads(containers[1]["config"])
    table["name"] = "v2"
    containers[1]["config"] = json.dumps(table)
    report["config"] = json.dumps({"bookmarks": [{
        "name": "bm1",
        "displayName": "Только таблица",
        "explorationState": {
            "activeSection": "ReportSection1",
            "filters": {"byName": {"Отчёт: Календарь.Дата": {}}},
            "sections": {"ReportSection1": {"visualContainers": {
                # Без display — видимый: так закладка показывает скрытую
                # в отчёте диаграмму.
                "v1": {"singleVisual": {"name": "v1"}},
                "v2": {"singleVisual": {
                    "name": "v2", "display": {"mode": "hidden"}}},
            }}},
        },
        "options": {"targetVisualNames": ["v1", "v2"],
                    "suppressData": True},
    }]})
    return report


@pytest.fixture
def sample_pbit(tmp_path: Path) -> str:
    path = write_pbit(tmp_path / "sample.pbit", model_schema(), layout())
    return str(path)


@pytest.fixture
def sample_result(sample_pbit: str):
    return analyze(sample_pbit)


@pytest.fixture
def bookmark_pbit(tmp_path: Path) -> str:
    path = write_pbit(tmp_path / "bookmarks.pbit", model_schema(),
                      bookmark_layout())
    return str(path)


@pytest.fixture
def bookmark_result(bookmark_pbit: str):
    return analyze(bookmark_pbit)


def quirk_layout() -> Dict[str, Any]:
    """Шаблон с тем, на чём ломались якоря в реальных файлах.

    У листа и у обоих визуалов пустые ``id`` (так бывает в Report/Layout),
    проекции без префикса ``measure:`` дают служебный ``field_id = "field"``,
    а визуалы одинаковые — различать их можно только по номеру на листе.
    """
    config = {
        "singleVisual": {
            "visualType": "tableEx",
            "projections": {
                "Values": [
                    {"queryRef": "Продажи.Сумма"},
                    {"queryRef": "measure: Продажи.Итог"},
                ],
            },
        },
    }
    return {
        "id": 0,
        "sections": [{
            "id": 0,
            "name": "",
            "displayName": "Основная",
            "ordinal": 0,
            "width": 1280,
            "height": 720,
            "config": json.dumps({"visibility": 0}),
            "visualContainers": [
                {"id": "", "x": 0, "y": 0, "z": 0, "width": 300,
                 "height": 200, "config": json.dumps(config)},
                {"id": "", "x": 320, "y": 0, "z": 1, "width": 300,
                 "height": 200, "config": json.dumps(config)},
            ],
        }],
    }


@pytest.fixture
def quirk_result(tmp_path: Path):
    path = write_pbit(tmp_path / "quirk.pbit", model_schema(), quirk_layout())
    return analyze(str(path))
