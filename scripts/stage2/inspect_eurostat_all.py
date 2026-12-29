# -*- coding: utf-8 -*-
import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
for ds in ["hsw_n2_01", "hsw_n2_02", "hsw_n2_03", "hsw_n2_04", "hsw_mi01", "hsw_mi02", "hsw_mi03", "hsw_mi04"]:
    fp = os.path.join(BASE, f"_probe_{ds}.json")
    if not os.path.exists(fp):
        continue
    try:
        j = json.load(open(fp, encoding="utf-8"))
    except Exception as e:
        print(ds, "parse err", e); continue
    print("=" * 20, ds, "=" * 20)
    print("label:", j.get("label"), "| updated:", j.get("updated"), "| id:", j.get("id"), "| size:", j.get("size"))
    dims = j.get("dimension", {})
    for k, v in dims.items():
        idx = v.get("category", {}).get("index", {})
        lbl = v.get("category", {}).get("label", {})
        print("  DIM", k, "n=", len(idx), list(idx.keys())[:12], "|", {c: lbl.get(c) for c in list(idx.keys())[:5]})
    print("  n_values:", len(j.get("value", {})))
