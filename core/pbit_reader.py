"""Чтение пакета ``.pbit``.

Файл ``.pbit`` — это ZIP, внутри которого лежат JSON-части без расширений.
``DataModelSchema`` и ``Report/Layout`` записаны в UTF-16 без BOM (иногда с
BOM или в UTF-8), поэтому кодировка определяется по содержимому, а не по имени.
"""
from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from typing import Any, Dict, Optional

MODEL_PART = "datamodelschema"
LAYOUT_PART = "report/layout"
VERSION_PART = "version"


class PbitReadError(Exception):
    """Файл не является пакетом Power BI или повреждён."""


@dataclass
class PbitPackage:
    """Разобранные части пакета."""

    path: str
    parts: Dict[str, Any]

    @property
    def model_schema(self) -> Dict[str, Any]:
        return self.parts.get("model", {})

    @property
    def layout(self) -> Dict[str, Any]:
        return self.parts.get("layout", {})

    @property
    def version(self) -> str:
        return str(self.parts.get("version", ""))


def decode_text(raw: bytes) -> str:
    """Декодирование части пакета: UTF-16 (BOM/без), UTF-8, затем cp1251."""
    if not raw:
        return ""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw.decode("utf-8-sig")
    # UTF-16 без BOM: каждый второй байт латинского текста — нулевой.
    sample = raw[:64]
    zeroes = sample[1::2].count(0)
    if zeroes >= max(1, len(sample[1::2]) // 2):
        try:
            return raw.decode("utf-16-le")
        except UnicodeDecodeError:
            pass
    for encoding in ("utf-8", "utf-8-sig", "cp1251"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def decode_json(raw: bytes) -> Dict[str, Any]:
    """JSON-объект из части пакета; пустой словарь, если часть не JSON."""
    text = decode_text(raw).strip().lstrip("\ufeff")
    if not text:
        return {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def normalize_name(name: str) -> str:
    """Имя части ZIP в нижнем регистре с прямыми слэшами."""
    return name.replace("\\", "/").strip().lower()


def read_package(path: str) -> PbitPackage:
    """Открыть ``.pbit`` и разобрать нужные части.

    Отсутствие ``DataModelSchema`` — не ошибка сама по себе: у отчёта с живым
    подключением модели в файле нет. Решение принимает вызывающий код.
    """
    parts: Dict[str, Any] = {}
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as error:
        raise PbitReadError(f"Не удалось открыть «{path}» как пакет .pbit: {error}") from error

    with archive:
        names = {normalize_name(name): name for name in archive.namelist()}
        model_name = names.get(MODEL_PART)
        layout_name = names.get(LAYOUT_PART)
        version_name = names.get(VERSION_PART)

        if model_name:
            parts["model"] = decode_json(archive.read(model_name))
        if layout_name:
            parts["layout"] = decode_json(archive.read(layout_name))
        if version_name:
            parts["version"] = decode_text(archive.read(version_name)).strip()

    if not parts.get("model") and not parts.get("layout"):
        raise PbitReadError(
            "В пакете нет ни DataModelSchema, ни Report/Layout — файл не похож на шаблон Power BI."
        )
    return PbitPackage(path=path, parts=parts)


def read_package_safe(path: str) -> Optional[PbitPackage]:
    """Как :func:`read_package`, но возвращает ``None`` вместо исключения."""
    try:
        return read_package(path)
    except PbitReadError:
        return None
