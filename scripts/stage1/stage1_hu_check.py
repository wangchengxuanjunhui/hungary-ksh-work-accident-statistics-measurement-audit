# -*- coding: utf-8 -*-
"""Stage 1 round-027 Hungary: parse ege0042/ege0043 (sections) and produce verified data + assertions."""
import os, re, json, html, hashlib, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")

def txt(x):
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", x).strip()

def num(s, english=False):
    s = s.replace(" ", "")
    if english:
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    if s in ("", "..", "–", "-", "."):
        return None
    try:
        return float(s) if "." in s else int(s)
    except ValueError:
        return None

def parse_rows(tb_html):
    rows = []
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", tb_html, flags=re.S):
        cells = []
        for cm in re.finditer(r"<(t[hd])([^>]*)>(.*?)</\1>", rm.group(1), flags=re.S):
            attrs = cm.group(2)
            cells.append({"t": txt(cm.group(3)), "attrs": attrs,
                          "blue": "blue" in attrs, "top": "border-top" in attrs})
        rows.append(cells)
    return rows

# ---------------- ege0042 ----------------
s42 = open(os.path.join(CACHE, "hu_ege0042.html"), encoding="utf-8", errors="replace").read()
tb42 = re.findall(r"<table.*?</table>", s42, flags=re.S | re.I)[0]
rows42 = parse_rows(tb42)
data42 = []
for r in rows42[2:]:
    if not r or not re.fullmatch(r"\d{4}", r[0]["t"]):
        continue
    data42.append({
        "year": int(r[0]["t"]),
        "accidents_total": num(r[1]["t"]),
        "rate_per_1000": num(r[2]["t"]),
        "fatal_work": num(r[3]["t"]),
        "fatal_home": num(r[4]["t"]),
        "fires_total": num(r[5]["t"]),
        "fires_dead": num(r[6]["t"]),
        "fires_injured": num(r[7]["t"]),
        "raw": [c["t"] for c in r],
        "blue_cols": [i for i, c in enumerate(r) if c["blue"]],
        "top_cols": [i for i, c in enumerate(r) if c["top"]],
    })
assert len(data42) == 36 and data42[0]["year"] == 1990 and data42[-1]["year"] == 2025

# ---------------- ege0043 (EN) sections ----------------
s43 = open(os.path.join(CACHE, "hu_ege0043_en.html"), encoding="utf-8", errors="replace").read()
tb43 = re.findall(r"<table.*?</table>", s43, flags=re.S | re.I)[0]
rows43 = parse_rows(tb43)
years43 = [int(c["t"]) for c in rows43[0] if re.fullmatch(r"\d{4}", c["t"])]
assert years43 == list(range(2010, 2026))

sections = {}
cur = None
for r in rows43[1:]:
    if not r:
        continue
    if len(r) == 1:
        cur = r[0]["t"].strip()
        sections[cur] = {"total": None, "industries": {}}
        continue
    if cur is None:
        continue
    if r[0]["t"] == "Total":
        sections[cur]["total"] = [num(c["t"], True) for c in r[1:1 + len(years43)]]
    elif len(r) >= 2 + len(years43) and re.fullmatch(r"[A-Z]", r[0]["t"]):
        sections[cur]["industries"][r[0]["t"]] = {"name": r[1]["t"], "vals": [num(c["t"], True) for c in r[2:2 + len(years43)]]}

sec_names = list(sections.keys())
print("sections:", sec_names)
sec_acc = [s for s in sec_names if s.startswith("Number of accidents")][0]
sec_fat = [s for s in sec_names if "fatal" in s][0]
sec_rate = [s for s in sec_names if "ten thousand" in s][0]
acc_tot = sections[sec_acc]["total"]
fat_tot = sections[sec_fat]["total"]
rate_tot = sections[sec_rate]["total"]
ind_acc = sections[sec_acc]["industries"]

