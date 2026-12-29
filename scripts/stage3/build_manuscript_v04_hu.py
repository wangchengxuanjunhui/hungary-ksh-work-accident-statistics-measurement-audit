# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.4.md for round-027 Hungary after Gate B v2 review.

Implements the accepted Gate B v2 items:
- DeepSeek P1-1: like-for-like industry comparison against Eurostat total
  (hsw_n2_01 non-fatal + hsw_n2_02 fatal) instead of Eurostat non-fatal only;
- DeepSeek P1-2 / GLM P1-2: Additional file 2 now contains Table S2.4 with all
  23 robustness entries;
- wording fixes (2010 ege0043-vs-non-fatal phrasing, 2009 break "rate calculation",
  sector direction "rose", Yalçın diacritic, Table 3 note, LFS methodological-change
  wording, '..' missing fire cells, implied-denominator approximate wording,
  fatal source hsw_n2_02, fixed-exclusion logic).
GLM P1-1 (1996 implied denominator) was checked and is not an error:
30,910 / 10.4 * 1,000 = 2,972,115.38, rounded 2,972,115, which is what the panel
and Additional file 2 show. v0.3 is left untouched."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V03 = STAGE3 / "Manuscript_draft_v0.3.md"
V04 = STAGE3 / "Manuscript_draft_v0.4.md"

