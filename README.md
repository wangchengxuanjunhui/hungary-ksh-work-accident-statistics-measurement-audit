# Hungarian KSH work accident statistics measurement audit, 1990-2025

Reproducible measurement audit of the Hungarian Central Statistical Office
(KSH) work accident statistics, 1990 to 2025. The study audits the published
aggregate tables ege0042 (work accidents, home accidents and fires) and
ege0043 (work accidents by national economy branch), the 2025 Hungarian
Statistical Yearbook table 3.4.28, the KSH methodology pages and metadata, and
compares the Hungarian figures with the Eurostat European Statistics on
Accidents at Work (ESAW) tables hsw_n2_01, hsw_n2_02 and hsw_n2_04.

## What the study does

- Audits the 36-year ege0042 series (1990-2025): accidents fell from 88,684 to
  21,235 (preliminary 2025 value), the rate per 1,000 employees from 35.6 to
  5.2 and fatal accidents from 428 to 70.
- Identifies three comparability breaks (1994, 2009 and 2025). At the 1993 to
  1994 rate break the published rate fell 61.44% while accidents fell 28.95%,
  implying a denominator change from 1,652,092 to 3,043,983 employees
  (+84.25%); the 2009 versus 2010 start year is stated inconsistently in the
  ege0042 footnote and the yearbook footnote a.
- Reconciles ege0042 and ege0043 year by year for 2010-2025: total accidents
  differ in all 15 years from 2010 to 2024 (+15 to +233) and agree only at the
  provisional 2025 value of 21,235; fatal counts differ in 9 of 16 years; the
  19-industry sum fails to close to the printed total in 7 years (-1 to -6).
- Compares the 2025 yearbook table (21,252 accidents, 65 fatal, 518 per
  100,000) with STADAT ege0042 (21,235, 70, 520) and documents the +17, -5 and
  -2 differences.
- Benchmarks ege0043 against Eurostat ESAW (2010-2024): the two sources match
  exactly in 5 years, in 2010 the ege0043 total equals the Eurostat non-fatal
  count only, and in 9 years Eurostat exceeds the ege0043 total by 9.06% to
  23.01% of the Eurostat total.
- Reports sector composition, an industry-level comparator, ten robustness
  scenarios and six reading rules. It is a descriptive measurement audit of
  published aggregate tables: it does not estimate incidence or causal effects,
  and it does not validate the KSH series against an external gold standard.

## Repository contents

- `data/panels/`: 10 harmonised derived panels (CSV), covering the
  annual ege0042 series, the 19-industry ege0043 long panel, the
  ege0042-ege0043 reconciliation, industry closure residuals, the yearbook
  comparison, methodology text audit, discontinuity panel, Eurostat ESAW
  external comparison, robustness scenarios and segment changes.
- `data/stage1/`: feasibility and literature-search records, source manifest,
  method quotations and the stage 1 innovation assessment.
- `data/stage2/`: analysis plan, data dictionary, results JSON, independent
  verification JSON, number reconciliation, build metadata, cache manifest and
  stage 2 gate log.
- `data/source_snapshots/`: the 11 frozen official source files - eight KSH
  files (ege0042, ege0043 in Hungarian and English, the 2025 yearbook chapter
  3.4 PDF, two methodology pages and two metadata pages) and three Eurostat
  ESAW API responses.
- `docs/`: STROBE checklists v1 to v6, Additional files 1 to 3, the number
  traceability file, the stage 3 innovation assessment, target-journal
  recommendation, the three Gate B adversarial review records and the stage 3
  figure, proof and finalisation records (v0.5 to v0.7). Records that contain
  author-identifying text are excluded.
- `figures/`: three 600 dpi figures in PNG and TIFF, source CSVs, captions,
  the figure source manifest and the figure verification result.
- `gates/`: stage 3 input manifest, number reconciliation and doc gate records
  for v0.5 to v0.7, Gate A page-inspection inventories, proof gate records,
  Gate B metadata and fact checks, self-citation verification, comparator
  result and the quality gate report.
- `scripts/`: stage 1, stage 2 and stage 3 analysis, verification, figure
  generation and gate scripts (118 Python files). Scripts containing
  author-identifying text are excluded.

## No manuscript copy

This repository contains no manuscript, abstract, cover letter, title page or
preprint text. The manuscript is submitted through the journal peer-review
system and is not deposited here. The submission is anonymised during review
and the repository address appears on the separate title page.

## Data sources

- Hungarian Central Statistical Office (KSH). STADAT table 4.1.1.45 (ege0042)
  and table 4.1.1.46 (ege0043), Hungarian and English versions, and the 2025
  Hungarian Statistical Yearbook chapter 3.4, table 3.4.28.
  `https://www.ksh.hu/stadat_files/ege/hu/ege0042.html`,
  `https://www.ksh.hu/stadat_files/ege/hu/ege0043.html`,
  `https://www.ksh.hu/stadat_files/ege/en/ege0043.html`,
  accessed 29 December 2026.
- Hungarian Central Statistical Office (KSH). Methodology pages and metadata
  (ADAC 4.1.1.45, 0581), accessed 29 December 2026.
- Eurostat. Accidents at work statistics: hsw_n2_01, hsw_n2_02 and hsw_n2_04,
  Hungary, 2008-2024, dissemination API, updated 21 October 2026 and
  25 September 2026, accessed 29 December 2026.

All source files are public aggregate official statistics. Hashes and byte
sizes are recorded in `data/stage1/stage1_hu_source_manifest.json` and
`data/stage2/stage2_hu_cache_manifest.json`. No individual-level data are
included.

## Reproduce

Run the scripts in `scripts/stage1`, `scripts/stage2` and `scripts/stage3` in
order. Stage 1 checks use the frozen sources under
`data/source_snapshots/`. Stage 2 uses `stage2/build_stage2_hu.py` to rebuild
the 10 panels and `results_stage2.json`, `stage2/verify_stage2_hu.py` for the
independent re-read and `stage2/reconcile_stage2_numbers_hu.py` for number
reconciliation. Stage 3 scripts rebuild the figures, the number reconciliation,
the doc gates and the manuscript proofs. Python 3 with numpy, matplotlib,
Pillow and python-docx is required for the full pipeline. The scripts read the
frozen source snapshots under `data/source_snapshots/` when placed in the
expected `_cache` folders.

## Notes

- KSH work accident statistics are administrative records based on
  notifications with a defined case threshold (more than three days of
  incapacity and fatalities), not a true incidence measure.
- The ege0042 rate is published per 1,000 employees, the ege0043 rate per
  10,000 employees and the yearbook rate per 100,000; conversions were
  arithmetic and rounding in the source can introduce small differences.
- The 2025 STADAT values are marked preliminary (blue) and the yearbook PDF
  creation and modification dates precede the STADAT last-update date.
- Published counts and rates are reported as published; the audit documents
  disagreements and does not attribute them to a single mechanism.
