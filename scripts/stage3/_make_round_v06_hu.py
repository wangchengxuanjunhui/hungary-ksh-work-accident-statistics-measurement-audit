# -*- coding: utf-8 -*-
"""Generate v0.6 round helper scripts from the v0.5 scripts by targeted text replacement."""
import pathlib

SRC = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3")

# ---- portal retest ----
p = (SRC / "portal_retest_stage3_v05_hu.py").read_text(encoding="utf-8")
p = p.replace('"""Round-027 Hungary stage 3: portal retest before repo/title page round."""',
              '"""Round-027 Hungary stage 3: portal retest before v0.6 availability round."""')
p = p.replace("portal_retest_stage3_v05_20261229.json", "portal_retest_stage3_v06_20261229.json")
assert "v0.6 availability round" in p and "v06_20261229" in p and "v05" not in p
(SRC / "portal_retest_stage3_v06_hu.py").write_text(p, encoding="utf-8")
print("portal_retest_stage3_v06_hu.py written")

# ---- reconcile v06 ----
t = (SRC / "reconcile_stage3_v05_numbers_hu.py").read_text(encoding="utf-8")
reps = [
    ("round-027 Hungary stage 3 v0.5 numbers reconciliation",
     "round-027 Hungary stage 3 v0.6 numbers reconciliation", 2),
    ("Manuscript_draft_v0.5.md, STROBE_checklist_en_v4_Hungary.md and Additional files 1 to 3",
     "Manuscript_draft_v0.6.md, STROBE_checklist_en_v5_Hungary.md and Additional files 1 to 3", 1),
    ('MS = STAGE3 / "Manuscript_draft_v0.5.md"', 'MS = STAGE3 / "Manuscript_draft_v0.6.md"', 1),
    ('STROBE = STAGE3 / "STROBE_checklist_en_v4_Hungary.md"',
     'STROBE = STAGE3 / "STROBE_checklist_en_v5_Hungary.md"', 1),
    ("stage3_v05_numbers_reconciliation.json", "stage3_v06_numbers_reconciliation.json", 2),
    ('chk("v05_strobe_v4_refs_v05", "Manuscript_draft_v0.5.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)',
     'chk("v06_strobe_v5_refs_v06", "Manuscript_draft_v0.6.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)', 1),
]
for old, new, n in reps:
    c = t.count(old)
    assert c == n, (old[:50], c, n)
    t = t.replace(old, new)

old2 = 'n_fail = sum(1 for c in CHECKS if not c["ok"])'
new2 = '''# ---------- v0.6 availability finalisation checks ----------
chk("v06_data_availability_final",
    "All derived aggregate panels, analysis code and verification scripts are available in a public repository, and the repository address is given on the title page."
    in MS_TEXT)
chk("v06_code_availability_final",
    "The analysis and verification scripts are available in the same public repository." in MS_TEXT)
chk("v06_a7_deposited",
    "All code and derived aggregate panels are deposited in a public repository (see the data availability statement)."
    in MS_TEXT and "are to be deposited" not in MS_TEXT)
chk("v06_no_tbd_future",
    "to be deposited" not in MS_TEXT and "will be given on the title page" not in MS_TEXT
    and "before submission" not in MS_TEXT)
chk("v06_abstract_299",
    len(ab.split()) == 299 and len(re.sub(r"\\*\\*[^*]+:\\*\\*", "", ab).split()) == 287)
chk("v06_strobe_hedge_unchanged", "299 words including section labels (287 excluding labels)" in STROBE_TEXT)

n_fail = sum(1 for c in CHECKS if not c["ok"])'''
c = t.count(old2)
assert c == 1, c
t = t.replace(old2, new2)
(SRC / "reconcile_stage3_v06_numbers_hu.py").write_text(t, encoding="utf-8")
print("reconcile_stage3_v06_numbers_hu.py written", len(t))

# ---- doc gates runner v06 ----
g = (SRC / "run_stage3_v05_doc_gates_hu.py").read_text(encoding="utf-8")
g = g.replace("STROBE_checklist_en_v4_Hungary.md", "STROBE_checklist_en_v5_Hungary.md")
g = g.replace("Manuscript_draft_v0.5.md", "Manuscript_draft_v0.6.md")
g = g.replace("v0.5 manuscript, STROBE v3 and Additional files", "v0.6 manuscript, STROBE v5 and Additional files")
g = g.replace('"""Run the three document gates on v0.5, STROBE v3 and Additional files 1 to 3."""',
              '"""Run the three document gates on v0.6, STROBE v5 and Additional files 1 to 3."""')
g = g.replace("v05_", "v06_")
g = g.replace("stage3_v05_doc_gates_hu.json", "stage3_v06_doc_gates_hu.json")
assert "v0.5" not in g and "v05" not in g, [x for x in ("v0.5", "v05") if x in g]
(SRC / "run_stage3_v06_doc_gates_hu.py").write_text(g, encoding="utf-8")
print("run_stage3_v06_doc_gates_hu.py written")
