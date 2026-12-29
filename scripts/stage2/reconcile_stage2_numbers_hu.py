# -*- coding: utf-8 -*-
"""round-027 Hungary stage 2: numbers reconciliation across results JSON and docs."""
import os
import json
import sys
import io
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
STAGE2 = os.path.join(PIPE, "阶段2-B-匈牙利工作事故统计测量审计")
res = json.load(open(os.path.join(STAGE2, "results_stage2.json"), encoding="utf-8"))

CHECKS = []


def chk(name, cond, detail=""):
    CHECKS.append({"name": name, "ok": bool(cond), "detail": str(detail)[:300] if detail else ""})


def norm(s):
    return s.replace("\u2212", "-").replace("\u2013", "-").replace("−", "-")


docs = {}
for fn in ["分析计划.md", "数据字典.md", "结果.md", "独立复核记录.md"]:
    p = os.path.join(STAGE2, fn)
    docs[fn] = norm(open(p, encoding="utf-8").read())

# 1. 算术恒等式
h = res["headline"]
x = h["ege0042_1990_2025_changes"]
chk("e2e_1990_denom", round(88684 / 35.6 * 1000) == 2491124, round(88684 / 35.6 * 1000))
chk("e2e_1994_denom_change", round((3043983 - 1652092) / 1652092 * 100, 2) == 84.25)
chk("e2e_1990_2025_all", x["accidents_1990_2025_pct"] == -76.06 and x["rate_1990_2025_pct"] == -85.39 and x["fatal_1990_2025_pct"] == -83.64)
chk("e2e_2010_2019", round((24055 - 20123) / 20123 * 100, 2) == 19.54)
chk("e2e_2019_2024", round((20240 - 24055) / 24055 * 100, 2) == -15.86)
chk("yb_2025_diffs", 21252 - 21235 == 17 and 65 - 70 == -5 and 518 - 520 == -2)
chk("yb_2010_rate_diff", 593 - 620 == -27)
r = res["reconciliation"]["by_year"]
diffs = [r[str(y)]["diff_42_minus_43"] for y in range(2010, 2025)]
chk("recon_min_max", min(diffs) == -33 and max(diffs) == 233 and diffs.count(-33) == 1)
chk("recon_neg_only_2023", [2010 + i for i, d in enumerate(diffs) if d < 0] == [2023])
fatal_diffs = [r[str(y)]["fatal_diff"] for y in range(2010, 2026)]
chk("recon_fatal_9_nonzero", sum(1 for d in fatal_diffs if d != 0) == 9 and r["2013"]["fatal_diff"] == 21 and r["2022"]["fatal_diff"] == -7)
gaps = [r[str(y)]["closure_gap"] for y in range(2010, 2026)]
chk("closure_sum_minus18", sum(gaps) == -18 and min(gaps) == -6 and [2010 + i for i, g in enumerate(gaps) if g != 0] == [2011, 2014, 2015, 2017, 2019, 2023, 2024])
chk("closure_sum_display", len(gaps) == 16)

e = res["external_eurostat"]["panel_by_year"]
chk("euro_2012_diff", e["2012"]["diff_ege0043_minus_eurostat_total"] == -3413 and e["2012"]["pct_diff"] == -16.61)
chk("euro_2024_diff", e["2024"]["diff_ege0043_minus_eurostat_total"] == -6044 and e["2024"]["pct_diff"] == -23.01)
chk("euro_2013_diff", e["2013"]["diff_ege0043_minus_eurostat_total"] == -1718 and e["2013"]["pct_diff"] == -9.06)
chk("euro_2022_fatal5", e["2022"]["fatal_diff_ege0043_minus_eurostat"] == 5 and e["2022"]["ege0043_fatal"] == 75 and e["2022"]["eurostat_fatal_n2"] == 70)
chk("euro_match5", res["external_eurostat"]["match_years_total"] == [2011, 2014, 2015, 2018, 2019])
chk("euro_mismatch9", len(res["external_eurostat"]["mismatch_years"]) == 9)
chk("euro_nonfatal_only_2010", res["external_eurostat"]["nonfatal_only_year"] == [2010] and e["2010"]["diff_ege0043_minus_eurostat_total"] == -96)

