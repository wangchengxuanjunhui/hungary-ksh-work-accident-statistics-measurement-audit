# Additional file 3. Frozen official source manifest and verification record

**Manuscript:** What Hungarian work accident statistics measure: a cross-source measurement audit of the KSH annual series, industry table, yearbook and Eurostat ESAW data, 1990 to 2025 (Manuscript_draft_v0.7.md)

All sources were downloaded and frozen on 29 December 2026. The manuscript analyses this frozen snapshot.

## Table S3.1. Frozen KSH official files (8 files)

| File | Content | URL | Bytes | SHA-256 |
|---|---|---|---:|---|
| hu_ege0042.html | STADAT 4.1.1.45 Munkabalesetek, otthoni balesetek és tűzesetek | https://www.ksh.hu/stadat_files/ege/hu/ege0042.html | 30061 | 1cd737db295ea128317be74c3743a617c9baef01fa18a6d3a5758c008d2f8665 |
| hu_ege0043.html | STADAT 4.1.1.46 A munkabalesetek száma nemzetgazdasági ágak szerint | https://www.ksh.hu/stadat_files/ege/hu/ege0043.html | 66885 | 2d52837cd03b4b969ece7a17be6f6db4aa0f8e163a8b32d71aa0f61b96b65f42 |
| hu_ege0043_en.html | STADAT 4.1.1.46 EN | https://www.ksh.hu/stadat_files/ege/en/ege0043.html | 63994 | 2208ea55309440a1746aaa2b29a79cb4ee0b5a9a18d00f5ee7691b7d57d4fb34 |
| hu_statevk2025_3_4.pdf | Magyar statisztikai évkönyv 2025 fejezet 3.4 | https://www.ksh.hu/evkonyvek/2025/magyar-statisztikai-evkonyv-2025/pdf/statevk2025_3_4.pdf | 635550 | e1becc50f50df53e082b324a7d1f12c866442bfd6ea374c3bb24a97e550ba763 |
| hu_ege_modsz.html | KSH Egészségügy, balesetek módszertan (HU) | https://www.ksh.hu/docs/hun/modsz/ege_modsz.html | 49486 | 5d684555c837ba75278954cb2df83a4bb1a71993c2f287e262c6c666e61d8cb3 |
| hu_ege_meth.html | KSH Health, accidents methodology (EN) | https://www.ksh.hu/docs/eng/modsz/ege_meth.html | 44658 | f003b97c9c1a1655f28198a9f9d75feb4080821e886d7526b465becbb30affc8 |
| hu_meta_ADAC.html | KSH meta ADAC (Balesetek) | https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=110&p_ot_id=100&p_obj_id=ADAC | 32162 | 70bd1f932963bd87a65ea8dc0d823693bc0c426ca938e2f5d09ca35960606f79 |
| hu_meta_0581.html | KSH meta 0581 | https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=310&p_ot_id=300&p_obj_id=0581 | 4231 | d0d5a67a2410ff7b58fadee79cadfa25901c0cec4923a99bec90ddb6554d90c6 |

## Table S3.2. Frozen Eurostat ESAW API responses (3 files)

| File | Dataset | Content | URL | Bytes | SHA-256 | API updated |
|---|---|---|---|---:|---|---|
| eurostat_hsw_n2_01.json | hsw_n2_01 | Non-fatal accidents at work by NACE Rev. 2 activity and sex | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?geo=HU&format=JSON&lang=EN | 178211 | 2370da055cc353782a2c8c6bcbeb1efe040d78fac6e7c0c9969fd5b92e539ed0 | 2026-10-21T23:00:00+0200 |
| eurostat_hsw_n2_02.json | hsw_n2_02 | Fatal Accidents at work by NACE Rev. 2 activity | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_02?geo=HU&format=JSON&lang=EN | 47934 | 37c970552faebfca17c7cd40eb887c5cbbcbad15943995aac20c1310307d42c7 | 2026-10-21T23:00:00+0200 |
| eurostat_hsw_n2_04.json | hsw_n2_04 | Accidents at work by days lost and NACE Rev. 2 activity | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_04?geo=HU&format=JSON&lang=EN | 240988 | b05ac508cb8884c14f8461ec397b509b2eff251a2390f4f9c3e2676778b210e4 | 2026-09-25T11:00:00+0200 |

## Release and update metadata

- Both STADAT tables (ege0042 and ege0043) state a last update of 10 November 2026.
- The 2025 Statistical Yearbook chapter 3.4 PDF containing table 3.4.28 has creation date 12 August 2026 (13:43:41 +02:00) and modification date 4 September 2026 (09:45:50 +02:00).
- Eurostat API updates: hsw_n2_01 and hsw_n2_02 on 21 October 2026; hsw_n2_04 on 25 September 2026.
- The Eurostat 2020 value carries a break-in-series flag (b).

## Verification record

- Independent source-to-panel build (build_stage2_hu.py): 117 assertions, 0 failures.
- Independent re-parse and recomputation (verify_stage2_hu.py; separate HTML parser, PyMuPDF word-level extraction): 78 checks, 0 failures.
- Stage 2 number reconciliation: 46 checks, 0 failures.
- Industry-level total comparator (industry_total_comparator_hu.py; Eurostat total = hsw_n2_01 non-fatal + hsw_n2_02 fatal, with hsw_n2_04 TOTAL and FAT consistency checks by industry for 17 years): 19 checks, 0 failures.
- Stage 3 manuscript, tables, figure legends, STROBE and Additional file reconciliation: explicit checks of every reported value against the frozen panels and arithmetic recomputation, 0 failures (stage3_v04_numbers_reconciliation.json in the public repository).
- Figure verification: 363 checks, 0 failures (3 figures, 600 dpi PNG and TIFF, 4,016 pixels wide, RGB, TIFF LZW, source CSV per figure).
- KSH symbol legend: dash (en dash) means non-occurrence. The ege0043 fatal block contains 107 dash cells (treated as zero for the fatal closure check); the accident block contains no dash cells.
