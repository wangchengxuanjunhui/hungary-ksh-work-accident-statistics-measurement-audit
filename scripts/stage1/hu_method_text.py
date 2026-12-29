# -*- coding: utf-8 -*-
"""Extract plain text from KSH methodology pages + dump key paragraphs."""
import re, html, os

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

def to_text(fn):
    s = open(os.path.join(CACHE, fn), encoding="utf-8", errors="replace").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()

for fn in ["hu_ege_modsz.html", "hu_ege_meth.html", "hu_meta_ADAC.html", "hu_meta_0581.html"]:
    t = to_text(fn)
    print("=" * 25, fn, len(t))
    # print paragraphs containing key terms
    keys = ["1994", "1993", "1992", "2009", "2010", "2021", "ESAW", "Eurostat", "baleset", "Munkabaleset", "munkabaleset", "munkaerő", "LFS", "változás", "áttérés", "módszertani"]
    paras = [p.strip() for p in t.split("\n") if p.strip()]
    shown = 0
    for p in paras:
        if any(k.lower() in p.lower() for k in ["1994", "2009", "2010", "2021", "esaw", "eurostat", "módszertan", "módszertani", "munkaerő-felmérés", "lfs", "baleset"]):
            if len(p) > 40:
                print("-", p[:900])
                shown += 1
                if shown > 40:
                    print("... more")
                    break
    print()