rob = res["robustness"]["scenarios"]
chk("rob_R01", rob["R01_ege0042_accidents_1990_2025"]["loglin_slope_pct_per_year"] == -2.704 and rob["R01_ege0042_accidents_1990_2025"]["loglin_r2"] == 0.5714)
chk("rob_R02", rob["R02_ege0042_accidents_1994_2025"]["loglin_slope_pct_per_year"] == -1.421)
chk("rob_R03", rob["R03_ege0042_rate_1994_2025"]["loglin_slope_pct_per_year"] == -2.508 and rob["R03_ege0042_rate_1994_2025"]["loglin_r2"] == 0.8457)
chk("rob_R04", rob["R04_ege0042_rate_2009_2025"]["loglin_slope_pct_per_year"] == -0.648)
chk("rob_R05", rob["R05_ege0042_fatal_1990_2025"]["loglin_slope_pct_per_year"] == -4.179 and rob["R05_ege0042_fatal_1990_2025"]["loglin_r2"] == 0.8403)
chk("rob_R06", rob["R06_ege0042_accidents_2010_2024_excl_2020_2021"]["loglin_slope_pct_per_year"] == 1.288)
chk("rob_R07", rob["R07_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"] == 1.212)
chk("rob_R08", rob["R08_ege0043_accidents_2010_2024"]["loglin_slope_pct_per_year"] == 1.24)
chk("rob_R09", rob["R09_eurostat_total_2010_2024"]["loglin_slope_pct_per_year"] == 2.422 and rob["R09_eurostat_total_2010_2024"]["loglin_r2"] == 0.6174)
chk("rob_R10", rob["R10_ege0043_accidents_2010_2025"]["loglin_slope_pct_per_year"] == 1.095)
chk("rob_R11", rob["R11_ege0042_fatal_1994_2025"]["loglin_slope_pct_per_year"] == -3.326 and rob["R11_ege0042_fatal_1994_2025"]["loglin_r2"] == 0.8517)
chk("rob_R12", rob["R12_eurostat_total_2010_2024_excl_2020_2021"]["loglin_slope_pct_per_year"] == 2.524)
sens = res["robustness"]["sensitivity_values"]
chk("sens_2025_replace", sens["ege0042_accidents_2024_to_2025_stadat"] == 4.92 and sens["ege0042_accidents_2024_to_2025_yearbook_2025"] == 5.0 and sens["ege0042_fatal_2024_to_2025_stadat"] == -6.67 and sens["ege0042_fatal_2024_to_2025_yearbook_2025"] == -13.33)
chk("sens_2010_2025_e43", sens["ege0043_accidents_2010_to_2025_pct"] == 6.23 and sens["ege0043_fatal_2010_to_2025_pct"] == -27.08)
chk("sens_euro_2010_2024", sens["eurostat_total_2010_to_2024_pct"] == 30.79 and sens["eurostat_nonfatal_2010_to_2024_pct"] == 31.02)

# 2. 文档数字出现核对
REQ_DOC_TOKENS = {
    "结果.md": ["88,684", "21,235", "35.6", "5.2", "428", "70", "-76.06", "-85.39", "-83.64", "+84.25",
              "1,652,092", "3,043,983", "50,554", "35,919", "+134", "+233", "-33", "-1,718", "-6,044",
              "-16.61", "-23.01", "-9.06", "21,252", "65", "518", "17", "-27", "117", "78"],
    "分析计划.md": ["1990", "2025", "2010", "16", "19", "13", "23", "-1,718", "-6,044", "-9.06", "-23.01", "2026 年 11 月 10 日", "2026 年 8 月 12 日"],
    "数据字典.md": ["36", "960", "16", "6", "13", "15", "23", "117", "78", "178,211", "47,934", "240,988", "67,590"],
    "独立复核记录.md": ["78", "117", "0.17", "-1,718", "-6,044", "-33", "+233", "2022", "21,252", "65", "518"],
}
for fn, toks in REQ_DOC_TOKENS.items():
    miss = [t for t in toks if t not in docs[fn]]
    chk("doc_tokens_" + fn, not miss, {"missing": miss})
chk("docs_have_no_placeholder_words",
    all(not re.search(r"(TODO|FIXME|待补|待确认|待定|XXX|\?\?\?|占位)", docs[fn]) for fn in docs))
# 3. 文档之间的关键数字一致
for token in ["21,235", "21,252", "518", "-1,718", "-6,044", "117", "78"]:
    chk("cross_doc_token_" + token, all(token in docs[fn] for fn in ["结果.md", "独立复核记录.md"]), token)

n_fail = sum(1 for c in CHECKS if not c["ok"])
out = {
    "task": "round-027 Hungary stage 2 numbers reconciliation",
    "n_checks": len(CHECKS),
    "n_failed": n_fail,
    "all_pass": n_fail == 0,
    "checks": CHECKS,
    "failed_names": [c["name"] for c in CHECKS if not c["ok"]],
}
with open(os.path.join(STAGE2, "stage2_numbers_reconciliation.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("reconcile checks:", len(CHECKS), "failed:", n_fail)
for c in CHECKS:
    if not c["ok"]:
        print("FAIL", c["name"], c["detail"])
