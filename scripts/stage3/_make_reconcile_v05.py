# -*- coding: utf-8 -*-
import pathlib

src = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v04_numbers_hu.py")
dst = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v05_numbers_hu.py")
t = src.read_text(encoding="utf-8")
t = t.replace("round-027 Hungary stage 3 v0.4 numbers reconciliation", "round-027 Hungary stage 3 v0.5 numbers reconciliation")
t = t.replace("Manuscript_draft_v0.4.md, STROBE_checklist_en_v3_Hungary.md and Additional files 1 to 3",
              "Manuscript_draft_v0.5.md, STROBE_checklist_en_v4_Hungary.md and Additional files 1 to 3")
t = t.replace("stage3_v04_numbers_reconciliation.json", "stage3_v05_numbers_reconciliation.json")
t = t.replace('MS = STAGE3 / "Manuscript_draft_v0.4.md"', 'MS = STAGE3 / "Manuscript_draft_v0.5.md"')
t = t.replace('STROBE = STAGE3 / "STROBE_checklist_en_v3_Hungary.md"', 'STROBE = STAGE3 / "STROBE_checklist_en_v4_Hungary.md"')
t = t.replace('chk("v04_sha256", hashlib.sha256(V04.read_bytes()).hexdigest() ==\n       "8eeac8bed42c1b453a28dc594b0534e01ab3fb20b7b454fbef06e314347a445f")',
              'chk("v05_sha256", hashlib.sha256(V05.read_bytes()).hexdigest() ==\n       "cde1fb2930b12b2b37a83c5434faf935397b2585ad6691ca722f472d32e08ca6")')
t = t.replace('chk("v04_strobe_v3_refs_v04", "Manuscript_draft_v0.4.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)',
              'chk("v05_strobe_v4_refs_v05", "Manuscript_draft_v0.5.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)')
old = 'chk("v04_af2_s24_23_rows", all(sid in a2 for sid in rob_ids) and len(rob_ids) == 23)'
new = ('rob_ids_display = ["R07_ege0042_accidents_2010_2024" if x == "R07_ege0043_accidents_2010_2024" '
       'else x for x in rob_ids]\n'
       'chk("v04_af2_s24_23_rows", all(sid in a2 for sid in rob_ids_display) and len(rob_ids) == 23\n'
       '    and "R07_ege0043_accidents_2010_2024" not in a2)')
assert old in t
t = t.replace(old, new)
old2 = 'n_fail = sum(1 for c in CHECKS if not c["ok"])'
new2 = '''# ---------- v0.5 Gate B v3 P2 editorial checks ----------
chk("v05_table5_note", "which equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal in all 17 years from 2008 to 2024" in MS_TEXT)
chk("v05_across_break_fixed", "After the 1994 break (1994 to 2025), the changes were -40.88% for accidents and -55.93% for the rate" in MS_TEXT
    and "Across the 1994 break the changes were" not in MS_TEXT)
chk("v05_2008_2009_reason", "The external comparison was restricted to 2010 to 2024" in MS_TEXT
    and "Eurostat data for 2008 and 2009 were used only for the internal consistency checks" in MS_TEXT)
chk("v05_esaw_differ", "Third, the official sources differ in four places" in MS_TEXT
    and "distinguishes the ESAW-based NACE sector table from the combined table aligned from 2025" in MS_TEXT)
chk("v05_ai_scope", "were used for language preparation, editing, formatting and review comments" in MS_TEXT
    and "used only for language preparation, editing and formatting" not in MS_TEXT)
chk("v05_af2_r07_fixed", "R07_ege0042_accidents_2010_2024" in a2 and "R07_ege0043_accidents_2010_2024" not in a2)
chk("v05_strobe_1b_count", "299 words including section labels (287 excluding labels)" in STROBE_TEXT)
chk("v05_strobe_13c_14c", "| 13c |" in STROBE_TEXT and "| 14c |" in STROBE_TEXT
    and "Not applicable; Results, Frozen sources" not in STROBE_TEXT)
chk("v05_strobe_no_na_location", "| 14c | Summarise follow-up time | Not applicable |" not in STROBE_TEXT)
chk("v05_abstract_299", len(ab.split()) == 299 and len(re.sub(r"\\*\\*[^*]+:\\*\\*", "", ab).split()) == 287)

n_fail = sum(1 for c in CHECKS if not c["ok"])'''
assert old2 in t
t = t.replace(old2, new2)
dst.write_text(t, encoding="utf-8")
print("written", dst.name, len(t))
