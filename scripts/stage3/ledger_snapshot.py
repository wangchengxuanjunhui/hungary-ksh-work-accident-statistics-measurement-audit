# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
led = ROOT / "投稿台账.md"
b = led.read_bytes()
lines = b.decode("utf-8","replace").splitlines()
print("ledger lines", len(lines), "sha256", hashlib.sha256(b).hexdigest(), "bytes", len(b))
for kw in ["Hungary","匈牙利","KSH","ege0042","OEM","Occupational and Environmental Medicine","BMJ Open","Journal of Public Health","Scandinavian Journal of Work"]:
    hits = [i for i,l in enumerate(lines) if kw.lower() in l.lower()]
    print(kw, len(hits), hits[:5])