EDITS = [
    ("abstract_yearbook_trim",
     "the 2025 Statistical Yearbook table 3.4.28",
     "the 2025 yearbook table 3.4.28"),
    ("abstract_outcome_trim",
     "implied denominators, and between-source differences",
     "implied denominators and between-source differences"),
    ("abstract_2025_yearbook_trim",
     "In 2025, the yearbook reported 21,252 accidents and 65 fatal versus 21,235 and 70 in STADAT.",
     "In 2025, the yearbook reported 21,252 accidents and 65 fatal versus 21,235 and 70 in STADAT."),
    ("abstract_denom_trim",
     "(+84.25%; derived from a one-decimal published rate)",
     "(+84.25%; from a one-decimal rate)"),
    ("abstract_breaks_trim",
     "Comparability breaks are marked in 1991 (fires), 1994 (rate), 2009 (rate) and 2025 (three columns, provisional).",
     "Comparability breaks are marked in 1991 (fires), 1994 and 2009 (rate) and 2025 (three columns, provisional)."),
    ("abstract_eurostat_2010",
     "Eurostat matched ege0043 in 5 of 15 years, equalled non-fatal counts only in 2010, and exceeded the ege0043 total by 9.06% to 23.01% of the Eurostat total in 9 years.",
     "Eurostat matched the ege0043 total in 5 of 15 years, exceeded it by 9.06% to 23.01% of the Eurostat total in 9 years, and in 2010 the ege0043 total equalled the Eurostat non-fatal count only."),
    ("defs_yearbook_wording",
     "Yearbook footnote a gives 2010 as the start of the LFS-based calculation; ege0043 states that its rate is calculated from LFS employee data.",
     "Yearbook footnote a gives 2010 as the year from which the 2021 methodological change is applied to the LFS-based rate; ege0043 states that its rate is calculated from LFS employee data."),
    ("defs_missing_fire_cells",
     "Yearbook footnote asterisk defines cases as more than three days of incapacity for work and fatalities.",
     "Yearbook footnote asterisk defines cases as more than three days of incapacity for work and fatalities. Fire deaths and injuries are printed as '..' for 1990 to 1993 and were retained as missing."),
    ("defs_implied_approx",
     "the implied denominator (annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer)",
     "the implied denominator (annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer and treated as approximate because the rate has one decimal place)"),
    ("proc_a5_total_comparator",
     "(A5) Eurostat ESAW external comparison: internal consistency was verified for 17 years (2008 to 2024) by checking that hsw_n2_01 non-fatal count equals hsw_n2_04 days-lost D_GE4 count and that hsw_n2_04 TOTAL equals D_GE4 plus FAT. Eurostat total (D_GE4 plus FAT) and fatal counts were then compared with ege0043 for 2010 to 2024, with match classes exact match to the Eurostat total, equals Eurostat non-fatal only, and mismatch, and with the median (range) industry-level percentage difference across the 19 industries relative to the Eurostat non-fatal count (Additional file 2).",
     "(A5) Eurostat ESAW external comparison: internal consistency was verified for 17 years (2008 to 2024) by checking that hsw_n2_01 non-fatal count equals hsw_n2_04 days-lost D_GE4 count, that hsw_n2_04 TOTAL equals D_GE4 plus FAT, that hsw_n2_02 fatal counts equal hsw_n2_04 FAT counts, and that hsw_n2_04 TOTAL equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal by NACE section in all 17 years. Eurostat total (non-fatal plus fatal, taken from hsw_n2_01 plus hsw_n2_02) and fatal counts (hsw_n2_02) were then compared with ege0043 for 2010 to 2024, with match classes exact match to the Eurostat total, equals Eurostat non-fatal only, and mismatch, and with the median (range) industry-level percentage difference across the 19 industries relative to the Eurostat total (hsw_n2_01 non-fatal plus hsw_n2_02 fatal), the like-for-like comparator that matches the ege0043 total definition (Additional file 2)."),
    ("results_1994_approx",
     "the footnote does not separately define the 1994 to 2008 denominator, and yearbook footnote a places the LFS-based calculation from 2010. Between 1993 and 1994, accidents fell 28.95% (50,554 to 35,919) and fatal work accidents fell 37.86% (243 to 151), while the rate fell 61.44% (30.6 to 11.8); the implied denominator rose from 1,652,092 to 3,043,983 (+84.25%).",
     "the footnote does not separately define the 1994 to 2008 denominator, and yearbook footnote a applies the same methodological change from 2010. Between 1993 and 1994, accidents fell 28.95% (50,554 to 35,919) and fatal work accidents fell 37.86% (243 to 151), while the rate fell 61.44% (30.6 to 11.8); the implied denominator, derived from the one-decimal published rate and rounded counts, rose approximately from 1,652,092 to 3,043,983 (+84.25%)."),
    ("table2_note_approx",
     "Note: Values are as published in STADAT table 4.1.1.45 (ege0042). The implied denominator is annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer. The 1991 fires column is also marked with a break in the source table (1990 counted only fires causing material damage).",
     "Note: Values are as published in STADAT table 4.1.1.45 (ege0042). The implied denominator is annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer. Because the rate has one decimal place and counts are rounded, the implied denominator is approximate. The 1991 fires column is also marked with a break in the source table (1990 counted only fires causing material damage)."),
    ("results_concordance_wording",
     "Four contradictions were found between official statements. First, the start year of the LFS-based rate: ege0042 footnote e states that the rate is calculated from 2009 according to methodological changes introduced on 1 January 2021, and the source table places the break before the 2009 rate column, while yearbook table 3.4.28 footnote a states that the rate is calculated from 2010 according to the same methodological change. Second, the ESAW start year: the ege0042 footnote states that work accident data are processed according to ESAW from 2025, metadata page ADAC states that KSH has compiled statistics according to ESAW since 2010, and the methodology page states that the full time series of the NACE sector table is based on ESAW from 2010.",
     "Four contradictions or differences were found between official sources. First, the start year of the 2021 methodological change applied to the rate: ege0042 footnote e states that the rate is calculated from 2009 according to methodological changes introduced on 1 January 2021, the source table places the break before the 2009 rate column, and yearbook table 3.4.28 footnote a states that the same methodological change is applied from 2010. Second, the ESAW start year: the ege0042 footnote states that work accident data are processed according to ESAW from 2025, metadata page ADAC states that KSH has compiled statistics according to ESAW since 2010, and the methodology page states that the complete time series of the NACE sector table is based on the ESAW methodology, with ADAC dating that compilation from 2010."),
    ("table3_note_2025",
     "The industry closure gap is the sum of the 19 industry accident counts minus the ege0043 Total for the year (not shown for 2025 because the closure gap is 0); the accident block contains no dash cells.",
     "The industry closure gap is the sum of the 19 industry accident counts minus the ege0043 Total for the year (0 in 2025); the accident block contains no dash cells."),
    ("results_sector_direction",
     "Manufacturing (C) fell from 6,921 in 2010 (34.62% of the total) to 9,096 in 2019 (38.08%) and then to 7,162 in 2025 (33.73%).",
     "Manufacturing (C) rose from 6,921 in 2010 (34.62% of the total) to 9,096 in 2019 (38.08%) and then fell to 7,162 in 2025 (33.73%)."),
    ("results_industry_total_ranges",
     "In each of the nine mismatch years all 19 industry-level differences relative to the Eurostat non-fatal count were negative (ranges across industries -16.89% to -14.29% in 2012, -9.35% to -6.79% in 2013, -16.85% to -14.71% in 2016, -16.67% to -6.55% in 2017, -16.91% to -14.37% in 2020, -11.11% to -6.58% in 2021, -20.00% to -14.88% in 2022, -16.95% to -15.06% in 2023 and -23.23% to -21.28% in 2024); the median industry-level difference was -16.47% in 2012, -8.91% in 2013, -16.46% in 2016, -8.92% in 2017, -16.61% in 2020, -8.93% in 2021, -16.48% in 2022, -16.54% in 2023 and -22.88% in 2024, while the median difference in match years was between 0.00% and 0.47% (Additional file 2).",
     "In each of the nine mismatch years all 19 industry-level differences relative to the Eurostat total were negative (ranges across industries -16.89% to -16.00% in 2012, -9.35% to -8.82% in 2013, -16.85% to -16.33% in 2016, -16.67% to -8.82% in 2017, -16.91% to -16.22% in 2020, -11.11% to -8.62% in 2021, -20.00% to -16.09% in 2022, -16.95% to -15.79% in 2023 and -23.23% to -22.22% in 2024); the median industry-level difference was -16.65% in 2012, -9.07% in 2013, -16.66% in 2016, -9.05% in 2017, -16.67% in 2020, -9.06% in 2021, -16.61% in 2022, -16.63% in 2023 and -23.03% in 2024. In the five exact-match years the median industry-level difference was 0.00%, and in 2010, when the ege0043 total equalled the Eurostat non-fatal count, 14 of the 19 industry differences were negative (median -0.23%, range -2.44% to 0.00%; Additional file 2)."),
    ("discussion_adds_approx",
     "because the implied denominator rose 84.25% from 1,652,092 to 3,043,983.",
     "because the implied denominator derived from the rounded published rate rose approximately 84.25% from 1,652,092 to 3,043,983."),
    ("discussion_adds_2009_wording",
     "Third, the official texts themselves conflict in four places: ege0042 footnote e and the table break place the LFS rate change in 2009, while yearbook footnote a gives 2010;",
     "Third, the official sources conflict in four places: ege0042 footnote e and the table break place the 2021 methodological change in the rate in 2009, while yearbook footnote a gives 2010;"),
    ("discussion_adds_eurostat_median",
     "Fourth, the external Eurostat ESAW delivery adds a further discrepancy: ege0043 matches the Eurostat total in 5 of 15 years, equals the Eurostat non-fatal count only in 2010, and falls 9.06% to 23.01% below the Eurostat total in 9 years, with all 19 industry-level differences negative in every mismatch year and median industry differences of -8.91% to -22.88% relative to the Eurostat non-fatal count.",
     "Fourth, the external Eurostat ESAW delivery adds a further discrepancy: the ege0043 total matches the Eurostat total in 5 of 15 years, in 2010 the ege0043 total equals the Eurostat non-fatal count only, and in 9 years ege0043 falls 9.06% to 23.01% below the Eurostat total, with all 19 industry-level differences negative in every mismatch year and median industry differences of -9.05% to -23.03% relative to the Eurostat total."),
    ("worked1_2009_wording",
     "The 2009 break marks a further change in the rate denominator, and the 2025 break marks provisional ESAW processing;",
     "The 2009 break marks a further change in the rate calculation (footnote e), and the 2025 break marks provisional ESAW processing;"),
    ("worked2_fixed_exclusion",
     "a fixed exclusion cannot by itself explain a difference that varies from 15 to 233 and changes sign to -33 in 2023, and its contribution cannot be determined from the frozen files.",
     "even if the size of an excluded group varies over time, an exclusion cannot produce the negative 2023 difference, and its contribution to the differences across years cannot be determined from the frozen files."),
    ("relation_yalcin_diacritic",
     "Yalcin analysed OECD panel data for 22 countries from 2014 to 2023",
     "Yalçın analysed OECD panel data for 22 countries from 2014 to 2023"),
    ("conclusions_eurostat_2010",
     "Eurostat ESAW data match ege0043 in 5 of 15 years, equal its non-fatal count only in 2010, and exceed the ege0043 total by 9.06% to 23.01% of the Eurostat total in 9 years.",
     "Eurostat ESAW data match the ege0043 total in 5 of 15 years, and in 2010 the ege0043 total equalled the Eurostat non-fatal count only; in 9 years Eurostat exceeded the ege0043 total by 9.06% to 23.01% of the Eurostat total."),
]


