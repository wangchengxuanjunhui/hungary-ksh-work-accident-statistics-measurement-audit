# Numbers traceability, stage 3 v0.1: Hungarian KSH work accident statistics measurement audit

> Date: 2026-12-29. Sources: `阶段2-B-匈牙利工作事故统计测量审计/results_stage2.json` (67,590 bytes, SHA-256 `44b47bd1bd908562473be61530e932eaeef18ba0fd5fadf29f55c881cd617abb`), the 10 stage 2 CSV panels, and the frozen official files listed in `stage2_hu_cache_manifest.json`. Script `_src/round027_hungary/stage3/reconcile_stage3_v01_numbers_hu.py`; machine-readable log `阶段3-B-匈牙利工作事故统计测量审计/stage3_v01_numbers_reconciliation.json` (279 checks, 0 failed, SHA-256 `90fbbfb518c481334df043014ee20689e7083f507e838a041dc8f7f54ea3c80f`). Manuscript `Manuscript_draft_v0.1.md` (SHA-256 `341e2d975fc0ec0681b026cbc95b4f22ecd0fbafcd0cabfc764e71d25cebfad3`). STROBE checklist `STROBE_checklist_en_v1_Hungary.md` (SHA-256 `795e107db804f1347dd29ec0a3e01849db602874e292085e2a20cd5300972a02`).

## 1. Table-to-source mapping

| Manuscript table | Rows checked | Source | Check logic |
|---|---:|---|---|
| Table 1. Frozen official sources | 7 source rows | `stage2_hu_cache_manifest.json` (ksh_files, eurostat_files) and stage 2 数据字典 | Byte counts, SHA-256 prefixes (first 8 hex), dates and coverage matched to the manifest |
| Table 2. Selected years of ege0042 | 13 years | `annual_ege0042_1990_2025.csv` | Accidents, rate per 1,000, fatal work accidents, implied denominator matched cell by cell; 1994 and 2025 break text checked against `discontinuity_panel.csv` and source markers |
| Table 3. ege0042 vs ege0043 reconciliation | 16 years (2010-2025) | `reconciliation_ege0042_ege0043.csv`, `industry_closure_residuals.csv` | 9 columns per year (accidents, fatal, difference, difference percent, closure gap) matched numerically cell by cell |
| Table 4. Yearbook 3.4.28 vs ege0042 | 6 years | `yearbook_3_4_28_vs_ege0042.csv` | 10 columns per year matched cell by cell |
| Table 5. Eurostat ESAW vs ege0043 | 15 years (2010-2024) | `external_eurostat_esaw_panel.csv` | 9 columns per year matched cell by cell, including match class and the 2020 break flag |

## 2. Key claim-to-source mapping

