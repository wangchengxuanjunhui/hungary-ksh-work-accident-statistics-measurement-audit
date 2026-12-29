# -*- coding: utf-8 -*-
"""Run Gate C (gate_text) on the five v0.7 BMJ Open proof DOCX files and the
writing-gate on the manuscript proof DOCX; write logs + summary JSON."""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"
GATE_TEXT = Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py")
WRITING_GATE = Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py")

PROOF = [
    ("manuscript", "Manuscript_v0.7_BMJOpen_门A校样.docx"),
    ("strobe", "STROBE_v6_BMJOpen_门A校样.docx"),
    ("af1", "Additional_file_1_BMJOpen_门A校样.docx"),
    ("af2", "Additional_file_2_BMJOpen_门A校样.docx"),
    ("af3", "Additional_file_3_BMJOpen_门A校样.docx"),
]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    out = {
        "task": "round-027 Hungary stage 3 v0.7 BMJ Open proof set: Gate C + proof writing-gate",
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "gateC": [],
        "writing_gate": None,
        "all_pass": True,
    }
    for i, (key, name) in enumerate(PROOF, 1):
        p = STAGE3 / name
        cp = subprocess.run([sys.executable, str(GATE_TEXT), str(p)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        txt = cp.stdout + cp.stderr
        log = SRC / f"gateC_v07_proof_{i}_20261229.log"
        log.write_text(txt, encoding="utf-8-sig")
        m = re.search(r"FAIL\s*(\d+)\s*/\s*WARN\s*(\d+)", txt)
        fail, warn = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        ok = cp.returncode == 0 and fail == 0
        out["gateC"].append({
            "key": key, "docx": name, "bytes": p.stat().st_size, "sha256": sha256(p),
            "returncode": cp.returncode, "fail": fail, "warn": warn, "ok": ok,
            "log": log.name, "log_sha256": sha256(log),
            "tail": "\n".join(txt.strip().splitlines()[-3:]),
        })
        out["all_pass"] = out["all_pass"] and ok
        print("gateC", key, fail, warn, ok)

    ms = STAGE3 / PROOF[0][1]
    cp = subprocess.run([sys.executable, str(WRITING_GATE), "--json", str(ms)],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = SRC / "v07_writing_gate_proof_Manuscript_20261229.log"
    log.write_text(cp.stdout + cp.stderr, encoding="utf-8")
    info = {}
    try:
        arr = json.loads(cp.stdout)
        info = arr[0] if isinstance(arr, list) and arr else (arr if isinstance(arr, dict) else {})
    except Exception as e:  # noqa: BLE001
        info = {"parse_error": repr(e)[:200]}
    ai = info.get("ai", {}) if isinstance(info.get("ai"), dict) else {}
    findings = info.get("findings", [])
    import collections
    counts = collections.Counter(f.get("rule") for f in findings)
    ai_score = ai.get("ai_score")
    out["writing_gate"] = {
        "docx": PROOF[0][1], "returncode": cp.returncode,
        "verdict": info.get("level"), "reason": info.get("reason"),
        "ai_score": ai_score, "ai_risk": ai.get("risk"),
        "ai_under_40": (ai_score is not None and ai_score < 40),
        "finding_counts": dict(counts),
        "passed": cp.returncode == 0 and info.get("level") in ("PASS", "PASS_WITH_WARN"),
        "log": log.name, "log_sha256": sha256(log),
    }
    out["all_pass"] = out["all_pass"] and out["writing_gate"]["passed"]
    outp = SRC / "stage3_v07_proof_gates_hu.json"
    body = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    outp.write_text(body, encoding="utf-8")
    (STAGE3 / outp.name).write_text(body, encoding="utf-8")
    print("writing_gate", out["writing_gate"]["verdict"], out["writing_gate"]["ai_score"],
          out["writing_gate"]["finding_counts"])
    print("all_pass", out["all_pass"], "sha", sha256(outp))


if __name__ == "__main__":
    main()
