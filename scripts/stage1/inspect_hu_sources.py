# -*- coding: utf-8 -*-
"""Inspect cached Hungarian KSH sources for round-027 stage 1."""
import re, sys, html

CACHE = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_radar\_cache_r27"

for fn in ["hu_ege0042.html", "hu_ege0043.html", "hu_ege0043_en.html"]:
    s = open(CACHE + "\\" + fn, encoding="utf-8", errors="replace").read()
    print("=" * 30, fn, len(s))
    m = re.search(r"<title>([^<]*)</title>", s)
    print("TITLE:", m.group(1).strip() if m else None)
    # update date
    for m in re.finditer(r"(Utolsó frissítés|Last updated)[^<]{0,60}", s):
        print("UPD:", re.sub(r"\s+", " ", m.group(0)))
    # methodology links
    for m in re.finditer(r'href="([^"]+)"', s):
        u = m.group(1)
        if any(k in u for k in ("meta", "modsz", "tajek", "dokument", "modszertan")):
            print("LINK:", u)
    # all footnotes/comments (title attributes of sup.comment)
    for m in re.finditer(r'<sup class="comment"[^>]*title="([^"]*)"', s):
        print("COMMENT:", html.unescape(re.sub(r"\s+", " ", m.group(1))))
    # the footnote block
    i = s.find('Lábjegyzet')
    if i < 0:
        i = s.find('Footnotes')
    if i >= 0:
        blk = s[i:i + 4500]
        blk = re.sub(r'<[^>]+>', ' ', blk)
        blk = html.unescape(re.sub(r'\s+', ' ', blk))
        print("FOOTNOTE-BLOCK:", blk[:3000])
    print()
