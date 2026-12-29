# -*- coding: utf-8 -*-
import os, re, json, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")


def txt(x):
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", x).strip()


def num(s, english=True):
    s = s.replace(" ", "").replace(",", "")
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
            cells.append(txt(cm.group(3)))
        rows.append(cells)
    return rows


s43 = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tb = re.findall(r"<table.*?</table>", s43, flags=re.S | re.I)[0]
rows = parse_rows(tb)
years = [int(c) for c in rows[0] if re.fullmatch(r"\d{4}", c)]
blocks = {}
cur = None
for r in rows[1:]:
    if len(r) == 1:
        cur = r[0].strip()
        blocks[cur] = {"total": None, "ind": {}}
        continue
    if r[0] == "Total":
        blocks[cur]["total"] = [num(x) for x in r[1:1 + len(years)]]
    elif re.fullmatch(r"[A-S]", r[0]):
        blocks[cur]["ind"][r[0]] = [num(x) for x in r[2:2 + len(years)]]
acc = blocks["Number of accidents"]["total"]
fat = blocks["Of which: fatal accidents"]["total"]
ind_acc = blocks["Number of accidents"]["ind"]
print("ege43 acc:", acc)
print("ege43 fat:", fat)

# Eurostat
def load(ds):
    fn = os.path.join(BASE, f"_probe_eurostat_{ds}.bin")
    if not os.path.exists(fn):
        fn = os.path.join(BASE, f"_probe_{ds}.json")
    return json.load(open(fn, encoding="utf-8"))


def decode(j):
    ids = j["id"]; sizes = j["size"]; dims = j["dimension"]
    idx = {k: {v: kk for kk, v in dims[k]["category"]["index"].items()} for k in ids}
    out = {}
    for flat, val in j.get("value", {}).items():
        rem = int(flat); coords = []
        for s in reversed(sizes):
            coords.append(rem % s); rem //= s
        coords = list(reversed(coords))
        codes = tuple(idx[ids[i]][coords[i]] for i in range(len(ids)))
        out[codes] = val
    return out

n1 = decode(load("hsw_n2_01"))  # non-fatal by nace & sex
n2 = decode(load("hsw_n2_02"))  # fatal by nace
n4 = decode(load("hsw_n2_04"))  # by days lost

codes = sorted(ind_acc.keys())
print("\nYear | e43_total | n1_T | n1_T+fat | n4_TOTAL | e43_fat | n2_fat | diff(e43 total - n1_T)")
for i, y in enumerate(years):
    if y > 2024:
        print(y, acc[i], "no eurostat"); continue
    t_n1 = n1.get(("A", "NR", "TOTAL", "T", "HU", str(y)))
    t_f2 = n2.get(("A", "NR", "TOTAL", "HU", str(y)))
    t_n4 = n4.get(("A", "TOTAL", "TOTAL", "NR", "HU", str(y)))
    print(y, acc[i], t_n1, (t_n1 + t_f2) if (t_n1 is not None and t_f2 is not None) else None, t_n4, fat[i], t_f2, acc[i] - t_n1 if t_n1 is not None else None)

print("\nIndustry compare 2010 & 2012 & 2016 & 2024 (e43 acc vs n1 non-fatal by industry):")
for y in (2010, 2012, 2016, 2019, 2024):
    i = years.index(y)
    print("YEAR", y)
    for c in codes:
        v43 = ind_acc[c][i]
        vn = n1.get(("A", "NR", c, "T", "HU", str(y)))
        if v43 != vn:
            print("  ", c, "e43", v43, "eurostat n1", vn, "diff", None if vn is None else v43 - vn)

print("\nFatal industry 2010/2013 compare e43 vs n2:")
for y in (2010, 2013, 2022, 2024):
    i = years.index(y)
    print("YEAR", y)
    for c in codes:
        v43 = blocks["Of which: fatal accidents"]["ind"][c][i]
        vn = n2.get(("A", "NR", c, "HU", str(y)))
        if v43 != vn:
            print("  ", c, "e43", v43, "n2", vn)
