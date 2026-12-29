# -*- coding: utf-8 -*-
"""Generate the v0.7 round helper scripts from the v0.5/v0.6 scripts by targeted replacement."""
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3")

# ---- reconcile v07 ----
t = (SRC / "reconcile_stage3_v06_numbers_hu.py").read_text(encoding="utf-8")
reps = [
    ("round-027 Hungary stage 3 v0.6 numbers reconciliation",
     "round-027 Hungary stage 3 v0.7 numbers reconciliation", 2),
    ("Manuscript_draft_v0.6.md, STROBE_checklist_en_v5_Hungary.md and Additional files 1 to 3",
     "Manuscript_draft_v0.7.md, STROBE_checklist_en_v6_Hungary.md and Additional files 1 to 3", 1),
    ('MS = STAGE3 / "Manuscript_draft_v0.6.md"', 'MS = STAGE3 / "Manuscript_draft_v0.7.md"', 1),
    ('STROBE = STAGE3 / "STROBE_checklist_en_v5_Hungary.md"',
     'STROBE = STAGE3 / "STROBE_checklist_en_v6_Hungary.md"', 1),
    ("stage3_v06_numbers_reconciliation.json", "stage3_v07_numbers_reconciliation.json", 2),
    ('chk("v06_strobe_v5_refs_v06", "Manuscript_draft_v0.6.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)',
     'chk("v07_strobe_v6_refs_v07", "Manuscript_draft_v0.7.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)', 1),
]
for old, new, n in reps:
    c = t.count(old)
    assert c == n, (old[:60], c, n)
    t = t.replace(old, new)

old2 = 'n_fail = sum(1 for c in CHECKS if not c["ok"])'
new2 = '''# ---------- v0.7 copy-edit checks (AI-rate proxy only; numbers and claims unchanged) ----------
chk("v07_full_part_hyphen",
    MS_TEXT.count("full- and part-time employed physical occupations") == 2
    and "full-time and part-time" not in MS_TEXT)
chk("v07_annual_series", "the complete annual series of the NACE sector table" in MS_TEXT
    and "time series" not in MS_TEXT)
chk("v07_across_years", "varies across years" in MS_TEXT and "over time" not in MS_TEXT)
chk("v07_abstract_299",
    len(ab.split()) == 299 and len(re.sub(r"\\*\\*[^*]+:\\*\\*", "", ab).split()) == 287)
chk("v07_version_unchanged", "Manuscript_draft_v0.7.md" in STROBE_TEXT and "301 lines" in STROBE_TEXT)

n_fail = sum(1 for c in CHECKS if not c["ok"])'''
c = t.count(old2)
assert c == 1, c
t = t.replace(old2, new2)
(SRC / "reconcile_stage3_v07_numbers_hu.py").write_text(t, encoding="utf-8")
print("reconcile_stage3_v07_numbers_hu.py written", len(t))

# ---- doc gates runner v07 ----
g = (SRC / "run_stage3_v06_doc_gates_hu.py").read_text(encoding="utf-8")
g = g.replace("Manuscript_draft_v0.6.md", "Manuscript_draft_v0.7.md")
g = g.replace("STROBE_checklist_en_v5_Hungary.md", "STROBE_checklist_en_v6_Hungary.md")
g = g.replace("on v0.6, STROBE v5 and Additional files", "on v0.7, STROBE v6 and Additional files")
g = g.replace("v0.6 manuscript, STROBE v5 and Additional files", "v0.7 manuscript, STROBE v6 and Additional files")
g = g.replace("v06_", "v07_")
g = g.replace("stage3_v06_doc_gates_hu.json", "stage3_v07_doc_gates_hu.json")
assert "v0.6" not in g and "v06" not in g, [x for x in ("v0.6", "v06") if x in g]
(SRC / "run_stage3_v07_doc_gates_hu.py").write_text(g, encoding="utf-8")
print("run_stage3_v07_doc_gates_hu.py written")

# ---- proof build v0.7 ----
p = (SRC / "build_bmjopen_v05_proof_hu.py").read_text(encoding="utf-8")
p = p.replace("Build the BMJ Open v0.5 Gate A proof set", "Build the BMJ Open v0.7 Gate A proof set")
p = p.replace("Manuscript_draft_v0.5.md", "Manuscript_draft_v0.7.md")
p = p.replace("STROBE_checklist_en_v4_Hungary.md", "STROBE_checklist_en_v6_Hungary.md")
p = p.replace("build_bmjopen_v05_proof_hu_meta.json", "build_bmjopen_v07_proof_hu_meta.json")
p = p.replace("Manuscript_v0.5_BMJOpen_门A校样", "Manuscript_v0.7_BMJOpen_门A校样")
p = p.replace("STROBE_v4_BMJOpen_门A校样", "STROBE_v6_BMJOpen_门A校样")
p = p.replace("Additional file 1 (v0.5)", "Additional file 1 (v0.7)")
p = p.replace("Additional file 2 (v0.5)", "Additional file 2 (v0.7)")
p = p.replace("Additional file 3 (v0.5)", "Additional file 3 (v0.7)")
p = p.replace("STROBE checklist (v4)", "STROBE checklist (v6)")
p = p.replace("measurement audit (v0.5)", "measurement audit (v0.7)")
for bad in ("v0.5", "v4_Hungary", "STROBE_v4", "checklist (v4)"):
    assert bad not in p, bad
(SRC / "build_bmjopen_v07_proof_hu.py").write_text(p, encoding="utf-8")
print("build_bmjopen_v07_proof_hu.py written", len(p))

# ---- render pages v06 ----
r = (SRC / "render_proof_pages_bmjopen_v05_hu.py").read_text(encoding="utf-8")
r = r.replace("v0.5 BMJ Open proof PDF pages", "v0.7 BMJ Open proof PDF pages")
r = r.replace("_visual_check_bmjopen_v05", "_visual_check_bmjopen_v07")
r = r.replace("Manuscript_v0.5_BMJOpen_门A校样.pdf", "Manuscript_v0.7_BMJOpen_门A校样.pdf")
r = r.replace("STROBE_v4_BMJOpen_门A校样.pdf", "STROBE_v6_BMJOpen_门A校样.pdf")
assert "v0.5" not in r and "v4_" not in r
(SRC / "render_proof_pages_bmjopen_v06_hu.py").write_text(r, encoding="utf-8")
print("render_proof_pages_bmjopen_v06_hu.py written")

# ---- gate A inventory v06 ----
a = (SRC / "make_gateA_inventory_bmjopen_v05_hu.py").read_text(encoding="utf-8")
a = a.replace("BMJ Open v0.5 proof set", "BMJ Open v0.7 proof set")
a = a.replace("manuscript v0.5 + STROBE v4", "manuscript v0.7 + STROBE v6")
a = a.replace("_visual_check_bmjopen_v05", "_visual_check_bmjopen_v07")
a = a.replace("stage3_gateA_visual_check_inventory_bmjopen_v05.json",
              "stage3_gateA_visual_check_inventory_bmjopen_v07.json")
assert "v0.5" not in a and "v4" not in a
(SRC / "make_gateA_inventory_bmjopen_v06_hu.py").write_text(a, encoding="utf-8")
print("make_gateA_inventory_bmjopen_v06_hu.py written")
