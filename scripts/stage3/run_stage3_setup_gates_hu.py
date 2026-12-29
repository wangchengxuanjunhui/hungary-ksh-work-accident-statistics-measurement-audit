# -*- coding: utf-8 -*-
"""Run three document gates on round-027 Hungary stage 3 setup docs and record evidence."""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"

WRITING_CHECK = ROOT / "_ops" / "scripts" / "writing_check.py"
GATE_TEXT = Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py")
WRITING_GATE = Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py")

DOCS = ["创新性评估.md", "目标刊推荐.md"]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(cmd):
    cp = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return cp.returncode, cp.stdout, cp.stderr


def parse_gate_text(out: str):
    import re
    m = re.search(r"FAIL\s*(\d+)\s*/\s*WARN\s*(\d+)", out)
    if not m:
        m = re.search(r'"fail":\s*(\d+).*?"warn":\s*(\d+)', out, re.S)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None, None


def main():
    log = {"task": "round-027 Hungary stage 3 setup docs", "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "docs": {}}
    all_ok = True
    for name in DOCS:
        p = STAGE3 / name
        entry = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
        # writing_check
        rc, out, err = run([sys.executable, str(WRITING_CHECK), str(p)])
        tail = (out + err).strip().splitlines()[-8:]
        passed_wc = rc == 0 and "结论: 通过" in (out + err)
        entry["writing_check"] = {"returncode": rc, "tail": "\n".join(tail), "passed": passed_wc}
        log_path = SRC / f"writing_check_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["writing_check"]["log"] = log_path.name
        # gate_text
        rc, out, err = run([sys.executable, str(GATE_TEXT), str(p)])
        fail, warn = parse_gate_text(out + err)
        passed_gt = rc == 0 and fail == 0
        entry["gate_text"] = {"returncode": rc, "fail": fail, "warn": warn, "passed": passed_gt,
                              "tail": "\n".join((out + err).strip().splitlines()[-6:])}
        log_path = SRC / f"gate_text_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["gate_text"]["log"] = log_path.name
        # writing-gate --json
        rc, out, err = run([sys.executable, str(WRITING_GATE), "--json", str(p)])
        info = {}
        try:
            arr = json.loads(out)
            info = arr[0] if isinstance(arr, list) and arr else (arr if isinstance(arr, dict) else {})
        except Exception as e:  # noqa: BLE001
            info = {"parse_error": repr(e)[:200]}
        passed_wg = rc == 0 and info.get("level") == "PASS"
        ai = info.get("ai", {}) if isinstance(info.get("ai"), dict) else {}
        entry["writing_gate"] = {
            "returncode": rc,
            "verdict": info.get("level"),
            "reason": info.get("reason"),
            "ai_score": ai.get("ai_score"),
            "ai_risk": ai.get("risk"),
            "passed": passed_wg,
        }
        log_path = SRC / f"writing_gate_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["writing_gate"]["log"] = log_path.name
        entry["all_pass"] = passed_wc and passed_gt and passed_wg
        all_ok = all_ok and entry["all_pass"]
        log["docs"][name] = entry
    log["all_passed"] = all_ok
    out_json = SRC / "stage3_setup_gates_hu.json"
    out_json.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(log, ensure_ascii=False, indent=1))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
