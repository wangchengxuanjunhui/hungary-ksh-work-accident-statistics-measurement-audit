# -*- coding: utf-8 -*-
import os, re, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
s = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tables = re.findall(r"<table.*?</table>", s, flags=re.S | re.I)
tb = tables[0]
rows = re.findall(r"<tr.*?</tr>", tb, flags=re.S | re.I)
for i, r in enumerate(rows[:8]):
    cells = re.findall(r"<(t[hd])([^>]*)>(.*?)</\1>", r, flags=re.S)
    print("ROW", i, "ncells", len(cells))
    for c in cells[:4]:
        attrs = c[1]
        val = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c[2]))).strip()
        print("   ", c[0], re.sub(r"\s+", " ", attrs)[:120], "::", val[:60])
s2 = open(os.path.join(CACHE, "hu_ege0042.html"), encoding="utf-8", errors="replace").read()
tb2 = re.findall(r"<table.*?</table>", s2, flags=re.S | re.I)[0]
rows2 = re.findall(r"<tr.*?</tr>", tb2, flags=re.S | re.I)
for i, r in enumerate(rows2[:4]):
    cells = re.findall(r"<(t[hd])([^>]*)>(.*?)</\1>", r, flags=re.S)
    print("42 ROW", i, "ncells", len(cells))
    for c in cells:
        val = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c[2]))).strip()
        print("   ", c[0], re.sub(r"\s+", " ", c[1])[:100], "::", val[:60])
