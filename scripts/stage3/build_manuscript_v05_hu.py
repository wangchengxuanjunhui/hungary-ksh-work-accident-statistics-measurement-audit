# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.5.md for round-027 Hungary: Gate B v3 P2 editorial fixes only."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V04 = STAGE3 / "Manuscript_draft_v0.4.md"
V05 = STAGE3 / "Manuscript_draft_v0.5.md"

EDITS = [
    ("table5_note_harmonise",
     "Note: Eurostat total is hsw_n2_04 TOTAL (days-lost D_GE4 plus FAT).",
     "Note: Eurostat total is hsw_n2_04 TOTAL (days-lost D_GE4 plus FAT), which equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal in all 17 years from 2008 to 2024."),
    ("worked1_across_break",
     "Across the 1994 break the changes were -40.88% for accidents and -55.93% for the rate.",
     "After the 1994 break (1994 to 2025), the changes were -40.88% for accidents and -55.93% for the rate."),
    ("proc_a5_2008_2009",
     "the like-for-like comparator that matches the ege0043 total definition (Additional file 2).",
     "the like-for-like comparator that matches the ege0043 total definition (Additional file 2). The external comparison was restricted to 2010 to 2024, the years covered by the ESAW-aligned ege0043 industry table, while Eurostat data for 2008 and 2009 were used only for the internal consistency checks."),
    ("discussion_esaw_conflict",
     "Third, the official sources conflict in four places: ege0042 footnote e and the table break place the 2021 methodological change in the rate in 2009, while yearbook footnote a gives 2010; footnote e applies the 1 January 2021 methodological change back to 2009 while metadata page ADAC states that already published data are not revised retrospectively; ege0042 gives 2025 as the ESAW start year, while metadata page ADAC gives 2010 and the methodology page states that the NACE sector table is ESAW based across its full series; and the 2025 values are printed as 21,235 accidents, 70 fatal and 520 per 100,000 in STADAT but 21,252, 65 and 518 per 100,000 in the yearbook.",
     "Third, the official sources differ in four places: ege0042 footnote e and the table break place the 2021 methodological change in the rate in 2009, while yearbook footnote a gives 2010; footnote e applies the 1 January 2021 methodological change back to 2009 while metadata page ADAC states that already published data are not revised retrospectively; ege0042 gives 2025 as the ESAW start year, metadata page ADAC gives 2010, and the methodology page distinguishes the ESAW-based NACE sector table from the combined table aligned from 2025 without stating ADAC's scope; and the 2025 values are printed as 21,235 accidents, 70 fatal and 520 per 100,000 in STADAT but 21,252, 65 and 518 per 100,000 in the yearbook."),
    ("ai_statement_scope",
     "**Generative AI statement:** Generative artificial intelligence tools (DeepSeek Harness, DeepSeek) were used only for language preparation, editing and formatting. All data extraction, calculations, numbers and interpretations were verified by the author.",
     "**Generative AI statement:** Generative artificial intelligence tools (DeepSeek Harness, DeepSeek) were used for language preparation, editing, formatting and review comments. All data extraction, calculations, numbers and interpretations were verified by the author."),
]


def main():
    v04_bytes = V04.read_bytes()
    text = v04_bytes.decode("utf-8")
    out = text
    for label, old, new in EDITS:
        cnt = out.count(old)
        if cnt != 1:
            raise SystemExit(f"EDIT {label}: occurrence count {cnt} (expected 1)")
        out = out.replace(old, new, 1)
    V05.write_bytes(out.encode("utf-8"))
    assert V04.read_bytes() == v04_bytes, "v0.4 modified!"
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", out, re.S).group(1)
    refs_part = out.split("## References")[1]
    ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", refs_part)]
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V04.name,
        "input_bytes": len(v04_bytes),
        "input_sha256": hashlib.sha256(v04_bytes).hexdigest(),
        "output": V05.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "output_lines": len(out.splitlines()),
        "output_words": len(out.split()),
        "abstract_words": len(ab.split()),
        "abstract_words_excl_labels": len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()),
        "n_edits": len(EDITS),
        "edit_labels": [e[0] for e in EDITS],
        "references_count": len(ref_nums),
    }
    for dst in (SRC / "build_v05_hu_meta.json", STAGE3 / "build_v05_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
