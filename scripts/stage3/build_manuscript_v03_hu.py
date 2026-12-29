# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.3.md for round-027 Hungary after Gate B v1 review.

Applies targeted replacements to v0.2, renumbers citations after removing two
less essential BMJ Open self-citations (Rezaei Darzi 2022 and Sagaro 2021; the
remaining three BMJ Open papers are retained, 3/16 = 18.8%), and writes the new
16-entry reference list. v0.2 is left untouched.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V02 = STAGE3 / "Manuscript_draft_v0.2.md"
V03 = STAGE3 / "Manuscript_draft_v0.3.md"

# (label, old, new) -- each old must occur exactly once in v0.2
EDITS = [
    # Abstract Results: approximate implied denominator; percentage base
    ("abstract_denominator_caveat",
     "Between 1993 and 1994, accidents fell 28.95% while the rate fell 61.44%, implying the denominator rose from 1,652,092 to 3,043,983 (+84.25%).",
     "Between 1993 and 1994, accidents fell 28.95% while the rate fell 61.44%, implying an approximate denominator rise from 1,652,092 to 3,043,983 (+84.25%; derived from a one-decimal published rate)."),
    ("abstract_eurostat_base",
     "Eurostat matched ege0043 in 5 of 15 years, equalled non-fatal counts only in 2010, and exceeded ege0043 by 9.06% to 23.01% in 9 years.",
     "Eurostat matched ege0043 in 5 of 15 years, equalled non-fatal counts only in 2010, and exceeded the ege0043 total by 9.06% to 23.01% of the Eurostat total in 9 years."),
    # Strengths
    ("strengths_first_to_our_knowledge",
     "- This is the first cross-source measurement audit of the 36-year Hungarian KSH work accident series, the 16-year industry table, the 2025 yearbook table and the Eurostat ESAW delivery for Hungary.",
     "- To our knowledge, this is the first cross-source measurement audit of the 36-year Hungarian KSH work accident series, the 16-year industry table, the 2025 yearbook table and the Eurostat ESAW delivery for Hungary, within the databases searched."),
    ("strengths_five_databases",
     "- The frozen official documents do not explain several observed discrepancies, and the literature search covered four databases and read records at title and abstract level.",
     "- The frozen official documents do not explain several observed discrepancies, and the literature search covered five databases and read records at title and abstract level."),
    # Introduction: drop refs 13 and 16, relocate citations, add Additional file 1
    ("intro_evidence_sentence",
     "Quality assessments of injury surveillance data show that two hospital data sources covering the same events can disagree in count and composition [12], that a surveillance dataset can under-represent particular regions and age groups [13], and that reporting of occupational injuries is influenced by macro-environment factors [14]. A scoping review of mining injuries found inconsistent injury definitions and rates across studies [15], and descriptive rates based on service-contact records depend on a defined at-risk denominator [16]. In Europe, the European Agency for Safety and Health at Work reviewed methods for estimating work-related accidents and illnesses among the self-employed and found that they differ across countries [17].",
     "Quality assessments of injury surveillance data show that two hospital data sources covering the same events can disagree in count and composition [12], and that reporting of occupational injuries is influenced by macro-environment factors [14]. A scoping review of mining injuries found inconsistent injury definitions and rates across studies [15]. In Europe, the European Agency for Safety and Health at Work reviewed methods for estimating work-related accidents and illnesses among the self-employed and found that they differ across countries [17]."),
    ("intro_contribution_extra",
     "The contribution is a cross-source measurement audit based on 11 frozen official files, 13 verbatim official methodology statements, 23 robustness and sensitivity entries, and an external Eurostat comparison, reported under the STROBE guidance [18].",
     "The contribution is a cross-source measurement audit based on 11 frozen official files, 13 verbatim official methodology statements (Additional file 1), 23 robustness and sensitivity entries, and an external Eurostat comparison, reported under the STROBE guidance [18]."),
    # Methods: STROBE adaptation, frozen snapshot, source manifest
    ("methods_strobe_adaptation",
     "The audit followed the Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) checklist for observational research as a reporting guide [18].",
     "The audit followed the Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) checklist for observational research as a reporting guide [18]. STROBE was designed for individual-participant studies and was adapted here to aggregate table cells: item 6b has no participant analogue, and its cell-level analogue is given in the checklist note."),
    ("methods_snapshot_full_hashes",
     "All 11 files were stored with byte counts and SHA-256 hashes (Table 1). The 2020 Eurostat flag was recorded as a break in series.",
     "All 11 files were stored with byte counts and full SHA-256 hashes (Table 1; Additional file 3). The analyses refer to this frozen snapshot of 29 December 2026. The 2020 Eurostat flag was recorded as a break in series."),
    # Methods definitions: ege0043 total includes fatal; footnote e accurate; conversions; dashes
    ("defs_rate_footnote",
     "KSH footnotes define the rate denominators: ege0042 uses the average number of full-time and part-time employed physical occupations until 1993 and employee data from the Labour Force Survey (LFS) from 2009, calculated according to methodological changes introduced on 1 January 2021; yearbook footnote a gives 2010 as the start; ege0043 states that its rate is calculated from LFS employee data.",
     "KSH footnotes define the rate denominators: footnote e of ege0042 states that the rate is based on employee data of the Labour Force Survey (LFS), that until 1993 it was based on the average number of full-time and part-time employed physical occupations, and that from 2009 it is calculated according to the methodological changes introduced on 1 January 2021; footnote e does not separately define the denominator for 1994 to 2008. Yearbook footnote a gives 2010 as the start of the LFS-based calculation; ege0043 states that its rate is calculated from LFS employee data."),
    ("defs_ege0043_includes_fatal",
     "The unit for ege0043 was the year by industry (2010 to 2025, 16 years, 19 national economy branches A to S and a Total row) in three blocks: work accidents, fatal work accidents, and the rate per 10,000 employees.",
     "The unit for ege0043 was the year by industry (2010 to 2025, 16 years, 19 national economy branches A to S and a Total row) in three blocks: work accidents, fatal work accidents, and the rate per 10,000 employees. In ege0043 the 'Number of accidents' total includes the fatal accidents reported separately in the block headed 'Of which: fatal accidents'."),
    ("defs_conversions_dash",
     "Derived quantities were a rate per 100,000 employees (rate per 1,000 times 100 for ege0042, or rate per 10,000 times 10 for ege0043), the implied denominator (annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer), percentage changes, percentage differences and percentage point differences. All published values were analysed as printed. No value was imputed, interpolated or deleted, and no annual series was revised.",
     "Derived quantities were a rate per 100,000 employees (rate per 1,000 times 100 for ege0042, or rate per 10,000 times 10 for ege0043, using the printed rate without re-rounding), the implied denominator (annual accidents divided by the rate per 1,000 employees times 1,000, rounded to the nearest integer), percentage changes, percentage differences and percentage point differences. All published values were analysed as printed. KSH's symbol legend defines a dash as non-occurrence; the ege0043 accident block contains no dash cells, and the fatal block contains 107 dash cells, which were treated as zero for the fatal-block closure check. No missing value was imputed, interpolated or deleted, and no annual series was revised."),
    # Methods procedures
    ("proc_a4_additionalfile1",
     "(A4) Official text audit: 13 statements were extracted verbatim from the frozen Hungarian and English footnotes, methodology pages and metadata pages and checked for existence in the frozen files.",
     "(A4) Official text audit: 13 statements were extracted verbatim from the frozen Hungarian and English footnotes, methodology pages and metadata pages and checked for existence in the frozen files; the original text, English gloss, source file and location of each statement are reproduced in Additional file 1."),
    ("proc_a5_median_base",
     "with match classes exact match to the Eurostat total, equals Eurostat non-fatal only, and mismatch, and with the median industry-level percentage difference across the 19 industries.",
     "with match classes exact match to the Eurostat total, equals Eurostat non-fatal only, and mismatch, and with the median (range) industry-level percentage difference across the 19 industries relative to the Eurostat non-fatal count (Additional file 2)."),
    ("proc_a6_robustness_counts",
     "A sensitivity analysis replaced the provisional 2025 STADAT values (21,235 accidents and 70 fatal) with the yearbook values (21,252 and 65) and recomputed the 2024 to 2025 change.",
     "A sensitivity analysis replaced the provisional 2025 STADAT values (21,235 accidents and 70 fatal) with the yearbook values (21,252 and 65) and recomputed the 2024 to 2025 change. The 23 robustness and sensitivity entries comprise 12 log-linear trend scenarios, one replacement sensitivity analysis and 10 reported scenario values."),
    ("proc_a7_counts",
     "(A7) Verification: the build script asserted consistency between frozen sources, panel values and summary results; an independent script re-parsed the frozen HTML with a different parser, decoded the PDF word by word and recomputed the main figures; a separate reconciliation script checked every number reported in the documents against the frozen results.",
     "(A7) Verification: the build script asserted consistency between frozen sources, panel values and summary results (117 assertions); an independent script re-parsed the frozen HTML with a different parser, decoded the PDF word by word and recomputed the main figures (78 checks); the stage 2 number reconciliation passed 46 checks; and a separate stage 3 reconciliation script checked every number reported in the manuscript, tables, figure legends and STROBE checklist against the frozen results (Additional file 3 records the verification)."),
    # Results: Table 1 note full hashes
    ("table1_note_full_hashes",
     "Note: SHA-256 digests are abbreviated to the first eight hexadecimal characters. Full hashes, frozen byte files and derived panels are recorded in the audit manifest and the public repository.",
     "Note: SHA-256 digests are abbreviated to the first eight hexadecimal characters. Full hashes, frozen byte files and derived panels are recorded in Additional file 3 and in the audit manifest and the public repository."),
    # Results: 1994 denominator label
    ("results_1994_denominator",
     "Second, the rate per 1,000 employees column is separated before 1994: from 1990 to 1993 the denominator was the average number of full-time and part-time employed physical occupations, and from 1994 it switched to LFS employee data.",
     "Second, the rate per 1,000 employees column is separated before 1994: the frozen footnote states that the rate is based on employee data of the Labour Force Survey, that from 1990 to 1993 the denominator was the average number of full-time and part-time employed physical occupations, and that from 2009 it is calculated according to the methodological changes introduced on 1 January 2021; the footnote does not separately define the 1994 to 2008 denominator, and yearbook footnote a places the LFS-based calculation from 2010."),
    # Results: concordance four contradictions
    ("results_concordance_intro",
     "All 13 audited statements were found verbatim in the frozen sources. They define the reporting year basis, the ESAW switch from 2025, the denominator rules, the case definition of more than three days of incapacity and fatalities in the yearbook, and the release policy that provisional ESAW data are published in the year after the reference year and final data in the second year.",
     "All 13 audited statements were found verbatim in the frozen sources; their original text, English gloss, source file and location are reproduced in Additional file 1. They define the reporting year basis, the ESAW switch from 2025, the denominator rules, the case definition of more than three days of incapacity and fatalities in the yearbook, and the release policy that provisional ESAW data are published in the year after the reference year and final data in the second year."),
    ("results_four_contradictions",
     "Three contradictions were found between official statements. First, the start year of the LFS-based rate:",
     "Four contradictions were found between official statements. First, the start year of the LFS-based rate:"),
    ("results_fourth_contradiction",
     "Third, the 2025 values: STADAT ege0042 and ege0043 report 21,235 work accidents, 70 fatal work accidents and 5.2 per 1,000 employees (520 per 100,000), while yearbook table 3.4.28 reports 21,252 work accidents, 65 fatal work accidents and 518 per 100,000. No text in the 11 frozen sources explains the 17-case or 5-fatal difference.",
     "Third, the 2025 values: STADAT ege0042 and ege0043 report 21,235 work accidents, 70 fatal work accidents and 5.2 per 1,000 employees (520 per 100,000), while yearbook table 3.4.28 reports 21,252 work accidents, 65 fatal work accidents and 518 per 100,000. Fourth, footnote e of ege0042 applies the methodological changes introduced on 1 January 2021 to the rate from 2009, whereas metadata page ADAC states that on a methodological change already published data are not revised retrospectively. No text in the 11 frozen sources explains the 17-case or 5-fatal difference."),
    # Results: Table 3 note dash handling
    ("table3_note_dash",
     "Note: Differences are ege0042 minus ege0043. The industry closure gap is the sum of the 19 industry accident counts minus the ege0043 Total for the year (not shown for 2025 because the closure gap is 0). The 2025 values are provisional.",
     "Note: Differences are ege0042 minus ege0043. The industry closure gap is the sum of the 19 industry accident counts minus the ege0043 Total for the year (not shown for 2025 because the closure gap is 0); the accident block contains no dash cells. In the separate fatal block, dashes are non-occurrence symbols per the KSH legend (107 cells) and were treated as zero for the fatal closure check, which closed in all 16 years. The 2025 values are provisional."),
    # Results: yearbook provisional clarification
    ("results_yearbook_2025_provisional",
     "For 2025 the yearbook reports 21,252 work accidents and 65 fatal work accidents, while STADAT reports 21,235 and 70:",
     "For 2025 the yearbook reports 21,252 work accidents and 65 fatal work accidents, while STADAT reports 21,235 and 70 (the yearbook 2025 value is not marked preliminary in the frozen PDF, whereas the STADAT 2025 values are):"),
    # Table 4 note
    ("table4_note_provisional",
     "Note: Differences are yearbook minus ege0042. The ege0042 rate per 100,000 is the published rate per 1,000 employees multiplied by 100. The 2025 ege0042 values are provisional.",
     "Note: Differences are yearbook minus ege0042. The ege0042 rate per 100,000 is the published rate per 1,000 employees multiplied by 100. The 2025 ege0042 values are provisional; the yearbook 2025 values are not marked preliminary."),
    # Results Eurostat: 2020 flag, 2010 wording, all 19 industries, 2022 three sources
    ("results_eurostat_2020flag",
     "A break-in-series flag was attached to the Eurostat 2020 value.",
     "A break-in-series flag was attached to the Eurostat 2020 value, which limits interpretation of that year."),
    ("results_eurostat_2010",
     "In 2010 ege0043 (19,989) equalled the Eurostat non-fatal count only and was 96 below the Eurostat total of 20,085 (-0.48%), consistent with the fatal count being omitted.",
     "In 2010 ege0043 (19,989) equalled the Eurostat non-fatal count only and was 96 below the Eurostat total of 20,085 (-0.48%); ege0043 reports 96 fatal accidents in that year and the ege0043 total includes them, so the frozen files do not explain why the ege0043 total equals the Eurostat non-fatal count."),
    ("results_eurostat_all19",
     "The mismatch was spread across all 19 industries: the median industry-level difference in mismatch years was -16.47% in 2012, -8.91% in 2013, -16.46% in 2016, -8.92% in 2017, -16.61% in 2020, -8.93% in 2021, -16.48% in 2022, -16.54% in 2023 and -22.88% in 2024, while the median difference in match years was between 0.00% and 0.47%.",
     "In each of the nine mismatch years all 19 industry-level differences relative to the Eurostat non-fatal count were negative (ranges across industries -16.89% to -14.29% in 2012, -9.35% to -6.79% in 2013, -16.85% to -14.71% in 2016, -16.67% to -6.55% in 2017, -16.91% to -14.37% in 2020, -11.11% to -6.58% in 2021, -20.00% to -14.88% in 2022, -16.95% to -15.06% in 2023 and -23.23% to -21.28% in 2024); the median industry-level difference was -16.47% in 2012, -8.91% in 2013, -16.46% in 2016, -8.92% in 2017, -16.61% in 2020, -8.93% in 2021, -16.48% in 2022, -16.54% in 2023 and -22.88% in 2024, while the median difference in match years was between 0.00% and 0.47% (Additional file 2)."),
    ("results_eurostat_2022_fatal",
     "Fatal work accident counts agreed between ege0043 and Eurostat in 14 of the 15 years; the exception was 2022, when ege0043 reported 75 and Eurostat 70 (+5).",
     "Fatal work accident counts agreed between ege0043 and Eurostat in 14 of the 15 years; the exception was 2022, when ege0043 reported 75 and Eurostat 70 (+5). In 2022 the three sources reported 68 fatal work accidents in ege0042, 75 in ege0043 and 70 in Eurostat."),
    ("table5_note",
     "Note: Eurostat total is hsw_n2_04 TOTAL (days-lost D_GE4 plus FAT). Fatal difference is ege0043 fatal minus Eurostat fatal. The Eurostat 2020 value carries a break-in-series flag (b). Source: Eurostat dissemination API for Hungary, accessed 29 December 2026.",
     "Note: Eurostat total is hsw_n2_04 TOTAL (days-lost D_GE4 plus FAT). The ege0043 total includes the fatal accidents listed separately as 'Of which: fatal accidents'. Difference % is (ege0043 minus Eurostat total) divided by the Eurostat total. Fatal difference is ege0043 fatal minus Eurostat fatal. The Eurostat 2020 value carries a break-in-series flag (b). Source: Eurostat dissemination API for Hungary, accessed 29 December 2026."),
    # Results robustness composition and 6.67
    ("results_robustness_counts",
     "Log-linear trends confirmed that the direction of change depends on the window and on the break structure.",
     "The 23 robustness and sensitivity entries comprise 12 log-linear trend scenarios, one replacement sensitivity analysis and 10 reported scenario values (Additional file 2). Log-linear trends confirmed that the direction of change depends on the window and on the break structure."),
    ("results_robustness_667",
     "the direction was unchanged, and the differences were 0.08 and 6.66 percentage points respectively.",
     "the direction was unchanged, and the differences were 0.08 and 6.67 percentage points respectively (6.66 from the rounded values)."),
    # Figure 1 legend fix
    ("fig1_legend_fatal",
     "(C) Fatal work accidents, falling from 428 in 1990 to 70 in 2025, with the 2013 local peak of 76 and the 2020 low of 64.",
     "(C) Fatal work accidents, falling from 428 in 1990 to 70 in 2025, with a local peak of 86 in 2015 and the series low of 62 in 2023."),
    # Discussion: what the audit adds
    ("discussion_sameday",
     "Second, the two same-day STADAT tables do not agree:",
     "Second, the two simultaneously updated STADAT tables do not agree:"),
    ("discussion_fourth_conflict",
     "Third, the official texts themselves conflict: ege0042 footnote e and the table break place the LFS rate change in 2009, while yearbook footnote a gives 2010; ege0042 gives 2025 as the ESAW start year, while metadata page ADAC gives 2010 and the methodology page states that the NACE sector table is ESAW based across its full series; and the 2025 values are printed as 21,235 accidents, 70 fatal and 520 per 100,000 in STADAT but 21,252, 65 and 518 per 100,000 in the yearbook.",
     "Third, the official texts themselves conflict in four places: ege0042 footnote e and the table break place the LFS rate change in 2009, while yearbook footnote a gives 2010; footnote e applies the 1 January 2021 methodological change back to 2009 while metadata page ADAC states that already published data are not revised retrospectively; ege0042 gives 2025 as the ESAW start year, while metadata page ADAC gives 2010 and the methodology page states that the NACE sector table is ESAW based across its full series; and the 2025 values are printed as 21,235 accidents, 70 fatal and 520 per 100,000 in STADAT but 21,252, 65 and 518 per 100,000 in the yearbook."),
    ("discussion_eurostat_all19_median",
     "with the gap spread across all 19 industries (median industry difference -8.91% to -22.88%).",
     "with all 19 industry-level differences negative in every mismatch year and median industry differences of -8.91% to -22.88% relative to the Eurostat non-fatal count."),
    # Discussion: Four worked consequences
    ("worked1_rounding",
     "The rate fall between 1993 and 1994 alone was 61.44%, compared with a 28.95% fall in accidents, because the denominator rose 84.25%.",
     "The rate fall between 1993 and 1994 alone was 61.44%, compared with a 28.95% fall in accidents, because the implied denominator derived from the rounded published rate rose by approximately 84.25%."),
    ("worked1_garbled",
     "Using the published 90, 1993-based and post-1994 segments as a single line overstates the improvement. The 2009 and 2025 breaks mark further changes in rate denominators and ESAW processing.",
     "Reading the published 1990 to 1993 and post-1994 segments as a single line overstates the improvement. The 2009 break marks a further change in the rate denominator, and the 2025 break marks provisional ESAW processing; the implied denominator changed by only -1.14% between 2024 and 2025."),
    ("worked2_nace842",
     "The two tables share a 10 November 2026 update date but differ in every year from 2010 to 2024, and the exclusion of NACE'08 842 organisations named in the ege0043 footnote cannot explain differences of 15 to 233 accidents across all industries. The 2025 agreement at 21,235 is the first equal value and does not show that the earlier differences are zero. The table chosen therefore changes the industry share and trend statement.",
     "The two tables share a 10 November 2026 update date but differ in every year from 2010 to 2024. The ege0043 footnote excludes organisations of NACE'08 842, but the published tables do not quantify that exclusion; a fixed exclusion cannot by itself explain a difference that varies from 15 to 233 and changes sign to -33 in 2023, and its contribution cannot be determined from the frozen files. The 2025 agreement at 21,235 is the first equal value and does not show that the earlier differences are zero. The table chosen therefore changes the industry share and trend statement."),
    ("worked4_8001",
     "The mining series falls from 80 in 2010 to 5 in 2016 and 2017, then rises to 16 in 2023 and 12 in 2025, within a total of 8,001 to 24,055 accidents.",
     "The mining series falls from 80 in 2010 to 5 in 2016 and 2017, then rises to 16 in 2023 and 12 in 2025, within ege0043 annual totals of 17,129 (2012) to 23,886 (2019)."),
    # Discussion: relation to previous work (drop two self-citations, renumber later)
    ("relation_rezaei",
     "Rezaei Darzi and colleagues showed that two Victorian hospital data sources covering the same events differed by about 10,000 cases and identified regional under-representation [12,13].",
     "Rezaei Darzi and colleagues showed that two Victorian hospital data sources covering the same events disagreed in count and composition [12]."),
    ("relation_sagaro",
     "Sagaro and colleagues derived injury and disease rates for seafarers from service contacts with a defined at-risk population [16], and Cruz-Ausejo and colleagues found inconsistent injury rates and definitions across mining studies [15].",
     "Cruz-Ausejo and colleagues found inconsistent injury rates and definitions across mining studies [15]."),
    ("relation_sameday",
     "or treated breaks, implied denominators and same-day source disagreements as primary outcomes.",
     "or treated breaks, implied denominators and disagreements between the sources as primary outcomes."),
    # New hypotheses paragraph before Implications; also soften rule 6 and denominator rule 2
    ("discussion_hypotheses",
     "### Implications for use of the tables",
     "### Possible explanations for the Eurostat gap\n\nThe year-grouped pattern of the Eurostat gap is consistent with several untested mechanisms. First, the two products may reflect different data vintages: the Eurostat datasets were updated in September and October 2026 and the STADAT tables on 10 November 2026, and the frozen files contain no revision log linking the deliveries. Second, coverage and organisational scope may differ: the ege0043 footnote excludes organisations of NACE'08 842, whereas the Eurostat ESAW delivery may include or classify them differently, and the size of that exclusion is not published. Third, case inclusion and reporting channels may differ, for example in the treatment of self-employed workers, unreported cases or particular branches, although both definitions refer to accidents with more than three days of lost work and fatalities. Fourth, the 2020 Eurostat value carries a break-in-series flag. These hypotheses cannot be tested with the 11 frozen aggregate files; they identify what a reconciliation with data producers would need to establish.\n\n### Implications for use of the tables"),
    ("rule2_denominator",
     "Second, when a rate is cited, state which denominator applies: the pre-1994 physical-worker average, the post-1994 LFS employee series, the 2009 or 2010 methodological change and the 2025 ESAW processing.",
     "Second, when a rate is cited, state which denominator basis applies: the pre-1994 physical-worker average, the LFS employee basis described in footnote e, the 2009 or 2010 methodological change and the 2025 ESAW processing."),
    ("rule6_soften",
     "Sixth, do not read year-on-year changes, industry shares or the mining series as changes in occupational risk, policy or enforcement, because the source tables contain unresolved breaks, residuals and cross-source gaps.",
     "Sixth, year-on-year changes, industry shares and the mining series should not be interpreted as changes in occupational risk, policy or enforcement without addressing the documented breaks, residuals and cross-source gaps."),
    # Limitations
    ("limitations_fourth",
     "Fourth, the official texts in the 11 frozen files do not resolve the 2009 or 2010 start year, the 2025 ESAW start year, the 15-year differences between ege0042 and ege0043, the 7 non-closure years, or the 9-year Eurostat discrepancy; the audit reports these as documented disagreements and does not attribute them to a single mechanism.",
     "Fourth, the official texts in the 11 frozen files do not resolve the 2009 or 2010 start year, the 1994 to 2008 denominator definition, the 2025 ESAW start year, the 15-year differences between ege0042 and ege0043, the 7 non-closure years, or the 9-year Eurostat discrepancy; the audit reports these as documented disagreements and does not attribute them to a single mechanism."),
    # Conclusions
    ("conclusions_denominator",
     "and the 1994 denominator change raised the implied denominator by 84.25% while accidents fell 28.95%,",
     "and the 1994 denominator change raised the implied denominator (derived from the rounded published rate) by approximately 84.25% while accidents fell 28.95%,"),
    ("conclusions_eurostat",
     "Eurostat ESAW data match ege0043 in 5 of 15 years, equal its non-fatal count only in 2010, and exceed it by 9.06% to 23.01% in 9 years.",
     "Eurostat ESAW data match ege0043 in 5 of 15 years, equal its non-fatal count only in 2010, and exceed the ege0043 total by 9.06% to 23.01% of the Eurostat total in 9 years."),
    ("conclusions_basis",
     "The audit provides a reproducible, verified basis for what these Hungarian tables can and cannot measure.",
     "The audit provides an auditable, verified basis for what these Hungarian tables can and cannot measure."),
    # Declarations data availability and AI statement
    ("data_availability_additionalfiles",
     "All derived aggregate panels, analysis code and verification scripts are to be deposited in a public repository before submission, and the repository address will be given on the title page.",
     "Additional files 1 to 3 (official statements, annual series and rate and industry supplements, and the frozen source manifest) accompany the manuscript. All derived aggregate panels, analysis code and verification scripts are to be deposited in a public repository before submission, and the repository address will be given on the title page."),
    ("ai_statement",
     "**Generative AI statement:** Generative artificial intelligence tools were used only for language preparation and editing. All data extraction, calculations, numbers and interpretations were verified by the author.",
     "**Generative AI statement:** Generative artificial intelligence tools (DeepSeek Harness, DeepSeek) were used only for language preparation, editing and formatting. All data extraction, calculations, numbers and interpretations were verified by the author."),
]

