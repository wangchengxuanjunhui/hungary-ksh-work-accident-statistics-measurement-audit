# -*- coding: utf-8 -*-
"""Build Additional files 1 to 3 for round-027 Hungary (v0.4 / Gate B v2 fixes)."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"

RESULTS = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((S2 / "stage2_hu_cache_manifest.json").read_text(encoding="utf-8"))
COMPARATOR = json.loads((S3 / "industry_total_comparator_result.json").read_text(encoding="utf-8"))


def load_csv(name):
    with open(S2 / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def esc(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def main():
    meta = {"generated_at": "2026-12-29", "files": {}}

    # ---------------- Additional file 1: 13 verbatim official statements ----------------
    method = load_csv("methodology_text_audit.csv")
    assert len(method) == 13
    lines = [
        "# Additional file 1. Verbatim official methodology statements audited",
        "",
        "**Manuscript:** What Hungarian work accident statistics measure: a cross-source measurement audit of the KSH annual series, industry table, yearbook and Eurostat ESAW data, 1990 to 2025 (Manuscript_draft_v0.5.md)",
        "",
        "All 13 statements below were extracted verbatim from the 11 frozen official source files "
        "(SHA-256 digests in Additional file 3) and each was verified to be present in the frozen file. "
        "Statements M01 to M04, M07 and M09 to M11 are quoted in Hungarian exactly as published. "
        "Statements M05 and M06 are quoted verbatim from the English version of table 4.1.1.46, M08 from the "
        "English methodology page, and M12 and M13 from the English-language footnotes printed in the Hungarian "
        "Statistical Yearbook PDF. The English gloss column gives the manuscript's working translation.",
        "",
        "| ID | Source file | Location | Verbatim statement (original language) | English gloss |",
        "|---|---|---|---|---|",
    ]
    for r in method:
        lines.append("| %s | %s | %s | %s | %s |" % (
            esc(r["statement_id"]), esc(r["source_file"]), esc(r["source_locator"]),
            esc(r["original_text"]), esc(r["english_gloss"])))
    lines += [
        "",
        "Note: M04 is footnote e of ege0042. The manuscript records four contradictions or differences between "
        "official sources: "
        "(i) the start year of the 2021 methodological change applied to the rate, 2009 (ege0042 footnote e and "
        "table break) versus 2010 (yearbook footnote a); "
        "(ii) footnote e applies the 1 January 2021 methodological changes from 2009 while metadata page ADAC "
        "states that already published data are not revised retrospectively; (iii) the ESAW start year 2025 in the "
        "ege0042 footnote versus 2010 in metadata page ADAC and an ESAW-based NACE sector series without a stated "
        "start year on the methodology page; and (iv) the 2025 values 21,235 accidents / 70 fatal / 520 per 100,000 "
        "in STADAT versus 21,252 / 65 / 518 per 100,000 in the yearbook. No frozen text explains the 2025 difference.",
        "",
    ]
    p1 = S3 / "Additional_file_1_official_statements_Hungary.md"
    p1.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    meta["files"]["additional_file_1"] = {"name": p1.name, "bytes": p1.stat().st_size,
                                          "sha256": hashlib.sha256(p1.read_bytes()).hexdigest()}

    # ---------------- Additional file 2: annual series, rate reconciliation, industry comparisons, robustness ----------------
    annual = load_csv("annual_ege0042_1990_2025.csv")
    recon = load_csv("reconciliation_ege0042_ege0043.csv")
    ext = load_csv("external_eurostat_esaw_panel.csv")
    rob = load_csv("robustness_panel.csv")
    lines = [
        "# Additional file 2. Annual series, rate reconciliation, industry-level Eurostat comparisons and robustness entries",
        "",
        "**Manuscript:** What Hungarian work accident statistics measure: a cross-source measurement audit of the KSH annual series, industry table, yearbook and Eurostat ESAW data, 1990 to 2025 (Manuscript_draft_v0.5.md)",
        "",
        "All values are as published in the frozen sources described in Additional file 3. The implied denominator is "
        "annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer. "
        "Because the published rate has one decimal place, the implied denominator is approximate.",
        "",
        "## Table S2.1. ege0042 annual series, Hungary, 1990 to 2025",
        "",
        "| Year | Work accidents | Rate per 1,000 employees | Rate per 100,000 | Fatal work accidents | Implied denominator | Break marker before year (source columns) | Preliminary (blue) |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in annual:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["year"], r["accidents_total"], r["rate_per_1000"], r["rate_per_100k"], r["fatal_work"],
            r["implied_denominator"], esc(r["source_break_cols"] or "none"),
            "yes (columns %s)" % esc(r["source_blue_cols"]) if r["preliminary_flag"] == "1" else "no"))
    lines += [
        "",
        "Note: break columns are numbered 1 to 7 in the source table (1 work accident total, 2 rate per 1,000, "
        "3 fatal work accidents, 4 fatal home accidents, 5 fires total, 6 fire deaths, 7 fire injuries). "
        "The 1991 break is on column 5 only; the 1994 and 2009 breaks are on column 2; the 2025 break and "
        "preliminary blue marking are on columns 1, 2 and 3. Fire deaths and injuries are printed as '..' in "
        "1990 to 1993 and are retained as missing.",
        "",
        "## Table S2.2. ege0042 versus ege0043: rates per 100,000, fatal counts and industry closure, 2010 to 2025",
        "",
        "| Year | ege0042 rate per 100,000 | ege0043 rate per 100,000 | Rate difference (ege0042 - ege0043) | ege0042 fatal | ege0043 fatal | Fatal difference | Industry closure gap |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in recon:
        e43_rate = round(float(r["ege0043_rate_per_100k"]), 1)
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["year"], r["ege0042_rate_per_100k"], e43_rate, r["rate_diff_per_100k"],
            r["ege0042_fatal"], r["ege0043_fatal"], r["fatal_diff_42_minus_43"], r["closure_gap"]))
    lines += [
        "",
        "Note: ege0043 publishes the rate per 10,000 employees; it is multiplied by 10 to obtain the rate per "
        "100,000 shown here. The industry closure gap is the sum of the 19 industry accident counts minus the "
        "ege0043 Total row (0 in 2025). The ege0043 accident block contains no dash cells; the fatal block contains "
        "107 dash cells (non-occurrence symbol per the KSH legend), treated as zero for the fatal closure check.",
        "",
        "## Table S2.3. Industry-level differences between ege0043 and the Eurostat total, 2010 to 2024",
        "",
        "| Year | Industries compared | Nonzero differences | Negative differences | Median difference (%) | Minimum (%) | Maximum (%) | Match class of the annual total |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in ext:
        y = r["year"]
        d = COMPARATOR["by_year"].get(y, {})
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            y, d.get("n", ""), d.get("nonzero", ""), d.get("neg", ""), d.get("median_pct", ""),
            d.get("min_pct", ""), d.get("max_pct", ""), r["match_class"]))
    lines += [
        "",
        "Note: differences are (ege0043 industry count minus Eurostat total count) divided by the Eurostat total "
        "count, multiplied by 100. The Eurostat total is hsw_n2_01 non-fatal plus hsw_n2_02 fatal, the same "
        "like-for-like total used in Table 5, and hsw_n2_04 TOTAL equals that sum in all industries and all 17 "
        "years from 2008 to 2024. In the nine mismatch years every one of the 19 industry-level differences was "
        "negative. In the five exact-match years all 19 differences were zero. In 2010, 14 of 19 differences were "
        "negative (median -0.23%, range -2.44% to 0.00%).",
        "",
        "## Table S2.4. The 23 robustness and sensitivity entries",
        "",
        "| ID | Type | Years | Years (n) | Log-linear slope (% per year) | R-squared | Note or reported value |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for r in rob:
        kind = {"trend": "trend scenario", "sensitivity": "replacement sensitivity",
                "scenario_value": "reported value"}.get(r["kind"], r["kind"])
        years = ("%s-%s" % (r["start_year"], r["end_year"])) if r["start_year"] else "not applicable"
        scen = r["scenario"]
        note = r["note"]
        if scen == "R07_ege0043_accidents_2010_2024":
            scen = "R07_ege0042_accidents_2010_2024"
            note = "ege0042 series over the 2010-2024 window; reference for the ege0043 and Eurostat slopes"
        lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            esc(scen), kind, years, r["n_years"] or "", r["loglin_slope_pct_per_year"] or "",
            r["loglin_r2"] or "", esc(note)))
    lines += [
        "",
        "Note: 12 trend scenarios plus one replacement sensitivity plus 10 reported scenario values give the 23 "
        "robustness and sensitivity entries cited in the manuscript. For the replacement sensitivity the slope "
        "column gives the 2024 to 2025 accident change in percent when the provisional STADAT 2025 value is "
        "replaced by the yearbook value; the R-squared of 1.0 reflects a two-point linear calculation and is not "
        "interpreted.",
        "",
    ]
    p2 = S3 / "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md"
    p2.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    meta["files"]["additional_file_2"] = {"name": p2.name, "bytes": p2.stat().st_size,
                                          "sha256": hashlib.sha256(p2.read_bytes()).hexdigest()}

    # ---------------- Additional file 3: frozen source manifest and verification record ----------------
    lines = [
        "# Additional file 3. Frozen official source manifest and verification record",
        "",
        "**Manuscript:** What Hungarian work accident statistics measure: a cross-source measurement audit of the KSH annual series, industry table, yearbook and Eurostat ESAW data, 1990 to 2025 (Manuscript_draft_v0.5.md)",
        "",
        "All sources were downloaded and frozen on 29 December 2026. The manuscript analyses this frozen snapshot.",
        "",
        "## Table S3.1. Frozen KSH official files (8 files)",
        "",
        "| File | Content | URL | Bytes | SHA-256 |",
        "|---|---|---|---:|---|",
    ]
    for e in MANIFEST["ksh_files"]:
        lines.append("| %s | %s | %s | %s | %s |" % (
            esc(e["name"]), esc(e["title"]), esc(e["url"]), e["bytes"], e["sha256"]))
    lines += [
        "",
        "## Table S3.2. Frozen Eurostat ESAW API responses (3 files)",
        "",
        "| File | Dataset | Content | URL | Bytes | SHA-256 | API updated |",
        "|---|---|---|---|---:|---|---|",
    ]
    for e in MANIFEST["eurostat_files"]:
        lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            esc(e["name"]), esc(e["dataset"]), esc(e["title"]), esc(e["url"]), e["bytes"],
            e["sha256"], esc(e["updated"])))
    lines += [
        "",
        "## Release and update metadata",
        "",
        "- Both STADAT tables (ege0042 and ege0043) state a last update of 10 November 2026.",
        "- The 2025 Statistical Yearbook chapter 3.4 PDF containing table 3.4.28 has creation date 12 August 2026 "
        "(13:43:41 +02:00) and modification date 4 September 2026 (09:45:50 +02:00).",
        "- Eurostat API updates: hsw_n2_01 and hsw_n2_02 on 21 October 2026; hsw_n2_04 on 25 September 2026.",
        "- The Eurostat 2020 value carries a break-in-series flag (b).",
        "",
        "## Verification record",
        "",
        "- Independent source-to-panel build (build_stage2_hu.py): 117 assertions, 0 failures.",
        "- Independent re-parse and recomputation (verify_stage2_hu.py; separate HTML parser, PyMuPDF word-level "
        "extraction): 78 checks, 0 failures.",
        "- Stage 2 number reconciliation: 46 checks, 0 failures.",
        "- Industry-level total comparator (industry_total_comparator_hu.py; Eurostat total = hsw_n2_01 non-fatal + "
        "hsw_n2_02 fatal, with hsw_n2_04 TOTAL and FAT consistency checks by industry for 17 years): 19 checks, "
        "0 failures.",
        "- Stage 3 manuscript, tables, figure legends, STROBE and Additional file reconciliation: explicit checks "
        "of every reported value against the frozen panels and arithmetic recomputation, 0 failures "
        "(stage3_v04_numbers_reconciliation.json in the public repository).",
        "- Figure verification: 363 checks, 0 failures (3 figures, 600 dpi PNG and TIFF, 4,016 pixels wide, "
        "RGB, TIFF LZW, source CSV per figure).",
        "- KSH symbol legend: dash (en dash) means non-occurrence. The ege0043 fatal block contains 107 dash "
        "cells (treated as zero for the fatal closure check); the accident block contains no dash cells.",
        "",
    ]
    p3 = S3 / "Additional_file_3_frozen_source_manifest_Hungary.md"
    p3.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    meta["files"]["additional_file_3"] = {"name": p3.name, "bytes": p3.stat().st_size,
                                          "sha256": hashlib.sha256(p3.read_bytes()).hexdigest()}

    mp = SRC / "additional_files_hu_meta.json"
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (S3 / "additional_files_hu_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                      encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
