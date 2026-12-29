# -*- coding: utf-8 -*-
"""Run writing_check / gate_text / writing-gate on the five stage 2 Hungary docs and log results."""
import os
import subprocess
import json
import hashlib
import datetime
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.abspath(os.path.join(BASE, "..", "..", ".."))
STAGE2 = os.path.join(PIPE, "阶段2-B-匈牙利工作事故统计测量审计")
DOCS = ["分析计划.md", "数据字典.md", "结果.md", "独立复核记录.md", "数字对账.md"]
WC = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


log = {"task": "round-027 Hungary stage 2", "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "docs": {}}
all_pass = True
for d in DOCS:
    p = os.path.join(STAGE2, d)
    b = open(p, "rb").read()
    rec = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    # writing_check
    rc, out = run([sys.executable, "-X", "utf8", WC, p])
    wc_pass = rc == 0 and "通过" in out and "不通过" not in out
    rec["writing_check"] = {"returncode": rc, "tail": out.strip()[-800:], "passed": wc_pass}
    # gate_text --json
    rc, out = run([sys.executable, "-X", "utf8", GT, p, "--json"])
    gt_fail = gt_warn = None
    try:
        j = json.loads(out[out.find("{"):])
        gt_fail, gt_warn = j.get("fail"), j.get("warn")
    except Exception:
        pass
    gt_pass = rc == 0 and gt_fail == 0
    rec["gate_text"] = {"returncode": rc, "fail": gt_fail, "warn": gt_warn, "passed": gt_pass,
                        "tail": out.strip()[-600:]}
    # writing-gate --json
    rc, out = run([sys.executable, "-X", "utf8", WG, p, "--json"])
    wg_level = wg_ai = wg_risk = None
    wg_reason = ""
    try:
        arr = json.loads(out[out.find("["):out.rfind("]") + 1])
        item = arr[0]
        wg_level = item.get("level")
        wg_reason = item.get("reason", "")
        ai = item.get("ai") or {}
        wg_ai = ai.get("ai_score")
        wg_risk = ai.get("risk")
    except Exception:
        pass
    wg_pass = rc == 0 and wg_level == "PASS"
    rec["writing_gate"] = {"returncode": rc, "verdict": wg_level, "ai_rate": wg_ai, "risk": wg_risk,
                           "reason": wg_reason, "passed": wg_pass,
                           "tail": out.strip()[-800:]}
    log["docs"][d] = rec
    if not (wc_pass and gt_pass and wg_pass):
        all_pass = False
    print(d, "| writing_check", wc_pass, "| gate_text", gt_pass, "fail", gt_fail, "warn", gt_warn,
          "| writing-gate", wg_level, "AI", wg_ai, wg_risk)
log["all_passed"] = all_pass
with open(os.path.join(STAGE2, "stage2_gates_log.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)
print("all_passed:", all_pass)