REFS_NEW = {
    1: "Hungarian Central Statistical Office (KSH). STADAT table 4.1.1.45: work accidents, home accidents and fires, Hungary, 1990-2025 (ege0042). Budapest: KSH. Available from: https://www.ksh.hu/stadat_files/ege/hu/ege0042.html (accessed 29 December 2026).",
    2: "Hungarian Central Statistical Office (KSH). STADAT table 4.1.1.46: number of work accidents by national economy branch, Hungary, 2010-2025 (ege0043), Hungarian and English versions. Budapest: KSH. Available from: https://www.ksh.hu/stadat_files/ege/en/ege0043.html (accessed 29 December 2026).",
    3: "Hungarian Central Statistical Office (KSH). Hungarian Statistical Yearbook 2025, chapter 3.4, table 3.4.28. Budapest: KSH. Available from: https://www.ksh.hu/evkonyvek/2025/magyar-statisztikai-evkonyv-2025/pdf/statevk2025_3_4.pdf (accessed 29 December 2026).",
    4: "Eurostat. Accidents at work statistics: non-fatal accidents at work by NACE Rev. 2 activity and sex (hsw_n2_01), fatal accidents at work by NACE Rev. 2 activity (hsw_n2_02), accidents at work by days lost and NACE Rev. 2 activity (hsw_n2_04), Hungary, 2008-2024. Dissemination API, updated 21 October 2026 and 25 September 2026. Available from: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?geo=HU&format=JSON&lang=EN; https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_02?geo=HU&format=JSON&lang=EN; https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_04?geo=HU&format=JSON&lang=EN (accessed 29 December 2026).",
    5: "Hungarian Central Statistical Office (KSH). Health, accidents methodology: methodological change from reference year 2025 (Hungarian and English pages). Budapest: KSH. Available from: https://www.ksh.hu/docs/eng/modsz/ege_meth.html (accessed 29 December 2026).",
    6: "Hungarian Central Statistical Office (KSH). Metadata page ADAC: accidents. Budapest: KSH. Available from: https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=110&p_ot_id=100&p_obj_id=ADAC (accessed 29 December 2026).",
    7: "Hungarian Central Statistical Office (KSH). Metadata page 0581: TE\u00c1OR'08 classification. Budapest: KSH. Available from: https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=310&p_ot_id=300&p_obj_id=0581 (accessed 29 December 2026).",
    8: "Tompa E, Mofidi A, van den Heuvel S, et al. Economic burden of work injuries and diseases: a framework and application in five European Union countries. BMC Public Health. 2021;21(1):49. doi:10.1186/s12889-020-10050-7",
    9: "Merisalu E, Lepp\u00e4l\u00e4 J, Jakob MC, et al. Variation in Eurostat and national statistics of accidents in agriculture. Agron Res. 2019;17(5):1969-1983. doi:10.15159/ar.19.190",
    10: "Ivascu LV, Cioca LI. Occupational accidents assessment by field of activity and investigation model for prevention and control. Safety. 2019;5(1):12. doi:10.3390/safety5010012",
    11: "Yalçın E. Socioeconomic determinants of occupational accidents in OECD countries. Rev Cercet Interv Soc. 2026;94:7-25. doi:10.33788/rcis.94.1",
    12: "Rezaei Darzi E, Berecki-Gisolf J. Assessing the quality of emergency department data for injury surveillance in Victoria, Australia: a comparative analysis of two Victorian hospital data sources. BMJ Open. 2024;14(6):e084621. doi:10.1136/bmjopen-2024-084621",
    13: "Mudenha WF, Naicker N, Singh T. Impact of the macro-environment on the reporting of occupational injuries and illnesses by low-income workers compared to middle-income workers in South Africa: a mixed-methods study protocol. BMJ Open. 2022;12(8):e063384. doi:10.1136/bmjopen-2022-063384",
    14: "Cruz-Ausejo L, Cama-Ttito NA, Flores Solano P, et al. Occupational accidents in mining workers: scoping review of studies published in the last 13 years. BMJ Open. 2024;14(10):e080572. doi:10.1136/bmjopen-2023-080572",
    15: "European Agency for Safety and Health at Work. A review of methods used across Europe to estimate work-related accidents and illnesses among the self-employed. Luxembourg: Publications Office of the European Union; 2010. doi:10.2802/39479",
    16: "von Elm E, Altman DG, Egger M, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X",
}

