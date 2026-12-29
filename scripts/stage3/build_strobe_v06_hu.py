# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v6_Hungary.md from v5: point the manuscript anchors to v0.7 only."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V5 = STAGE3 / "STROBE_checklist_en_v5_Hungary.md"
V6 = STAGE3 / "STROBE_checklist_en_v6_Hungary.md"
V5_SHA = "13b8c70d"


def main():
    v5_bytes = V5.read_bytes()
    assert hashlib.sha256(v5_bytes).hexdigest().startswith(V5_SHA)
    text = v5_bytes.decode("utf-8")
    cnt = text.count("Manuscript_draft_v0.6.md")
    assert cnt == 2, cnt
    out = text.replace("Manuscript_draft_v0.6.md", "Manuscript_draft_v0.7.md")
    assert "v0.6" not in out
    assert "301 lines" in out
    rows = len(re.findall(r"(?m)^\| (?:1a|1b|2|3|4|5|6a|6b|7|8|9|10|11|12a|12b|12c|12d|12e|13a|13b|13c|14a|14b|14c|15|16a|16b|16c|17|18|19|20|21|22) \|", out))
    assert rows == 34, rows
    V6.write_bytes(out.encode("utf-8"))
    assert V5.read_bytes() == v5_bytes, "STROBE v5 modified!"
    meta = {
        "generated_at": "2026-12-29",
        "based_on": V5.name,
        "input_sha256": hashlib.sha256(v5_bytes).hexdigest(),
        "output": V6.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
        "replacements": cnt,
        "strobe_rows": rows,
        "lines_note_unchanged": "301 lines" in out,
    }
    for dst in (SRC / "build_strobe_v06_hu_meta.json", STAGE3 / "build_strobe_v06_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