| Claim in manuscript | Value | Source or recomputation |
|---|---|---|
| ege0042 1990 and 2025 values | 88,684 accidents, 35.6 per 1,000, 428 fatal; 21,235, 5.2, 70 | `annual_ege0042_1990_2025.csv` rows 1990 and 2025 |
| Full-period change | -76.06% accidents, -85.39% rate, -83.64% fatal | Recomputed from annual panel; equals `results_stage2.json` headline |
| 1993 to 1994 break | Accidents 50,554 to 35,919 (-28.95%), rate 30.6 to 11.8 (-61.44%), fatal 243 to 151 (-37.86%) | Annual panel; implied denominator 1,652,092 to 3,043,983 (+84.25%) recomputed as accidents / rate x 1000 |
| 2008 to 2009 and 2009 to 2010 segments | -16.76%, -14.93%, -15.25%, -2.16%; +7.65%, +8.77%, -4.0%, -1.03% | `segment_change_panel.csv` rows 2008_2009 and 2009_2010 |
| 2013 to 2019, 2019 to 2020, 2020 to 2021 segments | +38.56%, +16.00%, +9.21%, +19.45%; -15.34%, -13.79%, -22.89%, -1.79%; +6.01%, +6.00%, +31.25%, +0.01% | `segment_change_panel.csv` rows 2013_2019, 2019_2020, 2020_2021 |
| 2024 to 2025 and 1994 to 2025 selected segments | +4.92%, +6.12%, -6.67%, -1.14%; -40.88%, -55.93%, -53.64%, +34.15% | `segment_change_panel.csv` rows 2024_2025 and 1994_2025 |
| ege0042 vs ege0043, 2010-2024 | All 15 years differ; +15 (2024) to +233 (2015, 1.11%); 2023 -33 (-0.16%); 2025 equal at 21,235 | `reconciliation_ege0042_ege0043.csv`; min positive difference recomputed as +15 (2024), second smallest +35 (2012) |
| Fatal difference between STADAT tables | 9 of 16 years differ; 2013 +21 (76 vs 55), 2022 -7 (68 vs 75) | `reconciliation_ege0042_ege0043.csv` column fatal_diff_42_minus_43 |
| Rate difference per 100,000 | Range -19.0 (2016) to +5.0 (2022); 0 in 2018; +1 in 2025 | `reconciliation_ege0042_ege0043.csv` column rate_diff_per_100k |
| Industry closure | 7 non-zero years: 2011 -1, 2014 -2, 2015 -6, 2017 -4, 2019 -2, 2023 -2, 2024 -1; fatal closure 0 in all 16 years | `industry_closure_residuals.csv` and `annual_ege0043_sector_long.csv` block fatal |
| Sector trajectories 2010, 2019, 2025 | C 6,921, 9,096, 7,162 (34.62%, 38.08%, 33.73%); H 2,475, 3,161, 3,240 (12.38%, 15.26%); G 2,549, 2,749, 2,504 (12.75%, 11.79%); F 1,040, 1,011, 926 (5.20%, 4.36%); B 80, 5 (2016 and 2017), 16 (2023), 12 (2025); Q 1,330 to 1,612; O 911 to 812 | `annual_ege0043_sector_long.csv` blocks accidents, fatal, rate_per_10000; shares recomputed against ege0043 Total |
| Yearbook 2025 discrepancy | 21,252 vs 21,235 (+17, +0.08%); 65 vs 70 (-5, -7.14%); 518 vs 520 (-2 per 100,000) | `yearbook_3_4_28_vs_ege0042.csv` row 2025 |
| Yearbook rate differences | +2 (2000), -27 (2010), +2 (2020), -1 (2023), -2 (2024), -2 (2025) | `yearbook_3_4_28_vs_ege0042.csv` column diff_rate_per_100k |
| Source dates | STADAT updated 2026-11-10; yearbook PDF created 2026-08-12 13:43:41 +02:00, modified 2026-09-04 09:45:50 +02:00 | `results_stage2.json` headline.stadat_last_updated and yearbook_3_4_28.pdf_creation / pdf_mod |
| Eurostat internal consistency and totals | 17 years 2008-2024 consistent; 2010 total 20,085 (19,989 + 96); 2024 total 26,269 (26,190 + 79); +30.79% total, +31.02% non-fatal | `external_eurostat_esaw_panel.csv`; `results_stage2.json` robustness sensitivity_values |
| ege0043 vs Eurostat match | Exact in 2011, 2014, 2015, 2018, 2019; 2010 equals non-fatal only (-96, -0.48%); 9 mismatch years -1,718 to -6,044 (-9.06% to -23.01%); 2022 fatal 75 vs 70 (+5) | `external_eurostat_esaw_panel.csv`; mismatch percentage recomputed against Eurostat total |
| Industry median percentage difference | -16.47 (2012), -8.91 (2013), -16.46 (2016), -8.92 (2017), -16.61 (2020), -8.93 (2021), -16.48 (2022), -16.54 (2023), -22.88 (2024); match years 0.00% to 0.47% | `results_stage2.json` external_eurostat.industry_median_pct_diff_by_year |
| Log-linear trends | ege0042 accidents -2.704%/yr (R2 0.5714) 1990-2025; -1.421% (0.5248) 1994-2025; +1.212% (0.2399) 2010-2024; +1.288% (0.2465) excluding 2020-2021; rate -2.508% (0.8457) 1994-2025; -0.648% (0.1975) 2009-2025; fatal -4.179% (0.8403) 1990-2025; -3.326% (0.8517) 1994-2025; ege0043 +1.240% (0.2534) 2010-2024; +1.095% (0.2390) 2010-2025; Eurostat +2.422% (0.6174) 2010-2024; +2.524% (0.6192) excluding 2020-2021 | `robustness_panel.csv` and `results_stage2.json` robustness.scenarios |
| 2025 replacement sensitivity | STADAT 21,235/70: +4.92% accidents, -6.67% fatal; yearbook 21,252/65: +5.00%, -13.33% | `results_stage2.json` robustness.sensitivity_values |
| Official methodology statements | 13 statements, all verbatim present; M01, M03, M04, M05, M06, M07, M08, M09, M10, M12, M13 cited in text | `methodology_text_audit.csv` column verified_present |
| Structural counts | 11 frozen files; 36 annual rows; 960 long-panel rows (3 x 16 x 20); 13 methodology statements; 23 robustness entries; 117 build assertions; 78 independent checks; 46 stage 2 reconciliation checks | `stage2_hu_cache_manifest.json`; `annual_ege0042_1990_2025.csv`; `annual_ege0043_sector_long.csv`; `methodology_text_audit.csv`; `robustness_panel.csv`; `results_stage2.json` assertions; `verify_stage2_result.json`; `stage2_numbers_reconciliation.json` |

