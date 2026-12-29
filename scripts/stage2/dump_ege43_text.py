# -*- coding: utf-8 -*-
import os, re, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
for fn in ["hu_ege0043.html", "hu_ege0043_en.html", "hu_ege0042.html"]:
    s = open(os.path.join(CACHE, fn), encoding="utf-8", errors="replace").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table|/td|/th)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    t = html.unescape(s)
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    lines = [x for x in lines if x]
    print("=" * 30, fn, "=" * 30)
    # print header area (before 2010 row) and tail after last data row
    for i, x in enumerate(lines[:40]):
        print("H:", x[:300])
    print("... TAIL ...")
    for x in lines[-25:]:
        print("T:", x[:400])
