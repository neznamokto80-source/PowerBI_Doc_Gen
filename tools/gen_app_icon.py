"""Иконки приложения из ``assets/PowerBI_Doc_Gen_icon.svg``.

SVG рисуется в PNG набора размеров (16–512), затем PNG складываются в
многоразмерный ``PowerBI_Doc_Gen.ico`` для PyInstaller и окна GUI. Внешние
зависимости не нужны: SVG рендерит PyQt5, ICO собирается вручную.

    python tools/gen_app_icon.py
"""
from __future__ import annotations

import os
import struct
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(PROJECT_ROOT, "assets")
SVG_NAME = "PowerBI_Doc_Gen_icon.svg"
ICON_NAME = "PowerBI_Doc_Gen.ico"
PNG_SIZES = (16, 24, 32, 48, 64, 128, 256, 512)
# В ICO ширина/высота записываются одним байтом: 256 — это 0.
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def render_png(svg_path: str, size: int) -> bytes:
    """Отрисовать SVG в PNG нужного размера и вернуть байты."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt5.QtCore import QByteArray, QBuffer, QIODevice, Qt
    from PyQt5.QtGui import QImage, QPainter
    from PyQt5.QtSvg import QSvgRenderer

    renderer = QSvgRenderer(svg_path)
    image = QImage(size, size, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing, True)
    renderer.render(painter)
    painter.end()

    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.WriteOnly)
    image.save(buffer, "PNG")
    buffer.close()
    return bytes(data)


def build_ico(pngs: dict[int, bytes]) -> bytes:
    """Собрать ICO из готовых PNG (сжатие PNG поддерживается Vista+)."""
    entries = []
    payload = b""
    offset = 6 + 16 * len(pngs)
    for size in sorted(pngs):
        data = pngs[size]
        entries.append(struct.pack(
            "<BBBBHHII",
            size if size < 256 else 0,
            size if size < 256 else 0,
            0, 0, 1, 32, len(data), offset,
        ))
        payload += data
        offset += len(data)
    header = struct.pack("<HHH", 0, 1, len(pngs))
    return header + b"".join(entries) + payload


def main() -> int:
    svg_path = os.path.join(ASSETS, SVG_NAME)
    if not os.path.isfile(svg_path):
        print(f"Нет файла {svg_path}")
        return 1
    rendered: dict[int, bytes] = {}
    for size in PNG_SIZES:
        data = render_png(svg_path, size)
        rendered[size] = data
        path = os.path.join(ASSETS, f"PowerBI_DocGen_icon_{size}.png")
        with open(path, "wb") as handle:
            handle.write(data)
        print(f"  {os.path.basename(path)} — {len(data)} байт")
    icon = build_ico({size: rendered[size] for size in ICO_SIZES})
    icon_path = os.path.join(ASSETS, ICON_NAME)
    with open(icon_path, "wb") as handle:
        handle.write(icon)
    print(f"  {ICON_NAME} — {len(icon)} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
