# -*- coding: utf-8 -*-
import csv
from pathlib import Path
base = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计")
for fn in ["yearbook_3_4_28_vs_ege0042.csv","reconciliation_ege0042_ege0043.csv","industry_closure_residuals.csv"]:
    print("###", fn)
    print((base/fn).read_text(encoding="utf-8"))
print("### annual 2010,2013,2022,2025")
rows = list(csv.DictReader((base/"annual_ege0042_1990_2025.csv").open(encoding="utf-8")))
for r in rows:
    if r["year"] in ("2010","2013","2022","2025"):
        print(r)
