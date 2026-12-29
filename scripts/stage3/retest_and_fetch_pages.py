# -*- coding: utf-8 -*-
"""Retest Springer Nature six entries + Frontiers + fetch candidate journal scope pages for round-027 Hungary stage3."""
import datetime, hashlib, json, ssl, time, urllib.request, urllib.error
from pathlib import Path

OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round027_hungary\stage3")
CACHE = OUT / "cache_pages"
CACHE.mkdir(parents=True, exist_ok=True)
CTX = ssl.create_default_context()

SPRINGER = [
    "https://submission.springernature.com/",
    "https://submission.nature.com/",
    "https://link.springer.com/journal/10694",
    "https://www.springernature.com/",
    "https://bmcpublichealth.biomedcentral.com/",
    "https://jomtjournal.biomedcentral.com/",
]
FRONTIERS = ["https://www.frontiersin.org/journals/public-health"]
PAGES = {
    "bmjopen_about": "https://bmjopen.bmj.com/pages/about/",
    "bmjopen_authors": "https://bmjopen.bmj.com/pages/authors/",
    "oem_about": "https://oem.bmj.com/pages/about/",
    "oem_authors": "https://oem.bmj.com/pages/authors/",
    "jpubhealth_about": "https://academic.oup.com/jpubhealth/pages/About",
    "jpubhealth_instructions": "https://academic.oup.com/jpubhealth/pages/General_Instructions",
    "sjweh_about": "https://www.sjweh.fi/about",
}

def probe(u, ctx, save=None):
    t0 = time.time()
    try:
        req = urllib.request.Request(u, method="GET", headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125 Safari/537.36"})
        with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
            code = r.status
            raw = r.read()
            body = raw.decode("utf-8", "replace")
            title = ""
            low = body.lower()
            i = low.find("<title")
            if i >= 0:
                j = body.find(">", i); k = low.find("</title>", j)
                if j > 0 and k > 0:
                    title = body[j+1:k].strip()[:160]
            res = {"url": u, "status": code, "elapsed": round(time.time()-t0,2), "title": title, "bytes": len(raw)}
            if save:
                p = CACHE / (save + ".html")
                p.write_bytes(raw)
                res["saved"] = str(p)
                res["sha256"] = hashlib.sha256(raw).hexdigest()
            return res
    except urllib.error.HTTPError as e:
        try: b = e.read(200).decode("utf-8","replace")
        except Exception: b = ""
        return {"url": u, "status": e.code, "elapsed": round(time.time()-t0,2), "body_head": b[:160]}
    except Exception as e:
        return {"url": u, "status": None, "elapsed": round(time.time()-t0,2), "error": repr(e)[:200]}

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%dT%H:%M:%S+08:00")
out = {"time": now, "springer": [probe(u, CTX) for u in SPRINGER], "frontiers": [probe(u, CTX) for u in FRONTIERS], "pages": {}}
for name, u in PAGES.items():
    out["pages"][name] = probe(u, CTX, save=name)
(OUT / "portal_retest_and_pages_20261229.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("time", now)
print("SPRINGER:", [(x["url"].split("//")[1].split("/")[0], x.get("status"), x.get("elapsed")) for x in out["springer"]])
print("FRONTIERS:", [(x.get("status"), x.get("elapsed")) for x in out["frontiers"]])
for k,v in out["pages"].items():
    print(k, v.get("status"), v.get("bytes"), v.get("elapsed"), "|", v.get("title","")[:80])
