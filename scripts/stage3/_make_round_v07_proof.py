# -*- coding: utf-8 -*-
"""Generate the v0.6 BMJ Open Gate A proof build script from the v0.5 script."""
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3")
t = (SRC / "build_bmjopen_v05_proof_hu.py").read_text(encoding="utf-8")
t = t.replace("Build the BMJ Open v0.5 Gate A proof set", "Build the BMJ Open v0.6 Gate A proof set")
t = t.replace("Manuscript_draft_v0.5.md", "Manuscript_draft_v0.6.md")
t = t.replace("STROBE_checklist_en_v4_Hungary.md", "STROBE_checklist_en_v5_Hungary.md")
t = t.replace("build_bmjopen_v05_proof_hu_meta.json", "build_bmjopen_v06_proof_hu_meta.json")
t = t.replace("Manuscript_v0.5_BMJOpen_门A校样", "Manuscript_v0.6_BMJOpen_门A校样")
t = t.replace("STROBE_v4_BMJOpen_门A校样", "STROBE_v5_BMJOpen_门A校样")
t = t.replace("Additional file 1 (v0.5)", "Additional file 1 (v0.6)")
t = t.replace("Additional file 2 (v0.5)", "Additional file 2 (v0.6)")
t = t.replace("Additional file 3 (v0.5)", "Additional file 3 (v0.6)")
t = t.replace("STROBE checklist (v4)", "STROBE checklist (v5)")
t = t.replace(
    "BMJ Open submission - Hungary work accident statistics measurement audit (v0.5)",
    "BMJ Open submission - Hungary work accident statistics measurement audit (v0.6)")
for bad in ("v0.5", "v4_Hungary", "STROBE_v4", "checklist (v4)"):
    assert bad not in t, bad
(SRC / "build_bmjopen_v06_proof_hu.py").write_text(t, encoding="utf-8")
print("written", len(t))
