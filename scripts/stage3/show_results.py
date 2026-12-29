# -*- coding: utf-8 -*-
import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\results_stage2.json").read_text(encoding="utf-8"))
def show(obj, depth=0, maxlen=260):
    s = json.dumps(obj, ensure_ascii=False)
    if len(s) > maxlen: s = s[:maxlen] + "..."
    print(s)
for k in ["headline","ege0042_discontinuities"]:
    print("###", k); show(d[k], maxlen=2400)
print("### reconciliation keys"); print(json.dumps({k:d["reconciliation"][k] for k in d["reconciliation"] if k!="by_year"}, ensure_ascii=False)[:1200])
print("### segments"); print(json.dumps(d["segments"], ensure_ascii=False)[:1600])
print("### external"); print(json.dumps({k:d["external_eurostat"][k] for k in d["external_eurostat"] if k!="panel_by_year"}, ensure_ascii=False)[:1600])
print("### robustness"); print(json.dumps(d["robustness"], ensure_ascii=False)[:2000])
print("### conditions"); print(json.dumps(d["conditions"], ensure_ascii=False)[:2000])
