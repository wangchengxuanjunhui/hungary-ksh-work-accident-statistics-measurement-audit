# -*- coding: utf-8 -*-
"""Run the three document gates on the v0.7 record and write record gates JSON."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
WRITING_CHECK = ROOT / "_ops" / "scripts" / "writing_check.py"
GATE_TEXT = Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py")
WRITING_GATE = Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py")
REC = "阶段3_v0.7_AI率精修与BMJOpen校样门A门C记录_20261229.md"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = STAGE3 / REC
    out = {"file": REC, "bytes": p.stat().st_size, "sha256": sha256(p)}
    cp = subprocess.run([sys.executable, str(WRITING_CHECK), str(p)],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = cp.stdout + cp.stderr
    (SRC / "v07_record_writing_check_20261229.log").write_text(txt, encoding="utf-8")
    out["writing_check"] = {"returncode": cp.returncode, "passed": cp.returncode == 0,
                            "tail": "\n".join(txt.strip().splitlines()[-4:])}
    cp = subprocess.run([sys.executable, str(GATE_TEXT), str(p)],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = cp.stdout + cp.stderr
    (SRC / "v07_record_gate_text_20261229.log").write_text(txt, encoding="utf-8-sig")
    import re
    m = re.search(r"FAIL\s*(\d+)\s*/\s*WARN\s*(\d+)", txt)
    fail, warn = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    out["gate_text"] = {"returncode": cp.returncode, "fail": fail, "warn": warn,
                        "passed": cp.returncode == 0 and fail == 0}
    cp = subprocess.run([sys.executable, str(WRITING_GATE), "--json", str(p)],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    (SRC / "v07_record_writing_gate_20261229.log").write_text(cp.stdout + cp.stderr, encoding="utf-8")
    info = json.loads(cp.stdout)[0]
    ai = info.get("ai", {})
    out["writing_gate"] = {"returncode": cp.returncode, "verdict": info.get("level"),
                           "ai_score": ai.get("ai_score"), "risk": ai.get("risk"),
                           "passed": cp.returncode == 0 and info.get("level") in ("PASS", "PASS_WITH_WARN")}
    out["all_pass"] = out["writing_check"]["passed"] and out["gate_text"]["passed"] and out["writing_gate"]["passed"]
    for dst in (SRC / "record_v07_gates_20261229.json", STAGE3 / "record_v07_gates_20261229.json"):
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
