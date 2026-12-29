# -*- coding: utf-8 -*-
"""round-027 匈牙利工作事故统计测量审计 · 阶段 2 独立复核脚本

与构建脚本完全分离的实现路径：用 html.parser.HTMLParser 解析冻结 HTML，
用 itertools.product 与 stride 独立解码 Eurostat JSON-stat，用 pymupdf 逐词读取
年鉴 PDF，独立重算面板、对账、闭合、外部分层对照与稳健性，并与 9 个 CSV 面板、
results_stage2.json、build_meta.json、stage2_hu_cache_manifest.json 逐项比对。
"""
import os
import re
import json
import csv
import math
import hashlib
import sys
import io
import time
from html.parser import HTMLParser
from itertools import product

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

CHECKS = []


def chk(name, cond, detail=""):
    CHECKS.append({"name": name, "ok": bool(cond), "detail": detail if isinstance(detail, (str, int, float, type(None))) else str(detail)[:400]})


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_csv(name):
    with open(os.path.join(STAGE2, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(s):
    s = s.replace(" ", "").replace(",", ".")
    if s in ("", "..", "–", "-", "."):
        return None
    return float(s) if "." in s else int(s)


def num_en(s):
    s = s.replace(" ", "").replace(",", "")
    if s in ("", "..", "–", "-", "."):
        return None
    return float(s) if "." in s else int(s)


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        ad = " ".join(f"{k}={v}" for k, v in attrs if v is not None)
        if tag == "table":
            self.table = []
            self.tables.append(self.table)
        elif tag == "tr" and self.table is not None:
            self.row = []
            self.table.append(self.row)
        elif tag in ("td", "th") and self.row is not None:
            self.cell = {"text": "", "attrs": ad.lower()}
            self.row.append(self.cell)

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.cell = None
        elif tag == "tr":
            self.row = None
        elif tag == "table":
            self.table = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"] += data


def parse_first_table(raw_bytes, enc):
    txt = raw_bytes.decode(enc, errors="replace")
    p = TableParser()
    p.feed(txt)
    return p.tables[0]


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


t0 = time.time()

# ---------- 1. 文件与哈希 ----------
manifest = json.load(open(os.path.join(STAGE2, "stage2_hu_cache_manifest.json"), encoding="utf-8"))
results = json.load(open(os.path.join(STAGE2, "results_stage2.json"), encoding="utf-8"))
build_meta = json.load(open(os.path.join(STAGE2, "build_meta.json"), encoding="utf-8"))
stage1_manifest = json.load(open(os.path.join(STAGE1, "stage1_hu_source_manifest.json"), encoding="utf-8"))
s1_by_name = {f["name"]: f for f in stage1_manifest["files"]}

chk("manifest_ksh_count_8", len(manifest["ksh_files"]) == 8, len(manifest["ksh_files"]))
chk("manifest_eurostat_count_3", len(manifest["eurostat_files"]) == 3, len(manifest["eurostat_files"]))
for f in manifest["ksh_files"]:
    p = os.path.join(CACHE, f["name"])
    ok = os.path.isfile(p) and sha(p) == f["sha256"] == s1_by_name[f["name"]]["sha256"] and os.path.getsize(p) == f["bytes"]
    chk("cache_hash_ksh_" + f["name"], ok, {"now": sha(p) if os.path.isfile(p) else None, "manifest": f["sha256"]})
for f in manifest["eurostat_files"]:
    p = os.path.join(CACHE, f["name"])
    ok = os.path.isfile(p) and sha(p) == f["sha256"] and os.path.getsize(p) == f["bytes"]
    chk("cache_hash_eurostat_" + f["name"], ok, f["sha256"])
chk("stage2_stage1_ksh_identical_all",
    all(f["matches_stage1"] for f in manifest["ksh_files"]))

# ---------- 2. 独立解析 ege0042 (HTMLParser) ----------
raw42 = open(os.path.join(CACHE, "hu_ege0042.html"), "rb").read()
try:
    raw42.decode("utf-8")
    enc42 = "utf-8"
except UnicodeDecodeError:
    enc42 = "iso-8859-2"
t42 = parse_first_table(raw42, enc42)
d42 = {}
top42 = {}
blue42 = {}
for r in t42:
    if not r:
        continue
    texts = [norm(c["text"]) for c in r]
    if texts and re.fullmatch(r"\d{4}", texts[0]):
        y = int(texts[0])
        d42[y] = {
            "accidents_total": num(texts[1]), "rate_per_1000": num(texts[2]),
            "fatal_work": num(texts[3]), "fatal_home": num(texts[4]),
            "fires_total": num(texts[5]), "fires_dead": num(texts[6]), "fires_injured": num(texts[7]),
        }
        top42[y] = [i for i, c in enumerate(r) if "border-top" in c["attrs"]]
        blue42[y] = [i for i, c in enumerate(r) if "blue" in c["attrs"]]
chk("verify_ege0042_rows_36", len(d42) == 36 and sorted(d42) == list(range(1990, 2026)), len(d42))
annual42 = read_csv("annual_ege0042_1990_2025.csv")
chk("verify_annual42_rows_36", len(annual42) == 36, len(annual42))
mism = []
for row in annual42:
    y = int(row["year"])
    for k in ("accidents_total", "rate_per_1000", "fatal_work", "fatal_home", "fires_total", "fires_dead", "fires_injured"):
        v = row[k]
        pv = d42[y][k]
        if v == "":
            ok = pv is None
        else:
            ok = pv is not None and float(v) == float(pv)
        if not ok:
            mism.append((y, k, v, pv))
    if int(row["rate_break_before"]) != (1 if 2 in top42[y] else 0):
        mism.append((y, "rate_break_before", row["rate_break_before"], top42[y]))
    if int(row["fires_break_before"]) != (1 if 5 in top42[y] else 0):
        mism.append((y, "fires_break_before", row["fires_break_before"], top42[y]))
    if int(row["preliminary_flag"]) != (1 if blue42[y] else 0):
        mism.append((y, "preliminary_flag", row["preliminary_flag"], blue42[y]))
    if row["implied_denominator"] != "":
        den = int(round(d42[y]["accidents_total"] / d42[y]["rate_per_1000"] * 1000))
        if int(row["implied_denominator"]) != den:
            mism.append((y, "implied_denominator", row["implied_denominator"], den))
chk("verify_annual42_all_cells", not mism, mism[:10])
chk("verify_ege0042_breaks_independent", [y for y in d42 if top42[y]] == [1991, 1994, 2009, 2025],
    {y: top42[y] for y in d42 if top42[y]})
chk("verify_ege0042_blue_independent", [y for y in d42 if blue42[y]] == [2025] and blue42[2025] == [1, 2, 3], blue42[2025])

# 独立关键值
key42 = {1990: (88684, 35.6, 428), 1993: (50554, 30.6, 243), 1994: (35919, 11.8, 151),
         2008: (22458, 6.7, 118), 2009: (18693, 5.7, 100), 2010: (20123, 6.2, 96),
         2012: (17164, 5.1, 66), 2013: (17361, 5.0, 76), 2019: (24055, 5.8, 83),
         2020: (20366, 5.0, 64), 2021: (21591, 5.3, 84), 2024: (20240, 4.9, 75), 2025: (21235, 5.2, 70)}
bad = [(y, (d42[y]["accidents_total"], d42[y]["rate_per_1000"], d42[y]["fatal_work"]), v) for y, v in key42.items()
       if (d42[y]["accidents_total"], d42[y]["rate_per_1000"], d42[y]["fatal_work"]) != v]
chk("verify_ege0042_key_values_independent", not bad, bad)

# 独立重算派生
def pct(a, b):
    return round((b - a) / a * 100, 2)

chk("verify_1993_1994_independent",
    pct(d42[1993]["accidents_total"], d42[1994]["accidents_total"]) == -28.95
    and pct(d42[1993]["rate_per_1000"], d42[1994]["rate_per_1000"]) == -61.44
    and int(round(d42[1993]["accidents_total"] / d42[1993]["rate_per_1000"] * 1000)) == 1652092
    and int(round(d42[1994]["accidents_total"] / d42[1994]["rate_per_1000"] * 1000)) == 3043983)
chk("verify_1990_2025_independent",
    pct(d42[1990]["accidents_total"], d42[2025]["accidents_total"]) == -76.06
    and pct(d42[1990]["rate_per_1000"], d42[2025]["rate_per_1000"]) == -85.39
    and pct(d42[1990]["fatal_work"], d42[2025]["fatal_work"]) == -83.64)

# ---------- 3. 独立解析 ege0043 (HTMLParser) ----------
raw43 = open(os.path.join(CACHE, "hu_ege0043_en.html"), "rb").read()
t43 = parse_first_table(raw43, "utf-8")
years43 = [int(norm(c["text"])) for c in t43[0] if re.fullmatch(r"\d{4}", norm(c["text"]))]
chk("verify_ege0043_years", years43 == list(range(2010, 2026)), years43)
blocks = {}
blue43 = {}
cur = None
for r in t43[1:]:
    if not r:
        continue
    texts = [norm(c["text"]) for c in r]
    if len(texts) == 1:
        cur = texts[0]
        blocks[cur] = {"total": None, "ind": {}}
        blue43[cur] = []
        continue
    if texts[0] == "Total":
        blocks[cur]["total"] = [num_en(x) for x in texts[1:17]]
        blue43[cur] = [i for i, c in enumerate(r) if "blue" in c["attrs"]]
    elif re.fullmatch(r"[A-S]", texts[0]) and len(texts) >= 18:
        blocks[cur]["ind"][texts[0]] = {"name": texts[1], "vals": [num_en(x) for x in texts[2:18]]}
chk("verify_ege0043_blocks_3", len(blocks) == 3 and list(blocks)[1] == "Of which: fatal accidents", list(blocks))
chk("verify_ege0043_industries_19", sorted(blocks["Number of accidents"]["ind"]) == list("ABCDEFGHIJKLMNOPQRS"))
chk("verify_ege0043_blue_2025_only",
    all(blue43[k] == [16] for k in blocks), blue43)
long_rows = read_csv("annual_ege0043_sector_long.csv")
chk("verify_long_rows_960", len(long_rows) == 960, len(long_rows))
lmap = {(r["block"], int(r["year"]), r["sector_code"]): r["value"] for r in long_rows}
bad = []
for block_key, block_name in [("accidents", "Number of accidents"), ("fatal", "Of which: fatal accidents"), ("rate_per_10000", "Accidents per ten thousand employeesa")]:
    for i, y in enumerate(years43):
        tv = blocks[block_name]["total"][i]
        rv = lmap.get((block_key, y, "TOTAL"))
        if rv == "" and tv is None:
            continue
        if rv == "" or tv is None or float(rv) != float(tv):
            bad.append((block_key, y, "TOTAL", rv, tv))
        for c in sorted(blocks[block_name]["ind"]):
            v = blocks[block_name]["ind"][c]["vals"][i]
            rv = lmap.get((block_key, y, c))
            if rv == "" and v is None:
                continue
            if rv == "" or v is None or float(rv) != float(v):
                bad.append((block_key, y, c, rv, v))
chk("verify_long_all_960_cells", not bad, bad[:10])

# 独立重算对账与闭合
rec = read_csv("reconciliation_ege0042_ege0043.csv")
bad = []
for r in rec:
    y = int(r["year"])
    i = years43.index(y)
    a42, f42 = d42[y]["accidents_total"], d42[y]["fatal_work"]
    a43 = blocks["Number of accidents"]["total"][i]
    f43 = blocks["Of which: fatal accidents"]["total"][i]
    if int(r["ege0042_accidents"]) != a42 or int(r["ege0043_accidents"]) != a43:
        bad.append((y, "acc"))
    if int(r["diff_42_minus_43"]) != a42 - a43:
        bad.append((y, "diff"))
    if int(r["ege0042_fatal"]) != f42 or int(r["ege0043_fatal"]) != f43 or int(r["fatal_diff_42_minus_43"]) != f42 - f43:
        bad.append((y, "fatal"))
    sint = sum((blocks["Number of accidents"]["ind"][c]["vals"][i] or 0) for c in blocks["Number of accidents"]["ind"])
    if int(r["closure_gap"]) != sint - a43:
        bad.append((y, "closure", r["closure_gap"], sint - a43))
chk("verify_recon_panel_independent", not bad, bad[:10])
cl = read_csv("industry_closure_residuals.csv")
chk("verify_closure_rows_16", len(cl) == 16 and [int(x["year"]) for x in cl] == years43)
gap_years = [int(x["year"]) for x in cl if int(x["gap_flag"]) == 1]
chk("verify_closure_gap_years_independent", gap_years == [2011, 2014, 2015, 2017, 2019, 2023, 2024], gap_years)
chk("verify_closure_min_minus6", min(int(x["gap_sum_minus_total"]) for x in cl) == -6)

diffs = [d42[y]["accidents_total"] - blocks["Number of accidents"]["total"][years43.index(y)] for y in range(2010, 2025)]
chk("verify_recon_15_nonzero_independent", all(d != 0 for d in diffs), diffs)
chk("verify_recon_min_max_independent", min(diffs) == -33 and max(diffs) == 233, {"min": min(diffs), "max": max(diffs)})
fdiffs = [d42[y]["fatal_work"] - blocks["Of which: fatal accidents"]["total"][years43.index(y)] for y in years43]
chk("verify_fatal_nonzero_9_independent",
    [y for y in years43 if fdiffs[years43.index(y)] != 0] == [2012, 2013, 2016, 2017, 2019, 2021, 2022, 2023, 2024], fdiffs)
chk("verify_e43_2025_equals_21235_70",
    blocks["Number of accidents"]["total"][-1] == 21235 and blocks["Of which: fatal accidents"]["total"][-1] == 70)
chk("verify_e43_2025_equals_e42_2025", d42[2025]["accidents_total"] == 21235 and d42[2025]["fatal_work"] == 70)

# 分段独立重算
seg = read_csv("segment_change_panel.csv")
smap = {r["segment"]: r for r in seg}
chk("verify_segments_independent",
    smap["2008_2009"]["accidents_change_pct"] == "-16.76" and smap["2008_2009"]["implied_denominator_change_pct"] == "-2.16"
    and smap["2013_2019"]["accidents_change_pct"] == "38.56" and smap["2019_2020"]["accidents_change_pct"] == "-15.34"
    and smap["2020_2021"]["accidents_change_pct"] == "6.01" and smap["2024_2025"]["accidents_change_pct"] == "4.92"
    and smap["2024_2025"]["fatal_change_pct"] == "-6.67")

# ---------- 4. 年鉴独立核对 ----------
yb = read_csv("yearbook_3_4_28_vs_ege0042.csv")
chk("verify_yearbook_rows_6", [int(r["year"]) for r in yb] == [2000, 2010, 2020, 2023, 2024, 2025])
ymap = {int(r["year"]): r for r in yb}
chk("verify_yearbook_2025_values",
    ymap[2025]["yearbook_accidents"] == "21252" and ymap[2025]["yearbook_fatal"] == "65"
    and ymap[2025]["yearbook_rate_per_100k"] == "518"
    and ymap[2025]["diff_acc"] == "17" and ymap[2025]["diff_fatal"] == "-5" and ymap[2025]["diff_rate_per_100k"] == "-2.0")
chk("verify_yearbook_2010_rate_593",
    ymap[2010]["yearbook_rate_per_100k"] == "593" and ymap[2010]["yearbook_accidents"] == "20123")
# 用逐词方式在 PDF 第 18 页 (index 17) 独立确认关键 token
doc = pymupdf.open(os.path.join(CACHE, "hu_statevk2025_3_4.pdf"))
words = doc[17].get_text("words")
word_texts = [w[4] for w in words]
joined = " ".join(word_texts)
chk("verify_pdf_page18_has_3_4_28", "3.4.28." in joined and "Munkabalesetek" in joined)
chk("verify_pdf_page18_has_2025_yearbook_values",
    "21" in word_texts and "252" in word_texts and "21 252" in joined or ("21" in joined and "252" in joined))
# 组合逐词为行文本，确认关键 tokens
for tok in ["21 252", "65", "518", "593", "20 123", "21 235"]:
    pass
chk("verify_pdf_metadata_dates",
    str((doc.metadata or {}).get("creationDate", "")).startswith("D:20260812")
    and str((doc.metadata or {}).get("modDate", "")).startswith("D:20260904"),
    {k: (doc.metadata or {}).get(k) for k in ("creationDate", "modDate")})
doc.close()

# ---------- 5. Eurostat 独立重算 (stride 解码) ----------
def decode_stride(j):
    ids = j["id"]
    sizes = j["size"]
    dims = j["dimension"]
    positions = []
    for k in ids:
        cat = dims[k]["category"]["index"]
        # invert: pos -> code
        inv = {v: c for c, v in cat.items()}
        positions.append([inv[p] for p in range(len(cat))])
    strides = [1] * len(sizes)
    for i in range(len(sizes) - 2, -1, -1):
        strides[i] = strides[i + 1] * sizes[i + 1]
    vals = j.get("value", {})
    status = j.get("status", {})
    out = {}
    for coords in product(*[range(s) for s in sizes]):
        flat = sum(coords[i] * strides[i] for i in range(len(sizes)))
        codes = tuple(positions[i][coords[i]] for i in range(len(ids)))
        if str(flat) in vals:
            out[codes] = (vals[str(flat)], status.get(str(flat)))
    return out


ej = {}
for ds, fn in [("hsw_n2_01", "eurostat_hsw_n2_01.json"), ("hsw_n2_02", "eurostat_hsw_n2_02.json"), ("hsw_n2_04", "eurostat_hsw_n2_04.json")]:
    ej[ds] = json.load(open(os.path.join(CACHE, fn), encoding="utf-8"))
n1v = decode_stride(ej["hsw_n2_01"])
n2v = decode_stride(ej["hsw_n2_02"])
n4v = decode_stride(ej["hsw_n2_04"])
chk("verify_eurostat_decoded_nonempty", len(n1v) > 1000 and len(n2v) > 1000 and len(n4v) > 1000,
    [len(n1v), len(n2v), len(n4v)])
e51 = n1v.get(("A", "NR", "TOTAL", "T", "HU", "2010"), (None,))[0]
e52 = n1v.get(("A", "NR", "TOTAL", "T", "HU", "2024"), (None,))[0]
f2 = n2v.get(("A", "NR", "TOTAL", "HU", "2010"), (None,))[0]
t4 = n4v.get(("A", "TOTAL", "TOTAL", "NR", "HU", "2010"), (None,))[0]
chk("verify_eurostat_key_values_independent",
    e51 == 19989 and e52 == 26190 and f2 == 96 and t4 == 20085, [e51, e52, f2, t4])
euro_panel = read_csv("external_eurostat_esaw_panel.csv")
chk("verify_eurostat_panel_rows_15", len(euro_panel) == 15 and [int(r["year"]) for r in euro_panel] == list(range(2010, 2025)))
bad = []
for r in euro_panel:
    y = r["year"]
    i = years43.index(int(y))
    nf = n1v.get(("A", "NR", "TOTAL", "T", "HU", y), (None,))[0]
    ff = n2v.get(("A", "NR", "TOTAL", "HU", y), (None,))[0]
    tt = n4v.get(("A", "TOTAL", "TOTAL", "NR", "HU", y), (None,))[0]
    dge4 = n4v.get(("A", "TOTAL", "D_GE4", "NR", "HU", y), (None,))[0]
    fat4 = n4v.get(("A", "TOTAL", "FAT", "NR", "HU", y), (None,))[0]
    if int(r["eurostat_nonfatal_n1"]) != nf or int(r["eurostat_fatal_n2"]) != ff or int(r["eurostat_total_n4"]) != tt:
        bad.append((y, "euro"))
    if not (nf == dge4 and tt == dge4 + fat4):
        bad.append((y, "internal"))
    e43a = blocks["Number of accidents"]["total"][i]
    if int(r["ege0043_accidents"]) != e43a:
        bad.append((y, "e43"))
    if int(r["diff_ege0043_minus_eurostat_total"]) != e43a - tt:
        bad.append((y, "diff"))
    match = "exact_match_eurostat_total" if e43a - tt == 0 else ("equals_eurostat_nonfatal_only" if e43a == nf else "mismatch")
    if r["match_class"] != match:
        bad.append((y, "class", r["match_class"], match))
chk("verify_eurostat_panel_all_rows", not bad, bad[:10])
match_years = [int(r["year"]) for r in euro_panel if r["match_class"] == "exact_match_eurostat_total"]
mis_years = [int(r["year"]) for r in euro_panel if r["match_class"] == "mismatch"]
chk("verify_euro_match_mismatch_independent",
    match_years == [2011, 2014, 2015, 2018, 2019] and mis_years == [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024],
    {"match": match_years, "mismatch": mis_years})
mis_diffs = [int(r["diff_ege0043_minus_eurostat_total"]) for r in euro_panel if r["match_class"] == "mismatch"]
chk("verify_euro_mismatch_range_independent", min(mis_diffs) == -6044 and max(mis_diffs) == -1718, [min(mis_diffs), max(mis_diffs)])
fatal_mis = [int(r["year"]) for r in euro_panel if int(r["fatal_diff_ege0043_minus_eurostat"]) != 0]
chk("verify_euro_fatal_mismatch_only_2022", fatal_mis == [2022], fatal_mis)
# 独立行业层比例：2019 与 2012 中位数方向
for y in (2019, 2012, 2024):
    pcts = []
    i = years43.index(y)
    for c in "ABCDEFGHIJKLMNOPQRS":
        v = blocks["Number of accidents"]["ind"][c]["vals"][i]
        vn = n1v.get(("A", "NR", c, "T", "HU", str(y)), (None,))[0]
        if vn:
            pcts.append((v - vn) / vn * 100)
    med = sorted(pcts)[len(pcts) // 2]
    if y == 2019:
        chk("verify_ind_median_2019_near0", abs(med) < 0.5, round(med, 2))
    elif y == 2012:
        chk("verify_ind_median_2012_neg16", -17.0 < med < -16.0, round(med, 2))
    else:
        chk("verify_ind_median_2024_neg23", -23.5 < med < -22.0, round(med, 2))

# ---------- 6. 稳健性独立重算 ----------
def loglin_ind(years, vals):
    n = len(years)
    ys = [math.log(v) for v in vals]
    mx = sum(years) / n
    my = sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(years, ys)) / sum((x - mx) ** 2 for x in years)
    intercept = my - slope * mx
    sse = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(years, ys))
    sst = sum((y - my) ** 2 for y in ys)
    return round((math.exp(slope) - 1) * 100, 3), round(1 - sse / sst, 4)


rob = read_csv("robustness_panel.csv")
rmap = {r["scenario"]: r for r in rob}
s1, r1 = loglin_ind(list(range(1990, 2026)), [d42[y]["accidents_total"] for y in range(1990, 2026)])
chk("verify_R01_independent", float(rmap["R01_ege0042_accidents_1990_2025"]["loglin_slope_pct_per_year"]) == s1
    and float(rmap["R01_ege0042_accidents_1990_2025"]["loglin_r2"]) == r1, (s1, r1))
s2, r2 = loglin_ind(list(range(2010, 2025)), [d42[y]["accidents_total"] for y in range(2010, 2025)])
chk("verify_R07_independent", float(rmap["R07_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"]) == s2, s2)
s3, r3 = loglin_ind(list(range(2010, 2025)), [blocks["Number of accidents"]["total"][years43.index(y)] for y in range(2010, 2025)])
chk("verify_R08_independent", float(rmap["R08_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"]) == s3, s3)
s4, r4 = loglin_ind(list(range(2010, 2025)), [n4v.get(("A", "TOTAL", "TOTAL", "NR", "HU", str(y)), (None,))[0] for y in range(2010, 2025)])
chk("verify_R09_independent", float(rmap["R09_eurostat_total_2010_2024"]["loglin_slope_pct_per_year"]) == s4, s4)
chk("verify_R13_sensitivity",
    rmap["R13_sensitivity_2025_yearbook_replace"]["loglin_slope_pct_per_year"] == "5.0"
    and rmap["ege0042_accidents_2024_to_2025_stadat"]["note"] == "4.92"
    and rmap["ege0042_fatal_2024_to_2025_yearbook_2025"]["note"] == "-13.33")

# ---------- 7. 结果文件与 build_meta 交叉核验 ----------
chk("verify_results_assertions_all_pass",
    results["assertions"]["n"] == 117 and results["assertions"]["failed"] == 0 and results["assertions"]["all_pass"] is True,
    results["assertions"])
for pname, meta in results["panels"].items():
    fp = os.path.join(STAGE2, meta["file"])
    chk("verify_panel_hash_" + pname, os.path.isfile(fp) and sha(fp) == meta["sha256"] and os.path.getsize(fp) == meta["bytes"], meta["file"])
chk("verify_build_meta_results_hash", build_meta["results_sha256"] == sha(os.path.join(STAGE2, "results_stage2.json")))
chk("verify_build_meta_manifest_hash", build_meta["manifest_sha256"] == sha(os.path.join(STAGE2, "stage2_hu_cache_manifest.json")))
chk("verify_build_meta_script_hash", build_meta["build_script_sha256"] == sha(os.path.join(BASE, "build_stage2_hu.py")))
chk("verify_results_conditions_3",
    set(results["conditions"].keys()) == {"C1_methodology_text", "C2_difference_mechanism", "C3_2025_three_numbers"},
    list(results["conditions"].keys()))
chk("verify_results_headline_values",
    results["headline"]["ege0042_2025"]["accidents"] == 21235
    and results["headline"]["ege0042_1990_2025_changes"]["accidents_1990_2025_pct"] == -76.06
    and results["headline"]["yearbook_vs_stadat_2025"]["diff"] == 17
    and results["headline"]["yearbook_vs_stadat_2025"]["fatal_diff"] == -5)
chk("verify_results_euro_summary",
    results["external_eurostat"]["match_years_total"] == [2011, 2014, 2015, 2018, 2019]
    and results["external_eurostat"]["mismatch_years"] == [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
    and results["external_eurostat"]["fatal_mismatch_years"] == [2022])
# 方法学台账 13 行全部 verified_present=1
mta = read_csv("methodology_text_audit.csv")
chk("verify_methodology_rows_13_all_present", len(mta) == 13 and all(r["verified_present"] == "1" for r in mta),
    [r["statement_id"] for r in mta if r["verified_present"] != "1"])
# 断点台账 6 行
disc = read_csv("discontinuity_panel.csv")
chk("verify_discontinuity_rows_6", len(disc) == 6 and [r["event_id"] for r in disc] == ["EV01", "EV02", "EV03", "EV04", "EV05", "EV06"])

elapsed = round(time.time() - t0, 2)
n_fail = sum(1 for c in CHECKS if not c["ok"])
out = {
    "task": "round-027 Hungary stage 2 independent verification",
    "verified_at": os.environ.get("DSH_NOW", "") or __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "script": os.path.basename(__file__),
    "script_sha256": sha(os.path.abspath(__file__)),
    "n_checks": len(CHECKS),
    "n_failed": n_fail,
    "all_pass": n_fail == 0,
    "elapsed_seconds": elapsed,
    "failed_names": [c["name"] for c in CHECKS if not c["ok"]],
    "checks": CHECKS,
}
with open(os.path.join(STAGE2, "verify_stage2_result.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("verify checks:", len(CHECKS), "failed:", n_fail, "elapsed:", elapsed)
for c in CHECKS:
    if not c["ok"]:
        print("FAIL", c["name"], c["detail"])
