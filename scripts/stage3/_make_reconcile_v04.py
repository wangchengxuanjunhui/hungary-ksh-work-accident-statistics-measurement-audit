# -*- coding: utf-8 -*-
import pathlib

src = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v03_numbers_hu.py")
dst = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v04_numbers_hu.py")
t = src.read_text(encoding="utf-8")
t = t.replace("round-027 Hungary stage 3 v0.3 numbers reconciliation", "round-027 Hungary stage 3 v0.4 numbers reconciliation")
t = t.replace("Manuscript_draft_v0.3.md, STROBE_checklist_en_v2_Hungary.md and Additional files 1 to 3",
              "Manuscript_draft_v0.4.md, STROBE_checklist_en_v3_Hungary.md and Additional files 1 to 3")
t = t.replace("stage3_v03_numbers_reconciliation.json", "stage3_v04_numbers_reconciliation.json")
t = t.replace('MS = STAGE3 / "Manuscript_draft_v0.3.md"', 'MS = STAGE3 / "Manuscript_draft_v0.4.md"')
t = t.replace('STROBE = STAGE3 / "STROBE_checklist_en_v2_Hungary.md"', 'STROBE = STAGE3 / "STROBE_checklist_en_v3_Hungary.md"')
t = t.replace('chk("v03_strobe_v2_refs_v03", "Manuscript_draft_v0.3.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)',
              'chk("v04_strobe_v3_refs_v04", "Manuscript_draft_v0.4.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)')
old = "n_fail = sum(1 for c in CHECKS if not c[\"ok\"])"
new = '''# ---------- v0.4 Gate B v2 revision checks ----------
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
chk("v04_af2_s24_23_rows", all(sid in a2 for sid in rob_ids) and len(rob_ids) == 23)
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

n_fail = sum(1 for c in CHECKS if not c["ok"])'''
assert old in t
t = t.replace(old, new)
dst.write_text(t, encoding="utf-8")
print("written", dst.name, len(t))
