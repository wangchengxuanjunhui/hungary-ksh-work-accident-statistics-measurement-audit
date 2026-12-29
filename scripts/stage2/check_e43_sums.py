# -*- coding: utf-8 -*-
import os, re, json, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

def txt(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ")).strip()

def num(s):
    s = s.replace(" ", "").replace(",", "")
    if s in ("", "..", "–", "-", "."):
        return None
    return float(s) if "." in s else int(s)

s = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tb = re.findall(r"<table.*?</table>", s, flags=re.S | re.I)[0]
rows = []
for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", tb, flags=re.S):
    rows.append([txt(c) for c in re.findall(r"<(?:t[hd])[^>]*>(.*?)</(?:t[hd])>", rm.group(1), flags=re.S)])
years = [int(x) for x in rows[0] if re.fullmatch(r"\d{4}", x)]
blocks = {}
cur = None
for r in rows[1:]:
    if len(r) == 1:
        cur = r[0]; blocks[cur] = {"total": None, "ind": {}}
        continue
    if r[0] == "Total":
        blocks[cur]["total"] = [num(x) for x in r[1:1 + len(years)]]
    elif re.fullmatch(r"[A-S]", r[0]):
        blocks[cur]["ind"][r[0]] = [num(x) for x in r[2:2 + len(years)]]

acc = blocks["Number of accidents"]; fat = blocks["Of which: fatal accidents"]
for i, y in enumerate(years[:6]):
    s_ind = sum((acc["ind"][c][i] or 0) for c in acc["ind"])
    s_fat = sum((fat["ind"][c][i] or 0) for c in fat["ind"])
    print(y, "acc_total", acc["total"][i], "sum_ind", s_ind, "gap", s_ind - acc["total"][i], "| fat_total", fat["total"][i], "sum_fat", s_fat, "gap", s_fat - fat["total"][i])

# Compare 2011 e43 industry vs Eurostat n1
def load(ds):
    for fn in (f"_probe_eurostat_{ds}.bin", f"_probe_{ds}.json"):
        p = os.path.join(BASE, fn)
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))
    raise FileNotFoundError(ds)

def decode(j):
    ids = j["id"]; sizes = j["size"]; dims = j["dimension"]
    idx = {k: {v: kk for kk, v in dims[k]["category"]["index"].items()} for k in ids}
    out = {}
    for flat, val in j.get("value", {}).items():
        rem = int(flat); coords = []
        for s in reversed(sizes):
            coords.append(rem % s); rem //= s
        coords = list(reversed(coords))
        out[tuple(idx[ids[i]][coords[i]] for i in range(len(ids)))] = val
    return out

n1 = decode(load("hsw_n2_01")); n2 = decode(load("hsw_n2_02"))
for y in (2010, 2011):
    i = years.index(y)
    print("YEAR", y)
    for c in sorted(acc["ind"]):
        v = acc["ind"][c][i] or 0
        vn = n1.get(("A", "NR", c, "T", "HU", str(y)), 0)
        vf = n2.get(("A", "NR", c, "HU", str(y)), 0) or 0
        print(" ", c, "e43", v, "euro_nf", vn, "euro_f", vf, "e43 - (nf+f)", v - (vn + vf))
