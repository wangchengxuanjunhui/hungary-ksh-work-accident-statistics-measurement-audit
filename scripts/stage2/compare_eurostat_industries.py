# -*- coding: utf-8 -*-
"""Compare ege0043 industry totals with Eurostat ESAW hsw_n2_01/hsw_n2_02 by year & industry."""
import os, re, json, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")


def txt(x):
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", x).strip()


def num(s, english=False):
    s = s.replace(" ", "")
    if english:
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    if s in ("", "..", "–", "-", "."):
        return None
    try:
        return float(s) if "." in s else int(s)
    except ValueError:
        return None


def parse_rows(tb):
    rows = []
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", tb, flags=re.S):
        cells = []
        for cm in re.finditer(r"<(t[hd])([^>]*)>(.*?)</\1>", rm.group(1), flags=re.S):
            cells.append({"t": txt(cm.group(3)), "attrs": cm.group(2),
                          "blue": "blue" in cm.group(2), "top": "border-top" in cm.group(2)})
        rows.append(cells)
    return rows


s43 = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tb = re.findall(r"<table.*?</table>", s43, flags=re.S | re.I)[0]
rows = parse_rows(tb)
years = [int(c["t"]) for c in rows[0] if re.fullmatch(r"\d{4}", c["t"])]
print("years", years)
# print section names and total rows
cur = None
sections = {}
for r in rows[1:]:
    if not r:
        continue
    if len(r) == 1:
        cur = r[0]["t"].strip()
        sections[cur] = {"total": None, "fatal_total": None, "industries": {}}
        print("SECTION:", repr(cur))
        continue
    if r[0]["t"] == "Total":
        print("  TOTAL row:", [c["t"] for c in r[:4]], "blue", [i for i, c in enumerate(r) if c["blue"]])
    elif r[0]["t"] == "Of which:":
        print("  OF WHICH row")

# parse cleanly: track section; handle "Of which: fatal" sub-section?
# Print the first 60 row labels to understand structure
labels = []
for i, r in enumerate(rows[:70]):
    if r:
        labels.append((i, len(r), r[0]["t"][:60], r[1]["t"][:40] if len(r) > 1 else ""))
for l in labels[:70]:
    print(l)
