# -*- coding: utf-8 -*-
"""Build stage3 input manifest and independently verify round-027 Hungary stage3 setup deliverables."""
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE1 = ROOT / "论文流水线" / "阶段1-B-匈牙利工作事故统计测量审计"
STAGE2 = ROOT / "论文流水线" / "阶段2-B-匈牙利工作事故统计测量审计"
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    checks = []

    def chk(name, ok, detail=None):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1. stage3 input manifest
    stage2_files = [
        "results_stage2.json",
        "annual_ege0042_1990_2025.csv",
        "annual_ege0043_sector_long.csv",
        "reconciliation_ege0042_ege0043.csv",
        "industry_closure_residuals.csv",
        "yearbook_3_4_28_vs_ege0042.csv",
        "methodology_text_audit.csv",
        "discontinuity_panel.csv",
        "external_eurostat_esaw_panel.csv",
        "robustness_panel.csv",
        "segment_change_panel.csv",
        "verify_stage2_result.json",
        "stage2_numbers_reconciliation.json",
        "stage2_gates_log.json",
        "stage2_hu_cache_manifest.json",
    ]
    manifest = {"generated_at": now(), "stage": "round-027 Hungary stage 3", "stage1": "阶段1-B-匈牙利工作事故统计测量审计", "stage2": "阶段2-B-匈牙利工作事故统计测量审计", "files": {}}
    for f in stage2_files:
        p = STAGE2 / f
        chk(f"exists_{f}", p.exists(), str(p))
        if p.exists():
            manifest["files"][f] = {"path": str(p), "bytes": p.stat().st_size, "sha256": sha256_file(p)}
    # stage1 source manifest reference
    s1m = STAGE1 / "stage1_hu_source_manifest.json"
    chk("exists_stage1_source_manifest", s1m.exists())
    if s1m.exists():
        manifest["stage1_source_manifest"] = {"path": str(s1m), "bytes": s1m.stat().st_size, "sha256": sha256_file(s1m)}
    # stage3 seed metadata hash
    sc_meta = SRC / "bmjopen_selfcite_meta.json"
    if sc_meta.exists():
        manifest["bmjopen_selfcite_meta"] = {"path": str(sc_meta), "bytes": sc_meta.stat().st_size, "sha256": sha256_file(sc_meta)}
    mp = STAGE3 / "stage3_input_manifest.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    chk("stage3_input_manifest_written", mp.exists())

    # 2. stage 2 results hash expected
    rr = STAGE2 / "results_stage2.json"
    chk("results_stage2_sha256", sha256_file(rr) == "44b47bd1bd908562473be61530e932eaeef18ba0fd5fadf29f55c881cd617abb", sha256_file(rr))

    # 3. gates log
    gl = json.loads((SRC / "stage3_setup_gates_hu.json").read_text(encoding="utf-8"))
    chk("gates_all_passed", gl.get("all_passed") is True)
    for doc in ["创新性评估.md", "目标刊推荐.md"]:
        d = gl["docs"][doc]
        chk(f"gate_all_pass_{doc}", d.get("all_pass") is True)
        p = STAGE3 / doc
        chk(f"hash_match_{doc}", sha256_file(p) == d["sha256"], {"now": sha256_file(p), "log": d["sha256"]})
        chk(f"filesize_match_{doc}", p.stat().st_size == d["bytes"])

    # 4. innovation doc content checks
    inno = (STAGE3 / "创新性评估.md").read_text(encoding="utf-8")
    for s in ["38/40", "37/40", "阶段 3 判定 GO", "研究空白", "贡献一句话", "最笨合理基准", "36/40", "Eurostat"]:
        chk(f"inno_has_{s}", s in inno)
    for s in ["；", "——"]:
        chk(f"inno_forbidden_{s}", s not in inno)

    # 5. numeric token check: key numbers in innovation doc exist in stage2 data (CSV/JSON/md)
    corpus_parts = []
    for f in stage2_files:
        p = STAGE2 / f
        if p.exists():
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    for f in ["结果.md", "数据字典.md", "分析计划.md", "独立复核记录.md", "数字对账.md"]:
        p = STAGE2 / f
        if p.exists():
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    corpus = "\n".join(corpus_parts)
    # normalize numbers: strip commas and plus signs, compare bare token
    def norm(s):
        return s.replace(",", "").replace("+", "").strip()
    tokens = ["88684", "21235", "35.6", "5.2", "428", "70", "76.06", "85.39", "83.64", "28.95",
              "61.44", "1652092", "3043983", "84.25", "233", "33", "1.11", "0.16", "9.06", "23.01",
              "21252", "518", "593", "620", "20240", "24055", "20123", "19.54", "15.86", "4.92",
              "6.67", "13.33", "76", "55", "68", "75", "2.704", "1.421", "2.508", "0.648",
              "4.179", "1.212", "1.24", "2.422", "1.288", "2.524"]
    missing = []
    for t in tokens:
        tn = norm(t)
        if tn not in corpus.replace(",", "").replace("+", ""):
            missing.append(t)
    chk("numeric_tokens_present_in_stage2", len(missing) == 0, {"missing": missing, "checked": len(tokens)})

    # 6. target journal doc content
    tj = (STAGE3 / "目标刊推荐.md").read_text(encoding="utf-8")
    for s in ["BMJ Open", "Occupational and Environmental Medicine", "Journal of Public Health", "首选", "备选", "保底", "Aims & Scope", "本刊自引"]:
        chk(f"target_has_{s}", s in tj)
    dois = ["10.1136/bmjopen-2022-063384", "10.1136/bmjopen-2023-080572", "10.1136/bmjopen-2024-084621",
            "10.1136/bmjopen-2022-063115", "10.1136/bmjopen-2020-044633"]
    for d in dois:
        chk(f"target_doi_{d}", d in tj)
    for s in ["；", "——"]:
        chk(f"target_forbidden_{s}", s not in tj)

    # 7. lock snapshot hash in doc matches current lock file (recorded at build time)
    lockp = ROOT / "_ops" / "submission-locks.json"
    lock_sha = sha256_file(lockp)
    chk("lock_sha_recorded", lock_sha in tj, {"lock_sha": lock_sha})
    ledp = ROOT / "投稿台账.md"
    led_sha = sha256_file(ledp)
    chk("ledger_sha_recorded", led_sha in tj, {"ledger_sha": led_sha})

    # 8. self-citation metadata and verification record
    if sc_meta.exists():
        meta = json.loads(sc_meta.read_text(encoding="utf-8"))
        chk("selfcite_meta_at_least_5", len(meta) >= 5, list(meta.keys()))
        for d in dois:
            chk(f"selfcite_meta_{d}", d in meta and "bmj open" in (meta[d].get("venue") or "").lower(), meta.get(d, {}).get("title", "")[:80])
    svp = SRC / "bmjopen_selfcite_verification.json"
    chk("selfcite_verification_exists", svp.exists())
    if svp.exists():
        sv = json.loads(svp.read_text(encoding="utf-8"))
        chk("selfcite_verification_5", len(sv.get("items", [])) == 5)
        chk("selfcite_verify_all_verified", all(x.get("verify") == "VERIFIED" for x in sv.get("items", [])))
        chk("selfcite_retraction_all_clear", all(x.get("retraction") == "clear" for x in sv.get("items", [])))

    result = {"generated_at": now(), "n_checks": len(checks), "n_failed": sum(1 for c in checks if not c["ok"]),
              "all_pass": all(c["ok"] for c in checks), "checks": checks}
    outp = STAGE3 / "verify_stage3_setup_result.json"
    outp.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"n_checks": result["n_checks"], "n_failed": result["n_failed"], "all_pass": result["all_pass"],
                      "failed": [c["name"] for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if result["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
