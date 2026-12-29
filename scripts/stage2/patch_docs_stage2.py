# -*- coding: utf-8 -*-
import os
B = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-B-匈牙利工作事故统计测量审计"
p = os.path.join(B, "独立复核记录.md")
t = open(p, encoding="utf-8").read()
reps = [
    ("复核共 77 项检查", "复核共 78 项检查"),
    ("核对 9 个面板的字节数", "核对 10 个面板的字节数"),
    ("核对 9 个面板哈希与字节数", "核对 10 个面板哈希与字节数"),
    ("| 复核检查总数 | 77 |", "| 复核检查总数 | 78 |"),
    ("| 复核耗时 | 0.24 秒 |", "| 复核耗时 | 0.17 秒 |"),
    ("9 个面板与 `results_stage2.json`", "10 个面板与 `results_stage2.json`"),
]
for a, b in reps:
    n = t.count(a)
    print(a, "count", n)
    t = t.replace(a, b)
open(p, "w", encoding="utf-8").write(t)

p2 = os.path.join(B, "数字对账.md")
t2 = open(p2, encoding="utf-8").read()
t2 = t2.replace("117、77 全部命中", "117、78 全部命中").replace("21,252、518、−1,718、−6,044、117、77", "21,252、518、−1,718、−6,044、117、78")
open(p2, "w", encoding="utf-8").write(t2)
print("done")
