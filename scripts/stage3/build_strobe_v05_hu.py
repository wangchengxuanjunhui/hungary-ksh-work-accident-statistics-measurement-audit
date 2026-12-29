# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v5_Hungary.md from v4: point the manuscript anchors to v0.6 only."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V4 = STAGE3 / "STROBE_checklist_en_v4_Hungary.md"
V5 = STAGE3 / "STROBE_checklist_en_v5_Hungary.md"
V4_SHA = "1cc2cdda"


def main():
    v4_bytes = V4.read_bytes()
    assert hashlib.sha256(v4_bytes).hexdigest().startswith(V4_SHA)
    text = v4_bytes.decode("utf-8")
    cnt = text.count("Manuscript_draft_v0.5.md")
    assert cnt == 2, cnt
    out = text.replace("Manuscript_draft_v0.5.md", "Manuscript_draft_v0.6.md")
    assert "v0.5" not in out
    assert "301 lines" in out
    rows = len(re.findall(r"(?m)^\| (?:1a|1b|2|3|4|5|6a|6b|7|8|9|10|11|12a|12b|12c|12d|12e|13a|13b|13c|14a|14b|14c|15|16a|16b|16c|17|18|19|20|21|22) \|", out))
    assert rows == 34, rows
    V5.write_bytes(out.encode("utf-8"))
    assert V4.read_bytes() == v4_bytes, "STROBE v4 modified!"
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V4.name,
        "input_sha256": hashlib.sha256(v4_bytes).hexdigest(),
        "output": V5.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "replacements": cnt,
        "strobe_rows": rows,
        "lines_note_unchanged": "301 lines" in out,
    }
    for dst in (SRC / "build_strobe_v05_hu_meta.json", STAGE3 / "build_strobe_v05_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
