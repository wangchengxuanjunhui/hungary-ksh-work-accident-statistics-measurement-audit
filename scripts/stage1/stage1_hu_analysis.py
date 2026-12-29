# -*- coding: utf-8 -*-
"""Derived analysis for round-027 Hungary stage 1 (from verified tables only)."""
import json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
chk = json.load(open(os.path.join(BASE, "stage1_hu_check.json"), encoding="utf-8"))
yb = json.load(open(os.path.join(BASE, "stage1_hu_yearbook.json"), encoding="utf-8"))
d42 = {r["year"]: r for r in chk["ege0042"]}

def pct(a, b):
    return round((b - a) / a * 100, 2)

def denom(y):
    r = d42[y]
    if not r["rate_per_1000"]:
        return None
    return round(r["accidents_total"] / r["rate_per_1000"] * 1000)

derived = {}
for y in sorted(d42):
    derived[y] = {
        "accidents_total": d42[y]["accidents_total"],
        "rate_per_1000": d42[y]["rate_per_1000"],
        "fatal_work": d42[y]["fatal_work"],
        "implied_denominator": denom(y),
    }

segs = {
    "1993_to_1994": (1993, 1994),
    "2008_to_2009": (2008, 2009),
    "2009_to_2010": (2009, 2010),
    "2013_to_2019": (2013, 2019),
    "2019_to_2020": (2019, 2020),
    "2020_to_2021": (2020, 2021),
    "2024_to_2025": (2024, 2025),
    "1990_to_2025": (1990, 2025),
    "1994_to_2025": (1994, 2025),
}
seg_out = {}
for k, (a, b) in segs.items():
    seg_out[k] = {
        "accidents_change_pct": pct(d42[a]["accidents_total"], d42[b]["accidents_total"]),
        "rate_change_pct": pct(d42[a]["rate_per_1000"], d42[b]["rate_per_1000"]),
        "fatal_change_pct": pct(d42[a]["fatal_work"], d42[b]["fatal_work"]),
        "implied_denom_change_pct": round((denom(b) / denom(a) - 1) * 100, 2),
    }

# yearbook vs ege0042 (years 2000, 2010, 2020, 2023, 2024, 2025)
ybyears = [2000, 2010, 2020, 2023, 2024, 2025]
yb_cmp = {}
for i, y in enumerate(ybyears):
    a_acc = d42[y]["accidents_total"]
    a_fat = d42[y]["fatal_work"]
    a_rate100k = round(d42[y]["rate_per_1000"] * 100, 1)
    b_acc = yb["accidents_at_work"][i]
    b_fat = yb["fatal_accidents_at_work"][i]
    b_rate = yb["accidents_per_100k_employees"][i]
    yb_cmp[y] = {
        "ege0042_accidents": a_acc, "yearbook_accidents": b_acc, "diff_acc": a_acc - b_acc,
        "ege0042_fatal": a_fat, "yearbook_fatal": b_fat, "diff_fatal": a_fat - b_fat,
        "ege0042_rate_per_100k": a_rate100k, "yearbook_rate_per_100k": b_rate,
        "diff_rate": round(a_rate100k - b_rate, 1),
    }

cmp = chk["compare_by_year"]
diff_pct = {}
for y, v in cmp.items():
    a = v["ege0042_total"]
    b = v["ege0043_acc_total"]
    diff_pct[y] = round((a - b) / b * 100, 2)

out = {
    "derived_by_year": derived,
    "segment_changes": seg_out,
    "yearbook_vs_ege0042": yb_cmp,
    "ege0042_minus_ege0043_pct": diff_pct,
    "diff_2010_2024": {str(y): cmp[str(y)]["diff_42_minus_43"] if str(y) in cmp else cmp[y]["diff_42_minus_43"] for y in range(2010, 2025)},
}
with open(os.path.join(BASE, "stage1_hu_analysis.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("segment changes:", json.dumps(seg_out, ensure_ascii=False, indent=1))
print("yearbook vs ege0042:", json.dumps(yb_cmp, ensure_ascii=False, indent=1))
print("diff pct:", json.dumps(diff_pct, ensure_ascii=False))
print("denom 1993,1994:", denom(1993), denom(1994))
