# -*- coding: utf-8 -*-
import re, html, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage2\_cache\hu_ege0042.html"
s = open(p, encoding="utf-8", errors="replace").read()
s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table|/td|/th|/tfoot|/thead)[^>]*>", "\n", s)
s = re.sub(r"<[^>]+>", " ", s)
t = html.unescape(s).replace("\xa0", " ")
lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
for x in lines:
    if any(k in x for k in ["1993", "2009", "bejelent", "tűzeset", "Halálozási", "2025", "Lábjegyzet"]):
        print(repr(x[:300]))
