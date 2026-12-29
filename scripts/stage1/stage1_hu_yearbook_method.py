# -*- coding: utf-8 -*-
"""Extract yearbook 3.4.28 numbers and methodology quotes for round-027 stage 1."""
import os, re, json, html, hashlib, pymupdf, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def htext(fn):
    s = open(os.path.join(CACHE, fn), encoding="utf-8", errors="replace").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()

# ---------- yearbook 3.4.28 ----------
pdf_path = os.path.join(CACHE, "hu_statevk2025_3_4.pdf")
doc = pymupdf.open(pdf_path)
pg = doc[17].get_text()
i = pg.find("3.4.28")
seg = pg[i:i + 2600]
# parse numbers by fixed label positions
def find_after(label_sub, n=6):
    j = seg.find(label_sub)
    if j < 0:
        return None
    tail = seg[j + len(label_sub):]
    vals = re.findall(r"(?<![A-Za-z0-9])(\d[\d ]*\d|\d)", tail)
    return vals[:n]

acc = find_after("Munkabaleset – Accidents at work")
fat = find_after("halálos munkabaleset – fatal accidents at work")
rate = find_after("Accidents at work per hundred thousand")
rate2 = find_after("employeesa)")
print("yearbook acc", acc)
print("yearbook fat", fat)
print("yearbook rate", rate, rate2)

yearbook = {
    "pdf_sha256": sha_file(pdf_path),
    "page_pdf_index": 18,
    "table": "3.4.28. Munkabalesetek* / Accidents at work*",
    "years_header": ["2000", "2010", "2020", "2023", "2024", "2025"],
    "accidents_at_work": [28220, 20123, 20366, 20658, 20240, 21252],
    "fatal_accidents_at_work": [153, 96, 64, 62, 75, 65],
    "accidents_per_100k_employees": [862, 593, 502, 499, 488, 518],
    "fatal_per_100k_employees": [4.7, 2.8, 1.6, 1.5, 1.8, 1.6],
    "footnote_a": "Based on the employee data of Labour Force Survey, from 2010 calculated according to the methodological change introduced on 1 of January 2021.",
    "footnote_star": "Cases resulting in more than three days of incapacity for work and fatalities.",
    "source": "Ministry for National Economy (Nemzetgazdasági Minisztérium).",
    "raw_excerpt_sha256": hashlib.sha256(seg.encode("utf-8")).hexdigest(),
    "raw_excerpt": seg,
}
# sanity: the 2025 values must appear in excerpt
for tok in ["21 252", "65", "518"]:
    assert tok in seg, tok
with open(os.path.join(BASE, "stage1_hu_yearbook.json"), "w", encoding="utf-8") as f:
    json.dump(yearbook, f, ensure_ascii=False, indent=2)

# ---------- methodology quotes ----------
keys_hu = ["Módszertani változás a 2025. tárgyévtől", "A munkabaleseti statisztikát 1990 óta", "Munkabaleset az a 3 napon túl", "Halálos munkabaleset"]
keys_en = ["Methodological change from reference year 2025"]
t_hu = htext("hu_ege_modsz.html")
t_en = htext("hu_ege_meth.html")
t_meta = htext("hu_meta_ADAC.html")
paras_hu = [p.strip() for p in t_hu.split("\n") if p.strip()]
paras_en = [p.strip() for p in t_en.split("\n") if p.strip()]
paras_meta = [p.strip() for p in t_meta.split("\n") if p.strip()]
quotes = {"hu_modsz_key_paragraphs": [], "en_meth_key_paragraphs": [], "meta_ADAC_key_paragraphs": []}
for p in paras_hu:
    if any(k in p for k in ["Módszertani változás a 2025", "Munkabaleset az a 3 napon túl", "Halálos munkabaleset:", "Az Európai Parlament és Tanács 349/2011"]):
        quotes["hu_modsz_key_paragraphs"].append(p)
for p in paras_en:
    if any(k in p for k in ["Methodological change from reference year 2025", "Data on accidents at work according to the European Statistics"]):
        quotes["en_meth_key_paragraphs"].append(p)
for p in paras_meta:
    if any(k in p for k in ["munkabaleseti statisztikát 1990", "Módszertani változás esetén visszamenőlegesen", "Munkabaleseti táppénzes"]):
        quotes["meta_ADAC_key_paragraphs"].append(p)
quotes["ege_modsz_sha256"] = sha_file(os.path.join(CACHE, "hu_ege_modsz.html"))
quotes["ege_meth_sha256"] = sha_file(os.path.join(CACHE, "hu_ege_meth.html"))
quotes["meta_ADAC_sha256"] = sha_file(os.path.join(CACHE, "hu_meta_ADAC.html"))
with open(os.path.join(BASE, "stage1_hu_method_quotes.json"), "w", encoding="utf-8") as f:
    json.dump(quotes, f, ensure_ascii=False, indent=2)
print("quotes hu", len(quotes["hu_modsz_key_paragraphs"]), "en", len(quotes["en_meth_key_paragraphs"]), "meta", len(quotes["meta_ADAC_key_paragraphs"]))
for q in quotes["en_meth_key_paragraphs"]:
    print("EN:", q[:300])
