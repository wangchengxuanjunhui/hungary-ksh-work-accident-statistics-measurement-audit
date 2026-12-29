# -*- coding: utf-8 -*-
"""Inspect stage-2 frozen Hungarian sources: footnotes, headers, methodology text."""
import os, re, html, sys, io, json
import fitz

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")


def htext(fn):
    s = open(os.path.join(CACHE, fn), encoding="utf-8", errors="replace").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table|/tfoot)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


for fn in ["hu_ege0042.html", "hu_ege0043_en.html", "hu_ege0043.html"]:
    s = open(os.path.join(CACHE, fn), encoding="utf-8", errors="replace").read()
    print("=" * 30, fn, "=" * 30)
    m = re.search(r"Utolsó frissítés[^<]*|Last updated[^<]*", s)
    print("updated:", m.group(0)[:120] if m else None)
    # table header rows
    tb = re.findall(r"<table.*?</table>", s, flags=re.S | re.I)[0]
    head = re.findall(r"<tr[^>]*>(.*?)</tr>", tb[:6000], flags=re.S)
    for r in head[:4]:
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
                 for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, flags=re.S)]
        print("HDR:", cells[:30])
    # text after table (footnotes)
    tail = tb and s[s.find(tb) + len(tb):] or ""
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", tail)
    t = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    lines = [x for x in lines if x and len(x) > 1]
    for x in lines[:20]:
        print("TAIL:", x[:500])

print("=" * 30, "methodology pages", "=" * 30)
for fn in ["hu_ege_modsz.html", "hu_ege_meth.html", "hu_meta_ADAC.html", "hu_meta_0581.html"]:
    print("-" * 20, fn)
    t = htext(fn)
    lines = [x.strip() for x in t.split("\n") if x.strip()]
    for x in lines:
        if any(k in x for k in ["1994", "1993", "2009", "2010", "2021", "2025", "ESAW", "munkaerő", "felmérés", "LFS", "method", "módszer", "változ"]):
            print("  >", x[:700])

print("=" * 30, "yearbook PDF", "=" * 30)
doc = fitz.open(os.path.join(CACHE, "hu_statevk2025_3_4.pdf"))
print("pages:", doc.page_count, "meta:", {k: v for k, v in (doc.metadata or {}).items() if v})
p0 = doc[0].get_text()
print("PAGE1:", re.sub(r"\s+", " ", p0)[:800])
# search for 3.4.28 heading page
for i in range(min(22, doc.page_count)):
    tx = doc[i].get_text()
    if "3.4.28" in tx:
        print("table 3.4.28 on page index", i)
        j = tx.find("3.4.28")
        print(re.sub(r"[ \t]+", " ", tx[max(0, j - 1500):j + 200])[:2200])
