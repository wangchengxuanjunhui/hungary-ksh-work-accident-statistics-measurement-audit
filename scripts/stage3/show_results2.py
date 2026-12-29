# -*- coding: utf-8 -*-
import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\results_stage2.json").read_text(encoding="utf-8"))
print("RECONCILIATION")
print(json.dumps(d["reconciliation"], ensure_ascii=False, indent=1)[:4000])
print("EXTERNAL mismatch details")
ext=d["external_eurostat"]
for k,v in ext.items():
    if k=="panel_by_year":
        print("panel years sample:", json.dumps(v[0], ensure_ascii=False), "...")
        for row in v:
            if row.get("year") in (2010,2012,2024,2022,2019,2011):
                print(json.dumps(row, ensure_ascii=False)[:400])
    else:
        print(k, json.dumps(v, ensure_ascii=False)[:600])
print("ROBUSTNESS scenarios keys/count")
sc=d["robustness"]["scenarios"]
print(len(sc), list(sc.keys()))
for k in ("R09_eurostat_total_2010_2024","R10_ege0042_accidents_2010_2024","R11_ege0043_accidents_2010_2025","R12_2025_yearbook_replacement"):
    if k in sc: print(k, json.dumps(sc[k], ensure_ascii=False))
print("sens:", json.dumps(d["robustness"].get("sensitivity_values"), ensure_ascii=False)[:1200])
print("panel rows:", d["panels"])
