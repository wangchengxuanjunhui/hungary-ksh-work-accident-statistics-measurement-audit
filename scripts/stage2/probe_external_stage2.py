# -*- coding: utf-8 -*-
"""Probe external sources for stage-2 verification conditions (Eurostat ESAW, KSH pages)."""
import urllib.request, ssl, json, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
URLS = [
    ("eurostat_hsw_acc_work", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_acc_work?geo=HU&format=JSON&lang=EN"),
    ("eurostat_hsw_n2_01", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?geo=HU&format=JSON&lang=EN"),
    ("eurostat_hsw_acc_inc", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_acc_inc?geo=HU&format=JSON&lang=EN"),
    ("ksh_yearbook", "https://www.ksh.hu/evkonyvek/2025/magyar-statisztikai-evkonyv-2025"),
    ("ksh_kiadvany", "https://www.ksh.hu/apps/shop.kiadvany?p_lang=HU&p_item_id=1026"),
    ("ksh_stadat_page", "https://www.ksh.hu/stadat"),
    ("eurostat_esaw_method", "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Accidents_at_work_-_statistics_based_on_ESAW"),
]
for name, url in URLS:
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            data = r.read()
            print(f"{name} HTTP {r.status} {len(data)} bytes {time.time()-t0:.2f}s")
            fn = f"_probe_{name}.bin"
            open(fn, "wb").write(data)
    except Exception as e:
        code = getattr(e, "code", "ERR")
        print(f"{name} HTTP {code} {time.time()-t0:.2f}s {str(e)[:120]}")
