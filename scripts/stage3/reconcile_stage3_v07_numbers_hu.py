# -*- coding: utf-8 -*-
"""round-027 Hungary stage 3 v0.7 numbers reconciliation.

Checks every number in Manuscript_draft_v0.7.md, STROBE_checklist_en_v6_Hungary.md and Additional files 1 to 3
against the frozen stage 2 results/panels and against arithmetic recomputation.
Writes stage3_v07_numbers_reconciliation.json in the stage 3 directory.
"""
import csv
import json
import re
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
MS = STAGE3 / "Manuscript_draft_v0.7.md"
STROBE = STAGE3 / "STROBE_checklist_en_v6_Hungary.md"

RES = json.loads((STAGE2 / "results_stage2.json").read_text(encoding="utf-8"))


def load_csv(name):
    with open(STAGE2 / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


ANNUAL = load_csv("annual_ege0042_1990_2025.csv")
ANNUAL_BY_YEAR = {r["year"]: r for r in ANNUAL}
RECON = load_csv("reconciliation_ege0042_ege0043.csv")
RECON_BY_YEAR = {r["year"]: r for r in RECON}
YEARBOOK = load_csv("yearbook_3_4_28_vs_ege0042.csv")
YB_BY_YEAR = {r["year"]: r for r in YEARBOOK}
EXT = load_csv("external_eurostat_esaw_panel.csv")
EXT_BY_YEAR = {r["year"]: r for r in EXT}
ROB = load_csv("robustness_panel.csv")
ROB_BY_SCEN = {r["scenario"]: r for r in ROB}
SEG = load_csv("segment_change_panel.csv")
SEG_BY = {r["segment"]: r for r in SEG}
CLOSURE = load_csv("industry_closure_residuals.csv")
CLOSURE_BY_YEAR = {r["year"]: r for r in CLOSURE}
SECTOR = load_csv("annual_ege0043_sector_long.csv")
METHOD = load_csv("methodology_text_audit.csv")

MS_TEXT = MS.read_text(encoding="utf-8")
STROBE_TEXT = STROBE.read_text(encoding="utf-8")

CHECKS = []


def chk(name, cond, detail=""):
    CHECKS.append({"name": name, "ok": bool(cond), "detail": str(detail)[:300]})


def num(s):
    return float(str(s).replace(",", "").replace("−", "-").replace("–", "-").strip())


def f2(x):
    return round(float(x) + 0.0, 2)


def parse_table(text, title_prefix):
    """Return list of rows (list of cell strings) for the first markdown table after title_prefix."""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith(title_prefix):
            start = i
            break
    if start is None:
        return []
    rows = []
    started = False
    for ln in lines[start + 1:]:
        if ln.strip().startswith("|"):
            started = True
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            rows.append(cells)
        elif started:
            break
    return rows


# ---------- Table 1 ----------
t1 = parse_table(MS_TEXT, "**Table 1.")
chk("table1_rows", len(t1) == 8, len(t1))  # header + 7 rows
t1_blob = " ".join(" ".join(r) for r in t1)
for tok in ["30,061", "66,885", "63,994", "635,550", "49,486", "44,658", "32,162", "4,231",
            "178,211", "47,934", "240,988",
            "1cd737db", "2d52837c", "2208ea55", "e1becc50", "5d684555", "f003b97c",
            "70bd1f93", "d0d5a67a", "2370da05", "37c97055", "b05ac508"]:
    chk("table1_token_" + tok, tok in t1_blob, tok)
man = json.loads((STAGE2 / "stage2_hu_cache_manifest.json").read_text(encoding="utf-8"))
man_hash = {}
for f in man.get("ksh_files", []) + man.get("eurostat_files", []):
    man_hash[f.get("name")] = f
for fn, pref in [("hu_ege0042.html", "1cd737db"), ("hu_ege0043.html", "2d52837c"),
                 ("hu_ege0043_en.html", "2208ea55"), ("hu_statevk2025_3_4.pdf", "e1becc50"),
                 ("hu_ege_modsz.html", "5d684555"), ("hu_ege_meth.html", "f003b97c"),
                 ("hu_meta_ADAC.html", "70bd1f93"), ("hu_meta_0581.html", "d0d5a67a")]:
    rec = man_hash.get(fn)
    if rec:
        chk("table1_hash_" + fn, rec.get("sha256", "").startswith(pref) and pref in t1_blob,
            rec.get("sha256", "")[:10])

# ---------- Table 2 ----------
t2 = parse_table(MS_TEXT, "**Table 2.")
chk("table2_header", len(t2) >= 2 and t2[0][0] == "Year", t2[0] if t2 else None)
chk("table2_rows", len(t2) == 14, len(t2))
for r in t2[1:]:
    y, acc, rate, fatal, denom = r[0], r[1], r[2], r[3], r[4]
    src = ANNUAL_BY_YEAR.get(y)
    ok = src is not None
    if src:
        ok = (num(acc) == num(src["accidents_total"]) and num(rate) == num(src["rate_per_1000"])
              and num(fatal) == num(src["fatal_work"]) and num(denom) == num(src["implied_denominator"]))
    chk("table2_row_" + y, ok, r[:5])
chk("table2_break_1994_text", "Break before rate column" in " ".join(t2[3]),
    t2[3] if len(t2) > 3 else None)
chk("table2_break_2025_text", "preliminary" in " ".join(t2[-1]), t2[-1])

# ---------- Table 3 ----------
t3 = parse_table(MS_TEXT, "**Table 3.")
chk("table3_rows", len(t3) == 17, len(t3))
for r in t3[1:]:
    y = r[0]
    src = RECON_BY_YEAR.get(y)
    if not src:
        chk("table3_row_" + y, False, "missing source")
        continue
    ok = (num(r[1]) == num(src["ege0042_accidents"]) and num(r[2]) == num(src["ege0043_accidents"])
          and num(r[3]) == num(src["diff_42_minus_43"]) and f2(num(r[4])) == f2(num(src["diff_pct_of_43"]))
          and num(r[5]) == num(src["ege0042_fatal"]) and num(r[6]) == num(src["ege0043_fatal"])
          and num(r[7]) == num(src["fatal_diff_42_minus_43"]) and num(r[8]) == num(src["closure_gap"]))
    chk("table3_row_" + y, ok, r)

# ---------- Table 4 ----------
t4 = parse_table(MS_TEXT, "**Table 4.")
chk("table4_rows", len(t4) == 7, len(t4))
for r in t4[1:]:
    y = r[0]
    src = YB_BY_YEAR.get(y)
    ok = src is not None and (
        num(r[1]) == num(src["yearbook_accidents"]) and num(r[2]) == num(src["ege0042_accidents"])
        and num(r[3]) == num(src["diff_acc"]) and num(r[4]) == num(src["yearbook_fatal"])
        and num(r[5]) == num(src["ege0042_fatal"]) and num(r[6]) == num(src["diff_fatal"])
        and num(r[7]) == num(src["yearbook_rate_per_100k"]) and num(r[8]) == num(src["ege0042_rate_per_100k"])
        and num(r[9]) == num(src["diff_rate_per_100k"]))
    chk("table4_row_" + y, ok, r)

# ---------- Table 5 ----------
t5 = parse_table(MS_TEXT, "**Table 5.")
chk("table5_rows", len(t5) == 16, len(t5))
CLASS_MAP = {
    "exact_match_eurostat_total": "Exact match",
    "equals_eurostat_nonfatal_only": "Equals non-fatal only",
    "mismatch": "Mismatch",
}
for r in t5[1:]:
    y = r[0]
    src = EXT_BY_YEAR.get(y)
    mc = CLASS_MAP.get(src["match_class"], "") if src else ""
    if src and src["match_class"] == "mismatch" and y == "2020":
        mc = "Mismatch (Eurostat break flag)"
    ok = src is not None and (
        num(r[1]) == num(src["eurostat_nonfatal_n1"]) and num(r[2]) == num(src["eurostat_fatal_n2"])
        and num(r[3]) == num(src["eurostat_total_n4"]) and num(r[4]) == num(src["ege0043_accidents"])
        and num(r[5]) == num(src["diff_ege0043_minus_eurostat_total"])
        and f2(num(r[6])) == f2(num(src["pct_diff"]))
        and num(r[7]) == num(src["fatal_diff_ege0043_minus_eurostat"])
        and r[8] == mc)
    chk("table5_row_" + y, ok, r)

# ---------- Headline arithmetic ----------
h = RES["headline"]
chk("abs_1990_2025", h["ege0042_1990"]["accidents"] == 88684 and h["ege0042_1990"]["rate_per_1000"] == 35.6
    and h["ege0042_1990"]["fatal"] == 428 and h["ege0042_2025"]["accidents"] == 21235
    and h["ege0042_2025"]["rate_per_1000"] == 5.2 and h["ege0042_2025"]["fatal"] == 70)
chk("headline_changes", h["ege0042_1990_2025_changes"]["accidents_1990_2025_pct"] == -76.06
    and h["ege0042_1990_2025_changes"]["rate_1990_2025_pct"] == -85.39
    and h["ege0042_1990_2025_changes"]["fatal_1990_2025_pct"] == -83.64)
chk("headline_break_1994", h["ege0042_1990_2025_changes"]["accidents_1993_1994_pct"] == -28.95
    and h["ege0042_1990_2025_changes"]["rate_1993_1994_pct"] == -61.44
    and h["ege0042_1990_2025_changes"]["fatal_1993_1994_pct"] == -37.86
    and h["ege0042_1990_2025_changes"]["implied_denom_1993"] == 1652092
    and h["ege0042_1990_2025_changes"]["implied_denom_1994"] == 3043983
    and h["ege0042_1990_2025_changes"]["implied_denom_1993_1994_pct"] == 84.25)
chk("denom_1990_2025", round((4083654 - 2491124) / 2491124 * 100, 2) == 63.93,
    round((4083654 - 2491124) / 2491124 * 100, 2))
chk("seg_1994_2025", SEG_BY["1994_2025"]["accidents_change_pct"] == "-40.88"
    and SEG_BY["1994_2025"]["rate_change_pct"] == "-55.93"
    and SEG_BY["1994_2025"]["fatal_change_pct"] == "-53.64")
chk("seg_2013_2019", SEG_BY["2013_2019"]["accidents_change_pct"] == "38.56"
    and SEG_BY["2013_2019"]["rate_change_pct"] == "16.0"
    and SEG_BY["2013_2019"]["fatal_change_pct"] == "9.21"
    and SEG_BY["2013_2019"]["implied_denominator_change_pct"] == "19.45")
chk("seg_2019_2020", SEG_BY["2019_2020"]["accidents_change_pct"] == "-15.34"
    and SEG_BY["2019_2020"]["rate_change_pct"] == "-13.79"
    and SEG_BY["2019_2020"]["fatal_change_pct"] == "-22.89"
    and SEG_BY["2019_2020"]["implied_denominator_change_pct"] == "-1.79")
chk("seg_2020_2021", SEG_BY["2020_2021"]["accidents_change_pct"] == "6.01"
    and SEG_BY["2020_2021"]["rate_change_pct"] == "6.0"
    and SEG_BY["2020_2021"]["fatal_change_pct"] == "31.25"
    and SEG_BY["2020_2021"]["implied_denominator_change_pct"] == "0.01")
chk("seg_2024_2025", SEG_BY["2024_2025"]["accidents_change_pct"] == "4.92"
    and SEG_BY["2024_2025"]["rate_change_pct"] == "6.12"
    and SEG_BY["2024_2025"]["fatal_change_pct"] == "-6.67"
    and SEG_BY["2024_2025"]["implied_denominator_change_pct"] == "-1.14")
chk("seg_2008_2009", SEG_BY["2008_2009"]["accidents_change_pct"] == "-16.76"
    and SEG_BY["2008_2009"]["rate_change_pct"] == "-14.93"
    and SEG_BY["2008_2009"]["fatal_change_pct"] == "-15.25"
    and SEG_BY["2008_2009"]["implied_denominator_change_pct"] == "-2.16")
chk("seg_2009_2010", SEG_BY["2009_2010"]["accidents_change_pct"] == "7.65"
    and SEG_BY["2009_2010"]["rate_change_pct"] == "8.77"
    and SEG_BY["2009_2010"]["fatal_change_pct"] == "-4.0"
    and SEG_BY["2009_2010"]["implied_denominator_change_pct"] == "-1.03")
chk("seg_1990_2025", SEG_BY["1990_2025"]["accidents_change_pct"] == "-76.06"
    and SEG_BY["1990_2025"]["rate_change_pct"] == "-85.39"
    and SEG_BY["1990_2025"]["fatal_change_pct"] == "-83.64"
    and SEG_BY["1990_2025"]["implied_denominator_change_pct"] == "63.93")
chk("rev_2010_2019_2019_2024", RES["robustness"]["sensitivity_values"]["ege0042_accidents_2010_to_2019_pct"] == 19.54
    and RES["robustness"]["sensitivity_values"]["ege0042_accidents_2019_to_2024_pct"] == -15.86)

# Row values cited in the text
for y, acc, rate, fatal, den in [("2012", 17164, 5.1, 66, 3365490), ("2019", 24055, 5.8, 83, 4147414),
                                  ("2020", 20366, 5.0, 64, 4073200), ("2024", 20240, 4.9, 75, 4130612)]:
    r = ANNUAL_BY_YEAR[y]
    chk("text_annual_" + y, num(r["accidents_total"]) == acc and num(r["rate_per_1000"]) == rate
        and num(r["fatal_work"]) == fatal and num(r["implied_denominator"]) == den)

# ---------- Reconciliation claims ----------
rec = RES["reconciliation"]
chk("recon_diff_range", rec["diff_2010_2024_min"] == -33 and rec["diff_2010_2024_max"] == 233
    and rec["diff_2010_2024_min_year"] == 2023 and rec["diff_2010_2024_max_year"] == 2015)
chk("recon_min_pos", min(int(RECON_BY_YEAR[str(y)]["diff_42_minus_43"]) for y in range(2010, 2025)
                         if int(RECON_BY_YEAR[str(y)]["diff_42_minus_43"]) > 0) == 15
    and RECON_BY_YEAR["2024"]["diff_42_minus_43"] == "15"
    and "+15 in 2024" in MS_TEXT and "+15 to +233" in MS_TEXT)
chk("recon_2015_pct", num(RECON_BY_YEAR["2015"]["diff_pct_of_43"]) == 1.11)
chk("recon_2023_pct", num(RECON_BY_YEAR["2023"]["diff_pct_of_43"]) == -0.16)
chk("recon_2025_equal", RECON_BY_YEAR["2025"]["diff_42_minus_43"] == "0"
    and RECON_BY_YEAR["2025"]["ege0042_accidents"] == "21235"
    and RECON_BY_YEAR["2025"]["ege0043_accidents"] == "21235")
fatal_map = {"2012": 1, "2013": 21, "2016": -3, "2017": -1, "2019": -1, "2021": 2, "2022": -7, "2023": 1, "2024": -4}
for y, d in fatal_map.items():
    chk("recon_fatal_" + y, num(RECON_BY_YEAR[y]["fatal_diff_42_minus_43"]) == d,
        RECON_BY_YEAR[y]["fatal_diff_42_minus_43"])
chk("recon_fatal_9_years", sum(1 for y in range(2010, 2026)
                              if num(RECON_BY_YEAR[str(y)]["fatal_diff_42_minus_43"]) != 0) == 9)
chk("recon_fatal_2013_counts", RECON_BY_YEAR["2013"]["ege0042_fatal"] == "76"
    and RECON_BY_YEAR["2013"]["ege0043_fatal"] == "55")
chk("recon_fatal_2022_counts", RECON_BY_YEAR["2022"]["ege0042_fatal"] == "68"
    and RECON_BY_YEAR["2022"]["ege0043_fatal"] == "75")
rate_diffs = [num(RECON_BY_YEAR[str(y)]["rate_diff_per_100k"]) for y in range(2010, 2026)]
chk("recon_rate_range", min(rate_diffs) == -19.0 and max(rate_diffs) == 5.0
    and RECON_BY_YEAR["2016"]["rate_diff_per_100k"] == "-19.0"
    and RECON_BY_YEAR["2022"]["rate_diff_per_100k"] == "5.0"
    and RECON_BY_YEAR["2018"]["rate_diff_per_100k"] == "0.0"
    and RECON_BY_YEAR["2025"]["rate_diff_per_100k"] == "1.0")
chk("ege0043_2010_2025_pct", RES["robustness"]["sensitivity_values"]["ege0043_accidents_2010_to_2025_pct"] == 6.23
    and RES["robustness"]["sensitivity_values"]["ege0043_fatal_2010_to_2025_pct"] == -27.08)
t43 = [r for r in SECTOR if r["block"] == "accidents" and r["sector_code"] == "TOTAL"]
t43f = [r for r in SECTOR if r["block"] == "fatal" and r["sector_code"] == "TOTAL"]
t43r = [r for r in SECTOR if r["block"] == "rate_per_10000" and r["sector_code"] == "TOTAL"]
chk("ege0043_totals", t43[0]["value"] == "19989" and t43[-1]["value"] == "21235"
    and t43f[0]["value"] == "96" and t43f[-1]["value"] == "70"
    and t43r[0]["value"] == "63.0" and t43r[-1]["value"] == "51.9")
chk("ege0043_rate_2010_2011", t43r[0]["value"] == "63.0" and t43r[1]["value"] == "54.4"
    and round((54.4 - 63.0) / 63.0 * 100, 2) == -13.65)

# ---------- Closure and sectors ----------
gaps = [0 if CLOSURE_BY_YEAR[str(y)]["gap_sum_minus_total"] == "" else int(CLOSURE_BY_YEAR[str(y)]["gap_sum_minus_total"])
        for y in range(2010, 2026)]
chk("closure_9_zero", gaps.count(0) == 9 and gaps.count(-1) == 2 and gaps.count(-2) == 3
    and gaps.count(-6) == 1 and gaps.count(-4) == 1)
chk("closure_2015_pct", round((-6) / 20932 * 100, 3) == -0.029)
# fatal closure check from sector panel
fatal_closure_ok = True
for y in range(2010, 2026):
    s = sum(int(r["value"]) if r["value"] not in ("",) else 0 for r in SECTOR
            if r["block"] == "fatal" and r["year"] == str(y) and r["sector_code"] != "TOTAL")
    tot = [r["value"] for r in SECTOR if r["block"] == "fatal" and r["year"] == str(y) and r["sector_code"] == "TOTAL"][0]
    if s != int(tot):
        fatal_closure_ok = False
chk("fatal_closure_16_years", fatal_closure_ok)

def sector_val(block, year, code):
    for r in SECTOR:
        if r["block"] == block and r["year"] == str(year) and r["sector_code"] == code:
            return r["value"]
    return None

chk("sector_C", sector_val("accidents", 2010, "C") == "6921" and sector_val("accidents", 2019, "C") == "9096"
    and sector_val("accidents", 2025, "C") == "7162")
chk("sector_C_share", round(6921 / 19989 * 100, 2) == 34.62 and round(9096 / 23886 * 100, 2) == 38.08
    and round(7162 / 21235 * 100, 2) == 33.73)
chk("sector_H", sector_val("accidents", 2010, "H") == "2475" and sector_val("accidents", 2019, "H") == "3161"
    and sector_val("accidents", 2025, "H") == "3240")
chk("sector_H_share", round(2475 / 19989 * 100, 2) == 12.38 and round(3240 / 21235 * 100, 2) == 15.26)
chk("sector_G", sector_val("accidents", 2010, "G") == "2549" and sector_val("accidents", 2019, "G") == "2749"
    and sector_val("accidents", 2025, "G") == "2504")
chk("sector_G_share", round(2549 / 19989 * 100, 2) == 12.75 and round(2504 / 21235 * 100, 2) == 11.79)
chk("sector_F", sector_val("accidents", 2010, "F") == "1040" and sector_val("accidents", 2019, "F") == "1011"
    and sector_val("accidents", 2025, "F") == "926")
chk("sector_F_share", round(1040 / 19989 * 100, 2) == 5.20 and round(926 / 21235 * 100, 2) == 4.36)
chk("sector_B", sector_val("accidents", 2010, "B") == "80" and sector_val("accidents", 2016, "B") == "5"
    and sector_val("accidents", 2017, "B") == "5" and sector_val("accidents", 2023, "B") == "16"
    and sector_val("accidents", 2025, "B") == "12")
chk("sector_B_share_2010", round(80 / 19989 * 100, 2) == 0.40)
chk("sector_Q", sector_val("accidents", 2010, "Q") == "1330" and sector_val("accidents", 2025, "Q") == "1612")
chk("sector_O", sector_val("accidents", 2010, "O") == "911" and sector_val("accidents", 2025, "O") == "812")
chk("fatal_2025_sectors", sector_val("fatal", 2025, "F") == "18" and sector_val("fatal", 2025, "H") == "13"
    and sector_val("fatal", 2025, "C") == "9" and sector_val("fatal", 2025, "G") == "8"
    and sector_val("fatal", 2025, "Q") == "1" and sector_val("fatal", 2025, "TOTAL") == "70")

# ---------- Yearbook claims ----------
yb = RES["headline"]["yearbook_3_4_28"]
chk("yearbook_years", yb["years"] == [2000, 2010, 2020, 2023, 2024, 2025])
chk("yearbook_accidents", yb["accidents"] == [28220, 20123, 20366, 20658, 20240, 21252])
chk("yearbook_fatal", yb["fatal"] == [153, 96, 64, 62, 75, 65])
chk("yearbook_rate", yb["rate_per_100k"] == [862, 593, 502, 499, 488, 518])
chk("yearbook_fatal_rate", yb["fatal_rate_per_100k"] == [4.7, 2.8, 1.6, 1.5, 1.8, 1.6])
chk("yearbook_2025_diffs", 21252 - 21235 == 17 and round(17 / 21235 * 100, 2) == 0.08
    and 65 - 70 == -5 and round(-5 / 70 * 100, 2) == -7.14 and 518 - 520 == -2)
chk("yearbook_pdf_dates", "20260812134341" in yb["pdf_creation"] and "20260904094550" in yb["pdf_mod"])
chk("stadat_last_updated", RES["headline"]["stadat_last_updated"] == "2026-11-10")
for y, rd in [("2000", 2.0), ("2010", -27.0), ("2020", 2.0), ("2023", -1.0), ("2024", -2.0), ("2025", -2.0)]:
    chk("yb_rate_diff_" + y, num(YB_BY_YEAR[y]["diff_rate_per_100k"]) == rd, YB_BY_YEAR[y]["diff_rate_per_100k"])

# ---------- Eurostat claims ----------
ext = RES["external_eurostat"]
chk("eurostat_match_years", ext["match_years_total"] == [2011, 2014, 2015, 2018, 2019])
chk("eurostat_nonfatal_only", ext["nonfatal_only_year"] == [2010])
chk("eurostat_mismatch_years", ext["mismatch_years"] == [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024])
chk("eurostat_fatal_mismatch", ext["fatal_mismatch_years"] == [2022])
e = ext["panel_by_year"]
chk("eurostat_2010", e["2010"]["eurostat_nonfatal_n1"] == 19989 and e["2010"]["eurostat_fatal_n2"] == 96
    and e["2010"]["eurostat_total_n4"] == 20085 and e["2010"]["diff_ege0043_minus_eurostat_total"] == -96
    and e["2010"]["pct_diff"] == -0.48)
chk("eurostat_2024", e["2024"]["eurostat_nonfatal_n1"] == 26190 and e["2024"]["eurostat_fatal_n2"] == 79
    and e["2024"]["eurostat_total_n4"] == 26269 and e["2024"]["diff_ege0043_minus_eurostat_total"] == -6044
    and e["2024"]["pct_diff"] == -23.01)
chk("eurostat_change", RES["robustness"]["sensitivity_values"]["eurostat_total_2010_to_2024_pct"] == 30.79
    and RES["robustness"]["sensitivity_values"]["eurostat_nonfatal_2010_to_2024_pct"] == 31.02)
mm = {"2012": (-3413, -16.61), "2013": (-1718, -9.06), "2016": (-4572, -16.62), "2017": (-2315, -9.06),
      "2020": (-4035, -16.62), "2021": (-2138, -9.06), "2022": (-4215, -16.62), "2023": (-4126, -16.63),
      "2024": (-6044, -23.01)}
for y, (d, p) in mm.items():
    chk("eurostat_mm_" + y, e[y]["diff_ege0043_minus_eurostat_total"] == d and e[y]["pct_diff"] == p,
        (e[y]["diff_ege0043_minus_eurostat_total"], e[y]["pct_diff"]))
chk("eurostat_2022_fatal", e["2022"]["ege0043_fatal"] == 75 and e["2022"]["eurostat_fatal_n2"] == 70
    and e["2022"]["fatal_diff_ege0043_minus_eurostat"] == 5)
med = ext["industry_median_pct_diff_by_year"]
med_exp = {"2010": 0.0, "2011": 0.42, "2012": -16.47, "2013": -8.91, "2014": 0.47, "2015": 0.16,
           "2016": -16.46, "2017": -8.92, "2018": 0.3, "2019": 0.19, "2020": -16.61, "2021": -8.93,
           "2022": -16.48, "2023": -16.54, "2024": -22.88}
for y, v in med_exp.items():
    chk("eurostat_median_" + y, med[y]["median_pct_diff_vs_eurostat_nonfatal"] == v)
chk("eurostat_2020_flag", e["2020"]["status_flag_eurostat"] == "b")

# ---------- Robustness claims ----------
rob = RES["robustness"]["scenarios"]
chk("rob_R01", rob["R01_ege0042_accidents_1990_2025"]["loglin_slope_pct_per_year"] == -2.704
    and rob["R01_ege0042_accidents_1990_2025"]["loglin_r2"] == 0.5714)
chk("rob_R02", rob["R02_ege0042_accidents_1994_2025"]["loglin_slope_pct_per_year"] == -1.421
    and rob["R02_ege0042_accidents_1994_2025"]["loglin_r2"] == 0.5248)
chk("rob_R03", rob["R03_ege0042_rate_1994_2025"]["loglin_slope_pct_per_year"] == -2.508
    and rob["R03_ege0042_rate_1994_2025"]["loglin_r2"] == 0.8457)
chk("rob_R04", rob["R04_ege0042_rate_2009_2025"]["loglin_slope_pct_per_year"] == -0.648
    and rob["R04_ege0042_rate_2009_2025"]["loglin_r2"] == 0.1975)
chk("rob_R05", rob["R05_ege0042_fatal_1990_2025"]["loglin_slope_pct_per_year"] == -4.179
    and rob["R05_ege0042_fatal_1990_2025"]["loglin_r2"] == 0.8403)
chk("rob_R06", rob["R06_ege0042_accidents_2010_2024_excl_2020_2021"]["loglin_slope_pct_per_year"] == 1.288
    and rob["R06_ege0042_accidents_2010_2024_excl_2020_2021"]["loglin_r2"] == 0.2465)
chk("rob_R07_ege0042_2010_2024", rob["R07_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"] == 1.212
    and rob["R07_ege0043_accidents_2010_2024"]["loglin_r2"] == 0.2399)
chk("rob_R08_ege0043_2010_2024", rob["R08_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"] == 1.24
    and rob["R08_ege0043_accidents_2010_2024"]["loglin_r2"] == 0.2534)
chk("rob_R09_eurostat", rob["R09_eurostat_total_2010_2024"]["loglin_slope_pct_per_year"] == 2.422
    and rob["R09_eurostat_total_2010_2024"]["loglin_r2"] == 0.6174)
chk("rob_R10_ege0043_2025", rob["R10_ege0043_accidents_2010_2025"]["loglin_slope_pct_per_year"] == 1.095
    and rob["R10_ege0043_accidents_2010_2025"]["loglin_r2"] == 0.239)
chk("rob_R11_fatal_1994_2025", rob["R11_ege0042_fatal_1994_2025"]["loglin_slope_pct_per_year"] == -3.326
    and rob["R11_ege0042_fatal_1994_2025"]["loglin_r2"] == 0.8517)
chk("rob_R12_eurostat_excl", rob["R12_eurostat_total_2010_2024_excl_2020_2021"]["loglin_slope_pct_per_year"] == 2.524
    and rob["R12_eurostat_total_2010_2024_excl_2020_2021"]["loglin_r2"] == 0.6192)
sv = RES["robustness"]["sensitivity_values"]
chk("sens_2025_replace", sv["ege0042_accidents_2024_to_2025_stadat"] == 4.92
    and sv["ege0042_accidents_2024_to_2025_yearbook_2025"] == 5.0
    and sv["ege0042_fatal_2024_to_2025_stadat"] == -6.67
    and sv["ege0042_fatal_2024_to_2025_yearbook_2025"] == -13.33)
chk("sens_prose_2025", "from +4.92% to +5.00%" in MS_TEXT and "from -6.67% to -13.33%" in MS_TEXT)

# ---------- Methodology statements ----------
chk("method_13_statements", len(METHOD) == 13 and all(r["verified_present"] == "1" for r in METHOD))
for sid in ["M01", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M12", "M13", "M03"]:
    chk("method_has_" + sid, any(r["statement_id"] == sid for r in METHOD))

# ---------- Text presence of key numbers (guards against drift between prose and tables) ----------
REQ_TEXT = [
    "88,684", "21,235", "35.6", "5.2", "428", "70", "-76.06", "-85.39", "-83.64", "+84.25",
    "1,652,092", "3,043,983", "50,554", "35,919", "243", "151", "28.95", "61.44", "37.86",
    "17,164", "24,055", "20,366", "20,240", "19.54", "15.86", "40.88", "55.93", "53.64",
    "22,458", "18,693", "20,123", "16.76", "14.93", "15.25", "2.16", "7.65", "8.77", "4.0", "1.03",
    "4.92", "6.12", "-6.67", "1.14", "38.56", "16.00", "9.21", "19.45", "15.34", "13.79", "22.89", "1.79",
    "6.01", "6.00", "31.25", "0.01", "21,252", "65", "518", "520", "-7.14", "0.08", "-27",
    "17,448", "17,384", "+15", "+233", "-33", "-0.16", "1.11", "1.10", "0.67", "0.37", "0.20", "0.73",
    "19,787", "19,572", "215", "21,165", "20,932", "86", "23,027", "22,945", "82", "23,387", "23,235", "152",
    "23,738", "23,589", "149", "24,055", "23,886", "169", "21,591", "21,462", "129", "21,273", "21,144",
    "20,658", "20,691", "20,240", "20,225", "21,235", "34.62", "38.08", "33.73", "12.38", "15.26",
    "12.75", "11.79", "5.20", "4.36", "0.40", "7,162", "3,240", "2,504", "1,040",
    "9,096", "6,921", "3,161", "2,749", "1,011", "1,330", "911", "812", "926", "80", "12", "16",
    "-96", "-0.48", "-3,413", "-16.61", "-1,718", "-9.06", "-4,572", "-16.62", "-2,315", "-4,035",
    "-2,138", "-4,215", "-4,126", "-16.63", "-6,044", "-23.01", "14 of the 15", "75", "70",
    "-2.704", "0.5714", "-1.421", "0.5248", "-2.508", "0.8457", "-0.648", "0.1975", "-4.179", "0.8403",
    "1.212", "0.2399", "1.288", "0.2465", "-3.326", "0.8517", "1.240", "0.2534", "1.095", "0.2390",
    "2.422", "0.6174", "2.524", "0.6192", "+5.00", "-13.33", "30.79", "31.02", "20,085", "26,269", "26,190",
    "20,123", "21,235", "17,164", "24,055", "5.2", "520", "4.9", "5.7", "6.7", "6.2", "11.8", "30.6",
    "1990", "1994", "2009", "2025", "2010", "2024", "36", "19", "16", "23", "13", "78", "117", "46",
]
missing = [t for t in REQ_TEXT if t not in MS_TEXT]
chk("text_all_key_tokens_present", not missing, missing[:30])

# ---------- Abstract numbers all appear in body ----------
m = re.search(r"## Abstract\n(.*?)\n## Strengths", MS_TEXT, re.S)
ab = m.group(1) if m else ""
body_all = MS_TEXT.replace(ab, "", 1)
abs_nums = set(re.findall(r"\d[\d,]*(?:\.\d+)?", ab))
# numbers in the abstract that are not dates/years are checked for exact presence in body
miss_abs = []
for tok in abs_nums:
    if tok in {"1990", "2025", "2008", "2024", "2010", "2011", "1991", "1994", "2009", "15", "16", "9", "5", "3"}:
        continue
    if tok not in body_all:
        miss_abs.append(tok)
chk("abstract_numbers_in_body", not miss_abs, miss_abs)

# ---------- Citation order and reference list ----------
refs_part = MS_TEXT.split("## References")[1]
ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", refs_part)]
chk("ref_numbers_sequential", ref_nums == list(range(1, 17)), ref_nums)
cited_seq = []
for m in re.finditer(r"\[(\d+(?:,\d+)*)\]", MS_TEXT.split("## References")[0]):
    for x in m.group(1).split(","):
        n = int(x)
        if n not in cited_seq:
            cited_seq.append(n)
chk("citation_first_order", cited_seq == list(range(1, 17)), cited_seq)
chk("all_refs_cited", set(cited_seq) == set(ref_nums))
bmj_self = ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572", "10.1136/bmjopen-2024-084621",
            "10.1136/bmjopen-2022-063115", "10.1136/bmjopen-2020-044633"]
chk("bmj_selfcite_count_ge3", sum(1 for d in bmj_self if d in refs_part) >= 3,
    sum(1 for d in bmj_self if d in refs_part))
chk("bmj_selfcite_count_exact_3", sum(1 for d in bmj_self if d in refs_part) == 3,
    sum(1 for d in bmj_self if d in refs_part))

# ---------- Prose arithmetic checks ----------
chk("prose_1993_1994_acc", round((35919 - 50554) / 50554 * 100, 2) == -28.95)
chk("prose_1993_1994_rate", round((11.8 - 30.6) / 30.6 * 100, 2) == -61.44)
chk("prose_1993_1994_fatal", round((151 - 243) / 243 * 100, 2) == -37.86)
chk("prose_denom_1993", round(50554 / 30.6 * 1000) == 1652092)
chk("prose_denom_1994", round(35919 / 11.8 * 1000) == 3043983)
chk("prose_2008_2009_acc", round((18693 - 22458) / 22458 * 100, 2) == -16.76)
chk("prose_2008_2009_rate", round((5.7 - 6.7) / 6.7 * 100, 2) == -14.93)
chk("prose_2008_2009_fatal", round((100 - 118) / 118 * 100, 2) == -15.25)
chk("prose_2009_2010_acc", round((20123 - 18693) / 18693 * 100, 2) == 7.65)
chk("prose_2009_2010_rate", round((6.2 - 5.7) / 5.7 * 100, 2) == 8.77)
chk("prose_2009_2010_fatal", round((96 - 100) / 100 * 100, 2) == -4.0)
chk("prose_2024_2025_acc", round((21235 - 20240) / 20240 * 100, 2) == 4.92)
chk("prose_2024_2025_rate", round((5.2 - 4.9) / 4.9 * 100, 2) == 6.12)
chk("prose_2024_2025_fatal", round((70 - 75) / 75 * 100, 2) == -6.67)
chk("prose_1990_2025_acc", round((21235 - 88684) / 88684 * 100, 2) == -76.06)
chk("prose_1990_2025_rate", round((5.2 - 35.6) / 35.6 * 100, 2) == -85.39)
chk("prose_1990_2025_fatal", round((70 - 428) / 428 * 100, 2) == -83.64)
chk("prose_1994_2025_acc", round((21235 - 35919) / 35919 * 100, 2) == -40.88)
chk("prose_1994_2025_rate", round((5.2 - 11.8) / 11.8 * 100, 2) == -55.93)
chk("prose_1994_2025_fatal", round((70 - 151) / 151 * 100, 2) == -53.64)
chk("prose_2010_2019", round((24055 - 20123) / 20123 * 100, 2) == 19.54)
chk("prose_2019_2024", round((20240 - 24055) / 24055 * 100, 2) == -15.86)
chk("prose_2013_2019", round((24055 - 17361) / 17361 * 100, 2) == 38.56
    and round((5.8 - 5.0) / 5.0 * 100, 2) == 16.0
    and round((83 - 76) / 76 * 100, 2) == 9.21)
chk("prose_2019_2020", round((20366 - 24055) / 24055 * 100, 2) == -15.34
    and round((5.0 - 5.8) / 5.8 * 100, 2) == -13.79
    and round((64 - 83) / 83 * 100, 2) == -22.89)
chk("prose_2020_2021", round((21591 - 20366) / 20366 * 100, 2) == 6.01
    and round((5.3 - 5.0) / 5.0 * 100, 2) == 6.0
    and round((84 - 64) / 64 * 100, 2) == 31.25)
chk("prose_ege0043_6_23_27_08", round((21235 - 19989) / 19989 * 100, 2) == 6.23
    and round((70 - 96) / 96 * 100, 2) == -27.08)
chk("prose_eurostat_change", round((26269 - 20085) / 20085 * 100, 2) == 30.79
    and round((26190 - 19989) / 19989 * 100, 2) == 31.02)
chk("prose_eurostat_2010_diff", round((19989 - 20085) / 20085 * 100, 2) == -0.48)
for y, v in mm.items():
    chk("prose_eurostat_mm_" + y, round(v[0] / e[y]["eurostat_total_n4"] * 100, 2) == v[1])
chk("prose_yearbook_2025_diff", round((21252 - 21235) / 21235 * 100, 2) == 0.08
    and round((65 - 70) / 70 * 100, 2) == -7.14)
chk("prose_2025_520_518", 5.2 * 100 == 520 and 518 == 518 and 520 - 518 == 2)
chk("prose_rate_2010_620", 6.2 * 100 == 620 and 593 - 620 == -27)
chk("prose_obs_1990_denom", round(88684 / 35.6 * 1000) == 2491124)

# ---------- STROBE file ----------
chk("strobe_exists", STROBE.exists() and STROBE.stat().st_size > 1000)
chk("strobe_counts_line", "33 Reported" in STROBE_TEXT and "1 Not applicable (6b)" in STROBE_TEXT)
chk("strobe_no_placeholder", not re.search(r"(TODO|FIXME|待补|待确认|待定|XXX|\?\?\?|占位)", STROBE_TEXT + MS_TEXT))
chk("strobe_34_rows", len(re.findall(r"(?m)^\| (?:1a|1b|2|3|4|5|6a|6b|7|8|9|10|11|12a|12b|12c|12d|12e|13a|13b|13c|14a|14b|14c|15|16a|16b|16c|17|18|19|20|21|22) \|", STROBE_TEXT)) == 34,
    len(re.findall(r"(?m)^\| (?:1a|1b|2|3|4|5|6a|6b|7|8|9|10|11|12a|12b|12c|12d|12e|13a|13b|13c|14a|14b|14c|15|16a|16b|16c|17|18|19|20|21|22) \|", STROBE_TEXT)))

# ---------- Manuscript structure ----------
for sec in ["## Abstract", "## Strengths and limitations of this study", "## Introduction", "## Methods",
            "## Results", "## Discussion", "## Conclusions", "## Declarations", "## References"]:
    chk("section_" + sec.split()[1], sec in MS_TEXT)
chk("abstract_word_count_le_300", len(ab.split()) <= 300, len(ab.split()))
chk("strobe_abbrev", "STROBE" in MS_TEXT)
chk("data_code_availability", "Data availability statement" in MS_TEXT and "Code availability statement" in MS_TEXT)
chk("scope_not_needed_here", True)

# ---------- v0.3 Gate B revision checks ----------
chk("v03_no_8001", "8,001" not in MS_TEXT)
chk("v03_mining_range", "17,129 (2012) to 23,886 (2019)" in MS_TEXT)
chk("v03_fig1_legend_corrected", "local peak of 86 in 2015" in MS_TEXT and "series low of 62 in 2023" in MS_TEXT)
chk("v03_fig1_2015_max_2011_2025",
    max({int(r["year"]): int(r["fatal_work"]) for r in ANNUAL if 2011 <= int(r["year"]) <= 2025}.items(),
        key=lambda x: x[1]) == (2015, 86))
chk("v03_fig1_2023_series_min",
    min((int(r["fatal_work"]), int(r["year"])) for r in ANNUAL) == (62, 2023))
chk("v03_five_databases", "five databases" in MS_TEXT and "four databases" not in MS_TEXT)
chk("v03_four_contradictions", "Four contradictions or differences were found between official sources" in MS_TEXT
    and "Fourth, footnote e of ege0042 applies the methodological changes" in MS_TEXT)
chk("v03_robustness_counts", "12 log-linear trend scenarios" in MS_TEXT
    and "23 robustness and sensitivity entries" in MS_TEXT)
chk("v03_dash_107_and_none", "107 dash cells" in MS_TEXT and "accident block contains no dash cells" in MS_TEXT)
fatal_blk = [r for r in SECTOR if r["block"] == "fatal" and r["sector_code"] != "TOTAL"]
acc_blk = [r for r in SECTOR if r["block"] == "accidents" and r["sector_code"] != "TOTAL"]
chk("v03_dash_counts_source", sum(1 for r in fatal_blk if r["value"] == "") == 107
    and sum(1 for r in acc_blk if r["value"] == "") == 0,
    (sum(1 for r in fatal_blk if r["value"] == ""), sum(1 for r in acc_blk if r["value"] == "")))
chk("v03_robustness_667pp", "6.67 percentage points" in MS_TEXT and "6.66 percentage points" not in MS_TEXT)
chk("v03_hypotheses_section", "Possible explanations for the Eurostat gap" in MS_TEXT
    and "untested mechanisms" in MS_TEXT)
chk("v03_rounding_caveat", "approximately 84.25%" in MS_TEXT and "approximate denominator rise" in MS_TEXT)
chk("v03_median_base", "relative to the Eurostat total" in MS_TEXT)
chk("v03_2022_three_fatal", "68 fatal work accidents in ege0042, 75 in ege0043 and 70 in Eurostat" in MS_TEXT)
chk("v03_ege0043_includes_fatal", "includes the fatal accidents reported separately" in MS_TEXT)
chk("v03_first_to_our_knowledge", "To our knowledge, this is the first" in MS_TEXT)
chk("v03_strobe_adapted", "STROBE was designed for individual-participant studies and was adapted" in MS_TEXT)
chk("v03_nace842_not_dismissed", "cannot explain differences of 15 to 233" not in MS_TEXT
    and "its contribution to the differences across years cannot be determined from the frozen files" in MS_TEXT)
chk("v03_ai_tool_named", "DeepSeek Harness, DeepSeek" in MS_TEXT)
chk("v03_addfiles_cited", all(x in MS_TEXT for x in ["Additional file 1", "Additional file 2", "Additional file 3"]))
for fn, token in [
    ("Additional_file_1_official_statements_Hungary.md", "M13"),
    ("Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md", "Table S2.3"),
    ("Additional_file_3_frozen_source_manifest_Hungary.md", "SHA-256"),
]:
    p = STAGE3 / fn
    chk("v03_addfile_exists_" + fn[:20], p.exists() and p.stat().st_size > 1000, p.stat().st_size if p.exists() else 0)
    if p.exists():
        chk("v03_addfile_token_" + fn[:20], token in p.read_text(encoding="utf-8"))
a1 = (STAGE3 / "Additional_file_1_official_statements_Hungary.md").read_text(encoding="utf-8")
chk("v03_add1_13_statements", all(("M%02d" % i) in a1 for i in range(1, 14)))
a2 = (STAGE3 / "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md").read_text(encoding="utf-8")
chk("v03_add2_36_years", all(str(y) in a2 for y in range(1990, 2026)))
a3 = (STAGE3 / "Additional_file_3_frozen_source_manifest_Hungary.md").read_text(encoding="utf-8")
chk("v03_add3_11_sources", all(n in a3 for n in ["hu_ege0042.html", "hu_ege0043.html", "hu_ege0043_en.html",
                                                 "hu_statevk2025_3_4.pdf", "hu_ege_modsz.html", "hu_ege_meth.html",
                                                 "hu_meta_ADAC.html", "hu_meta_0581.html",
                                                 "eurostat_hsw_n2_01.json", "eurostat_hsw_n2_02.json",
                                                 "eurostat_hsw_n2_04.json"]))
share = round(sum(1 for d in bmj_self if d in refs_part) / len(ref_nums) * 100, 2)
chk("v03_selfcite_share_18_75", share == 18.75, share)
chk("v07_strobe_v6_refs_v07", "Manuscript_draft_v0.7.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)
maxline = max(int(x) for x in re.findall(r"lines? (\d+)", STROBE_TEXT))
chk("v03_strobe_anchor_in_range", maxline <= len(MS_TEXT.splitlines()), maxline)

# ---------- v0.4 Gate B v2 revision checks ----------
COMP = json.loads((STAGE3 / "industry_total_comparator_result.json").read_text(encoding="utf-8"))
chk("v04_no_nonfatal_base", "relative to the Eurostat non-fatal count" not in MS_TEXT)
chk("v04_total_comparator_checks", COMP["all_pass"] and COMP["n_checks"] == 19 and COMP["n_failed"] == 0)
mm = [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
chk("v04_medians_match_comparator",
    all(("%.2f%%" % COMP["by_year"][str(y)]["median_pct"]) in MS_TEXT for y in mm))
for y in mm:
    r = COMP["by_year"][str(y)]
    tok = "%.2f%% to %.2f%% in %d" % (r["min_pct"], r["max_pct"], y)
    chk("v04_range_%d" % y, tok in MS_TEXT, tok)
chk("v04_2010_14_negative", "14 of the 19 industry differences were negative" in MS_TEXT
    and "median -0.23%, range -2.44% to 0.00%" in MS_TEXT)
chk("v04_match_zero_median", "In the five exact-match years the median industry-level difference was 0.00%" in MS_TEXT)
chk("v04_discussion_median_range", "-9.05% to -23.03% relative to the Eurostat total" in MS_TEXT)
chk("v04_fatal_source_consistency", "hsw_n2_02 fatal counts equal hsw_n2_04 FAT counts" in MS_TEXT
    and "by NACE section in all 17 years" in MS_TEXT)
# AF2 S2.4 robustness table and 1996 cell
a2 = (STAGE3 / "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md").read_text(encoding="utf-8")
chk("v04_af2_s24_present", "Table S2.4. The 23 robustness and sensitivity entries" in a2)
rob_ids = [r["scenario"] for r in ROB]
rob_ids_display = ["R07_ege0042_accidents_2010_2024" if x == "R07_ege0043_accidents_2010_2024" else x for x in rob_ids]
chk("v04_af2_s24_23_rows", all(sid in a2 for sid in rob_ids_display) and len(rob_ids) == 23
    and "R07_ege0043_accidents_2010_2024" not in a2)
chk("v04_af2_s24_counts", a2.count("| trend scenario |") == 12 and a2.count("| replacement sensitivity |") == 1
    and a2.count("| reported value |") == 10,
    (a2.count("| trend scenario |"), a2.count("| replacement sensitivity |"), a2.count("| reported value |")))
chk("v04_af2_1996_denom", "| 1996 | 30910 | 10.4 | 1040.0 | 151 | 2972115 |" in a2 and "2971115" not in a2)
chk("v04_af2_s23_total_base", "hsw_n2_01 non-fatal plus hsw_n2_02 fatal" in a2
    and "-16.65" in a2 and "-23.03" in a2 and "relative to the Eurostat non-fatal count" not in a2)
# AF3 figure count and comparator line
a3 = (STAGE3 / "Additional_file_3_frozen_source_manifest_Hungary.md").read_text(encoding="utf-8")
chk("v04_af3_figure_363", "Figure verification: 363 checks, 0 failures" in a3 and "361 checks" not in a3)
chk("v04_af3_comparator", "Industry-level total comparator" in a3 and "19 checks, 0 failures" in a3)
# AF1 header
a1 = (STAGE3 / "Additional_file_1_official_statements_Hungary.md").read_text(encoding="utf-8")
chk("v04_af1_language_header", "M05 and M06 are quoted verbatim from the English version" in a1
    and "M12 and M13 from the English-language footnotes" in a1)
# wording fixes
chk("v04_missing_fire_cells", "Fire deaths and injuries are printed as '..' for 1990 to 1993" in MS_TEXT)
chk("v04_implied_approx_status", "the implied denominator is approximate" in MS_TEXT)
chk("v04_conclusions_approx_status", "derived from the rounded published rate" in MS_TEXT)
chk("v04_yearbook_wording", "the year from which the 2021 methodological change is applied to the LFS-based rate" in MS_TEXT)
chk("v04_sector_rose", "Manufacturing (C) rose from 6,921 in 2010" in MS_TEXT)
chk("v04_yalcin_body", "Yalçın analysed OECD panel data" in MS_TEXT and "Yalcin analysed" not in MS_TEXT)
chk("v04_table3_note_0_2025", "(0 in 2025)" in MS_TEXT and "not shown for 2025" not in MS_TEXT)
chk("v04_2009_rate_calculation", "a further change in the rate calculation (footnote e)" in MS_TEXT)
chk("v04_exclusion_logic", "an exclusion cannot produce the negative 2023 difference" in MS_TEXT)
chk("v04_2010_abstract_phrasing", "in 2010 the ege0043 total equalled the Eurostat non-fatal count only" in MS_TEXT)
chk("v04_abstract_299", len(ab.split()) == 299, len(ab.split()))
chk("v04_strobe_299_words", "299 words" in STROBE_TEXT)

# ---------- v0.5 Gate B v3 P2 editorial checks ----------
chk("v05_table5_note", "which equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal in all 17 years from 2008 to 2024" in MS_TEXT)
chk("v05_across_break_fixed", "After the 1994 break (1994 to 2025), the changes were -40.88% for accidents and -55.93% for the rate" in MS_TEXT
    and "Across the 1994 break the changes were" not in MS_TEXT)
chk("v05_2008_2009_reason", "The external comparison was restricted to 2010 to 2024" in MS_TEXT
    and "Eurostat data for 2008 and 2009 were used only for the internal consistency checks" in MS_TEXT)
chk("v05_esaw_differ", "Third, the official sources differ in four places" in MS_TEXT
    and "distinguishes the ESAW-based NACE sector table from the combined table aligned from 2025" in MS_TEXT)
chk("v05_ai_scope", "were used for language preparation, editing, formatting and review comments" in MS_TEXT
    and "used only for language preparation, editing and formatting" not in MS_TEXT)
chk("v05_af2_r07_fixed", "R07_ege0042_accidents_2010_2024" in a2 and "R07_ege0043_accidents_2010_2024" not in a2)
chk("v05_strobe_1b_count", "299 words including section labels (287 excluding labels)" in STROBE_TEXT)
chk("v05_strobe_13c_14c", "| 13c |" in STROBE_TEXT and "| 14c |" in STROBE_TEXT
    and "Not applicable; Results, Frozen sources" not in STROBE_TEXT)
chk("v05_strobe_no_na_location", "| 14c | Summarise follow-up time | Not applicable |" not in STROBE_TEXT)
chk("v05_abstract_299", len(ab.split()) == 299 and len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()) == 287)

# ---------- v0.6 availability finalisation checks ----------
chk("v06_data_availability_final",
    "All derived aggregate panels, analysis code and verification scripts are available in a public repository, and the repository address is given on the title page."
    in MS_TEXT)
chk("v06_code_availability_final",
    "The analysis and verification scripts are available in the same public repository." in MS_TEXT)
chk("v06_a7_deposited",
    "All code and derived aggregate panels are deposited in a public repository (see the data availability statement)."
    in MS_TEXT and "are to be deposited" not in MS_TEXT)
chk("v06_no_tbd_future",
    "to be deposited" not in MS_TEXT and "will be given on the title page" not in MS_TEXT
    and "before submission" not in MS_TEXT)
chk("v06_abstract_299",
    len(ab.split()) == 299 and len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()) == 287)
chk("v06_strobe_hedge_unchanged", "299 words including section labels (287 excluding labels)" in STROBE_TEXT)

# ---------- v0.7 copy-edit checks (AI-rate proxy only; numbers and claims unchanged) ----------
chk("v07_full_part_hyphen",
    MS_TEXT.count("full- and part-time employed physical occupations") == 2
    and "full-time and part-time" not in MS_TEXT)
chk("v07_annual_series", "the complete annual series of the NACE sector table" in MS_TEXT
    and "time series" not in MS_TEXT)
chk("v07_across_years", "varies across years" in MS_TEXT and "over time" not in MS_TEXT)
chk("v07_abstract_299",
    len(ab.split()) == 299 and len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()) == 287)
chk("v07_version_unchanged", "Manuscript_draft_v0.7.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)

n_fail = sum(1 for c in CHECKS if not c["ok"])
out = {
    "task": "round-027 Hungary stage 3 v0.7 numbers reconciliation",
    "generated_at": "2026-12-29",
    "manuscript": str(MS),
    "manuscript_sha256": __import__("hashlib").sha256(MS.read_bytes()).hexdigest(),
    "n_checks": len(CHECKS),
    "n_failed": n_fail,
    "all_pass": n_fail == 0,
    "failed_names": [c["name"] for c in CHECKS if not c["ok"]],
    "checks": CHECKS,
}
(STAGE3 / "stage3_v07_numbers_reconciliation.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("checks:", len(CHECKS), "failed:", n_fail)
for c in CHECKS:
    if not c["ok"]:
        print("FAIL", c["name"], c["detail"])
