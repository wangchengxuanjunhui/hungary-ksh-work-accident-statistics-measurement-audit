# -*- coding: utf-8 -*-
"""round-027 匈牙利 KSH 工作事故统计测量审计 · 阶段 2 数据准备构建脚本

读取阶段 2 _cache 冻结源（8 件 KSH 官方件 + 3 件 Eurostat ESAW 官方 API 响应），
构建 ege0042 36 年面板、ege0043 16 年 × 19 行业 × 3 分块长面板、两表对账与闭合残差、
年鉴 3.4.28 对照、断点与方法学文本台账、外部分层对照（Eurostat ESAW 匈牙利）、
稳健性面板与 results_stage2.json；内置断言，全部数值只来自冻结源。
"""
import os
import re
import json
import html
import csv
import math
import hashlib
import datetime
import io
import sys

try:
    import pymupdf
except ImportError:  # pragma: no cover
    import fitz as pymupdf

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "_cache")
PIPE = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
STAGE1 = os.path.join(PIPE, "阶段1-B-匈牙利工作事故统计测量审计")
STAGE2 = os.path.join(PIPE, "阶段2-B-匈牙利工作事故统计测量审计")
os.makedirs(STAGE2, exist_ok=True)

CHECKS = []


def chk(name, cond, detail=""):
    CHECKS.append({"name": name, "ok": bool(cond), "detail": detail})
    if not cond:
        print("ASSERT FAIL:", name, str(detail)[:400])


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def write_csv(name, fieldnames, rows):
    path = os.path.join(STAGE2, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return {"file": name, "rows": len(rows), "bytes": os.path.getsize(path), "sha256": sha256_file(path)}


def read_html_auto(fn):
    raw = open(os.path.join(CACHE, fn), "rb").read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("iso-8859-2", errors="replace")


def html_text(fn):
    s = read_html_auto(fn)
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/table|/td|/th|/tfoot|/thead)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    t = html.unescape(s).replace("\xa0", " ")
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    return "\n".join(x for x in lines if x)


