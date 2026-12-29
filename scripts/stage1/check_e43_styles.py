# -*- coding: utf-8 -*-
import re
s = open(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage1\_cache\hu_ege0043_en.html", encoding="utf-8", errors="replace").read()
from collections import Counter
c = Counter()
for m in re.finditer(r'border[^;"<]*', s):
    c[m.group(0).strip()[:60]] += 1
for k, v in c.most_common(20):
    print(v, "|", k)
print("total border matches", sum(c.values()))
# find rows around 2010 in rate section
idx = s.find("63.0")
print("idx 63.0", idx)
print(s[idx-500:idx+300][:800])
