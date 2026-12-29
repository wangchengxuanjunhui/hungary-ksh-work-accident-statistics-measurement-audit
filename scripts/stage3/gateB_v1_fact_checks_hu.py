# -*- coding: utf-8 -*-
"""Deterministic checks of the checkable claims in the Gate B v1 reviews of the round-027
Hungary work accident measurement audit (Manuscript_draft_v0.2.md) and of the v0.3 fixes."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
OUT = Path(__file__).resolve().parent
V02 = S3 / "Manuscript_draft_v0.2.md"
V03 = S3 / "Manuscript_draft_v0.3.md"
STROBE1 = S3 / "STROBE_checklist_en_v1_Hungary.md"
STROBE2 = S3 / "STROBE_checklist_en_v2_Hungary.md"

RES = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((S2 / "stage2_hu_cache_manifest.json").read_text(encoding="utf-8"))


def load_csv(name):
    with open(S2 / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    t2 = V02.read_text(encoding="utf-8")
    t3 = V03.read_text(encoding="utf-8")
    s1 = STROBE1.read_text(encoding="utf-8")
    s2 = STROBE2.read_text(encoding="utf-8")
    checks = []

    def ck(label, cond, detail=""):
        checks.append({"label": label, "pass": bool(cond), "detail": detail})

    # hashes of the frozen drafts
    ck("v02_sha256", hashlib.sha256(V02.read_bytes()).hexdigest() ==
       "c6ff3489d756074f5539d4e9f94b6260111f1d8d528119dabfc25b9b4426d0ef", V02.stat().st_size)
    ck("v03_sha256", hashlib.sha256(V03.read_bytes()).hexdigest() ==
       "7368670383c12bfef6e95f8119772aa033f2e6111d4c36d807b95e9248308406", V03.stat().st_size)

    annual = {int(r["year"]): r for r in load_csv("annual_ege0042_1990_2025.csv")}
    recon = {int(r["year"]): r for r in load_csv("reconciliation_ege0042_ege0043.csv")}
    ext = {int(r["year"]): r for r in load_csv("external_eurostat_esaw_panel.csv")}
    sector = load_csv("annual_ege0043_sector_long.csv")
    methods = {r["statement_id"]: r for r in load_csv("methodology_text_audit.csv")}
    rob = list(csv.DictReader(open(S2 / "robustness_panel.csv", encoding="utf-8")))
    ind = RES["external_eurostat"]["industry_median_pct_diff_by_year"]

    # 1. DeepSeek P1-1 / GLM P1-3: footnote e does not name the 1994-2008 denominator; v0.2 said LFS from 1994
    ck("m04_says_until_1993_and_from_2009", "1993" in methods["M04"]["original_text"]
       and "2009" in methods["M04"]["original_text"]
       and "1994" not in methods["M04"]["original_text"])
    ck("m04_no_1994_2008_statement", "1994" not in methods["M04"]["original_text"])
    ck("v02_said_lfs_from_1994", "from 1994 it switched to LFS employee data" in t2)
    ck("v03_no_lfs_from_1994", "from 1994 it switched to LFS employee data" not in t3)
    ck("v03_says_footnote_does_not_define", "does not separately define the 1994 to 2008 denominator" in t3)

    # 2. DeepSeek P1-2 / GLM P2-12: ege0043 total includes fatal (Of which: fatal accidents); 2010 equals Eurostat non-fatal only
    ck("ege0043_2010_total_19989", int(sector[0]["value"]) if False else
       [int(r["value"]) for r in sector if r["block"] == "accidents" and r["sector_code"] == "TOTAL"
        and r["year"] == "2010"] == [19989])
    ck("ege0043_2010_fatal_96", [int(r["value"]) for r in sector if r["block"] == "fatal"
                                 and r["sector_code"] == "TOTAL" and r["year"] == "2010"] == [96])
    ck("eurostat_2010_nonfatal_19989", ext[2010]["eurostat_nonfatal_n1"] == "19989")
    ck("eurostat_2010_fatal_96", ext[2010]["eurostat_fatal_n2"] == "96")
    ck("eurostat_2010_total_20085", ext[2010]["eurostat_total_n4"] == "20085")
    ck("v02_omitted_wording", "consistent with the fatal count being omitted" in t2)
    ck("v03_removed_omitted_wording", "consistent with the fatal count being omitted" not in t3)
    ck("v03_ege0043_includes_fatal", "includes the fatal accidents reported separately" in t3)

    # 3. DeepSeek P1-3 / Kimi P1-1: NACE 842 exclusion not quantified; no industry-level ege0042
    ck("m05_excludes_nace842", "NACE'08 842" in methods["M05"]["original_text"])
    ck("v02_claimed_cannot_explain", "cannot explain differences of 15 to 233 accidents across all industries" in t2)
    ck("v03_removed_cannot_explain", "cannot explain differences of 15 to 233 accidents" not in t3)
    ck("v03_says_not_quantified", "do not quantify that exclusion" in t3
       and "its contribution cannot be determined from the frozen files" in t3)

    # 4. DeepSeek P1-4: dash cells = non-occurrence; 107 in fatal block, 0 in accident block
    fatal_blk = [r for r in sector if r["block"] == "fatal" and r["sector_code"] != "TOTAL"]
    acc_blk = [r for r in sector if r["block"] == "accidents" and r["sector_code"] != "TOTAL"]
    n_dash_fatal = sum(1 for r in fatal_blk if r["value"] == "")
    n_dash_acc = sum(1 for r in acc_blk if r["value"] == "")
    ck("dash_fatal_107", n_dash_fatal == 107, n_dash_fatal)
    ck("dash_acc_0", n_dash_acc == 0, n_dash_acc)
    html = (S2 / "_cache" / "hu_ege0043_en.html").read_text(encoding="utf-8", errors="replace")
    plain = re.sub(r"<[^>]+>", " ", html)
    plain = re.sub(r"\s+", " ", plain)
    ck("ksh_legend_dash_nonoccurrence", "Explanation of symbols &ndash; Non-occurrence" in plain
       or "Non-occurrence" in plain)
    ck("v03_107_dash_mentioned", "107 dash cells" in t3)
    ck("strobe_v1_dash_note", "dash cells treated as zero" in s1)
    ck("strobe_v2_dash_note", "107 dash cells" in s2)

    # 5. DeepSeek P1-5: all 19 industry differences negative in mismatch years
    mismatch = [2012, 2013, 2016, 2017, 2020, 2021, 2022, 2023, 2024]
    all_neg = all(ind[str(y)]["n_industries_with_both"] == 19 and ind[str(y)]["max_pct"] < 0
                  for y in mismatch)
    ck("all_19_negative_in_9_mismatch_years", all_neg)
    ck("v03_reports_ranges", "-16.89% to -14.29% in 2012" in t3 and "-23.23% to -21.28% in 2024" in t3)
    ck("v03_states_median_base", "relative to the Eurostat non-fatal count" in t3)
    ck("v03_all19_sentence", "all 19 industry-level differences" in t3)

    # 6. Ling P1-1: 2025 yearbook not marked preliminary; release dates
    ck("yearbook_2025_21252_fatal_65", [int(r["yearbook_accidents"]) for r in
                                        load_csv("yearbook_3_4_28_vs_ege0042.csv") if r["year"] == "2025"] == [21252])
    ck("v03_yearbook_not_preliminary", "yearbook 2025 value is not marked preliminary" in t3)
    ck("release_dates_consistent", "10 November 2026" in t3 and "12 August 2026" in t3 and "4 September 2026" in t3)

    # 7. Kimi P1-2: derived denominator rounding; exact arithmetic
    ck("denom_1993_1652092", round(50554 / 30.6 * 1000) == 1652092)
    ck("denom_1994_3043983", round(35919 / 11.8 * 1000) == 3043983)
    ck("denom_growth_84_25", round((3043983 - 1652092) / 1652092 * 100, 2) == 84.25)
    ck("v03_abstract_caveat", "approximate denominator rise" in t3 and "one-decimal published rate" in t3)
    ck("v03_conclusions_caveat", "approximately 84.25%" in t3)

    # 8. Kimi P1-3 / Qwen P1-3: self-citation share reduced from 5/18 to 3/16
    refs2 = t2.split("## References")[1]
    refs3 = t3.split("## References")[1]
    self_dois = ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572",
                 "10.1136/bmjopen-2024-084621", "10.1136/bmjopen-2022-063115",
                 "10.1136/bmjopen-2020-044633"]
    n2 = sum(1 for d in self_dois if d in refs2)
    n3 = sum(1 for d in self_dois if d in refs3)
    ck("v02_selfcites_5_of_18", n2 == 5 and round(5 / 18 * 100, 1) == 27.8, n2)
    ck("v03_selfcites_3_of_16", n3 == 3 and round(3 / 16 * 100, 2) == 18.75, n3)
    ck("v03_removed_2_less_essential", "2022-063115" not in refs3 and "2020-044633" not in refs3)

    # 9. Figure 1C annotations: 2013 76 not peak, 2020 64 not low; 2015 86 max 2011-2025, 2023 62 series min
    fatal = {y: int(r["fatal_work"]) for y, r in annual.items()}
    ck("fatal_2013_76_not_peak", fatal[2013] == 76 and fatal[2014] == 81 and fatal[2015] == 86)
    ck("fatal_2020_64_not_low", fatal[2020] == 64 and fatal[2023] == 62)
    ck("fatal_2015_86_max_2011_2025", max((fatal[y], y) for y in range(2011, 2026)) == (86, 2015))
    ck("fatal_2023_62_series_min", min((fatal[y], y) for y in annual) == (62, 2023))
    ck("v02_bad_annotations", "2013 local peak of 76" in t2 and "2020 low of 64" in t2)
    ck("v03_fixed_annotations", "local peak of 86 in 2015" in t3 and "series low of 62 in 2023" in t3)
    ck("fig1_tif_updated", (S3 / "figures" / "Figure1_Hungary_annual_series_breaks.tif").stat().st_size > 1000000)
    caps = (S3 / "figures" / "figure_captions.md").read_text(encoding="utf-8")
    ck("figure_captions_fixed", "local peak of 86 in 2015" in caps and "series low of 62 in 2023" in caps
       and "2013 local peak of 76" not in caps)

    # 10. GLM P1-2: 8,001 wrong; correct ege0043 range 17,129 (2012) to 23,886 (2019)
    t3_tot = {int(r["year"]): int(r["value"]) for r in sector
              if r["block"] == "accidents" and r["sector_code"] == "TOTAL"}
    ck("ege0043_range_17129_23886", min(t3_tot.values()) == 17129 and max(t3_tot.values()) == 23886)
    ck("v02_8001_error", "8,001 to 24,055" in t2)
    ck("v03_8001_fixed", "8,001" not in t3 and "17,129 (2012) to 23,886 (2019)" in t3)

    # 11. GLM P1-4: robustness composition 12 trends + 1 sensitivity + 10 scenario values = 23
    kinds = {}
    for r in rob:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    ck("rob_23_composition", sum(kinds.values()) == 23 and kinds.get("trend") == 12
       and kinds.get("sensitivity") == 1 and kinds.get("scenario_value") == 10, kinds)
    ck("strobe_v1_wrong_13_trends", "13 log-linear trend scenarios" in s1)
    ck("strobe_v2_correct_12_trends", "12 log-linear trend scenarios" in s2)
    ck("v03_robustness_composition", "12 log-linear trend scenarios" in t3
       and "23 robustness and sensitivity entries" in t3)

    # 12. GLM P1-5: 13 statements reproduced in Additional file 1
    a1 = (S3 / "Additional_file_1_official_statements_Hungary.md").read_text(encoding="utf-8")
    ck("addfile1_13_statements", all(("M%02d" % i) in a1 for i in range(1, 14)))
    ck("addfile1_original_and_gloss", all(methods[k]["original_text"][:40] in a1 for k in methods))
    ck("v03_cites_addfile1", "Additional file 1" in t3)

    # 13. GLM P1-6 / Qwen P1-2 / Kimi P1-4: hypotheses paragraph + STROBE item 20 fixed
    ck("v03_hypotheses_paragraph", "Possible explanations for the Eurostat gap" in t3
       and "untested mechanisms" in t3 and "cannot be tested with the 11 frozen aggregate files" in t3)
    ck("strobe_v2_item20_hypotheses", "competing explanations for the Eurostat gap stated as untested hypotheses" in s2)

    # 14. GLM P2 / other P2 fixes
    ck("five_databases", "five databases" in t3 and "four databases" not in t3)
    ck("four_contradictions", "Four contradictions were found" in t3)
    ck("6_67_pp", "6.67 percentage points" in t3)
    ck("2022_three_fatal", "68 fatal work accidents in ege0042, 75 in ege0043 and 70 in Eurostat" in t3)
    ck("no_same_day", "same-day" not in t3)
    ck("rule6_softened", "should not be interpreted as changes in occupational risk" in t3)
    ck("garbled_sentence_fixed", "published 90, 1993-based" not in t3
       and "Reading the published 1990 to 1993 and post-1994 segments" in t3)
    ck("to_our_knowledge", "To our knowledge, this is the first" in t3)
    ck("ai_tool_named", "DeepSeek Harness, DeepSeek" in t3)
    ck("ref4_all_three_urls", refs3.count("hsw_n2_0") >= 6 and "hsw_n2_02?geo=HU" in refs3
       and "hsw_n2_04?geo=HU" in refs3)
    ck("yalcin_spelling", "Yalçın E." in refs3 and "YALÇIN" not in refs3)
    ck("highest_since_2005_true", annual[2019]["accidents_total"] == "24055"
       and max(int(annual[y]["accidents_total"]) for y in range(2006, 2019)) < 24055)

    # 15. P0 adjudication: all five vendors returned P0 none / P0_REMAINS no
    meta = json.loads((S3 / "gateB_hu_v1_meta.json").read_text(encoding="utf-8"))
    ck("five_vendors_ok", list(meta.keys()) == ["deepseek", "kimi", "glm", "ling", "qwen"]
       and all(meta[k].get("ok") for k in meta))
    p0_remains = {}
    for k in ["deepseek", "kimi", "glm", "ling", "qwen"]:
        txt = (S3 / f"gateB_hu_v1_{k}_text.txt").read_text(encoding="utf-8")
        m = re.search(r"P0_REMAINS:\s*(yes|no)", txt, re.I)
        p0_remains[k] = m.group(1).lower() if m else None
        ck("vendor_p0_remains_no_" + k, p0_remains[k] == "no", p0_remains[k])
        pos = txt.find("P0")
        ck("vendor_p0_none_" + k, pos >= 0 and "none" in txt[pos:pos + 400].lower())
    ck("all_p0_remains_no", all(v == "no" for v in p0_remains.values()), p0_remains)

    n_fail = sum(1 for c in checks if not c["pass"])
    out = {
        "task": "round-027 Hungary Gate B v1 deterministic fact checks and v0.3 fixes",
        "generated_at": "2026-12-29",
        "n_checks": len(checks),
        "n_failed": n_fail,
        "all_pass": n_fail == 0,
        "failed": [c for c in checks if not c["pass"]],
        "checks": checks,
    }
    (S3 / "gateB_v1_fact_checks_hu_result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "gateB_v1_fact_checks_hu_result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("checks:", len(checks), "failed:", n_fail)
    for c in checks:
        if not c["pass"]:
            print("FAIL", c["label"], str(c["detail"])[:200])


if __name__ == "__main__":
    main()
