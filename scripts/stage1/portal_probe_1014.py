# -*- coding: utf-8 -*-
import urllib.request, ssl, time, json, datetime
urls = [
    "https://submission.springernature.com/",
    "https://submission.nature.com/",
    "https://link.springer.com/journal/10694",
    "https://www.springernature.com/",
    "https://bmcpublichealth.biomedcentral.com/",
    "https://jomtjournal.biomedcentral.com/",
    "https://www.frontiersin.org/journals/public-health",
]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
out = []
for u in urls:
    t = time.time()
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        r = urllib.request.urlopen(req, timeout=12, context=ssl.create_default_context())
        out.append({"url": u, "status": r.status, "elapsed": round(time.time() - t, 2)})
    except Exception as e:
        out.append({"url": u, "status": getattr(e, "code", None), "error": str(e)[:80], "elapsed": round(time.time() - t, 2)})
print(json.dumps({"at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "results": out}, ensure_ascii=False))
for o in out:
    print(o.get("status"), o.get("elapsed"), o["url"])
