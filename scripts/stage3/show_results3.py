# -*- coding: utf-8 -*-
import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\results_stage2.json").read_text(encoding="utf-8"))
ext=d["external_eurostat"]
pb=ext["panel_by_year"]
print(type(pb), list(pb.keys())[:20])
for y in ["2010","2012","2013","2022","2024","2019"]:
    if y in pb: print(y, json.dumps(pb[y], ensure_ascii=False)[:500])
print("match", ext["match_years_total"], "nonfatal", ext["nonfatal_only_year"], "mismatch", ext["mismatch_years"], "fatal mismatch", ext["fatal_mismatch_years"])
sc=d["robustness"]["scenarios"]
print("n_scenarios", len(sc)); print("keys", list(sc.keys()))
for k,v in sc.items():
    print(k, "|", v.get("scenario"), "|", v.get("loglin_slope_pct_per_year"), "|", v.get("loglin_r2"), "|", v.get("note"))
print("sensitivity:", json.dumps(d["robustness"].get("sensitivity_values"), ensure_ascii=False)[:1500])
