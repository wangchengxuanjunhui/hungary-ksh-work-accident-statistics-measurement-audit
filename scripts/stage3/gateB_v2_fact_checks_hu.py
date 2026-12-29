# -*- coding: utf-8 -*-
"""Deterministic adjudication checks for Gate B v2 (v0.3 reviews) and v0.4 fixes."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
OUT = Path(__file__).resolve().parent
V03 = S3 / "Manuscript_draft_v0.3.md"
V04 = S3 / "Manuscript_draft_v0.4.md"
STROBE3 = S3 / "STROBE_checklist_en_v3_Hungary.md"
AF1 = S3 / "Additional_file_1_official_statements_Hungary.md"
AF2 = S3 / "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md"
AF3 = S3 / "Additional_file_3_frozen_source_manifest_Hungary.md"
COMP = json.loads((S3 / "industry_total_comparator_result.json").read_text(encoding="utf-8"))
REC = json.loads((S3 / "stage3_v04_numbers_reconciliation.json").read_text(encoding="utf-8"))
GATES = json.loads((S3 / "stage3_v04_doc_gates_hu.json").read_text(encoding="utf-8"))
META = json.loads((S3 / "gateB_hu_v2_meta.json").read_text(encoding="utf-8"))


def main():
    t3 = V03.read_text(encoding="utf-8")
    t4 = V04.read_text(encoding="utf-8")
    s3 = STROBE3.read_text(encoding="utf-8")
    a1 = AF1.read_text(encoding="utf-8")
    a2 = AF2.read_text(encoding="utf-8")
    a3 = AF3.read_text(encoding="utf-8")
    checks = []

    def ck(label, cond, detail=""):
        checks.append({"label": label, "pass": bool(cond), "detail": detail})

    # hashes
    ck("v03_sha256", hashlib.sha256(V03.read_bytes()).hexdigest() ==
       "7368670383c12bfef6e95f8119772aa033f2e6111d4c36d807b95e9248308406")
    ck("v04_sha256", hashlib.sha256(V04.read_bytes()).hexdigest() ==
       "8eeac8bed42c1b453a28dc594b0534e01ab3fb20b7b454fbef06e314347a445f")

    # vendor meta and P0 adjudication
    ck("v2_four_vendors_ok", list(META.keys()) == ["deepseek", "glm", "seed", "ling"]
       and all(META[k]["ok"] for k in META))
    for k in ["deepseek", "glm", "seed", "ling"]:
        txt = (S3 / f"gateB_hu_v2_{k}_text.txt").read_text(encoding="utf-8")
        m = re.search(r"P0_REMAINS[:*\s]+(yes|no)", txt, re.I)
        ck("v2_p0_remains_no_" + k, m is not None and m.group(1).lower() == "no", m.group(1) if m else None)
        if k == "ling":
            # Ling self-reported one P0 wording item (denominator precision) but P0_REMAINS no; adjudicated in v0.4
            ck("v2_ling_reported_p0_wording", "P0 (Must fix" in txt or "P0 (Fatal" in txt)
        else:
            ck("v2_p0_none_" + k, "P0: none" in txt or "P0** none" in txt or "P0: none**" in txt
               or "P0: none." in txt or "**P0: none**" in txt)
    # Seed: accept, no P1; DeepSeek/GLM: P0 none
    ck("seed_accept", "Accept" in (S3 / "gateB_hu_v2_seed_text.txt").read_text(encoding="utf-8"))

    # GLM P1-1: 1996 implied denominator is 2,972,115 (correct), not 2,971,115
    rows = list(csv.DictReader(open(S2 / "annual_ege0042_1990_2025.csv", encoding="utf-8")))
    r1996 = [r for r in rows if r["year"] == "1996"][0]
    ck("glm1996_arithmetic", int(r1996["accidents_total"]) == 30910 and float(r1996["rate_per_1000"]) == 10.4
       and round(30910 / 10.4 * 1000) == 2972115, round(30910 / 10.4 * 1000))
    ck("glm1996_af2_shows_2972115", "| 1996 | 30910 | 10.4 | 1040.0 | 151 | 2972115 |" in a2)
    ck("glm1996_no_2971115", "2971115" not in a2 and "2,971,115" not in a2)
    ck("glm1996_panel_value", r1996["implied_denominator"] == "2972115", r1996["implied_denominator"])

    # DeepSeek P1-1: industry comparator fixed to Eurostat total
    res2 = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
    stage2_keys = list(res2["external_eurostat"]["industry_median_pct_diff_by_year"]["2012"].keys())
    ck("stage2_old_metric_was_nonfatal", "median_pct_diff_vs_eurostat_nonfatal" in stage2_keys, stage2_keys)
    ck("v3_used_nonfatal_base", "relative to the Eurostat non-fatal count" in t3)
    ck("v4_uses_total_base", "relative to the Eurostat total" in t4
       and "relative to the Eurostat non-fatal count" not in t4)
    ck("comparator_all_pass", COMP["all_pass"] and COMP["n_checks"] == 19 and COMP["n_failed"] == 0)
    mm = [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
    ck("v4_medians_match", all(("%.2f%%" % COMP["by_year"][str(y)]["median_pct"]) in t4 for y in mm))
    ck("v4_ranges_match", all(("%.2f%% to %.2f%% in %d" % (
        COMP["by_year"][str(y)]["min_pct"], COMP["by_year"][str(y)]["max_pct"], y)) in t4 for y in mm))
    ck("v4_match_median_0", "In the five exact-match years the median industry-level difference was 0.00%" in t4)
    ck("v4_2010_14_negative", "14 of the 19 industry differences were negative" in t4
       and "median -0.23%, range -2.44% to 0.00%" in t4)
    ck("comparator_n4_consistency", any(c["name"] == "n4_total_equals_n1_plus_n2_all_industries_17y" and c["ok"]
                                        for c in COMP["checks"])
       and any(c["name"] == "n2_fatal_equals_n4_FAT_all_industries_17y" and c["ok"] for c in COMP["checks"]))

    # DeepSeek P1-2 / GLM P1-2: AF2 S2.4 lists all 23 robustness entries
    rob = list(csv.DictReader(open(S2 / "robustness_panel.csv", encoding="utf-8-sig")))
    ck("af2_s24_heading", "Table S2.4. The 23 robustness and sensitivity entries" in a2)
    ck("af2_s24_all_23_ids", all(r["scenario"] in a2 for r in rob) and len(rob) == 23)
    ck("af2_s24_kind_counts", a2.count("| trend scenario |") == 12 and a2.count("| replacement sensitivity |") == 1
       and a2.count("| reported value |") == 10)
    ck("v4_cites_s24", "Additional file 2" in t4 and "23 robustness and sensitivity entries" in t4)

    # GLM P2-3: sector direction fixed
    ck("v3_sector_fell", "Manufacturing (C) fell from 6,921 in 2010" in t3)
    ck("v4_sector_rose", "Manufacturing (C) rose from 6,921 in 2010" in t4
       and "and then fell to 7,162 in 2025" in t4)

    # GLM P2-4: 2010 equality phrasing
    ck("v4_2010_phrasing", "in 2010 the ege0043 total equalled the Eurostat non-fatal count only" in t4)

    # GLM P2-5: 2009 break wording
    ck("v4_2009_calculation", "a further change in the rate calculation (footnote e)" in t4
       and "further change in the rate denominator" not in t4)

    # GLM P2-6: methodology page attribution
    ck("v4_method_page_wording", "with ADAC dating that compilation from 2010" in t4
       and "methodology page states that the full time series of the NACE sector table is based on ESAW from 2010" not in t4)

    # GLM P2-7: AF1 language header
    ck("af1_language_header", "M05 and M06 are quoted verbatim from the English version of table 4.1.1.46" in a1
       and "M12 and M13 from the English-language footnotes" in a1)

    # GLM P2-8: Table 3 note
    ck("table3_note_fixed", "(0 in 2025)" in t4 and "not shown for 2025" not in t4)

    # GLM P2-9: match-year median (now 0.00%)
    ck("match_year_median_0", "median industry-level difference was 0.00%" in t4)

    # GLM P2-10: '..' fire cells in manuscript; STROBE anchors
    ck("v4_fire_dotdot", "Fire deaths and injuries are printed as '..' for 1990 to 1993 and were retained as missing" in t4)
    ck("strobe_v3_14b_note", "fire deaths and injuries are '..' for 1990-1993 (line 59)" in s3)

    # GLM P2-11: Yalçın in body
    ck("v4_yalcin_diacritic", "Yalçın analysed OECD panel data" in t4 and "Yalcin analysed" not in t4)

    # GLM P2-12: figure count 363 in AF3
    ck("af3_figure_363", "Figure verification: 363 checks, 0 failures" in a3 and "361 checks" not in a3)

    # DeepSeek P2-2: fixed exclusion wording
    ck("v4_exclusion_logic", "an exclusion cannot produce the negative 2023 difference" in t4)

    # DeepSeek P2-3: LFS wording
    ck("v4_lfs_wording", "the year from which the 2021 methodological change is applied to the LFS-based rate" in t4
       and "start year of the LFS-based rate" not in t4)

    # DeepSeek P2-4: fatal source stated
    ck("v4_fatal_source", "hsw_n2_02 fatal counts equal hsw_n2_04 FAT counts" in t4
       and "by NACE section in all 17 years" in t4)

    # Ling P0 wording: implied denominator approximate in Results and Table 2 note
    ck("v4_results_approx", "derived from the one-decimal published rate and rounded counts, rose approximately" in t4)
    ck("v4_table2_approx", "Because the rate has one decimal place and counts are rounded, the implied denominator is approximate" in t4)

    # abstract and structure
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", t4, re.S).group(1)
    ck("v4_abstract_le_300", len(ab.split()) <= 300, len(ab.split()))
    ck("v4_abstract_299", len(ab.split()) == 299, len(ab.split()))
    ck("v4_lines_301", len(t4.splitlines()) == 301)
    ck("v4_refs_16", [int(x) for x in re.findall(r"(?m)^(\d+)\. ", t4.split("## References")[1])] == list(range(1, 17)))
    refs = t4.split("## References")[1]
    ck("v4_selfcite_3", sum(1 for d in ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572",
                                         "10.1136/bmjopen-2024-084621"] if d in refs) == 3
       and "bmjopen-2022-063115" not in refs and "bmjopen-2020-044633" not in refs)

    # reconciliation and gates
    ck("v4_reconciliation_349_pass", REC["all_pass"] and REC["n_failed"] == 0 and REC["n_checks"] == 349,
       (REC["n_checks"], REC["n_failed"]))
    ck("v4_doc_gates_all_pass", GATES["all_passed"] is True)
    ck("strobe_v3_refs_v04", "Manuscript_draft_v0.4.md" in s3 and "299 words" in s3)
    maxline = max(int(x) for x in re.findall(r"lines? (\d+)", s3))
    ck("strobe_v3_anchor_range", maxline <= 301, maxline)

    n_fail = sum(1 for c in checks if not c["pass"])
    out = {
        "task": "round-027 Hungary Gate B v2 deterministic adjudication and v0.4 fixes",
        "generated_at": "2026-12-29",
        "n_checks": len(checks),
        "n_failed": n_fail,
        "all_pass": n_fail == 0,
        "failed": [c for c in checks if not c["pass"]],
        "checks": checks,
    }
    for dst in (S3 / "gateB_v2_fact_checks_hu_result.json", OUT / "gateB_v2_fact_checks_hu_result.json"):
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("checks:", len(checks), "failed:", n_fail)
    for c in checks:
        if not c["pass"]:
            print("FAIL", c["label"], str(c["detail"])[:200])


if __name__ == "__main__":
    main()