def main():
    v03_bytes = V03.read_bytes()
    text = v03_bytes.decode("utf-8")
    out = text
    for label, old, new in EDITS:
        cnt = out.count(old)
        if cnt != 1:
            raise SystemExit(f"EDIT {label}: occurrence count {cnt} (expected 1)")
        out = out.replace(old, new, 1)

    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", out, re.S).group(1)
    ab_words = len(ab.split())
    if ab_words > 300:
        raise SystemExit(f"abstract too long: {ab_words} words")

    for tok in ["8,001", "relative to the Eurostat non-fatal count", "Yalcin", "2013 local peak",
                "2020 low of 64", "start of the LFS-based calculation", "start year of the LFS-based rate"]:
        if tok in out:
            raise SystemExit("residual token: " + tok)
    must_present = [
        "relative to the Eurostat total", "-16.65% in 2012", "-23.03% in 2024",
        "-16.89% to -16.00% in 2012", "-23.23% to -22.22% in 2024",
        "14 of the 19 industry differences were negative", "median -0.23%",
        "hsw_n2_02 fatal counts equal hsw_n2_04 FAT counts",
        "rose from 6,921 in 2010", "Yalçın analysed",
        "Fire deaths and injuries are printed as '..' for 1990 to 1993",
        "the implied denominator is approximate", "0 in 2025", "an exclusion cannot produce the negative 2023 difference",
    ]
    for tok in must_present:
        if tok not in out:
            raise SystemExit("missing expected token: " + tok)

    V04.write_bytes(out.encode("utf-8"))
    assert V03.read_bytes() == v03_bytes, "v0.3 modified!"
    refs_part = out.split("## References")[1]
    ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", refs_part)]
    cited = []
    for m in re.finditer(r"\[(\d+(?:,\d+)*)\]", out.split("## References")[0]):
        for x in m.group(1).split(","):
            n = int(x)
            if n not in cited:
                cited.append(n)
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V03.name,
        "input_bytes": len(v03_bytes),
        "input_sha256": hashlib.sha256(v03_bytes).hexdigest(),
        "output": V04.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "output_lines": len(out.splitlines()),
        "output_words": len(out.split()),
        "abstract_words": ab_words,
        "n_edits": len(EDITS),
        "edit_labels": [e[0] for e in EDITS],
        "references_count": len(ref_nums),
        "citation_first_order": cited,
        "citation_order_ok": cited == list(range(1, 17)),
    }
    for dst in (SRC / "build_v04_hu_meta.json", STAGE3 / "build_v04_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