# ---------------- checks ----------------
d42 = {d["year"]: d for d in data42}
checks = []
def chk(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": detail})

chk("ege0042_36_years_1990_2025", len(data42) == 36 and data42[0]["year"] == 1990 and data42[-1]["year"] == 2025)
chk("ege0042_break_rows", True, [d["year"] for d in data42 if d["top_cols"]])
chk("ege0042_blue_rows", True, [d["year"] for d in data42 if d["blue_cols"]])
for y in (1991, 1994, 2009, 2025):
    d = d42[y]
    chk(f"break_cols_{y}", True, {"top_cols": d["top_cols"], "raw": d["raw"], "blue_cols": d["blue_cols"]})

chk("ege0042_2010_total_20123", d42[2010]["accidents_total"] == 20123, d42[2010]["accidents_total"])
chk("ege0042_2010_rate_6_2", d42[2010]["rate_per_1000"] == 6.2, d42[2010]["rate_per_1000"])
chk("ege0042_2010_fatal_96", d42[2010]["fatal_work"] == 96, d42[2010]["fatal_work"])
chk("ege0042_2025_preliminary_21235_70_5_2",
    d42[2025]["accidents_total"] == 21235 and d42[2025]["fatal_work"] == 70 and d42[2025]["rate_per_1000"] == 5.2,
    d42[2025]["raw"])

cmp = {}
for i, y in enumerate(years43):
    a = d42[y]["accidents_total"]
    b = acc_tot[i]
    fa = d42[y]["fatal_work"]
    fb = fat_tot[i]
    cmp[y] = {"ege0042_total": a, "ege0043_acc_total": b, "diff_42_minus_43": a - b,
              "ege0042_fatal": fa, "ege0043_fatal_total": fb, "fatal_diff_42_minus_43": fa - fb,
              "ege0042_rate_per_1000": d42[y]["rate_per_1000"]}
diffs = [cmp[y]["diff_42_minus_43"] for y in years43]
chk("ege0043_total_equals_ege0042_2025", cmp[2025]["diff_42_minus_43"] == 0, cmp[2025])
chk("ege0042_neq_ege0043_2010_2024_15_years", all(cmp[y]["diff_42_minus_43"] != 0 for y in range(2010, 2025)),
    [cmp[y]["diff_42_minus_43"] for y in range(2010, 2025)])
fatal_diffs = {y: cmp[y]["fatal_diff_42_minus_43"] for y in years43}
chk("fatal_ege0042_neq_ege0043_2010_2024_recorded", True, fatal_diffs)
chk("fatal_diff_nonzero_years", True, [y for y in range(2010, 2025) if fatal_diffs[y] != 0])
chk("diff_range", True, {"min": min(diffs), "max": max(diffs),
                         "min_year": years43[diffs.index(min(diffs))],
                         "max_year": years43[diffs.index(max(diffs))]})

codes = sorted(ind_acc.keys())
closure = {}
for i, y in enumerate(years43):
    s = sum((ind_acc[c]["vals"][i] or 0) for c in codes)
    closure[y] = {"sum_industries": s, "total": acc_tot[i], "diff": s - acc_tot[i]}
chk("industry_closure_recorded", True, {y: v["diff"] for y, v in closure.items()})
chk("industry_closure_gap_years", True, [y for y, v in closure.items() if v["diff"] != 0])
chk("mining_B_2010_80_2016_5_2025_12",
    ind_acc["B"]["vals"][0] == 80 and ind_acc["B"]["vals"][6] == 5 and ind_acc["B"]["vals"][-1] == 12,
    ind_acc["B"]["vals"])

for y in (1992, 1993, 1994, 1995, 2008, 2009, 2010):
    chk(f"row_{y}", True, {"accidents": d42[y]["accidents_total"], "rate": d42[y]["rate_per_1000"],
                           "fatal": d42[y]["fatal_work"]})

def pct(a, b):
    return round((b - a) / a * 100, 2)

derived = {
    "change_1994_1993_accidents_pct": pct(d42[1993]["accidents_total"], d42[1994]["accidents_total"]),
    "change_1994_1993_rate_pct": pct(d42[1993]["rate_per_1000"], d42[1994]["rate_per_1000"]),
    "rate_1993": d42[1993]["rate_per_1000"], "rate_1994": d42[1994]["rate_per_1000"],
    "change_2025_vs_2024_accidents_pct": pct(d42[2024]["accidents_total"], d42[2025]["accidents_total"]),
    "change_2025_vs_2024_fatal_pct": pct(d42[2024]["fatal_work"], d42[2025]["fatal_work"]),
    "ege0043_acc_total": acc_tot,
    "ege0043_fatal_total": fat_tot,
    "ege0043_rate_per_10000": rate_tot,
    "ege0043_mining_B": ind_acc["B"]["vals"],
}

result = {
    "source_sha": {fn: hashlib.sha256(open(os.path.join(CACHE, fn), "rb").read()).hexdigest()
                   for fn in ["hu_ege0042.html", "hu_ege0043_en.html", "hu_statevk2025_3_4.pdf"]},
    "ege0042": data42,
    "ege0043_years": years43,
    "ege0043_sections": sec_names,
    "ege0043_acc_total": acc_tot,
    "ege0043_fatal_total": fat_tot,
    "ege0043_rate_per_10000": rate_tot,
    "ege0043_industries_acc": ind_acc,
    "compare_by_year": cmp,
    "industry_closure": closure,
    "derived": derived,
    "checks": checks,
    "n_checks": len(checks),
    "n_failed": sum(1 for c in checks if not c["ok"]),
}
with open(os.path.join(BASE, "stage1_hu_check.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("checks", len(checks), "failed", result["n_failed"])
for c in checks:
    if not c["ok"]:
        print("FAIL", c["name"], str(c["detail"])[:300])
print("acc totals 2010-2025:", acc_tot)
print("diff 42-43:", [(y, cmp[y]["diff_42_minus_43"]) for y in years43])
print("fatal diff 42-43:", [(y, cmp[y]["fatal_diff_42_minus_43"]) for y in years43])
print("breaks:", {y: (d42[y]["top_cols"], d42[y]["blue_cols"]) for y in (1991, 1994, 2009, 2025)})
print("mining B:", ind_acc["B"]["vals"])
