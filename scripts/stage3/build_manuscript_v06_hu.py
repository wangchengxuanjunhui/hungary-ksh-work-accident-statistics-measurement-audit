# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.6.md for round-027 Hungary: finalise Data and Code availability statements."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V05 = STAGE3 / "Manuscript_draft_v0.5.md"
V06 = STAGE3 / "Manuscript_draft_v0.6.md"
V05_SHA = "cde1fb2930b12b2b37a83c5434faf935397b2585ad6691ca722f472d32e08ca6"

EDITS = [
    ("a7_deposited",
     "All code and derived aggregate panels are to be deposited in a public repository before submission (see the data availability statement).",
     "All code and derived aggregate panels are deposited in a public repository (see the data availability statement)."),
    ("data_availability_final",
     "All derived aggregate panels, analysis code and verification scripts are to be deposited in a public repository before submission, and the repository address will be given on the title page.",
     "All derived aggregate panels, analysis code and verification scripts are available in a public repository, and the repository address is given on the title page."),
    ("code_availability_final",
     "The analysis and verification scripts are to be deposited in the same public repository before submission.",
     "The analysis and verification scripts are available in the same public repository."),
]


def main():
    v05_bytes = V05.read_bytes()
    sha = hashlib.sha256(v05_bytes).hexdigest()
    assert sha == V05_SHA, sha
    text = v05_bytes.decode("utf-8")
    out = text
    for label, old, new in EDITS:
        cnt = out.count(old)
        if cnt != 1:
            raise SystemExit(f"EDIT {label}: occurrence count {cnt} (expected 1)")
        out = out.replace(old, new, 1)
    V06.write_bytes(out.encode("utf-8"))
    assert V05.read_bytes() == v05_bytes, "v0.5 modified!"
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", out, re.S).group(1)
    refs_part = out.split("## References")[1]
    ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", refs_part)]
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V05.name,
        "input_bytes": len(v05_bytes),
        "input_sha256": sha,
        "output": V06.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "output_lines": len(out.splitlines()),
        "output_words": len(out.split()),
        "abstract_words": len(ab.split()),
        "abstract_words_excl_labels": len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()),
        "n_edits": len(EDITS),
        "edit_labels": [e[0] for e in EDITS],
        "references_count": len(ref_nums),
        "unchanged_other_lines": len(text.splitlines()) == len(out.splitlines()),
    }
    for dst in (SRC / "build_v06_hu_meta.json", STAGE3 / "build_v06_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
