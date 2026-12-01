import os
import re

from core.analyzer import analyze
from core.export_html import build_html
from core.linkcheck import check_html

result = analyze(r"D:/temp/Аналитика продаж.pbit")
html = build_html(result)
path = os.path.join(os.environ.get("TEMP", "."), "pbi_diagram.html")
open(path, "w", encoding="utf-8", newline="\n").write(html)
print("html:", path, len(html))
print("check_html:", check_html(html)[:5])
print("links:", len(re.findall(r'class="pbi-diagram-link"', html)))
print("fields:", len(re.findall(r'class="pbi-rel-field"', html)))
print("labels:", len(re.findall(r'class="pbi-rel-label"', html)))
print("arrows:", len(re.findall(r'class="pbi-link-arrow"', html)))
svg = re.search(r'<svg viewBox="0 0 [\d.]+ [\d.]+" width="(\d+)" height="(\d+)"', html)
print("svg:", svg.groups() if svg else None)
print("script:", "_DIAGRAM" if "data-rel~=" in html else "MISSING")