def cell_text(x):
    x = re.sub(r"<[^>]+>", "", x)
    x = html.unescape(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", x).strip()


def num_hu(s):
    s = s.replace(" ", "")
    if s in ("", "..", "–", "-", "."):
        return None
    s = s.replace(",", ".")
    return float(s) if "." in s else int(s)


def num_en(s):
    s = s.replace(" ", "").replace(",", "")
    if s in ("", "..", "–", "-", "."):
        return None
    return float(s) if "." in s else int(s)


def parse_rows(tb):
    rows = []
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", tb, flags=re.S | re.I):
        cells = []
        for cm in re.finditer(r"<(t[hd])([^>]*)>(.*?)</\1>", rm.group(1), flags=re.S | re.I):
            attrs = cm.group(2)
            cells.append({
                "t": cell_text(cm.group(3)),
                "blue": "blue" in attrs.lower(),
                "top": "border-top" in attrs.lower(),
            })
        rows.append(cells)
    return rows


# ============================================================
# 0. 冻结清单
# ============================================================
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
stage1_manifest = json.load(open(os.path.join(STAGE1, "stage1_hu_source_manifest.json"), encoding="utf-8"))
manifest = {
    "generated_at": now,
    "stage": "round-027 Hungary stage 2",
    "ksh_files": [],
    "eurostat_files": [],
}
for f in stage1_manifest["files"]:
    p = os.path.join(CACHE, f["name"])
    ok = os.path.isfile(p)
    b = os.path.getsize(p) if ok else None
    h = sha256_file(p) if ok else None
    manifest["ksh_files"].append({
        "name": f["name"], "url": f["url"], "title": f["title"],
        "bytes": b, "sha256": h,
        "stage1_sha256": f["sha256"], "stage1_bytes": f["bytes"],
        "matches_stage1": bool(ok and h == f["sha256"] and b == f["bytes"]),
    })
    chk("manifest_match_stage1_" + f["name"], ok and h == f["sha256"] and b == f["bytes"],
        {"now": h, "stage1": f["sha256"]})

EUROSTAT_META = [
    ("eurostat_hsw_n2_01.json", "hsw_n2_01", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?geo=HU&format=JSON&lang=EN",
     "Non-fatal accidents at work by NACE Rev. 2 activity and sex"),
    ("eurostat_hsw_n2_02.json", "hsw_n2_02", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_02?geo=HU&format=JSON&lang=EN",
     "Fatal Accidents at work by NACE Rev. 2 activity"),
    ("eurostat_hsw_n2_04.json", "hsw_n2_04", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_04?geo=HU&format=JSON&lang=EN",
     "Accidents at work by days lost and NACE Rev. 2 activity"),
]
euro = {}
for fn, ds, url, title in EUROSTAT_META:
    p = os.path.join(CACHE, fn)
    raw = open(p, "rb").read()
    j = json.loads(raw.decode("utf-8"))
    euro[ds] = j
    manifest["eurostat_files"].append({
        "name": fn, "dataset": ds, "url": url, "title": title,
        "api_label": j.get("label"), "updated": j.get("updated"),
        "bytes": len(raw), "sha256": sha256_bytes(raw),
        "downloaded": "2026-12-29",
    })
    chk("eurostat_loaded_" + ds, j.get("label") is not None and len(j.get("value", {})) > 0,
        {"label": j.get("label"), "updated": j.get("updated"), "n": len(j.get("value", {}))})

with open(os.path.join(STAGE2, "stage2_hu_cache_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

# ============================================================
# 1. 解析 ege0042
# ============================================================
s42 = read_html_auto("hu_ege0042.html")
tb42 = re.findall(r"<table.*?</table>", s42, flags=re.S | re.I)[0]
rows42 = parse_rows(tb42)
data42 = []
for r in rows42:
    if not r or not re.fullmatch(r"\d{4}", r[0]["t"]):
        continue
    data42.append({
        "year": int(r[0]["t"]),
        "accidents_total": num_hu(r[1]["t"]),
        "rate_per_1000": num_hu(r[2]["t"]),
        "fatal_work": num_hu(r[3]["t"]),
        "fatal_home": num_hu(r[4]["t"]),
        "fires_total": num_hu(r[5]["t"]),
        "fires_dead": num_hu(r[6]["t"]),
        "fires_injured": num_hu(r[7]["t"]),
        "blue_cols": [i for i, c in enumerate(r) if c["blue"]],
        "top_cols": [i for i, c in enumerate(r) if c["top"]],
    })
chk("ege0042_36_rows_1990_2025", len(data42) == 36 and data42[0]["year"] == 1990 and data42[-1]["year"] == 2025,
    {"n": len(data42), "first": data42[0]["year"], "last": data42[-1]["year"]})
d42 = {d["year"]: d for d in data42}

# 派生字段
annual42 = []
for i, d in enumerate(data42):
    y = d["year"]
    rate100k = round(d["rate_per_1000"] * 100, 2) if d["rate_per_1000"] is not None else None
    denom = int(round(d["accidents_total"] / d["rate_per_1000"] * 1000)) if d["rate_per_1000"] else None
    prev = data42[i - 1] if i > 0 else None
    yoy_acc = round((d["accidents_total"] - prev["accidents_total"]) / prev["accidents_total"] * 100, 2) if prev else ""
    yoy_rate = round((d["rate_per_1000"] - prev["rate_per_1000"]) / prev["rate_per_1000"] * 100, 2) if prev else ""
    annual42.append({
        "year": y,
        "accidents_total": d["accidents_total"],
        "rate_per_1000": d["rate_per_1000"],
        "rate_per_100k": rate100k,
        "fatal_work": d["fatal_work"],
        "fatal_home": d["fatal_home"],
        "fires_total": d["fires_total"],
        "fires_dead": d["fires_dead"],
        "fires_injured": d["fires_injured"],
        "implied_denominator": denom,
        "fatality_share_pct": round(d["fatal_work"] / d["accidents_total"] * 100, 2),
        "accidents_yoy_pct": yoy_acc,
        "rate_yoy_pct": yoy_rate,
        "rate_break_before": 1 if 2 in d["top_cols"] else 0,
        "fires_break_before": 1 if 5 in d["top_cols"] else 0,
        "preliminary_flag": 1 if d["blue_cols"] else 0,
        "source_break_cols": "|".join(str(x) for x in d["top_cols"]),
        "source_blue_cols": "|".join(str(x) for x in d["blue_cols"]),
    })
m_annual42 = write_csv("annual_ege0042_1990_2025.csv", list(annual42[0].keys()), annual42)

# 关键值断言
chk("ege0042_1990_88684_35_6_428",
    d42[1990]["accidents_total"] == 88684 and d42[1990]["rate_per_1000"] == 35.6 and d42[1990]["fatal_work"] == 428,
    d42[1990]["raw"] if "raw" in d42[1990] else "")
chk("ege0042_1993_50554_30_6_243",
    d42[1993]["accidents_total"] == 50554 and d42[1993]["rate_per_1000"] == 30.6 and d42[1993]["fatal_work"] == 243)
chk("ege0042_1994_35919_11_8_151",
    d42[1994]["accidents_total"] == 35919 and d42[1994]["rate_per_1000"] == 11.8 and d42[1994]["fatal_work"] == 151)
chk("ege0042_2008_2009_2010",
    d42[2008]["accidents_total"] == 22458 and d42[2009]["accidents_total"] == 18693 and d42[2010]["accidents_total"] == 20123
    and d42[2010]["rate_per_1000"] == 6.2 and d42[2010]["fatal_work"] == 96)
chk("ege0042_2012_min_17164", d42[2012]["accidents_total"] == 17164 and d42[2012]["fatal_work"] == 66)
chk("ege0042_2019_24055", d42[2019]["accidents_total"] == 24055 and d42[2019]["fatal_work"] == 83)
chk("ege0042_2024_20240_75_4_9",
    d42[2024]["accidents_total"] == 20240 and d42[2024]["fatal_work"] == 75 and d42[2024]["rate_per_1000"] == 4.9)
chk("ege0042_2025_21235_5_2_70",
    d42[2025]["accidents_total"] == 21235 and d42[2025]["rate_per_1000"] == 5.2 and d42[2025]["fatal_work"] == 70)
chk("ege0042_break_rows_1991_1994_2009_2025",
    [d["year"] for d in data42 if d["top_cols"]] == [1991, 1994, 2009, 2025],
    {d["year"]: d["top_cols"] for d in data42 if d["top_cols"]})
chk("ege0042_blue_rows_only_2025",
    [d["year"] for d in data42 if d["blue_cols"]] == [2025] and d42[2025]["blue_cols"] == [1, 2, 3],
    d42[2025]["blue_cols"])
chk("ege0042_1994_rate_break_only_col2", d42[1994]["top_cols"] == [2])
chk("ege0042_2009_rate_break_only_col2", d42[2009]["top_cols"] == [2])
chk("ege0042_1991_fires_break_col5", d42[1991]["top_cols"] == [5])
chk("ege0042_2025_break_cols_1_2_3", d42[2025]["top_cols"] == [1, 2, 3])
chk("ege0042_fires_dead_missing_1990_1993",
    all(d42[y]["fires_dead"] is None and d42[y]["fires_injured"] is None for y in (1990, 1991, 1992, 1993))
    and d42[1994]["fires_dead"] == 221 and d42[2025]["fires_dead"] == 127 and d42[2025]["fires_injured"] == 1034)

x42 = {
    "accidents_1990_2025_pct": round((d42[2025]["accidents_total"] - d42[1990]["accidents_total"]) / d42[1990]["accidents_total"] * 100, 2),
    "rate_1990_2025_pct": round((d42[2025]["rate_per_1000"] - d42[1990]["rate_per_1000"]) / d42[1990]["rate_per_1000"] * 100, 2),
    "fatal_1990_2025_pct": round((d42[2025]["fatal_work"] - d42[1990]["fatal_work"]) / d42[1990]["fatal_work"] * 100, 2),
    "accidents_1993_1994_pct": round((d42[1994]["accidents_total"] - d42[1993]["accidents_total"]) / d42[1993]["accidents_total"] * 100, 2),
    "rate_1993_1994_pct": round((d42[1994]["rate_per_1000"] - d42[1993]["rate_per_1000"]) / d42[1993]["rate_per_1000"] * 100, 2),
    "fatal_1993_1994_pct": round((d42[1994]["fatal_work"] - d42[1993]["fatal_work"]) / d42[1993]["fatal_work"] * 100, 2),
    "implied_denom_1993": int(round(d42[1993]["accidents_total"] / d42[1993]["rate_per_1000"] * 1000)),
    "implied_denom_1994": int(round(d42[1994]["accidents_total"] / d42[1994]["rate_per_1000"] * 1000)),
}
x42["implied_denom_1993_1994_pct"] = round((x42["implied_denom_1994"] - x42["implied_denom_1993"]) / x42["implied_denom_1993"] * 100, 2)
chk("x42_1990_2025_values", x42["accidents_1990_2025_pct"] == -76.06 and x42["rate_1990_2025_pct"] == -85.39 and x42["fatal_1990_2025_pct"] == -83.64, x42)
chk("x42_1993_1994_values", x42["accidents_1993_1994_pct"] == -28.95 and x42["rate_1993_1994_pct"] == -61.44 and x42["implied_denom_1993_1994_pct"] == 84.25, x42)
chk("x42_implied_denom_1993_1994", x42["implied_denom_1993"] == 1652092 and x42["implied_denom_1994"] == 3043983, x42)

# ============================================================
# 2. 解析 ege0043
# ============================================================
s43 = read_html_auto("hu_ege0043_en.html")
tb43 = re.findall(r"<table.*?</table>", s43, flags=re.S | re.I)[0]
rows43 = parse_rows(tb43)
years43 = [int(c["t"]) for c in rows43[0] if re.fullmatch(r"\d{4}", c["t"])]
chk("ege0043_years_2010_2025", years43 == list(range(2010, 2026)), years43)
blocks43 = {}
cur = None
for r in rows43[1:]:
    if not r:
        continue
    if len(r) == 1:
        cur = r[0]["t"].strip()
        blocks43[cur] = {"total": None, "industries": {}, "total_blue": [], "total_top": []}
        continue
    if cur is None:
        continue
    if r[0]["t"] == "Total":
        blocks43[cur]["total"] = [num_en(c["t"]) for c in r[1:1 + len(years43)]]
        blocks43[cur]["total_blue"] = [i for i, c in enumerate(r) if c["blue"]]
        blocks43[cur]["total_top"] = [i for i, c in enumerate(r) if c["top"]]
    elif re.fullmatch(r"[A-Z]", r[0]["t"]) and len(r) >= 2 + len(years43):
        blocks43[cur]["industries"][r[0]["t"]] = {
            "name": r[1]["t"],
            "vals": [num_en(c["t"]) for c in r[2:2 + len(years43)]],
        }

sec_keys = list(blocks43.keys())
chk("ege0043_three_blocks", len(sec_keys) == 3 and sec_keys[0] == "Number of accidents" and sec_keys[1] == "Of which: fatal accidents" and sec_keys[2].startswith("Accidents per ten thousand"), sec_keys)
acc43 = blocks43["Number of accidents"]["total"]
fat43 = blocks43["Of which: fatal accidents"]["total"]
rate43 = blocks43["Accidents per ten thousand employeesa"]["total"]
ind_acc43 = blocks43["Number of accidents"]["industries"]
ind_fat43 = blocks43["Of which: fatal accidents"]["industries"]
ind_rate43 = blocks43["Accidents per ten thousand employeesa"]["industries"]
codes = sorted(ind_acc43.keys())
chk("ege0043_19_industries_A_S", codes == list("ABCDEFGHIJKLMNOPQRS") and len(codes) == 19, codes)
chk("ege0043_all_blocks_19_industries",
    sorted(ind_fat43.keys()) == codes and sorted(ind_rate43.keys()) == codes)

# 长表
sector_long = []
block_spec = [
    ("accidents", "Number of accidents", "Number of accidents", ind_acc43),
    ("fatal", "Of which: fatal accidents", "Of which: fatal accidents", ind_fat43),
    ("rate_per_10000", "Accidents per ten thousand employeesa", "Accidents per ten thousand employees (LFS employee data)", ind_rate43),
]
for block_code, block_label, block_label_en, inds in block_spec:
    for i, y in enumerate(years43):
        sector_long.append({"block": block_code, "year": y, "sector_code": "TOTAL", "sector_name": "Total", "value": blocks43[block_label]["total"][i]})
        for c in codes:
            sector_long.append({"block": block_code, "year": y, "sector_code": c, "sector_name": inds[c]["name"], "value": inds[c]["vals"][i]})
m_sector = write_csv("annual_ege0043_sector_long.csv", ["block", "year", "sector_code", "sector_name", "value"], sector_long)
chk("ege0043_sector_long_rows", len(sector_long) == 3 * 16 * 20, len(sector_long))

chk("ege0043_2010_total_19989", acc43[0] == 19989 and fat43[0] == 96 and rate43[0] == 63.0, [acc43[0], fat43[0], rate43[0]])
chk("ege0043_2025_total_21235_70", acc43[-1] == 21235 and fat43[-1] == 70, [acc43[-1], fat43[-1]])
chk("ege0043_2025_blue_total_only_2025",
    all(v == 16 for v in [blocks43[k]["total_blue"] for k in sec_keys]) if False else
    blocks43["Number of accidents"]["total_blue"] == [16] and blocks43["Of which: fatal accidents"]["total_blue"] == [16] and blocks43["Accidents per ten thousand employeesa"]["total_blue"] == [16],
    {k: blocks43[k]["total_blue"] for k in sec_keys})
chk("ege0043_mining_B_2010_80_2016_5_2025_12",
    ind_acc43["B"]["vals"][0] == 80 and ind_acc43["B"]["vals"][6] == 5 and ind_acc43["B"]["vals"][-1] == 12, ind_acc43["B"]["vals"])
chk("ege0043_manufacturing_C_2010_6921_2019_9096_2025_7162",
    ind_acc43["C"]["vals"][0] == 6921 and ind_acc43["C"]["vals"][9] == 9096 and ind_acc43["C"]["vals"][-1] == 7162)
chk("ege0043_transport_H_2010_2475_2025_3240",
    ind_acc43["H"]["vals"][0] == 2475 and ind_acc43["H"]["vals"][-1] == 3240)

# 对账与闭合
recon_rows = []
closure_rows = []
cmp = {}
for i, y in enumerate(years43):
    a42 = d42[y]["accidents_total"]
    f42 = d42[y]["fatal_work"]
    a43 = acc43[i]
    f43 = fat43[i]
    diff = a42 - a43
    fdiff = f42 - f43
    rate42_100k = round(d42[y]["rate_per_1000"] * 100, 1)
    rate43_100k = round(rate43[i] * 10, 1)
    s_ind = sum((ind_acc43[c]["vals"][i] or 0) for c in codes)
    gap = s_ind - a43
    cmp[y] = {
        "ege0042_accidents": a42, "ege0043_accidents": a43, "diff_42_minus_43": diff,
        "diff_pct_of_43": round(diff / a43 * 100, 2),
        "ege0042_fatal": f42, "ege0043_fatal": f43, "fatal_diff": fdiff,
        "ege0042_rate_per_100k": rate42_100k, "ege0043_rate_per_100k": rate43_100k,
        "rate_diff_per_100k": round(rate42_100k - rate43_100k, 1),
        "closure_gap": gap,
    }
    recon_rows.append({
        "year": y,
        "ege0042_accidents": a42, "ege0043_accidents": a43,
        "diff_42_minus_43": diff, "diff_pct_of_43": round(diff / a43 * 100, 2),
        "ege0042_fatal": f42, "ege0043_fatal": f43, "fatal_diff_42_minus_43": fdiff,
        "ege0042_rate_per_100k": rate42_100k, "ege0043_rate_per_100k": rate43_100k,
        "rate_diff_per_100k": round(rate42_100k - rate43_100k, 1),
        "closure_gap": gap,
    })
    closure_rows.append({
        "year": y, "n_industries": len(codes), "sum_industries": s_ind,
        "total": a43, "gap_sum_minus_total": gap,
        "gap_pct_of_total": round(gap / a43 * 100, 3),
        "gap_flag": 1 if gap != 0 else 0,
    })
m_recon = write_csv("reconciliation_ege0042_ege0043.csv", list(recon_rows[0].keys()), recon_rows)
m_closure = write_csv("industry_closure_residuals.csv", list(closure_rows[0].keys()), closure_rows)

diffs_2010_2024 = [cmp[y]["diff_42_minus_43"] for y in range(2010, 2025)]
chk("recon_2010_2024_all_15_nonzero", all(d != 0 for d in diffs_2010_2024), diffs_2010_2024)
chk("recon_2025_equal_0", cmp[2025]["diff_42_minus_43"] == 0, cmp[2025])
chk("recon_diff_range_minmax",
    min(diffs_2010_2024) == -33 and diffs_2010_2024.index(-33) == 13
    and max(diffs_2010_2024) == 233 and diffs_2010_2024.index(233) == 5,
    {"min": min(diffs_2010_2024), "max": max(diffs_2010_2024)})
chk("recon_2023_minus33_only_negative",
    sum(1 for d in diffs_2010_2024 if d < 0) == 1 and cmp[2023]["diff_42_minus_43"] == -33)
fatal_diffs = {y: cmp[y]["fatal_diff"] for y in years43}
chk("recon_fatal_nonzero_years_9",
    [y for y in years43 if fatal_diffs[y] != 0] == [2012, 2013, 2016, 2017, 2019, 2021, 2022, 2023, 2024],
    {y: fatal_diffs[y] for y in years43 if fatal_diffs[y] != 0})
chk("recon_fatal_2013_plus21_2022_minus7", fatal_diffs[2013] == 21 and fatal_diffs[2022] == -7, fatal_diffs)
chk("recon_fatal_2025_equal", fatal_diffs[2025] == 0)
closure_gap_years = [y for y in years43 if cmp[y]["closure_gap"] != 0]
chk("closure_gap_years_7",
    closure_gap_years == [2011, 2014, 2015, 2017, 2019, 2023, 2024],
    {y: cmp[y]["closure_gap"] for y in closure_gap_years})
chk("closure_gap_min_2015_minus6", cmp[2015]["closure_gap"] == -6 and min(cmp[y]["closure_gap"] for y in years43) == -6)

# 分段变化
seg_defs = [(1993, 1994), (2008, 2009), (2009, 2010), (2013, 2019), (2019, 2020), (2020, 2021), (2024, 2025), (1990, 2025), (1994, 2025)]
seg_rows = []
seg = {}
for a, b in seg_defs:
    acc_pct = round((d42[b]["accidents_total"] - d42[a]["accidents_total"]) / d42[a]["accidents_total"] * 100, 2)
    rate_pct = round((d42[b]["rate_per_1000"] - d42[a]["rate_per_1000"]) / d42[a]["rate_per_1000"] * 100, 2)
    fat_pct = round((d42[b]["fatal_work"] - d42[a]["fatal_work"]) / d42[a]["fatal_work"] * 100, 2)
    den_a = d42[a]["accidents_total"] / d42[a]["rate_per_1000"] * 1000
    den_b = d42[b]["accidents_total"] / d42[b]["rate_per_1000"] * 1000
    den_pct = round((den_b - den_a) / den_a * 100, 2)
    seg[f"{a}_{b}"] = {"accidents_pct": acc_pct, "rate_pct": rate_pct, "fatal_pct": fat_pct, "implied_denom_pct": den_pct}
    seg_rows.append({
        "segment": f"{a}_{b}", "start_year": a, "end_year": b,
        "accidents_change_pct": acc_pct, "rate_change_pct": rate_pct,
        "fatal_change_pct": fat_pct, "implied_denominator_change_pct": den_pct,
    })
m_seg = write_csv("segment_change_panel.csv", list(seg_rows[0].keys()), seg_rows)
chk("seg_2008_2009", seg["2008_2009"]["accidents_pct"] == -16.76 and seg["2008_2009"]["rate_pct"] == -14.93 and seg["2008_2009"]["implied_denom_pct"] == -2.16, seg["2008_2009"])
chk("seg_2009_2010", seg["2009_2010"]["accidents_pct"] == 7.65 and seg["2009_2010"]["rate_pct"] == 8.77, seg["2009_2010"])
chk("seg_2013_2019", seg["2013_2019"]["accidents_pct"] == 38.56 and seg["2013_2019"]["rate_pct"] == 16.0, seg["2013_2019"])
chk("seg_2019_2020", seg["2019_2020"]["accidents_pct"] == -15.34 and seg["2019_2020"]["rate_pct"] == -13.79, seg["2019_2020"])
chk("seg_2020_2021", seg["2020_2021"]["accidents_pct"] == 6.01 and seg["2020_2021"]["rate_pct"] == 6.0, seg["2020_2021"])
chk("seg_2024_2025", seg["2024_2025"]["accidents_pct"] == 4.92 and seg["2024_2025"]["rate_pct"] == 6.12 and seg["2024_2025"]["fatal_pct"] == -6.67, seg["2024_2025"])

# ============================================================
# 3. 年鉴 3.4.28 对照
# ============================================================
s1_yb = json.load(open(os.path.join(STAGE1, "stage1_hu_yearbook.json"), encoding="utf-8"))
pdf_path = os.path.join(CACHE, "hu_statevk2025_3_4.pdf")
doc = pymupdf.open(pdf_path)
pg = doc[17].get_text()
idx = pg.find("3.4.28. Munkabalesetek")
chk("yearbook_table_found_page17", idx >= 0, idx)
seg_yb = pg[idx:]
j_forr = seg_yb.find("Forrás:")
if j_forr > 0:
    seg_yb = seg_yb[:j_forr + 120]


def nums_after(seg, label, start=0, n=6):
    j = seg.find(label, start)
    if j < 0:
        return None, -1
    tail = seg[j + len(label):]
    toks = re.findall(r"\d[\d ]*(?:,\d+)?", tail)
    vals = []
    for t in toks:
        t = t.strip().replace(" ", "")
        if not t:
            continue
        vals.append(float(t.replace(",", ".")) if "," in t else int(t))
        if len(vals) == n:
            break
    return vals, j


yb_acc, _ = nums_after(seg_yb, "Munkabaleset – Accidents at work")
yb_fat, j_fat = nums_after(seg_yb, "halálos munkabaleset – fatal accidents at work")
yb_rate, j_rate = nums_after(seg_yb, "Accidents at work per hundred thousand")
j_rate_end = seg_yb.find("employeesa)", j_rate)
yb_frate, _ = nums_after(seg_yb, "halálos munkabaleset", j_rate_end)
chk("yearbook_parse_matches_stage1",
    yb_acc == s1_yb["accidents_at_work"] and yb_fat == s1_yb["fatal_accidents_at_work"]
    and yb_rate == s1_yb["accidents_per_100k_employees"] and yb_frate == s1_yb["fatal_per_100k_employees"],
    {"acc": yb_acc, "fat": yb_fat, "rate": yb_rate, "frate": yb_frate})
chk("yearbook_2025_21252_65_518", yb_acc[-1] == 21252 and yb_fat[-1] == 65 and yb_rate[-1] == 518)
chk("yearbook_2010_593", yb_rate[1] == 593 and yb_acc[1] == 20123 and yb_fat[1] == 96)

yb_rows = []
for i, y in enumerate(s1_yb["years_header"]):
    y = int(y)
    e = d42[y]
    yb_rows.append({
        "year": y,
        "yearbook_accidents": yb_acc[i], "ege0042_accidents": e["accidents_total"],
        "diff_acc": yb_acc[i] - e["accidents_total"],
        "yearbook_fatal": yb_fat[i], "ege0042_fatal": e["fatal_work"],
        "diff_fatal": yb_fat[i] - e["fatal_work"],
        "yearbook_rate_per_100k": yb_rate[i], "ege0042_rate_per_100k": round(e["rate_per_1000"] * 100, 1),
        "diff_rate_per_100k": round(yb_rate[i] - e["rate_per_1000"] * 100, 1),
        "yearbook_fatal_rate_per_100k": yb_frate[i],
    })
m_yb = write_csv("yearbook_3_4_28_vs_ege0042.csv", list(yb_rows[0].keys()), yb_rows)
yb_cmp = {r["year"]: r for r in yb_rows}
chk("yb_2025_diff_acc_plus17_fatal_minus5_rate_minus2",
    yb_cmp[2025]["diff_acc"] == 17 and yb_cmp[2025]["diff_fatal"] == -5 and yb_cmp[2025]["diff_rate_per_100k"] == -2.0,
    yb_cmp[2025])
chk("yb_2010_diff_rate_minus27", yb_cmp[2010]["diff_rate_per_100k"] == -27.0, yb_cmp[2010])
chk("yb_equal_acc_fatal_2000_2010_2020_2023_2024",
    all(yb_cmp[y]["diff_acc"] == 0 and yb_cmp[y]["diff_fatal"] == 0 for y in (2000, 2010, 2020, 2023, 2024)))

meta = doc.metadata or {}
chk("yearbook_pdf_created_2026_08_12", str(meta.get("creationDate", "")).startswith("D:20260812"), meta.get("creationDate"))
chk("yearbook_pdf_modified_2026_09_04", str(meta.get("modDate", "")).startswith("D:20260904"), meta.get("modDate"))
doc.close()

# ============================================================
# 4. 方法学文本台账
# ============================================================
t42 = html_text("hu_ege0042.html")
t43 = html_text("hu_ege0043_en.html")
t43hu = html_text("hu_ege0043.html")
t_modsz = html_text("hu_ege_modsz.html")
t_meth = html_text("hu_ege_meth.html")
t_adac = html_text("hu_meta_ADAC.html")

METHOD_ITEMS = [
    ("M01", "hu_ege0042.html", "Lábjegyzet a/b", "A bejelentés éve alapján. 2025-től az Eurostat ESAW (European Statistics on Accidents at Work) szerint feldolgozott munkabaleseti adatok.",
     "Based on the year of report. From 2025, accidents at work processed according to Eurostat ESAW.", "ege0042 accident total and fatal columns: reporting-year basis, ESAW from 2025"),
    ("M02", "hu_ege0042.html", "Lábjegyzet c", "Adatok forrása: a 2016. évi CLV. törvény 30.§-a alapján végzett Halálozási lap című KSH-adatgyűjtés, és a 351/2013 (X.4.) 42.§-a által elrendelt Halottvizsgálati bizonyítvány című adatátvétel.",
     "Source of fatal home accident data: KSH mortality-sheet data collection under Section 30 of Act CLV of 2016 and death-certificate data transfer ordered by Section 42 of Government Decree 351/2013 (X.4.).", "fatal_home column source"),
    ("M03", "hu_ege0042.html", "Lábjegyzet d", "1990-ben anyagi kárt okozott tűzesetek, 1991-től az összes tűzeset.",
     "In 1990 fires causing material damage, from 1991 all fires.", "fires_total column break at 1991 (border-top on column 5)"),
    ("M04", "hu_ege0042.html", "Lábjegyzet e", "A Munkaerő-felmérés alkalmazotti adatai alapján. 1993-ig a teljes és nem teljes munkaidőben foglalkoztatott fizikai foglalkozásúak átlagos létszáma alapján. 2009-től a 2021. január 1-jén bevezetett módszertani változások szerint számolva.",
     "Based on employee data of the Labour Force Survey. Until 1993 based on the average number of full-time and part-time employed physical occupations. From 2009 calculated according to methodological changes introduced on 1 January 2021.", "rate denominator: until 1993 physical-worker average; from 2009 2021-01-01 LFS methodology"),
    ("M05", "hu_ege0043_en.html", "Footnotes *", "Data on accidents at work according to Eurostat ESAW (European Statistics on Accidents at Work). Organizations of NACE'08 842 are excluded.",
     "English original.", "ege0043 whole 2010-2025 series ESAW based and excludes NACE'08 842 organizations"),
    ("M06", "hu_ege0043_en.html", "Footnotes a", "Calculated by the employee data of Labour Force Survey.",
     "English original.", "ege0043 rate block denominator"),
    ("M07", "hu_ege_modsz.html", "Módszertani változás a 2025. tárgyévtől", "Módszertani változás a 2025. tárgyévtől: a munkabaleseti adatokat tartalmazó táblák az ESAW módszertana alapján számított előzetes adatokkal kerülnek publikálásra a tárgyévet követő évben. A végleges adatok a tárgyévet követő második évben jelennek meg. A nemzetgazdasági ágak szerinti tábla teljes idősora az ESAW módszertanán alapul. Ehhez igazodik a 2025. tárgyévtől a területi bontás szerinti, illetve a halálos otthoni balesetekkel és tűzesetekkel közös táblában szereplő munkabaleseti statisztika is.",
     "From reference year 2025 the accident tables publish provisional ESAW data in the year after the reference year, final data in the second year; the NACE sector table whole series builds on ESAW; from 2025 regional and combined tables align.", "methodology page HU: provisional and final release schedule"),
    ("M08", "hu_ege_meth.html", "Methodological change from reference year 2025", "Methodological change from reference year 2025: the tables on accidents at work are published as provisional data according to the ESAW methodology in the year following the reference year. The final data are released in the second year following the reference year. The complete time series of the table by NACE sectors are based on the ESAW methodology. From reference year 2025 statistics on accidents at work by regional breakdown as well as statistics on accidents at work included in the same table with fatal home accidents and fire cases align with this.",
     "English original.", "methodology page EN: same statement"),
    ("M09", "hu_meta_ADAC.html", "munkabaleseti statisztikát 1990", "A munkabaleseti statisztikát 1990 óta veszi át a KSH a területért felelős hatóságtól, 2010-től az Európai Munkabaleseti Statisztika (ESAW) módszertan szerint. 2001-től folyik az adatgyűjtés európai uniós harmonizációja, 2004-től küldjük meg a munkabaleseti adatokat az Eurostat részére. Az adatátadás az Európai Parlament és a Tanács 1338/2008/EK rendelete, illetve a Bizottság 349/2011/EU rendelete szerint 2013-tól kötelező.",
     "KSH has taken over accident statistics since 1990, since 2010 according to ESAW methodology; EU harmonisation from 2001, data sent to Eurostat from 2004, mandatory from 2013.", "meta ADAC: ESAW from 2010, conflicting with ege0042 footnote saying 2025"),
    ("M10", "hu_meta_ADAC.html", "Módszertani változás esetén", "Módszertani változás esetén visszamenőlegesen a már megjelent adatokat nem revideáljuk, az időbeli összehasonlíthatóság korlátait a felhasználók felé jelezzük az adatsorok vonallal történő elválasztásával, vagy módszertani megjegyzéssel.",
     "On methodological change, already published data are not revised retrospectively; comparability limits are signalled by line separation or methodological notes.", "meta ADAC: no retrospective revision rule"),
    ("M11", "hu_meta_0581.html", "TEÁOR'08", "TEÁOR'08 - Gazdasági tevékenységek egységes ágazati osztályozási rendszere, 2008-2009 - teljes hierarchia",
     "TEÁOR'08 classification page (HU statistical classification of economic activities).", "industry classification reference"),
]
# 年鉴脚注来自 PDF 文本
yb_foot_a = "Based on the employee data of Labour Force Survey, from 2010 calculated according to the methodological change introduced on 1 of January 2021."
yb_foot_star = "Cases resulting in more than three days of incapacity for work and fatalities."
pg_all = "".join(doc[i].get_text() for i in range(0)) if False else ""
# 重新打开 PDF 以抽取脚注全文并断言
doc2 = pymupdf.open(pdf_path)
pg18 = doc2[17].get_text()
doc2.close()
norm_pg18 = re.sub(r"\s+", " ", pg18)
chk("yearbook_footnote_a_text_present", yb_foot_a in norm_pg18 or "from 2010 calculated according to the methodological change" in norm_pg18, norm_pg18[:200])
chk("yearbook_footnote_star_present", "more than three days of incapacity for work and fatalities" in norm_pg18)
METHOD_ITEMS.append(("M12", "hu_statevk2025_3_4.pdf", "Table 3.4.28 footnote a", yb_foot_a, "English original.", "yearbook rate: LFS employee data, from 2010 per 2021-01-01 method change"))
METHOD_ITEMS.append(("M13", "hu_statevk2025_3_4.pdf", "Table 3.4.28 footnote *", yb_foot_star, "English original.", "case definition: more than 3 days incapacity and fatalities"))

method_rows = []
texts = {"hu_ege0042.html": t42, "hu_ege0043_en.html": t43, "hu_ege0043.html": t43hu,
         "hu_ege_modsz.html": t_modsz, "hu_ege_meth.html": t_meth, "hu_meta_ADAC.html": t_adac,
         "hu_meta_0581.html": html_text("hu_meta_0581.html")}
for mid, src, loc, orig, gloss, rel in METHOD_ITEMS:
    present = None
    if src in texts:
        present = orig in texts[src] or re.sub(r"\s+", " ", orig) in re.sub(r"\s+", " ", texts[src])
    elif src.endswith(".pdf"):
        present = re.sub(r"\s+", " ", orig) in norm_pg18
    chk("method_text_present_" + mid, present is None or present, {"source": src, "locator": loc})
    method_rows.append({
        "statement_id": mid, "source_file": src, "source_locator": loc,
        "original_text": orig, "english_gloss": gloss, "relevance": rel,
        "verified_present": "" if present is None else (1 if present else 0),
    })
m_method = write_csv("methodology_text_audit.csv", list(method_rows[0].keys()), method_rows)
# 直接断言关键文本段落存在
chk("method_M04_present", "1993-ig a teljes és nem teljes munkaidőben foglalkoztatott fizikai foglalkozásúak átlagos létszáma alapján." in t42)
chk("method_M04_2009_present", "2009-től a 2021. január 1-jén bevezetett módszertani változások szerint számolva." in t42)
chk("method_M09_present", "2010-től az Európai Munkabaleseti Statisztika (ESAW)" in t_adac)
chk("method_M10_present", "visszamenőlegesen a már megjelent adatokat nem revideáljuk" in t_adac)
chk("method_M07_present", "előzetes adatokkal kerülnek publikálásra a tárgyévet követő évben" in t_modsz)
chk("method_M08_present", "provisional data according to the ESAW methodology in the year following the reference year" in t_meth)

# 断点台账
dis_rows = [
    {"event_id": "EV01", "year": 1991, "affected_column": "fires_total", "column_index": 5,
     "break_marker": 1, "preliminary_flag": 0, "official_text_short": "1990 material-damage fires only, from 1991 all fires (footnote d)",
     "source_file": "hu_ege0042.html", "status": "break_marker_confirmed_by_source"},
    {"event_id": "EV02", "year": 1994, "affected_column": "rate_per_1000", "column_index": 2,
     "break_marker": 1, "preliminary_flag": 0, "official_text_short": "until 1993 physical-worker average, from 1994 LFS employee data (footnote e)",
     "source_file": "hu_ege0042.html", "status": "break_marker_confirmed_by_source"},
    {"event_id": "EV03", "year": 2009, "affected_column": "rate_per_1000", "column_index": 2,
     "break_marker": 1, "preliminary_flag": 0, "official_text_short": "from 2009 per 2021-01-01 methodology (ege0042 footnote e), from 2010 (yearbook footnote a), border before 2009",
     "source_file": "hu_ege0042.html;hu_statevk2025_3_4.pdf", "status": "official_texts_conflict_2009_vs_2010"},
    {"event_id": "EV04", "year": 2025, "affected_column": "accidents_total|rate_per_1000|fatal_work", "column_index": "1|2|3",
     "break_marker": 1, "preliminary_flag": 1, "official_text_short": "blue preliminary values, ESAW from 2025 (footnotes a and b), provisional in following year and final in second year (methodology)",
     "source_file": "hu_ege0042.html;hu_ege_modsz.html", "status": "preliminary_and_break_confirmed"},
    {"event_id": "EV05", "year": 2010, "affected_column": "ege0043_whole_series_2010_2025", "column_index": "all",
     "break_marker": 0, "preliminary_flag": 0, "official_text_short": "whole ege0043 series ESAW-based and excludes NACE'08 842 organizations (footnote *)",
     "source_file": "hu_ege0043_en.html", "status": "series_definition_note"},
    {"event_id": "EV06", "year": 2025, "affected_column": "ege0043_total_and_all_blocks", "column_index": "all",
     "break_marker": 0, "preliminary_flag": 1, "official_text_short": "blue number Preliminary datum for 2025 in all three blocks",
     "source_file": "hu_ege0043_en.html", "status": "preliminary_confirmed"},
]
m_disc = write_csv("discontinuity_panel.csv", list(dis_rows[0].keys()), dis_rows)

# ============================================================
# 5. Eurostat ESAW 外部对照
# ============================================================
def decode_jsonstat(j):
    ids = j["id"]
    sizes = j["size"]
    dims = j["dimension"]
    idx = {k: {v: kk for kk, v in dims[k]["category"]["index"].items()} for k in ids}
    out = {}
    status = j.get("status", {})
    for flat, val in j.get("value", {}).items():
        rem = int(flat)
        coords = []
        for s in reversed(sizes):
            coords.append(rem % s)
            rem //= s
        coords = list(reversed(coords))
        codes = tuple(idx[ids[i]][coords[i]] for i in range(len(ids)))
        out[codes] = (val, status.get(str(flat)))
    return out


n1 = decode_jsonstat(euro["hsw_n2_01"])
n2 = decode_jsonstat(euro["hsw_n2_02"])
n4 = decode_jsonstat(euro["hsw_n2_04"])
euro_rows = []
for y in range(2008, 2025):
    ys = str(y)
    val_n1, st_n1 = n1.get(("A", "NR", "TOTAL", "T", "HU", ys), (None, None))
    rate_n1, _ = n1.get(("A", "RT_INC", "TOTAL", "T", "HU", ys), (None, None))
    val_n2, st_n2 = n2.get(("A", "NR", "TOTAL", "HU", ys), (None, None))
    rate_n2, _ = n2.get(("A", "RT_INC", "TOTAL", "HU", ys), (None, None))
    val_n4, st_n4 = n4.get(("A", "TOTAL", "TOTAL", "NR", "HU", ys), (None, None))
    val_dge4, _ = n4.get(("A", "TOTAL", "D_GE4", "NR", "HU", ys), (None, None))
    val_fat, _ = n4.get(("A", "TOTAL", "FAT", "NR", "HU", ys), (None, None))
    # 内部一致性：n1 NR == n4 D_GE4；n4 TOTAL == D_GE4 + FAT
    chk(f"euro_internal_consistency_{y}",
        val_n1 == val_dge4 and val_n4 == (val_dge4 + val_fat),
        {"n1": val_n1, "dge4": val_dge4, "fat": val_fat, "total": val_n4})
    if y >= 2010:
        i = years43.index(y)
        e43a = acc43[i]
        e43f = fat43[i]
        diff = e43a - val_n4
        if diff == 0:
            match = "exact_match_eurostat_total"
        elif e43a == val_n1:
            match = "equals_eurostat_nonfatal_only"
        else:
            match = "mismatch"
        pct = round(diff / val_n4 * 100, 2)
        euro_rows.append({
            "year": y,
            "eurostat_nonfatal_n1": val_n1,
            "eurostat_fatal_n2": val_n2,
            "eurostat_total_n4": val_n4,
            "eurostat_nonfatal_rate_rtinc_per_100k": rate_n1,
            "eurostat_fatal_rate_rtinc_per_100k": rate_n2,
            "ege0043_accidents": e43a,
            "ege0043_fatal": e43f,
            "diff_ege0043_minus_eurostat_total": diff,
            "pct_diff": pct,
            "fatal_diff_ege0043_minus_eurostat": e43f - val_n2,
            "match_class": match,
            "status_flag_eurostat": st_n1 or "",
        })
    # 2008-2009 ege0043 不存在
m_euro = write_csv("external_eurostat_esaw_panel.csv", list(euro_rows[0].keys()), euro_rows)
euro_cmp = {r["year"]: r for r in euro_rows}
match_years = [r["year"] for r in euro_rows if r["match_class"] == "exact_match_eurostat_total"]
nonfatal_only_years = [r["year"] for r in euro_rows if r["match_class"] == "equals_eurostat_nonfatal_only"]
mismatch_years = [r["year"] for r in euro_rows if r["match_class"] == "mismatch"]
chk("euro_match_years_5", match_years == [2011, 2014, 2015, 2018, 2019], match_years)
chk("euro_nonfatal_only_2010", nonfatal_only_years == [2010], nonfatal_only_years)
chk("euro_mismatch_years_9", mismatch_years == [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024], mismatch_years)
chk("euro_mismatch_min_max",
    min(euro_cmp[y]["diff_ege0043_minus_eurostat_total"] for y in mismatch_years) == -6044
    and max(euro_cmp[y]["diff_ege0043_minus_eurostat_total"] for y in mismatch_years) == -1718,
    {y: euro_cmp[y]["diff_ege0043_minus_eurostat_total"] for y in mismatch_years})
chk("euro_mismatch_max_pct_2024_minus23", euro_cmp[2024]["pct_diff"] == -23.01, euro_cmp[2024]["pct_diff"])
chk("euro_fatal_match_14_of_15",
    [y for y in range(2010, 2025) if euro_cmp[y]["fatal_diff_ege0043_minus_eurostat"] != 0] == [2022],
    {y: euro_cmp[y]["fatal_diff_ege0043_minus_eurostat"] for y in range(2010, 2025)})
chk("euro_2022_fatal_75_vs_70", euro_cmp[2022]["ege0043_fatal"] == 75 and euro_cmp[2022]["eurostat_fatal_n2"] == 70)
# 不匹配年份行业层面普遍性：算 19 行业差值中位数比例
ind_pattern = {}
for y in range(2010, 2025):
    i = years43.index(y)
    pcts = []
    for c in codes:
        v = ind_acc43[c]["vals"][i] or 0
        vn = n1.get(("A", "NR", c, "T", "HU", str(y)), (None, None))[0]
        if vn:
            pcts.append((v - vn) / vn * 100)
    ind_pattern[y] = {"n_industries_with_both": len(pcts),
                      "median_pct_diff_vs_eurostat_nonfatal": round(sorted(pcts)[len(pcts) // 2], 2) if pcts else None,
                      "min_pct": round(min(pcts), 2) if pcts else None,
                      "max_pct": round(max(pcts), 2) if pcts else None}
chk("euro_mismatch_all19_shift_2012_median_neg16", abs(ind_pattern[2012]["median_pct_diff_vs_eurostat_nonfatal"] + 16.35) < 1.0, ind_pattern[2012])
chk("euro_match_2019_median_near0", abs(ind_pattern[2019]["median_pct_diff_vs_eurostat_nonfatal"]) < 0.5, ind_pattern[2019])

# ============================================================
# 6. 稳健性面板（对数线性趋势）
# ============================================================
def loglin(years, vals):
    ys = [math.log(v) for v in vals]
    n = len(ys)
    mx = sum(years) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in years)
    sxy = sum((x - mx) * (y - my) for x, y in zip(years, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    yhat = [intercept + slope * x for x in years]
    sse = sum((y - yh) ** 2 for y, yh in zip(ys, yhat))
    sst = sum((y - my) ** 2 for y in ys)
    r2 = 1 - sse / sst if sst > 0 else None
    return {"n": n, "slope_pct_per_year": round((math.exp(slope) - 1) * 100, 3), "r2": round(r2, 4) if r2 is not None else None}


rob_rows = []


def add_rob(name, kind, years, vals, extra=None):
    st = loglin(list(years), list(vals))
    row = {"scenario": name, "kind": kind, "start_year": years[0], "end_year": years[-1],
           "n_years": st["n"], "loglin_slope_pct_per_year": st["slope_pct_per_year"],
           "loglin_r2": st["r2"], "note": extra or ""}
    rob_rows.append(row)
    return row


add_rob("R01_ege0042_accidents_1990_2025", "trend", list(range(1990, 2026)), [d42[y]["accidents_total"] for y in range(1990, 2026)])
add_rob("R02_ege0042_accidents_1994_2025", "trend", list(range(1994, 2026)), [d42[y]["accidents_total"] for y in range(1994, 2026)], "post 1994 denominator break")
add_rob("R03_ege0042_rate_1994_2025", "trend", list(range(1994, 2026)), [d42[y]["rate_per_1000"] for y in range(1994, 2026)])
add_rob("R04_ege0042_rate_2009_2025", "trend", list(range(2009, 2026)), [d42[y]["rate_per_1000"] for y in range(2009, 2026)], "post 2009 rate break")
add_rob("R05_ege0042_fatal_1990_2025", "trend", list(range(1990, 2026)), [d42[y]["fatal_work"] for y in range(1990, 2026)])
add_rob("R06_ege0042_accidents_2010_2024_excl_2020_2021", "trend",
        [y for y in range(2010, 2025) if y not in (2020, 2021)],
        [d42[y]["accidents_total"] for y in range(2010, 2025) if y not in (2020, 2021)], "exclude pandemic years")
add_rob("R07_ege0043_accidents_2010_2024", "trend", list(range(2010, 2025)), [d42[y]["accidents_total"] for y in range(2010, 2025)], "partial 2010-2024 on ege0042 (reference)")
add_rob("R08_ege0043_accidents_2010_2024", "trend", list(range(2010, 2025)), [acc43[years43.index(y)] for y in range(2010, 2025)], "ege0043 series")
add_rob("R09_eurostat_total_2010_2024", "trend", list(range(2010, 2025)), [euro_cmp[y]["eurostat_total_n4"] for y in range(2010, 2025)], "Eurostat ESAW HU total")
add_rob("R10_ege0043_accidents_2010_2025", "trend", list(range(2010, 2026)), acc43, "include preliminary 2025")
add_rob("R11_ege0042_fatal_1994_2025", "trend", list(range(1994, 2026)), [d42[y]["fatal_work"] for y in range(1994, 2026)])
add_rob("R12_eurostat_total_2010_2024_excl_2020_2021", "trend",
        [y for y in range(2010, 2025) if y not in (2020, 2021)],
        [euro_cmp[y]["eurostat_total_n4"] for y in range(2010, 2025) if y not in (2020, 2021)], "external series exclude pandemic years")

# 情景级变化
sens = {
    "ege0042_accidents_2024_to_2025_stadat": round((d42[2025]["accidents_total"] - d42[2024]["accidents_total"]) / d42[2024]["accidents_total"] * 100, 2),
    "ege0042_accidents_2024_to_2025_yearbook_2025": round((yb_acc[-1] - d42[2024]["accidents_total"]) / d42[2024]["accidents_total"] * 100, 2),
    "ege0042_fatal_2024_to_2025_stadat": round((d42[2025]["fatal_work"] - d42[2024]["fatal_work"]) / d42[2024]["fatal_work"] * 100, 2),
    "ege0042_fatal_2024_to_2025_yearbook_2025": round((yb_fat[-1] - d42[2024]["fatal_work"]) / d42[2024]["fatal_work"] * 100, 2),
    "ege0042_accidents_2010_to_2019_pct": round((d42[2019]["accidents_total"] - d42[2010]["accidents_total"]) / d42[2010]["accidents_total"] * 100, 2),
    "ege0042_accidents_2019_to_2024_pct": round((d42[2024]["accidents_total"] - d42[2019]["accidents_total"]) / d42[2019]["accidents_total"] * 100, 2),
    "ege0043_accidents_2010_to_2025_pct": round((acc43[-1] - acc43[0]) / acc43[0] * 100, 2),
    "ege0043_fatal_2010_to_2025_pct": round((fat43[-1] - fat43[0]) / fat43[0] * 100, 2),
    "eurostat_total_2010_to_2024_pct": round((euro_cmp[2024]["eurostat_total_n4"] - euro_cmp[2010]["eurostat_total_n4"]) / euro_cmp[2010]["eurostat_total_n4"] * 100, 2),
    "eurostat_nonfatal_2010_to_2024_pct": round((euro_cmp[2024]["eurostat_nonfatal_n1"] - euro_cmp[2010]["eurostat_nonfatal_n1"]) / euro_cmp[2010]["eurostat_nonfatal_n1"] * 100, 2),
}
add_rob("R13_sensitivity_2025_yearbook_replace", "sensitivity", [2024, 2025],
        [d42[2024]["accidents_total"], yb_acc[-1]], "2024 ege0042, 2025 yearbook 21252")
for k, v in sens.items():
    rob_rows.append({"scenario": k, "kind": "scenario_value", "start_year": "", "end_year": "",
                     "n_years": "", "loglin_slope_pct_per_year": "", "loglin_r2": "", "note": v})
m_rob = write_csv("robustness_panel.csv", list(rob_rows[0].keys()), rob_rows)
chk("sens_2025_yearbook_acc_plus17_change", sens["ege0042_accidents_2024_to_2025_stadat"] == 4.92 and sens["ege0042_accidents_2024_to_2025_yearbook_2025"] == 5.0, sens)
chk("sens_fatal_yearbook_change", sens["ege0042_fatal_2024_to_2025_stadat"] == -6.67 and sens["ege0042_fatal_2024_to_2025_yearbook_2025"] == -13.33, sens)
chk("sens_2010_2019_pct", sens["ege0042_accidents_2010_to_2019_pct"] == 19.54 and sens["ege0042_accidents_2019_to_2024_pct"] == -15.86, sens)

rob_map = {r["scenario"]: r for r in rob_rows}
chk("rob_R01_slope_negative", rob_map["R01_ege0042_accidents_1990_2025"]["loglin_slope_pct_per_year"] < 0)
chk("rob_R08_ege0043_slope", rob_map["R08_ege0043_accidents_2010_2024"]["n_years"] == 15)

# ============================================================
# 7. 条件核实结论（阶段 2 三项条件）
# ============================================================
conditions = {
    "C1_methodology_text": {
        "question": "KSH 方法学原文核验：1994 年分母口径、2009 与 2010 年 LFS 方法变化起算年、2021-01-01 修订",
        "status": "partially_verified_official_contradiction_unresolved",
        "evidence": [
            "ege0042 footnote e: until 1993 average full-time and part-time physical occupations, from 2009 per methodology changes introduced 1 January 2021.",
            "ege0042 table border-top on rate column before 1994 and before 2009.",
            "Yearbook 3.4.28 footnote a: from 2010 calculated according to methodological change introduced 1 January 2021.",
            "Meta ADAC: KSH took over accident statistics in 1990, from 2010 according to ESAW methodology; no retrospective revision of already published data.",
            "Methodology page: from reference year 2025 provisional ESAW data in following year, final in second year; NACE sector table whole series on ESAW.",
        ],
        "conclusion": "1994 denominator switch is documented in ege0042 footnote e (physical-worker average until 1993 then LFS employee data), reconciling the +84.25% implied denominator jump. The 2009 vs 2010 start-year conflict remains in the official texts: ege0042 footnote e says 2009, the border is before 2009, yearbook footnote a says 2010, meta ADAC ESAW start is 2010. No official revision note resolving the conflict was found in the 8 frozen sources.",
        "unresolved": "No separate KSH LFS methodological change document located in the frozen sources; conflict left documented, not resolved by inference.",
    },
    "C2_difference_mechanism": {
        "question": "差异机制核验：ege0043 排除 TEÁOR'08 842 与 ege0042 的 15 年差异、2023 年 −33 变号、2013 年致死差 +21",
        "status": "partially_verified_new_external_discrepancy_found",
        "evidence": [
            "ege0043 footnote *: ESAW based, organizations of NACE'08 842 are excluded; whole 2010-2025 series.",
            "ege0043 industry block sums match its Total in 9 of 16 years, gaps in 7 years (2011 -1, 2014 -2, 2015 -6, 2017 -4, 2019 -2, 2023 -2, 2024 -1); fatal block closes in all years.",
            "ege0042 vs ege0043 total differ in all 15 years 2010-2024 (+35 to +233), unique negative 2023 -33, equal in 2025 at 21235.",
            "Fatal ege0042 vs ege0043 differ in 9 of 16 years (-7 to +21; 2013 +21, 2022 -7), equal in 2025 at 70.",
            "New external check: Eurostat ESAW hsw_n2_01 non-fatal + hsw_n2_02 fatal + hsw_n2_04 total for Hungary (updated 2026-10-21 / 2026-09-25) match ege0043 total exactly in 5 years (2011, 2014, 2015, 2018, 2019), equal non-fatal only in 2010 (diff -96), and differ in 9 years (2012, 2013, 2016, 2017, 2020-2024) by -1,718 to -6,044 (-9.06% to -23.01%). Fatal matches Eurostat in 14 of 15 years, 2022 ege0043 75 vs Eurostat 70.",
            "In the 9 mismatch years the industry-level differences are spread across all 19 sectors (2012 median vs Eurostat non-fatal about -16%, 2019 median near 0), so the NACE 842 exclusion in ege0043 cannot explain the multi-thousand gaps.",
        ],
        "conclusion": "The NACE 842 exclusion does not explain the ege0042 vs ege0043 gaps because the gaps are thousands of cases across all sectors and sign-flip in 2023. The external Eurostat ESAW comparison shows ege0043 equals the delivered ESAW series in 5 years and diverges sharply in 9 years, indicating a dataset-vintage or definition difference between KSH STADAT and the Eurostat Hungary delivery. The exact mechanism for the 9 mismatch years and the 2023 +-33 sign flip is not documented in the frozen official texts.",
        "unresolved": "KSH revision log or correspondence explaining year-specific gaps not available in frozen sources; Eurostat dataset notes not fetched. Recorded as a documented discrepancy requiring cautious interpretation, not attributed to a single cause.",
    },
    "C3_2025_three_numbers": {
        "question": "2025 年三套数字关系：STADAT 21235/70/520 vs 年鉴 21252/65/518 与初步数据地位",
        "status": "partially_verified_vintage_dates_recorded_official_explanation_absent",
        "evidence": [
            "STADAT ege0042 and ege0043 both last updated 10 November 2026, 2025 values marked blue preliminary: 21235 accidents, 70 fatal, 5.2 per 1000 (520 per 100k).",
            "Yearbook 2025 table 3.4.28 gives 21252 accidents, 65 fatal, 518 per 100k.",
            "Yearbook PDF metadata creationDate D:20260812, modDate D:20260904, earlier than the STADAT update date 2026-11-10.",
            "Methodology page: from reference year 2025 provisional data published in year following reference year, final data in second year.",
            "Meta ADAC: no retrospective revision; comparability limits signalled by line or methodological note.",
        ],
        "conclusion": "The yearbook value 21,252 vs STADAT 21,235 (+17, +0.08%) and fatal 65 vs 70 (-5, -7.14%) are consistent with the yearbook being compiled from an earlier data vintage (PDF Aug-Sep 2026) before the 10 November 2026 STADAT update. No official text explicitly states the reason for the revision; recorded as a vintage difference supported by dates, not as a confirmed causal mechanism.",
        "unresolved": "No KSH revision note for the 17-case and 5-fatal difference found in frozen sources.",
    },
}

# ============================================================
# 8. 汇总 results_stage2.json
# ============================================================
results = {
    "meta": {
        "stage": "round-027 Hungary stage 2",
        "generated_at": now,
        "stage2_dir": STAGE2,
        "frozen_sources": {
            "ksh": {m["name"]: m["sha256"] for m in manifest["ksh_files"]},
            "eurostat": {m["name"]: m["sha256"] for m in manifest["eurostat_files"]},
        },
    },
    "headline": {
        "ege0042_1990": {"accidents": d42[1990]["accidents_total"], "rate_per_1000": d42[1990]["rate_per_1000"], "fatal": d42[1990]["fatal_work"]},
        "ege0042_1993": {"accidents": d42[1993]["accidents_total"], "rate_per_1000": d42[1993]["rate_per_1000"], "fatal": d42[1993]["fatal_work"]},
        "ege0042_1994": {"accidents": d42[1994]["accidents_total"], "rate_per_1000": d42[1994]["rate_per_1000"], "fatal": d42[1994]["fatal_work"]},
        "ege0042_2009": {"accidents": d42[2009]["accidents_total"], "rate_per_1000": d42[2009]["rate_per_1000"], "fatal": d42[2009]["fatal_work"]},
        "ege0042_2010": {"accidents": d42[2010]["accidents_total"], "rate_per_1000": d42[2010]["rate_per_1000"], "fatal": d42[2010]["fatal_work"]},
        "ege0042_2012": {"accidents": d42[2012]["accidents_total"], "rate_per_1000": d42[2012]["rate_per_1000"], "fatal": d42[2012]["fatal_work"]},
        "ege0042_2019": {"accidents": d42[2019]["accidents_total"], "rate_per_1000": d42[2019]["rate_per_1000"], "fatal": d42[2019]["fatal_work"]},
        "ege0042_2024": {"accidents": d42[2024]["accidents_total"], "rate_per_1000": d42[2024]["rate_per_1000"], "fatal": d42[2024]["fatal_work"]},
        "ege0042_2025": {"accidents": d42[2025]["accidents_total"], "rate_per_1000": d42[2025]["rate_per_1000"], "fatal": d42[2025]["fatal_work"], "preliminary": True},
        "ege0042_1990_2025_changes": x42,
        "yearbook_3_4_28": {"years": [int(x) for x in s1_yb["years_header"]], "accidents": yb_acc, "fatal": yb_fat,
                            "rate_per_100k": yb_rate, "fatal_rate_per_100k": yb_frate,
                            "pdf_creation": meta.get("creationDate"), "pdf_mod": meta.get("modDate")},
        "stadat_last_updated": "2026-11-10",
        "yearbook_vs_stadat_2025": {"accidents_stadat": 21235, "accidents_yearbook": 21252, "diff": 17,
                                     "fatal_stadat": 70, "fatal_yearbook": 65, "fatal_diff": -5,
                                     "rate_stadat_per_100k": 520, "rate_yearbook_per_100k": 518, "rate_diff": -2},
    },
    "ege0042_discontinuities": {
        "break_rows": [d["year"] for d in data42 if d["top_cols"]],
        "break_cols_by_year": {str(d["year"]): d["top_cols"] for d in data42 if d["top_cols"]},
        "blue_years": [d["year"] for d in data42 if d["blue_cols"]],
        "preliminary_2025_cols": d42[2025]["blue_cols"],
        "rate_break_years": [1994, 2009, 2025],
        "fires_break_year": 1991,
        "implied_denominator_1993": x42["implied_denom_1993"],
        "implied_denominator_1994": x42["implied_denom_1994"],
        "implied_denominator_change_pct": x42["implied_denom_1993_1994_pct"],
    },
    "ege0043_panel": {
        "years": years43,
        "n_industries": 19,
        "n_rows_long": len(sector_long),
        "totals_accidents": acc43, "totals_fatal": fat43, "totals_rate_per_10000": rate43,
        "industry_closure": {str(y): cmp[y]["closure_gap"] for y in years43},
        "closure_gap_years": closure_gap_years,
        "closure_gap_min": -6,
    },
    "reconciliation": {
        "by_year": {str(y): cmp[y] for y in years43},
        "diff_2010_2024_min": -33, "diff_2010_2024_max": 233,
        "diff_2010_2024_min_year": 2023, "diff_2010_2024_max_year": 2015,
        "fatal_nonzero_years": [y for y in years43 if fatal_diffs[y] != 0],
        "fatal_2013_plus21": fatal_diffs[2013], "fatal_2022_minus7": fatal_diffs[2022],
        "equal_2025": True,
    },
    "segments": seg,
    "external_eurostat": {
        "datasets": [{"dataset": m["dataset"], "updated": m["updated"], "label": m["api_label"], "sha256": m["sha256"]} for m in manifest["eurostat_files"]],
        "panel_by_year": {str(r["year"]): r for r in euro_rows},
        "match_years_total": match_years,
        "nonfatal_only_year": nonfatal_only_years,
        "mismatch_years": mismatch_years,
        "fatal_mismatch_years": [2022],
        "industry_median_pct_diff_by_year": ind_pattern,
    },
    "robustness": {
        "scenarios": {r["scenario"]: r for r in rob_rows},
        "sensitivity_values": sens,
    },
    "conditions": conditions,
    "panels": {"annual_ege0042_1990_2025": m_annual42, "annual_ege0043_sector_long": m_sector,
               "reconciliation_ege0042_ege0043": m_recon, "industry_closure_residuals": m_closure,
               "yearbook_3_4_28_vs_ege0042": m_yb, "methodology_text_audit": m_method,
               "discontinuity_panel": m_disc, "external_eurostat_esaw_panel": m_euro,
               "robustness_panel": m_rob, "segment_change_panel": m_seg},
    "assertions": {"n": len(CHECKS), "failed": sum(1 for c in CHECKS if not c["ok"]),
                   "failed_names": [c["name"] for c in CHECKS if not c["ok"]],
                   "all_pass": all(c["ok"] for c in CHECKS)},
    "checks": CHECKS,
}
results_path = os.path.join(STAGE2, "results_stage2.json")
with open(results_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

build_meta = {
    "generated_at": now,
    "build_script": os.path.basename(__file__),
    "build_script_sha256": sha256_file(os.path.abspath(__file__)),
    "results_sha256": sha256_file(results_path),
    "results_bytes": os.path.getsize(results_path),
    "manifest_sha256": sha256_file(os.path.join(STAGE2, "stage2_hu_cache_manifest.json")),
    "panels": results["panels"],
    "assertions": results["assertions"],
}
with open(os.path.join(STAGE2, "build_meta.json"), "w", encoding="utf-8") as f:
    json.dump(build_meta, f, ensure_ascii=False, indent=2)

print("assertions:", len(CHECKS), "failed:", results["assertions"]["failed"])
print("panels:")
for k, v in results["panels"].items():
    print("  ", k, v["rows"], "rows", v["bytes"], "bytes")
print("conditions statuses:", {k: v["status"] for k, v in conditions.items()})
print("euro match:", match_years, "nonfatal_only:", nonfatal_only_years, "mismatch:", mismatch_years)
print("robustness R01:", rob_map["R01_ege0042_accidents_1990_2025"])
print("results bytes:", os.path.getsize(results_path))
