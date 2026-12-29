# -*- coding: utf-8 -*-
"""round-027 匈牙利 KSH 阶段 1：下载官方源并冻结 SHA-256 清单。"""
import os, json, hashlib, time, urllib.request, ssl, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.abspath(os.path.join(BASE, "..", "..", "round027_radar", "_cache_r27"))
CACHE = os.path.join(BASE, "_cache")
os.makedirs(CACHE, exist_ok=True)

UA = "Mozilla/5.0 (Windows NT 10.0; Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
TARGETS = [
    ("hu_ege0042.html", "https://www.ksh.hu/stadat_files/ege/hu/ege0042.html", "STADAT 4.1.1.45 Munkabalesetek, otthoni balesetek és tűzesetek"),
    ("hu_ege0043.html", "https://www.ksh.hu/stadat_files/ege/hu/ege0043.html", "STADAT 4.1.1.46 A munkabalesetek száma nemzetgazdasági ágak szerint"),
    ("hu_ege0043_en.html", "https://www.ksh.hu/stadat_files/ege/en/ege0043.html", "STADAT 4.1.1.46 EN"),
    ("hu_statevk2025_3_4.pdf", "https://www.ksh.hu/evkonyvek/2025/magyar-statisztikai-evkonyv-2025/pdf/statevk2025_3_4.pdf", "Magyar statisztikai évkönyv 2025 fejezet 3.4"),
    ("hu_ege_modsz.html", "https://www.ksh.hu/docs/hun/modsz/ege_modsz.html", "KSH Egészségügy, balesetek módszertan (HU)"),
    ("hu_ege_meth.html", "https://www.ksh.hu/docs/eng/modsz/ege_meth.html", "KSH Health, accidents methodology (EN)"),
    ("hu_meta_ADAC.html", "https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=110&p_ot_id=100&p_obj_id=ADAC", "KSH meta ADAC (Balesetek)"),
    ("hu_meta_0581.html", "https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=310&p_ot_id=300&p_obj_id=0581", "KSH meta 0581"),
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

manifest = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "files": []}
for name, url, title in TARGETS:
    t0 = time.time()
    entry = {"name": name, "url": url, "title": title}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            data = r.read()
            entry["status"] = r.status
        entry["bytes"] = len(data)
        entry["sha256"] = sha(data)
        entry["elapsed"] = round(time.time() - t0, 2)
        with open(os.path.join(CACHE, name), "wb") as f:
            f.write(data)
        # compare with radar cache where name matches
        rp = os.path.join(RADAR, name)
        if os.path.isfile(rp):
            old = open(rp, "rb").read()
            entry["radar_cache_bytes"] = len(old)
            entry["radar_cache_sha256"] = sha(old)
            entry["identical_to_radar_cache"] = (old == data)
        else:
            entry["identical_to_radar_cache"] = None
    except Exception as e:
        entry["status"] = getattr(e, "code", "ERR")
        entry["error"] = str(e)[:200]
    manifest["files"].append(entry)
    print(entry.get("status"), entry.get("bytes"), entry.get("sha256", "")[:16], entry.get("identical_to_radar_cache"), name)

with open(os.path.join(BASE, "stage1_hu_source_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print("manifest written")
