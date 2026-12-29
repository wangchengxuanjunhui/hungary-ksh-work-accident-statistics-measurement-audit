# -*- coding: utf-8 -*-
import json, hashlib, re
from pathlib import Path
from collections import Counter

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
lockp = ROOT / "_ops" / "submission-locks.json"
b = lockp.read_bytes()
d = json.loads(b.decode("utf-8"))
locks = d["locks"]
locked = Counter()
released = []
for k, v in locks.items():
    if v.get("state") == "locked":
        for t in v.get("targets", {}).values():
            locked[t.get("outlet")] += 1
    else:
        released.append((k, v.get("state"), v.get("note","")[:60]))
print("lock_sha256", hashlib.sha256(b).hexdigest())
print("n_locks", len(locks), "updated", d.get("updated"))
print("locked_outlets", len(locked), "locked_total", sum(locked.values()))
for k, c in locked.most_common():
    print(f"LOCKED {c} {k}")
print("---released---")
for x in released:
    print("RELEASED", x)
# ledger
ledp = ROOT / "_ops" / "投稿台账.md"
lb = ledp.read_bytes()
txt = lb.decode("utf-8", "replace")
lines = txt.splitlines()
print("ledger_lines", len(lines), "sha256", hashlib.sha256(lb).hexdigest())
for kw in ["Frontiers in Public Health", "Occupational and Environmental Medicine", "Scandinavian", "BMJ Open", "Journal of Public Health", "Medicine", "Hungary", "匈牙利", "IIDB", "Public Health Reports"]:
    hits = [i for i,l in enumerate(lines) if kw.lower() in l.lower()]
    print(f"LEDGER kw={kw!r} hits={len(hits)}")
PY