## 3. Prose arithmetic checks

The script recomputes every percentage quoted in the text from the printed source values: 1993 to 1994 (-28.95%, -61.44%, -37.86%, +84.25%), 2008 to 2009 (-16.76%, -14.93%, -15.25%, -2.16%), 2009 to 2010 (+7.65%, +8.77%, -4.0%, -1.03%), 2024 to 2025 (+4.92%, +6.12%, -6.67%, -1.14%), 1990 to 2025 (-76.06%, -85.39%, -83.64%), 1994 to 2025 (-40.88%, -55.93%, -53.64%), 2010 to 2019 (+19.54%), 2019 to 2024 (-15.86%), 2013 to 2019 (+38.56%, +16.00%, +9.21%), 2019 to 2020 (-15.34%, -13.79%, -22.89%), 2020 to 2021 (+6.01%, +6.00%, +31.25%), ege0043 2010 to 2025 (+6.23%, -27.08%), Eurostat totals (+30.79%, +31.02%), the 2010 non-fatal-only difference (-0.48%), each mismatch year percentage (-16.61%, -9.06%, -16.62%, -9.06%, -16.62%, -9.06%, -16.62%, -16.63%, -23.01%), the yearbook 2025 differences (+0.08%, -7.14%), and the implied denominators 1,652,092 and 3,043,983. The abstract contains 284 words (limit 300 for BMJ Open), and every abstract number appears in the body.

## 4. Citation and reference checks

- 18 references numbered in order of first appearance (1 to 18), every reference cited at least once, every citation defined in the reference list.
- Five BMJ Open self-citations are present (DOIs 10.1136/bmjopen-2022-063384, 10.1136/bmjopen-2023-080572, 10.1136/bmjopen-2024-084621, 10.1136/bmjopen-2022-063115, 10.1136/bmjopen-2020-044633), exceeding the minimum of 3.
- Official KSH and Eurostat source URLs, accessed 29 December 2026, are listed as references 1 to 7. The 11 literature references were checked with `reference_verify`: 9 were VERIFIED at the first pass and 2 were CHECK (the author spelling for Yalçın and the corporate author for the EU-OSHA report); both were corrected and re-verified, giving 11 VERIFIED, 0 CHECK, 0 NOT FOUND. Metadata were also checked with paper_get and cite_verify.

## 5. Correction note: minimum positive difference between ege0042 and ege0043

During manuscript reconciliation, the stage 2 prose statement that the minimum positive difference between ege0042 and ege0043 in 2010 to 2024 was +35 in 2012 was found to be inaccurate. `reconciliation_ege0042_ege0043.csv` shows that 2024 has a difference of +15 (+0.07%), which is smaller than +35 in 2012 (+0.20%); 2023 is -33 (-0.16%). The manuscript and Table 3 use the correct range +15 to +233, with 2024 as the minimum positive difference and 2012 (+35) as the second smallest. `创新性评估.md` was corrected from "+35 至 +233" to "+15 至 +233" and its three document gates were re-run (new SHA-256 `c7331e53645e82f749f7c3138d3f1629f18223a0989865e4a4df01b78be46dee`). Stage 2 raw panels, `results_stage2.json`, the build script and the stage 2 verification log are unaffected and unchanged; the stage 2 prose file `结果.md` is a frozen historical record and was not edited.
