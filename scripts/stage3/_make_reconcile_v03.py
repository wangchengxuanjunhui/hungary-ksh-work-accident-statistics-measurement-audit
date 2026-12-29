# -*- coding: utf-8 -*-
import pathlib

src = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v01_numbers_hu.py")
dst = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\reconcile_stage3_v03_numbers_hu.py")
t = src.read_text(encoding="utf-8")
t = t.replace("round-027 Hungary stage 3 v0.1 numbers reconciliation", "round-027 Hungary stage 3 v0.3 numbers reconciliation")
t = t.replace("Manuscript_draft_v0.1.md and STROBE_checklist_en_v1_Hungary.md",
              "Manuscript_draft_v0.3.md, STROBE_checklist_en_v2_Hungary.md and Additional files 1 to 3")
t = t.replace("stage3_v01_numbers_reconciliation.json", "stage3_v03_numbers_reconciliation.json")
t = t.replace('MS = STAGE3 / "Manuscript_draft_v0.1.md"', 'MS = STAGE3 / "Manuscript_draft_v0.3.md"')
t = t.replace('STROBE = STAGE3 / "STROBE_checklist_en_v1_Hungary.md"', 'STROBE = STAGE3 / "STROBE_checklist_en_v2_Hungary.md"')
t = t.replace('chk("ref_numbers_sequential", ref_nums == list(range(1, 19)), ref_nums)',
              'chk("ref_numbers_sequential", ref_nums == list(range(1, 17)), ref_nums)')
t = t.replace('chk("citation_first_order", cited_seq == list(range(1, 19)), cited_seq)',
              'chk("citation_first_order", cited_seq == list(range(1, 17)), cited_seq)')
old = ('chk("bmj_selfcite_count_ge3", sum(1 for d in bmj_self if d in refs_part) >= 3,\n'
       '    sum(1 for d in bmj_self if d in refs_part))')
new = old + ('\nchk("bmj_selfcite_count_exact_3", sum(1 for d in bmj_self if d in refs_part) == 3,\n'
             '    sum(1 for d in bmj_self if d in refs_part))')
assert old in t
t = t.replace(old, new)
dst.write_text(t, encoding="utf-8")
print("written", dst.name, len(t))