OLD_TO_NEW = {}
for n in range(1, 13):
    OLD_TO_NEW[n] = n
OLD_TO_NEW.update({14: 13, 15: 14, 17: 15, 18: 16})


def main():
    v02_bytes = V02.read_bytes()
    text = v02_bytes.decode("utf-8")
    out = text
    for label, old, new in EDITS:
        cnt = out.count(old)
        if cnt != 1:
            raise SystemExit(f"EDIT {label}: occurrence count {cnt} (expected 1)")
        out = out.replace(old, new, 1)

    # renumber citations in body (drop 13 and 16 must have no remaining occurrence)
    head, refs = out.split("## References", 1)

    def renum(m):
        nums = [int(x) for x in m.group(1).split(",")]
        new = []
        for n in nums:
            if n in (13, 16):
                raise SystemExit(f"removed reference [{n}] still cited in body near: "
                                 + head[max(0, m.start() - 80):m.start() + 80])
            if n not in OLD_TO_NEW:
                raise SystemExit(f"unexpected citation [{n}]")
            new.append(OLD_TO_NEW[n])
        return "[" + ",".join(str(x) for x in sorted(new)) + "]"

    head_new = re.sub(r"\[(\d+(?:,\d+)*)\]", renum, head)

    ref_lines = ["", ""]
    for n in range(1, 17):
        ref_lines.append(f"{n}. {REFS_NEW[n]}")
    refs_new = "\n".join(ref_lines) + "\n"
    out_new = head_new + "## References" + refs_new

    # assertions on removed/added content
    must_absent = ["8,001", "2013 local peak", "2020 low of 64", "2013 peak", "2020 low",
                   "four databases", "13 log-linear trend", "same-day",
                   "cannot explain differences of 15 to 233",
                   "bmjopen-2022-063115", "bmjopen-2020-044633", "YALÇIN"]
    for tok in must_absent:
        assert tok not in out_new, f"unexpected residual token: {tok}"
    must_present = ["local peak of 86 in 2015", "series low of 62 in 2023", "five databases",
                    "12 log-linear trend scenarios", "23 robustness and sensitivity entries",
                    "Four contradictions", "Additional file 1", "Additional file 2",
                    "Additional file 3", "107 dash cells", "6.67 percentage points", "17,129 (2012) to 23,886 (2019)",
                    "Possible explanations for the Eurostat gap", "approximately 84.25%",
                    "relative to the Eurostat non-fatal count", "bmjopen-2024-084621", "bmjopen-2022-063384",
                    "bmjopen-2023-080572", "DeepSeek Harness"]
    for tok in must_present:
        assert tok in out_new, f"missing expected token: {tok}"

    V03.write_bytes(out_new.encode("utf-8"))
    assert V02.read_bytes() == v02_bytes, "v0.2 modified!"

    # check citation sequence
    body = out_new.split("## References")[0]
    cited = []
    for m in re.finditer(r"\[(\d+(?:,\d+)*)\]", body):
        for x in m.group(1).split(","):
            n = int(x)
            if n not in cited:
                cited.append(n)
    ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", out_new.split("## References")[1])]
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", out_new, re.S).group(1)
    meta = {
        "generated_at": "2026-12-29",
        "input": V02.name,
        "input_bytes": len(v02_bytes),
        "input_sha256": hashlib.sha256(v02_bytes).hexdigest(),
        "output": V03.name,
        "output_bytes": len(out_new.encode("utf-8")),
        "output_sha256": hashlib.sha256(out_new.encode("utf-8")).hexdigest(),
        "output_lines": len(out_new.splitlines()),
        "output_words": len(out_new.split()),
        "abstract_words": len(ab.split()),
        "n_edits": len(EDITS),
        "edit_labels": [e[0] for e in EDITS],
        "references_count": len(ref_nums),
        "reference_numbers": ref_nums,
        "citation_first_order": cited,
        "citation_order_ok": cited == list(range(1, 17)),
        "bmj_selfcite_count": sum(1 for d in ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572",
                                              "10.1136/bmjopen-2024-084621", "10.1136/bmjopen-2022-063115",
                                              "10.1136/bmjopen-2020-044633"]
                                  if d in out_new.split("## References")[1]),
    }
    (SRC / "build_v03_hu_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (STAGE3 / "build_v03_hu_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
