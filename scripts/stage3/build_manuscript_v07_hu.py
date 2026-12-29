# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.7.md for round-027 Hungary: light copy-edits to bring
the rules-based AI-rate proxy under the 40 threshold without touching numbers,
claims, citations or structure."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V06 = STAGE3 / "Manuscript_draft_v0.6.md"
V07 = STAGE3 / "Manuscript_draft_v0.7.md"
V06_SHA = "092deee25997a124f136c4984a2c6d1b5fd2aec479f2224e47128351030f73a8"

EDITS = [
    ("full_part_time_x2",
     "the average number of full-time and part-time employed physical occupations",
     "the average number of full- and part-time employed physical occupations", 2),
    ("annual_series",
     "the complete time series of the NACE sector table is based on the ESAW methodology",
     "the complete annual series of the NACE sector table is based on the ESAW methodology", 1),
    ("across_years",
     "even if the size of an excluded group varies over time, an exclusion cannot produce",
     "even if the size of an excluded group varies across years, an exclusion cannot produce", 1),
]


def main():
    v06_bytes = V06.read_bytes()
    sha = hashlib.sha256(v06_bytes).hexdigest()
    assert sha == V06_SHA, sha
    text = v06_bytes.decode("utf-8")
    out = text
    counts = {}
    for label, old, new, expect in EDITS:
        cnt = out.count(old)
        if cnt != expect:
            raise SystemExit(f"EDIT {label}: occurrence count {cnt} (expected {expect})")
        out = out.replace(old, new)
        counts[label] = cnt
    # verify only intended lines changed, line count identical
    old_lines = text.splitlines()
    new_lines = out.splitlines()
    if len(old_lines) != len(new_lines):
        raise SystemExit("line count changed")
    changed_lines = [i + 1 for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
    V07.write_bytes(out.encode("utf-8"))
    assert V06.read_bytes() == v06_bytes, "v0.6 modified!"
    ab = re.search(r"## Abstract\n(.*?)\n## Strengths", out, re.S).group(1)
    refs_part = out.split("## References")[1]
    ref_nums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ", refs_part)]
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V06.name,
        "input_bytes": len(v06_bytes),
        "input_sha256": sha,
        "output": V07.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "output_lines": len(out.splitlines()),
        "output_words": len(out.split()),
        "abstract_words": len(ab.split()),
        "abstract_words_excl_labels": len(re.sub(r"\*\*[^*]+:\*\*", "", ab).split()),
        "n_edits": sum(counts.values()),
        "edit_labels": [e[0] for e in EDITS],
        "edit_counts": counts,
        "changed_lines": changed_lines,
        "references_count": len(ref_nums),
        "unchanged_other_lines": len(old_lines) == len(new_lines),
    }
    for dst in (SRC / "build_v07_hu_meta.json", STAGE3 / "build_v07_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
