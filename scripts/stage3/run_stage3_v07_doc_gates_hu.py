# -*- coding: utf-8 -*-
"""Run the three document gates on v0.7, STROBE v6 and Additional files 1 to 3."""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
WRITING_CHECK = ROOT / "_ops" / "scripts" / "writing_check.py"
GATE_TEXT = Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py")
WRITING_GATE = Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py")
DOCS = [
    "Manuscript_draft_v0.7.md",
    "STROBE_checklist_en_v6_Hungary.md",
    "Additional_file_1_official_statements_Hungary.md",
    "Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md",
    "Additional_file_3_frozen_source_manifest_Hungary.md",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(cmd):
    cp = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return cp.returncode, cp.stdout, cp.stderr


def parse_gate_text(out: str):
    m = re.search(r"FAIL\s*(\d+)\s*/\s*WARN\s*(\d+)", out)
    if not m:
        m = re.search(r'"fail":\s*(\d+).*?"warn":\s*(\d+)', out, re.S)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None, None


def main():
    log = {"task": "round-027 Hungary stage 3 v0.7 manuscript, STROBE v6 and Additional files",
           "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "docs": {}}
    all_ok = True
    for name in DOCS:
        p = STAGE3 / name
        entry = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
        rc, out, err = run([sys.executable, str(WRITING_CHECK), str(p)])
        tail = (out + err).strip().splitlines()[-8:]
        passed_wc = rc == 0 and "结论: 通过" in (out + err)
        entry["writing_check"] = {"returncode": rc, "tail": "\n".join(tail), "passed": passed_wc}
        log_path = SRC / f"v07_writing_check_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["writing_check"]["log"] = log_path.name
        rc, out, err = run([sys.executable, str(GATE_TEXT), str(p)])
        fail, warn = parse_gate_text(out + err)
        passed_gt = rc == 0 and fail == 0
        entry["gate_text"] = {"returncode": rc, "fail": fail, "warn": warn, "passed": passed_gt,
                              "tail": "\n".join((out + err).strip().splitlines()[-8:])}
        log_path = SRC / f"v07_gate_text_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["gate_text"]["log"] = log_path.name
        rc, out, err = run([sys.executable, str(WRITING_GATE), "--json", str(p)])
        info = {}
        try:
            arr = json.loads(out)
            info = arr[0] if isinstance(arr, list) and arr else (arr if isinstance(arr, dict) else {})
        except Exception as e:  # noqa: BLE001
            info = {"parse_error": repr(e)[:200]}
        verdict = info.get("level")
        ai = info.get("ai", {}) if isinstance(info.get("ai"), dict) else {}
        ai_score = ai.get("ai_score")
        passed_wg = (rc == 0 and verdict in ("PASS", "PASS_WITH_WARN")
                     and (ai_score is None or ai_score < 75))
        entry["writing_gate"] = {
            "returncode": rc,
            "verdict": verdict,
            "reason": info.get("reason"),
            "ai_score": ai_score,
            "ai_risk": ai.get("risk"),
            "passed": passed_wg,
        }
        log_path = SRC / f"v07_writing_gate_{name.replace('.md','')}_20261229.log"
        log_path.write_text(out + err, encoding="utf-8")
        entry["writing_gate"]["log"] = log_path.name
        entry["all_pass"] = passed_wc and passed_gt and passed_wg
        all_ok = all_ok and entry["all_pass"]
        log["docs"][name] = entry
    log["all_passed"] = all_ok
    out_json = SRC / "stage3_v07_doc_gates_hu.json"
    out_json.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    (STAGE3 / "stage3_v07_doc_gates_hu.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: {"wc": v["writing_check"]["passed"], "gt": [v["gate_text"]["fail"], v["gate_text"]["warn"]],
                          "wg": [v["writing_gate"]["verdict"], v["writing_gate"]["ai_score"]],
                          "all": v["all_pass"]} for k, v in log["docs"].items()}, ensure_ascii=False, indent=1))
    print("all_passed", all_ok)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
