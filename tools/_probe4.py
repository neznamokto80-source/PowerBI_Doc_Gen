import re

source = open("_probe_preview.html", encoding="utf-8").read()
style = re.search(r"<style>.*?</style>", source, re.S).group(0)
blocks = re.findall(r'<div class="pbi-diagram">.*?</div>', source, re.S)
page = ("<!doctype html><meta charset=\"utf-8\">" + style +
        "<body style=\"margin:0;background:#fff\">" + "".join(blocks) +
        "<script>" + re.search(r"<script>\(function\(\)\{\s*function toggle.*?</script>", source, re.S).group(0)[8:-9] + "</script>")
open("_probe_diagram.html", "w", encoding="utf-8", newline="\n").write(page)
print("blocks:", len(blocks), "bytes:", len(page))
