# -*- coding: utf-8 -*-
"""Dump the HTML tables of KSH ege0042 / ege0043 with row/col labels."""
import re, html, sys

CACHE = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_radar\_cache_r27"

def strip(t):
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()

def dump(fn):
    s = open(CACHE + "\\" + fn, encoding="utf-8", errors="replace").read()
    print("=" * 30, fn)
    tables = re.findall(r"<table.*?</table>", s, flags=re.S | re.I)
    print("n_tables:", len(tables))
    for ti, tb in enumerate(tables[:4]):
        rows = re.findall(r"<tr.*?</tr>", tb, flags=re.S | re.I)
        print("-- table", ti, "rows", len(rows))
        for ri, r in enumerate(rows[:6]):
            cells = re.findall(r"<t[hd][^>]*>.*?</t[hd]>", r, flags=re.S | re.I)
            vals = [strip(c) for c in cells]
            print(ri, " | ".join(vals)[:500])
        # search vertical bar markers anywhere in table
        bars = re.findall(r"[^>]{0,30}\|\s*[^<]{0,30}", strip(tb))
        print("bar-marker samples:", bars[:10])
    # find where '|' is in raw html near th/td
    hits = [m.start() for m in re.finditer(r"\|", s)]
    print("raw pipe count:", len(hits))
    for h in hits[:10]:
        print("  pipe ctx:", strip(s[max(0, h - 150):h + 150])[:220])

for fn in sys.argv[1:] or ["hu_ege0042.html", "hu_ege0043_en.html"]:
    dump(fn)
