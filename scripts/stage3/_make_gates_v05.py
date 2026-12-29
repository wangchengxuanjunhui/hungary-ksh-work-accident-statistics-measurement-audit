# -*- coding: utf-8 -*-
import pathlib

src = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\run_stage3_v04_doc_gates_hu.py")
dst = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\run_stage3_v05_doc_gates_hu.py")
t = src.read_text(encoding="utf-8")
t = t.replace("v0.4", "v0.5").replace("v03", "v04")
t = t.replace("Manuscript_draft_v0.4.md", "Manuscript_draft_v0.5.md")
t = t.replace("STROBE_checklist_en_v3_Hungary.md", "STROBE_checklist_en_v4_Hungary.md")
t = t.replace("v04_writing_check", "v05_writing_check").replace("v04_gate_text", "v05_gate_text").replace("v04_writing_gate", "v05_writing_gate")
t = t.replace("stage3_v04_doc_gates_hu.json", "stage3_v05_doc_gates_hu.json")
# ensure DOCS list has the right names
t = t.replace('"Manuscript_draft_v0.5.md",\n    "STROBE_checklist_en_v4_Hungary.md"', '"Manuscript_draft_v0.5.md",\n    "STROBE_checklist_en_v4_Hungary.md"')
dst.write_text(t, encoding="utf-8")
print("written", dst.name, "DOCS has v0.5:", "Manuscript_draft_v0.5.md" in t, "v0.4 left:", "Manuscript_draft_v0.4.md" in t)
