# -*- coding: utf-8 -*-
import re, html, sys, io, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage2\_cache\hu_ege0042.html"
raw = open(p, "rb").read()
print("bom?", raw[:4])
try:
    s = raw.decode("utf-8")
    print("utf-8 ok, len", len(s))
except UnicodeDecodeError as e:
    print("utf-8 fail", e)
    s = raw.decode("iso-8859-2", errors="replace")
s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table|/td|/th|/tfoot|/thead)[^>]*>", "\n", s)
s = re.sub(r"<[^>]+>", " ", s)
t = html.unescape(s).replace("\xa0", " ")
lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
for x in lines:
    if "1993" in x and "ig" in x:
        print("LINE:", ascii(x))
        print("codepoints:", [hex(ord(c)) for c in x[:60]])
        exp = "1993-ig a teljes és nem teljes munkaidőben foglalkoztatott fizikai foglalkozásúak átlagos létszáma alapján."
        print("exp:", ascii(exp))
        print("match:", x == exp)
        for i, (a, b) in enumerate(zip(x, exp)):
            if a != b:
                print("first diff", i, ascii(a), hex(ord(a)), "vs", ascii(b), hex(ord(b)))
                break
