# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.2.md for round-027 Hungary: embed the three
600-dpi figures after their caption titles and drop the placeholder note
"(to be plotted in the revision)". No other text is changed."""
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
V01 = STAGE3 / "Manuscript_draft_v0.1.md"
V02 = STAGE3 / "Manuscript_draft_v0.2.md"
FIG = STAGE3 / "figures"

FIGURES = [
    (1, "Annual work accidents, rate per 1,000 employees, fatal work accidents and implied denominator in Hungary, 1990 to 2025",
     "Figure1_Hungary_annual_series_breaks.png"),
    (2, "Between-source reconciliation and industry closure, 2010 to 2025",
     "Figure2_Hungary_source_reconciliation_closure.png"),
    (3, "ege0043 compared with Eurostat ESAW Hungarian totals, 2010 to 2024",
     "Figure3_Hungary_vs_Eurostat_ESAW.png"),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    v01_bytes = V01.read_bytes()
    text = v01_bytes.decode("utf-8")
    out = text
    changes = []
    for n, title, fn in FIGURES:
        old = f"**Figure {n}. {title} (to be plotted in the revision).**"
        new = (f"**Figure {n}. {title}.**\n\n"
               f"![Figure {n}](figures/{fn})")
        assert out.count(old) == 1, f"caption Fig {n} count {out.count(old)}"
        out = out.replace(old, new, 1)
        changes.append({
            "figure": n,
            "removed_note": "(to be plotted in the revision)",
            "image_link": f"figures/{fn}",
            "caption_line_after": f"**Figure {n}. {title}.**",
        })
    assert "to be plotted in the revision" not in out
    # structural check: removing the image lines and restoring the old note gives v0.1 exactly
    recon = out
    for n, title, fn in FIGURES:
        recon = recon.replace(
            f"**Figure {n}. {title}.**\n\n![Figure {n}](figures/{fn})",
            f"**Figure {n}. {title} (to be plotted in the revision).**", 1)
    assert recon == text, "v0.2 differs from v0.1 beyond the planned figure edits"
    V02.write_bytes(out.encode("utf-8"))
    # source untouched
    assert V01.read_bytes() == v01_bytes
    meta = {
        "generated_at": "2026-12-29",
        "input": V01.name,
        "input_bytes": len(v01_bytes),
        "input_sha256": sha(v01_bytes),
        "output": V02.name,
        "output_bytes": len(out.encode("utf-8")),
        "output_sha256": sha(out.encode("utf-8")),
        "output_lines": len(out.splitlines()),
        "changes": changes,
        "n_changes": len(changes),
        "image_links": [f"figures/{fn}" for _, _, fn in FIGURES],
        "roundtrip_restore_equals_v01": True,
    }
    mp = SRC / "build_v02_hu_meta.json"
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (STAGE3 / "build_v02_hu_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
