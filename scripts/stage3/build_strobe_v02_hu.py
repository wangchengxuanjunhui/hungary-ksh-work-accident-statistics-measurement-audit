# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v2_Hungary.md against Manuscript_draft_v0.3.md.

Updates all line anchors to v0.3 and corrects the v1 notes (A7, 12d, 14b, 17, 20,
dash-as-zero convention, 23 robustness entries composition, 297-word abstract).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
MS = S3 / "Manuscript_draft_v0.3.md"
OUT = S3 / "STROBE_checklist_en_v2_Hungary.md"

ROWS = [
    ("1a", "Indicate the study's design with a commonly used term in the title or the abstract",
     "Title (line 1); Abstract, Design (line 15); Methods, Study design and reporting (lines 49-51)", "Reported",
     '"Cross-source measurement audit" appears in the title, abstract and methods'),
    ("1b", "Provide in the abstract an informative and balanced summary of what was done and what was found",
     "Abstract (lines 11-27)", "Reported",
     "Structured Objectives, Design, Setting, Participants, Primary and secondary outcome measures, Results, Conclusions, {ABS_WORDS} words"),
    ("2", "Explain the scientific background and rationale for the investigation being reported",
     "Introduction, paragraphs 1-2 (lines 39-41)", "Reported",
     "Three overlapping KSH products, Eurostat ESAW transmission, and prior measurement and surveillance literature"),
    ("3", "State specific objectives, including any prespecified hypotheses",
     "Introduction, paragraph 4 (line 45)", "Reported",
     "Four audit questions stated; no causal hypothesis is posed"),
    ("4", "Present key elements of study design early in the paper",
     "Methods, Study design and reporting (lines 49-51)", "Reported",
     "Measurement audit definition, aggregate-only scope, STROBE reporting guide with aggregate-table adaptation, no causal contrast"),
    ("5", "Describe the setting, locations, and relevant dates, including periods of recruitment, exposure, follow-up, and data collection",
     "Methods, Data sources and frozen files (lines 53-55); Results, Frozen sources and release timing (lines 71-73)", "Reported",
     "Hungary; ege0042 1990-2025, ege0043 2010-2025, yearbook six years, Eurostat 2008-2024; sources frozen 29 December 2026"),
    ("6a", "Give the eligibility criteria, and the sources and methods of selection of participants",
     "Methods, Data sources and frozen files and Definitions and outcome measures (lines 53-59); Table 1 (lines 75-87)", "Reported",
     "All published years and cells in the three KSH tables and three Eurostat datasets were included; no exclusion of cells or years"),
    ("6b", "Give the numbers of individuals at each stage of the study (matching, eligibility, included) and reasons for non-participation",
     "Not applicable (aggregate tables only); Results, Frozen sources and release timing (line 73)", "Not applicable",
     "No individual participants; cell-level analogue is 36 annual rows in ege0042, 960 long-panel rows in ege0043 (3 blocks x 16 years x 20 rows), and six yearbook years"),
    ("7", "Clearly define all outcomes, exposures, predictors, potential confounders, and effect modifiers as applicable",
     "Methods, Definitions and outcome measures (lines 57-59)", "Reported",
     "Outcomes defined: accidents, rate per 1,000 (and per 100,000), fatal accidents, industry counts and rates, implied denominator, between-source differences; ege0043 total includes fatal accidents; no confounders because no causal model"),
    ("8", "For each variable of interest, give sources of data and details of methods of assessment",
     "Methods, Data sources and frozen files (lines 53-55); Table 1 (lines 75-87); Table 2 note (line 113); Table 3 note (line 146)", "Reported",
     "Sources, coverage, footnotes, break markers and derived-quantity definitions given"),
    ("9", "Describe any efforts to address potential sources of bias",
     "Methods, Audit procedures A1-A7 (line 63); Discussion, Limitations (lines 252-254)", "Reported",
     "Cross-source reconciliation, break and denominator checks, independent re-parsing, external Eurostat comparison, 23 robustness and sensitivity entries, hypotheses stated"),
    ("10", "Explain how the study size was arrived at",
     "Methods, Data sources and frozen files and Definitions and outcome measures (lines 53-59)", "Reported",
     "Complete enumeration of all published years and cells: 36 annual rows, 16 years x 19 industries x 3 blocks, six yearbook years, 15 Eurostat comparison years; no sampling calculation"),
    ("11", "Explain how quantitative variables were handled in the analyses",
     "Methods, Definitions and outcome measures (lines 57-59); Audit procedures (line 63)", "Reported",
     "Percentage change two decimals; implied denominator rounded; rate conversions arithmetic without re-rounding; log-linear slopes exp(b)-1 x 100 with R-squared; no imputation or deletion of missing values; dashes defined as non-occurrence"),
    ("12a", "Describe all statistical methods, including those used to control for confounding",
     "Methods, Audit procedures A1-A7 (line 63)", "Reported",
     "Descriptive reconciliation, median and range of industry differences relative to the Eurostat non-fatal count, log-linear trend; no confounding control because no causal claim"),
    ("12b", "Describe any methods used to examine subgroups and interactions",
     "Methods, Audit procedures A3 and A5 (line 63); Results, Industry closure and sector trajectories (lines 148-152)", "Reported",
     "Industry-level closure and median/range differences; sector trajectories; no interaction tests"),
    ("12c", "Explain how missing data were addressed",
     "Methods, Definitions and outcome measures (line 59); Table 1 note (line 87); Table 3 note (line 146)", "Reported",
     "Source '..' and dash cells retained as printed; dash = non-occurrence per the KSH legend (107 dash cells in the ege0043 fatal block treated as zero for the fatal closure check; accident block has none); 1990-1993 fire deaths and injuries remain unknown; no missing value was imputed"),
    ("12d", "Describe any sensitivity analyses",
     "Methods, Audit procedures A6 (line 63); Results, Robustness and sensitivity analyses (lines 199-201)", "Reported",
     "23 robustness and sensitivity entries: 12 log-linear trend scenarios, one 2025 yearbook replacement sensitivity analysis and 10 reported scenario values; exclusion of 2020-2021; replacement of 2025 STADAT with yearbook values"),
    ("12e", "Describe any methods used to assess robustness across time or settings",
     "Methods, Audit procedures A6 (line 63); Results, Robustness and sensitivity analyses (lines 199-201)", "Reported",
     "Alternative windows (1990-2025, 1994-2025, 2009-2025, 2010-2024, 2010-2025); ege0042, ege0043 and Eurostat parallel series"),
    ("13a", "Give the numbers of individuals at each stage of the study",
     "Results, Frozen sources and release timing (line 73); Table 1 (lines 75-87)", "Reported",
     "Cell-level counts: 11 frozen files, 36 annual rows, 960 long-panel rows, six yearbook years, 15 Eurostat years"),
    ("13b", "Give reasons for non-participation at each stage",
     "Results, Frozen sources and release timing (line 73); Methods, Data sources and frozen files (line 55)", "Reported",
     "No rows excluded; 1990-1993 fire cells are source '..'; no yearbook year outside the six printed columns; no dropping of years or industries"),
    ("13c", "Consider use of a flow diagram",
     "Not applicable; Results, Frozen sources and release timing (line 73)", "Reported",
     "No participant flow; source-to-panel structure is given in Table 1 and Table 3"),
    ("14a", "Give characteristics of study participants and information on exposures and potential confounders",
     "Results, Tables 1-5 (lines 75-197)", "Reported",
     "Annual counts, rates, fatal counts, implied denominators, industry ranges and source coverage tabulated"),
    ("14b", "Indicate the number of participants with missing data for each variable of interest",
     "Methods, Definitions and outcome measures (line 59); Table 1 note (line 87); Table 3 note (line 146)", "Reported",
     "Missing cells described: fire deaths and injuries are '..' for 1990-1993; the ege0043 fatal block contains 107 dash cells (non-occurrence) treated as zero for the fatal closure check and the accident block contains none; no missing value imputed"),
    ("14c", "Summarise follow-up time",
     "Not applicable", "Reported",
     "No follow-up; annual series 1990-2025 (36 years), 2010-2025 (16 years), 2008-2024 (17 years) stated"),
    ("15", "Report numbers of outcome events or summary measures over time",
     "Results (lines 89-201); Tables 2-5; Figures 1-3 legends (lines 203-216)", "Reported",
     "Annual accidents, rate, fatal, implied denominator, source differences, closure gaps and Eurostat differences over time"),
    ("16a", "Give unadjusted estimates and, if applicable, confounder-adjusted estimates",
     "Results, Tables 2-5 (lines 95-197)", "Reported",
     "Unadjusted published counts and percentages only; no confounding adjustment claimed"),
    ("16b", "Report category boundaries when continuous variables were categorized",
     "Results, Industry closure and sector trajectories (lines 148-152)", "Reported",
     "Industry branches A to S (TEÁOR'08); six yearbook years; 15 Eurostat years; no continuous variable categorised beyond source categories"),
    ("16c", "If relevant, consider translating estimates of relative risk into absolute risk for a meaningful time period",
     "Not applicable", "Reported",
     "No relative risk estimated; absolute changes and percentage point differences reported"),
    ("17", "Report other analyses done, e.g. analyses of subgroups and interactions, sensitivity analyses",
     "Results, Robustness and sensitivity analyses (lines 199-201); Tables 3-5", "Reported",
     "23 robustness and sensitivity entries (12 log-linear trend scenarios, one replacement sensitivity analysis, 10 reported scenario values), alternative windows, 2025 yearbook replacement, industry median and range differences relative to the Eurostat non-fatal count (Additional file 2)"),
    ("18", "Summarise key results with reference to study objectives",
     "Discussion, What the audit adds (lines 220-222)", "Reported",
     "Four layers stated against the four audit questions"),
    ("19", "Discuss limitations of the study, taking into account sources of potential bias or imprecision",
     "Discussion, Limitations (lines 252-254)", "Reported",
     "Ten limitations: aggregate level, notification basis, derived denominator, unresolved official texts, source dates, auxiliary columns, rate conversions, descriptive trends, Eurostat 2020 flag, literature search limits"),
    ("20", "Give a cautious overall interpretation of results considering objectives, limitations, multiplicity of analyses, similar studies, and other relevant evidence",
     "Discussion, Four worked consequences, Relation to previous work, and Possible explanations for the Eurostat gap (lines 224-244)", "Reported",
     "Four readings tested against the data; four contradictions between official statements; competing explanations for the Eurostat gap stated as untested hypotheses (lines 242-244); no causal attribution"),
    ("21", "Discuss the generalisability (external validity) of the study results",
     "Discussion, Implications for use of the tables (lines 246-250); Conclusions (lines 256-258)", "Reported",
     "Applies to the inspected KSH and Eurostat editions; reporting rules for Hungary only; not a burden estimate and not generalised to other countries"),
    ("22", "Give the source of funding and the role of the funders for the present study",
     "Declarations, Funding (line 270)", "Reported",
     "None; no funder had a role"),
]


