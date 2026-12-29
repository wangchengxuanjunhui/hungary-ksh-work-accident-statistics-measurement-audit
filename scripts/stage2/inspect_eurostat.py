# -*- coding: utf-8 -*-
import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
j = json.load(open(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage2\_probe_eurostat_hsw_n2_01.bin", encoding="utf-8"))
print("keys:", list(j.keys()))
print("label:", j.get("label"))
print("updated:", j.get("updated"))
print("id:", j.get("id"), "size:", j.get("size"))
dims = j.get("dimension", {})
for k, v in dims.items():
    cat = v.get("category", {})
    idx = cat.get("index", {})
    lbl = cat.get("label", {})
    print("DIM", k, v.get("label"), "n=", len(idx))
    if len(idx) <= 40:
        for code in list(idx.keys())[:40]:
            print("   ", code, lbl.get(code, ""))
print("n_values:", len(j.get("value", {})))
# decode: print first few values with dims
ids = j.get("id")
sizes = j.get("size")
print(ids, sizes)
idx = {k: {v: kk for kk, v in dims[k]["category"]["index"].items()} for k in ids}
from itertools import product
cnt = 0
for flat, val in j.get("value", {}).items():
    rem = int(flat)
    coords = []
    for s in reversed(sizes):
        coords.append(rem % s)
        rem //= s
    coords = list(reversed(coords))
    codes = [idx[ids[i]][coords[i]] for i in range(len(ids))]
    if cnt < 25:
        print(codes, val)
    cnt += 1
