# -*- coding: utf-8 -*-
"""Probe additional Eurostat ESAW datasets for Hungary."""
import urllib.request, ssl, sys, io, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
DATASETS = ["hsw_n2_02", "hsw_n2_03", "hsw_n2_04", "hsw_acc_work", "hsw_acc_leave", "hsw_mi01", "hsw_mi02", "hsw_mi03", "hsw_mi04", "hsw_04_01"]
for ds in DATASETS:
    url = f"https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{ds}?geo=HU&format=JSON&lang=EN"
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as r:
            data = r.read()
            print(f"{ds} HTTP {r.status} {len(data)} bytes {time.time()-t0:.2f}s")
            open(os.path.join(BASE, f"_probe_{ds}.json"), "wb").write(data)
    except Exception as e:
        print(f"{ds} HTTP {getattr(e,'code','ERR')} {time.time()-t0:.2f}s {str(e)[:100]}")