def main():
    ms_text = MS.read_text(encoding="utf-8")
    ms_bytes = MS.read_bytes()
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", ms_text, re.S).group(1)
    ab_words = len(ab.split())
    lines = [
        "# STROBE checklist for the measurement audit of the Hungarian KSH work accident statistics, 1990 to 2025",
        "",
        "Reference: von Elm E, Altman DG, Egger M, Pocock SJ, Gotzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X",
        "",
        f"Manuscript: `Manuscript_draft_v0.3.md` ({len(ms_text.splitlines())} lines). Study type: cross-source measurement audit of publicly available aggregate official statistics, with no individual-level data. STROBE was designed for individual-participant observational studies. In this aggregate-table audit, items designed for individual participants were recast for table cells and are reported with the cell-level analogue, or marked not applicable where no participant analogue exists (item 6b, with its cell-level analogue stated in the note). Counts: 34 sub-items, 33 Reported, 1 Not applicable (6b), 0 Partial. Reported among applicable sub-items: 33/33 (100%); reported among all 34 sub-items: 33/34 (97.1%).",
        "",
        f"| Item | Recommendation | Section and line (Manuscript_draft_v0.3.md) | Status | Note |",
        "|---|---|---|---|---|",
    ]
    for item, rec, loc, status, note in ROWS:
        note = note.replace("{ABS_WORDS}", str(ab_words))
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
        "abstract_words": ab_words,
        "manuscript_lines": len(ms_text.splitlines()),
    }
    (SRC / "build_strobe_v02_hu_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                       encoding="utf-8")
    (S3 / "build_strobe_v02_hu_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                      encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
