# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v4_Hungary.md against Manuscript_draft_v0.5.md.

v0.5 keeps the 301-line layout, so line anchors remain valid. Updates the 1b
word-count convention, the 13c/14c status/location labels and keeps the v3
overrides for 8, 12a, 12b, 12c, 14b and 17."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_strobe_v02_hu as V2  # noqa: E402

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
MS = S3 / "Manuscript_draft_v0.5.md"
OUT = S3 / "STROBE_checklist_en_v4_Hungary.md"

ROWS = [list(r) for r in V2.ROWS]
for r in ROWS:
    item = r[0]
    if item == "1b":
        r[4] = ("Structured Objectives, Design, Setting, Participants, Primary and secondary outcome "
                "measures, Results, Conclusions, 299 words including section labels (287 excluding labels)")
    elif item == "8":
        r[2] = ("Methods, Data sources and frozen files (lines 53-55); Table 1 (lines 75-87); "
                "Table 2 note (line 113); Table 3 note (line 146)")
    elif item == "12a":
        r[4] = ("Descriptive reconciliation, median and range of industry differences relative to the "
                "Eurostat total (hsw_n2_01 non-fatal plus hsw_n2_02 fatal), log-linear trend; no "
                "confounding control because no causal claim")
    elif item == "12b":
        r[4] = ("Industry-level closure and median/range differences relative to the Eurostat total; "
                "sector trajectories; no interaction tests")
    elif item == "12c":
        r[2] = ("Methods, Definitions and outcome measures (line 59); Table 1 note (line 87); "
                "Table 3 note (line 146)")
        r[4] = ("Source '..' and dash cells retained as printed: fire deaths and injuries are '..' for "
                "1990-1993 (line 59); dash = non-occurrence per the KSH legend (107 dash cells in the "
                "ege0043 fatal block treated as zero for the fatal closure check, accident block has "
                "none); no missing value was imputed")
    elif item == "13c":
        r[2] = "Results, Frozen sources and release timing (line 73); Table 1 (lines 75-87)"
        r[4] = "No participant flow; source-to-panel structure is given in Table 1 and Table 3"
    elif item == "14b":
        r[2] = ("Methods, Definitions and outcome measures (line 59); Table 1 note (line 87); "
                "Table 3 note (line 146)")
        r[4] = ("Missing cells described: fire deaths and injuries are '..' for 1990-1993 (line 59); "
                "the ege0043 fatal block contains 107 dash cells (non-occurrence) treated as zero for "
                "the fatal closure check and the accident block contains none; no missing value imputed")
    elif item == "14c":
        r[2] = ("Methods, Definitions and outcome measures (line 59); Results, Frozen sources and "
                "release timing (line 73)")
        r[4] = ("No follow-up; annual series 1990-2025 (36 years), 2010-2025 (16 years), 2008-2024 "
                "(17 years) are stated")
    elif item == "17":
        r[4] = ("23 robustness and sensitivity entries (12 log-linear trend scenarios, one replacement "
                "sensitivity analysis, 10 reported scenario values; Additional file 2 table S2.4), "
                "alternative windows, 2025 yearbook replacement, industry median and range differences "
                "relative to the Eurostat total (Additional file 2 table S2.3)")


def main():
    ms_text = MS.read_text(encoding="utf-8")
    ms_bytes = MS.read_bytes()
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", ms_text, re.S).group(1)
    ab_all = len(ab.split())
    ab_excl = len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split())
    lines = [
        "# STROBE checklist for the measurement audit of the Hungarian KSH work accident statistics, 1990 to 2025",
        "",
        "Reference: von Elm E, Altman DG, Egger M, Pocock SJ, Gotzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X",
        "",
        f"Manuscript: `Manuscript_draft_v0.5.md` ({len(ms_text.splitlines())} lines). Study type: cross-source measurement audit of publicly available aggregate official statistics, with no individual-level data. STROBE was designed for individual-participant observational studies. In this aggregate-table audit, items designed for individual participants were recast for table cells and are reported with the cell-level analogue, or marked not applicable where no participant analogue exists (item 6b, with its cell-level analogue stated in the note). Counts: 34 sub-items, 33 Reported, 1 Not applicable (6b), 0 Partial. Reported among applicable sub-items: 33/33 (100%); reported among all 34 sub-items: 33/34 (97.1%).",
        "",
        "| Item | Recommendation | Section and line (Manuscript_draft_v0.5.md) | Status | Note |",
        "|---|---|---|---|---|",
    ]
    for item, rec, loc, status, note in ROWS:
        lines.append(f"| {item} | {rec} | {loc} | {status} | {note} |")
    lines += [
        "",
        "Note on the aggregate-table analogue of item 6b: no individuals were studied, so there are no participants to count or lose at stages. The relevant enumeration is the full set of published table cells, given in Table 1 (source files, coverage and rows) and Results, Frozen sources and release timing (11 frozen files, 36 annual rows, 960 long-panel rows, six yearbook years, 15 Eurostat comparison years). All figures are unaudited published values; no cell was excluded.",
        "",
    ]
    out = "\n".join(lines)
    OUT.write_text(out, encoding="utf-8", newline="\n")
    meta = {
        "generated_at": "2026-12-29",
        "manuscript": MS.name,
        "manuscript_bytes": len(ms_bytes),
        "manuscript_sha256": hashlib.sha256(ms_bytes).hexdigest(),
        "output": OUT.name,
        "output_bytes": OUT.stat().st_size,
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "n_rows": len(ROWS),
        "abstract_words_all": ab_all,
        "abstract_words_excl_labels": ab_excl,
        "manuscript_lines": len(ms_text.splitlines()),
    }
    for dst in (HERE / "build_strobe_v04_hu_meta.json", S3 / "build_strobe_v04_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
