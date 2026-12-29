# -*- coding: utf-8 -*-
"""Deterministic confirmation checks for Gate B v3 (v0.4 reviews) and v0.5 P2 fixes."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
OUT = Path(__file__).resolve().parent
V04 = S3 / "Manuscript_draft_v0.4.md"
V05 = S3 / "Manuscript_draft_v0.5.md"
STROBE4 = S3 / "STROBE_checklist_en_v4_Hungary.md"
AF1 = S3 / "Additional_file_1_official_statements_Hungary.md"
AF2 = S3 / "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md"
AF3 = S3 / "Additional_file_3_frozen_source_manifest_Hungary.md"
COMP = json.loads((S3 / "industry_total_comparator_result.json").read_text(encoding="utf-8"))
REC = json.loads((S3 / "stage3_v05_numbers_reconciliation.json").read_text(encoding="utf-8"))
GATES = json.loads((S3 / "stage3_v05_doc_gates_hu.json").read_text(encoding="utf-8"))
META = json.loads((S3 / "gateB_hu_v3_meta.json").read_text(encoding="utf-8"))


def main():
    t4 = V04.read_text(encoding="utf-8")
    t5 = V05.read_text(encoding="utf-8")
    s4 = STROBE4.read_text(encoding="utf-8")
    a1 = AF1.read_text(encoding="utf-8")
    a2 = AF2.read_text(encoding="utf-8")
    a3 = AF3.read_text(encoding="utf-8")
    checks = []

    def ck(label, cond, detail=""):
        checks.append({"label": label, "pass": bool(cond), "detail": detail})

    # hashes
    ck("v04_sha256", hashlib.sha256(V04.read_bytes()).hexdigest() ==
       "8eeac8bed42c1b453a28dc594b0534e01ab3fb20b7b454fbef06e314347a445f")
    ck("v05_sha256", hashlib.sha256(V05.read_bytes()).hexdigest() ==
       "cde1fb2930b12b2b37a83c5434faf935397b2585ad6691ca722f472d32e08ca6")
    ck("strobe_v4_sha256", hashlib.sha256(STROBE4.read_bytes()).hexdigest() ==
       "1cc2cdda2323e5b69c5bf72c872d9555dc97a5390d937f0f7c274b3afe6577ec")

    # v3 vendors
    ck("v3_three_vendors_ok", list(META.keys()) == ["deepseek", "glm", "seed"]
       and all(META[k]["ok"] for k in META))
    for k in ["deepseek", "glm", "seed"]:
        txt = (S3 / f"gateB_hu_v3_{k}_text.txt").read_text(encoding="utf-8")
        m = re.search(r"P0_REMAINS[:*\s]+(yes|no)", txt, re.I)
        ck("v3_p0_remains_no_" + k, m is not None and m.group(1).lower() == "no", m.group(1) if m else None)
        ck("v3_p0_none_" + k, re.search(r"P0[^\n]{0,80}\n?[^\n]{0,40}none", txt, re.I) is not None
           or "P0: none" in txt)
        ck("v3_p1_none_" + k, re.search(r"P1[^\n]{0,80}\n?[^\n]{0,40}none", txt, re.I) is not None
           or re.search(r"P1\s*\n+\s*None", txt, re.I) is not None or "P1: none" in txt)

    # 36 implied denominators recomputed
    rows = list(csv.DictReader(open(S2 / "annual_ege0042_1990_2025.csv", encoding="utf-8")))
    bad = []
    for r in rows:
        v = round(int(r["accidents_total"]) / float(r["rate_per_1000"]) * 1000)
        if v != int(r["implied_denominator"]):
            bad.append((r["year"], v, r["implied_denominator"]))
    ck("all_36_implied_denominators_recompute", not bad and len(rows) == 36, bad)
    ck("v4_1996_correct", "| 1996 | 30910 | 10.4 | 1040.0 | 151 | 2972115 |" in a2)

    # v4 industry comparator confirmed
    ck("comparator_pass", COMP["all_pass"] and COMP["n_checks"] == 19 and COMP["n_failed"] == 0)
    mm = [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
    ck("v4_medians_match", all(("%.2f%%" % COMP["by_year"][str(y)]["median_pct"]) in t4 for y in mm))
    ck("v4_ranges_match", all(("%.2f%% to %.2f%% in %d" % (
        COMP["by_year"][str(y)]["min_pct"], COMP["by_year"][str(y)]["max_pct"], y)) in t4 for y in mm))
    ck("v4_2010_14_negative", "14 of the 19 industry differences were negative" in t4)
    ck("v4_match_zero", "median industry-level difference was 0.00%" in t4)

    # v4 robustness table
    rob = list(csv.DictReader(open(S2 / "robustness_panel.csv", encoding="utf-8-sig")))
    disp = ["R07_ege0042_accidents_2010_2024" if r["scenario"] == "R07_ege0043_accidents_2010_2024"
            else r["scenario"] for r in rob]
    ck("s24_all_23_display_ids", all(sid in a2 for sid in disp) and len(rob) == 23)
    ck("s24_counts", a2.count("| trend scenario |") == 12 and a2.count("| replacement sensitivity |") == 1
       and a2.count("| reported value |") == 10)

    # v0.5 P2 fixes
    ck("v05_table5_note", "which equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal in all 17 years from 2008 to 2024" in t5)
    ck("v05_across_break", "After the 1994 break (1994 to 2025), the changes were -40.88% for accidents and -55.93% for the rate" in t5
       and "Across the 1994 break the changes were" not in t5)
    ck("v05_2008_2009_reason", "The external comparison was restricted to 2010 to 2024" in t5
       and "Eurostat data for 2008 and 2009 were used only for the internal consistency checks" in t5)
    ck("v05_esaw_differ", "Third, the official sources differ in four places" in t5
       and "distinguishes the ESAW-based NACE sector table from the combined table aligned from 2025" in t5)
    ck("v05_ai_scope", "were used for language preparation, editing, formatting and review comments" in t5)
    ck("v05_r07_label", "R07_ege0042_accidents_2010_2024" in a2 and "R07_ege0043_accidents_2010_2024" not in a2)
    ck("v05_strobe_1b", "299 words including section labels (287 excluding labels)" in s4)
    ck("v05_strobe_13c_14c", "| 13c |" in s4 and "| 14c |" in s4
       and "Not applicable; Results, Frozen sources" not in s4
       and "| 14c | Summarise follow-up time | Not applicable |" not in s4)
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", t5, re.S).group(1)
    ck("v05_abstract_299_287", len(ab.split()) == 299 and len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()) == 287,
       (len(ab.split()), len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split())))

    # structural invariants
    ck("v05_lines_301", len(t5.splitlines()) == 301)
    ck("v05_refs_16", [int(x) for x in re.findall(r"(?m)^(\d+)\. ", t5.split("## References")[1])] == list(range(1, 17)))
    refs = t5.split("## References")[1]
    ck("v05_selfcites_3", sum(1 for d in ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572",
                                           "10.1136/bmjopen-2024-084621"] if d in refs) == 3)
    # five tables, three figures
    ck("v05_five_tables", len(re.findall(r"\*\*Table \d", t5)) == 5)
    ck("v05_three_figures", len(re.findall(r"\*\*Figure \d", t5)) == 3)

    # reconciliation and gates
    ck("v05_reconciliation_359", REC["all_pass"] and REC["n_failed"] == 0 and REC["n_checks"] == 359,
       (REC["n_checks"], REC["n_failed"]))
    ck("v05_doc_gates_all_pass", GATES["all_passed"] is True)
    ck("v05_reduce_gate_all", all(v["all_pass"] for v in GATES["docs"].values()))
    ck("strobe_v4_refs_v05", "Manuscript_draft_v0.5.md" in s4 and "301 lines" in s4)
    # additional files reference v0.5
    ck("af_refs_v05", all("Manuscript_draft_v0.5.md" in x for x in (a1, a2, a3)))

    n_fail = sum(1 for c in checks if not c["pass"])
    out = {
        "task": "round-027 Hungary Gate B v3 deterministic confirmation and v0.5 P2 fixes",
        "generated_at": "2026-12-29",
        "n_checks": len(checks),
        "n_failed": n_fail,
        "all_pass": n_fail == 0,
        "failed": [c for c in checks if not c["pass"]],
        "checks": checks,
    }
    for dst in (S3 / "gateB_v3_fact_checks_hu_result.json", OUT / "gateB_v3_fact_checks_hu_result.json"):
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("checks:", len(checks), "failed:", n_fail)
    for c in checks:
        if not c["pass"]:
            print("FAIL", c["label"], str(c["detail"])[:200])


if __name__ == "__main__":
    main()
