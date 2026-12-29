# -*- coding: utf-8 -*-
import json, hashlib
from pathlib import Path
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计\results_stage2.json")
b = p.read_bytes()
d = json.loads(b.decode("utf-8"))
print("sha256", hashlib.sha256(b).hexdigest(), "bytes", len(b))
print("keys:", list(d.keys()))
for k in d.keys():
    v = d[k]
    if isinstance(v, dict):
        print("--", k, list(v.keys())[:20])
    else:
        print("--", k, type(v).__name__, str(v)[:200])
