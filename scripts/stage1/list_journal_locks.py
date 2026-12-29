# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\submission-locks.json"
d = json.load(open(p, encoding="utf-8"))
print("updated", d.get("updated"))
items = list(d["locks"].values())
rows = []
for it in items:
    if it.get("kind") == "journal" and it.get("state") == "locked":
        for k, t in (it.get("targets") or {}).items():
            rows.append((t.get("outlet", k), t.get("ref"), t.get("submitted"), it.get("title", "")[:55]))
rows.sort(key=lambda r: str(r[0]))
for r in rows:
    print(" | ".join(str(x) for x in r))
print("n_rows", len(rows), "n_outlets", len(set(r[0] for r in rows)))
