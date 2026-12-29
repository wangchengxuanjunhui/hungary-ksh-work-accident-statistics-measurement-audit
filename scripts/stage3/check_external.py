# -*- coding: utf-8 -*-
import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\results_stage2.json").read_text(encoding="utf-8"))
# print external keys fully and any 17-year mention
ext = d["external_eurostat"]
for k,v in ext.items():
    s = json.dumps(v, ensure_ascii=False)
    print(k, len(s), s[:300])
# find 2008 in external panels
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\external_eurostat_esaw_panel.csv")
print(p.read_text(encoding="utf-8")[:600])
# grep results json for internal consistency
s = json.dumps(d, ensure_ascii=False)
for kw in ["internal","consistency","17","2010_2024"]:
    print(kw, s.count(kw))
