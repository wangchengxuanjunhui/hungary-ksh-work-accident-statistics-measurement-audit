# -*- coding: utf-8 -*-
"""Point the Additional files 1-3 manuscript anchor from v0.5 to v0.7 (no other change)."""
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"

FILES = [
    ("Additional_file_1_official_statements_Hungary.md", "9e823380"),
    ("Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md", "1a2d7e08"),
    ("Additional_file_3_frozen_source_manifest_Hungary.md", "7cdfbf15"),
]


def main():
    meta = {"generated_at": "2026-12-29", "files": {}}
    for name, sha_prefix in FILES:
        p = STAGE3 / name
        raw = p.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        assert sha.startswith(sha_prefix), (name, sha)
        text = raw.decode("utf-8")
        cnt = text.count("Manuscript_draft_v0.5.md")
        assert cnt == 1, (name, cnt)
        out = text.replace("Manuscript_draft_v0.5.md", "Manuscript_draft_v0.7.md")
        assert "v0.5" not in out
        p.write_bytes(out.encode("utf-8"))
        new_sha = hashlib.sha256(out.encode("utf-8")).hexdigest()
        meta["files"][name] = {
            "input_sha256": sha, "output_sha256": new_sha,
            "bytes": len(out.encode("utf-8")), "replacements": cnt,
        }
    for dst in (SRC / "build_additional_files_v07_hu_meta.json",
                STAGE3 / "build_additional_files_v07_hu_meta.json"):
        dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
