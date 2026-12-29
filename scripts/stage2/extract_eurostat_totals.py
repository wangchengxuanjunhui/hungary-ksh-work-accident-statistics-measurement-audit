# -*- coding: utf-8 -*-
"""Extract Hungary ESAW totals from Eurostat datasets and inspect KSH pages."""
import json, sys, io, os, re, html
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))


def load(ds):
    fn = os.path.join(BASE, f"_probe_{ds}.json")
    if not os.path.exists(fn):
        fn = os.path.join(BASE, f"_probe_eurostat_{ds}.bin")
    return json.load(open(fn, encoding="utf-8"))


def dim_maps(j):
    ids = j["id"]
    sizes = j["size"]
    dims = j["dimension"]
    idx = {k: {v: kk for kk, v in dims[k]["category"]["index"].items()} for k in ids}
    out = {}
    for flat, val in j.get("value", {}).items():
        rem = int(flat)
        coords = []
        for s in reversed(sizes):
            coords.append(rem % s)
            rem //= s
        coords = list(reversed(coords))
        codes = tuple(idx[ids[i]][coords[i]] for i in range(len(ids)))
        out[codes] = (val, j.get("status", {}).get(str(flat)))
    return ids, out


# hsw_n2_01 non-fatal: id ['freq','unit','nace_r2','sex','geo','time']
j = load("hsw_n2_01")
ids, vals = dim_maps(j)
print("hsw_n2_01 ids", ids)
for y in range(2008, 2025):
    row = {}
    for unit in ("NR", "RT_INC"):
        for sex in ("T", "M", "F"):
            k = ("A", unit, "TOTAL", sex, "HU", str(y))
            row[f"{unit}_{sex}"] = vals.get(k, (None, None))
    print(y, "NR_T", row["NR_T"], "RT_T", row["RT_INC_T"])

print()
j = load("hsw_n2_02")
ids, vals = dim_maps(j)
print("hsw_n2_02 ids", ids)
for y in range(2008, 2025):
    row = {}
    for unit in ("NR", "RT_INC"):
        k = ("A", unit, "TOTAL", "HU", str(y))
        row[unit] = vals.get(k, (None, None))
    print(y, row)

print()
j = load("hsw_n2_04")
ids, vals = dim_maps(j)
print("hsw_n2_04 ids", ids)
for y in range(2008, 2025):
    row = {}
    for sev in ("TOTAL", "D_GE4", "FAT"):
        k = ("A", "TOTAL", sev, "NR", "HU", str(y))
        row[sev] = vals.get(k, (None, None))
    print(y, row)

# KSH probes
for fn in ["_probe_ksh_yearbook.bin", "_probe_ksh_kiadvany.bin"]:
    p = os.path.join(BASE, fn)
    if not os.path.exists(p):
        continue
    s = open(p, encoding="utf-8", errors="replace").read()
    print("=" * 20, fn, len(s))
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html.unescape(t)
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    lines = [x for x in lines if x]
    for x in lines[:80]:
        if any(k in x for k in ["2025", "2026", "megjelen", "kiad", "évkönyv", "Munkabaleset", "statisztikai"]):
            print("  ", x[:300])
