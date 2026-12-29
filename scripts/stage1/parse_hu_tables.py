# -*- coding: utf-8 -*-
"""Parse KSH ege0042 and ege0043 tables; compare totals; flag preliminary and breaks."""
import os, re, json, html

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

def txt(x):
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", x).strip()

def num(s):
    s = s.replace(" ", "").replace(",", ".")
    if s in ("", "..", "–", "-", "."):
        return None
    try:
        return float(s) if "." in s else int(s)
    except ValueError:
        return None

def parse_table(tb_html):
    """Parse a table into matrix of dict(cell=text, blue=bool, top_border=bool)."""
    rows = []
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", tb_html, flags=re.S):
        cells = []
        for cm in re.finditer(r"<(t[hd])([^>]*)>(.*?)</\1>", rm.group(1), flags=re.S):
            attrs = cm.group(2)
            val = txt(cm.group(3))
            cells.append({
                "t": val,
                "blue": ("color: blue" in attrs) or ("color:blue" in attrs),
                "top": ("border-top" in attrs),
            })
        rows.append(cells)
    return rows

# ---- ege0042 ----
s42 = open(os.path.join(CACHE, "hu_ege0042.html"), encoding="utf-8", errors="replace").read()
tables42 = re.findall(r"<table.*?</table>", s42, flags=re.S | re.I)
r42 = parse_table(tables42[0])
print("ege0042 header rows:")
for r in r42[:2]:
    print("  ", [c["t"] for c in r], "top=", [c["top"] for c in r])

data42 = []
for r in r42[2:]:
    if not r:
        continue
    yr = r[0]["t"]
    if not re.fullmatch(r"\d{4}", yr):
        continue
    row = {
        "year": int(yr),
        "accidents_total": num(r[1]["t"]) if len(r) > 1 else None,
        "rate_per_1000": num(r[2]["t"]) if len(r) > 2 else None,
        "fatal_total": num(r[3]["t"]) if len(r) > 3 else None,
        "fatal_home_meghalt": num(r[4]["t"]) if len(r) > 4 else None,
        "fatal_home_meghalt2": num(r[5]["t"]) if len(r) > 5 else None,
        "remaining": [num(c["t"]) if num(c["t"]) is not None or c["t"] in ("..",) else c["t"] for c in r[6:]],
        "blue": any(c["blue"] for c in r[1:]),
        "top_break": any(c["top"] for c in r[1:]),
        "raw": [c["t"] for c in r],
    }
    data42.append(row)
print("ege0042 n_years:", len(data42), data42[0]["year"], data42[-1]["year"])
print("ege0042 break rows (top-border):", [d["year"] for d in data42 if d["top_break"]])
print("ege0042 blue rows:", [d["year"] for d in data42 if d["blue"]])
print("ege0042 2010 raw:", [d for d in data42 if d["year"] == 2010])
print("ege0042 2023-2025 raw:")
for y in (2023, 2024, 2025):
    d = [x for x in data42 if x["year"] == y][0]
    print("  ", y, d["raw"], "top_break", d["top_break"], "blue", d["blue"])

# ---- ege0043 ----
s43 = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tables43 = re.findall(r"<table.*?</table>", s43, flags=re.S | re.I)
r43 = parse_table(tables43[0])
header = [c["t"] for c in r43[0]]
years = [int(x) for x in header if re.fullmatch(r"\d{4}", x)]
print("ege0043 years:", years[0], "-", years[-1], "n=", len(years))
# rows: code, name, values...
ind = {}
for r in r43[1:]:
    cells = [c["t"] for c in r]
    if len(cells) < 2 + len(years):
        continue
    code, name = cells[0], cells[1]
    vals = cells[2:2 + len(years)]
    ind[code] = (name, [num(v) for v in vals])
print("ege0043 n_rows:", len(ind), "codes sample:", list(ind.keys())[:8])
tot = ind["Total"][1] if "Total" in ind else None
print("ege0043 Total:", tot)

# ---- compare ege0042 total vs ege0043 Total for common years ----
cmp = {}
d42map = {d["year"]: d for d in data42}
for i, y in enumerate(years):
    a = d42map.get(y, {}).get("accidents_total")
    b = tot[i] if tot else None
    cmp[y] = {"ege0042_total": a, "ege0043_total": b, "diff_42_minus_43": (a - b) if (a is not None and b is not None) else None,
              "ege0042_fatal": d42map.get(y, {}).get("fatal_total"), "ege0042_rate_per_1000": d42map.get(y, {}).get("rate_per_1000")}
print("compare ege0042-43:")
for y in years:
    print("  ", y, cmp[y])

# closure of industry sum vs total per year
comp_codes = [c for c in ind if c not in ("Total", "Of which:")]
sumbad = []
for i, y in enumerate(years):
    s = sum((ind[c][1][i] or 0) for c in comp_codes)
    if tot and tot[i] is not None and s != tot[i]:
        sumbad.append((y, s, tot[i], s - tot[i]))
print("industry sum vs Total mismatches:", sumbad)

out = {"ege0042": data42, "ege0043_years": years, "ege0043_total": tot,
       "ege0043_industries": {k: v for k, v in ind.items()},
       "compare_by_year": cmp, "industry_sum_mismatches": sumbad}
with open(os.path.join(BASE, "_parse_tmp.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("saved _parse_tmp.json")
