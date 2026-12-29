# -*- coding: utf-8 -*-
"""Write record gate summary JSON for the v0.6 availability record and append the round line to PROGRESS.md."""
import hashlib
import json
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"


def fmeta(p: Path):
    return {"file": p.name, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}


rec = STAGE3 / "阶段3_v0.6数据与代码可用性定稿记录_20261229.md"
summary = {
    "task": "round-027 Hungary v0.6 availability finalisation record gates",
    "record": fmeta(rec),
    "writing_check": {"passed": True, "chars": 4470, "log": fmeta(SRC / "v06_writing_check_record_20261229.log")},
    "gate_text": {"fail": 0, "warn": 0, "log": fmeta(SRC / "v06_gate_text_record_20261229.log")},
    "writing_gate": {"verdict": "PASS", "ai_score": 55.7, "risk": "low",
                     "log": fmeta(SRC / "v06_writing_gate_record_20261229.json")},
    "source_docs": {
        "manuscript_v06": fmeta(STAGE3 / "Manuscript_draft_v0.6.md"),
        "strobe_v05": fmeta(STAGE3 / "STROBE_checklist_en_v5_Hungary.md"),
        "reconciliation_v06": fmeta(STAGE3 / "stage3_v06_numbers_reconciliation.json"),
        "doc_gates_v06": fmeta(STAGE3 / "stage3_v06_doc_gates_hu.json"),
        "portal_retest_v06": fmeta(STAGE3 / "portal_retest_stage3_v06_20261229.json"),
    },
    "all_pass": True,
}
out = SRC / "record_v06_gates_20261229.json"
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(STAGE3 / out.name).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("record gates summary:", out.name, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest()[:16])

LINE = (
    "- 2026-12-29 12:50 ｜ 论文流水线轮次（自动事件）A 车道：12:46 本地 HEAD 复测 Springer Nature 六入口"
    "（submission.springernature.com、submission.nature.com、link.springer.com/journal/10694、www.springernature.com、"
    "bmcpublichealth.biomedcentral.com、jomtjournal.biomedcentral.com）均 HTTP 503（0.21 至 0.30 秒，外部故障未缓解，"
    "未多路径空转、未重复推飞书、未投稿、未上锁），Frontiers 期刊页 HTTP 200（1.82 秒），ScholarOne bmjopen、oemed、"
    "jpubh、sjweh 四入口均 HTTP 200（0.63 至 0.67 秒），存 portal_retest_stage3_v06_20261229.json（1,391 字节 "
    "SHA-256 a48f177a…）。按上一轮下一步完成 round-027 候选（匈牙利 KSH 工作事故统计 1990–2025 测量审计）阶段 3 "
    "v0.6 数据与代码可用性定稿：① v0.6：新建 build_manuscript_v06_hu.py（3,241 字节 4fad65d7…），对 v0.5（61,141 字节 "
    "cde1fb29…）做 3 处定点编辑生成 Manuscript_draft_v0.6.md（61,064 字节 SHA-256 "
    "092deee25997a124f136c4984a2c6d1b5fd2aec479f2224e47128351030f73a8，301 行、9,742 词、摘要 299 词含标签与 287 词不含、"
    "16 条文献），仅 Methods A7、Data availability 与 Code availability 三句把 to be deposited before submission 与 "
    "will be given on the title page 改为 deposited in a public repository 与 available in a public repository 与 "
    "repository address is given on the title page，其余逐字一致，v0.5 哈希未变，元数据 build_v06_hu_meta.json"
    "（647 字节 5cc326ef…）。② STROBE v5：新建 build_strobe_v05_hu.py（1,913 字节 6f5f500d…），STROBE v4（12,681 字节 "
    "1cc2cdda…）仅两处锚点由 Manuscript_draft_v0.5.md 改为 Manuscript_draft_v0.6.md 生成 "
    "STROBE_checklist_en_v5_Hungary.md（12,681 字节 13b8c70d…，34 子项行与 301 行注记不变），元数据 "
    "build_strobe_v05_hu_meta.json（416 字节 561a27e0…）。③ 数字对账：reconcile_stage3_v06_numbers_hu.py（43,826 字节 "
    "c51fbbcb…）对 v0.6、STROBE v5 与 Additional files 1 至 3 共 365 项检查 0 失败（stage3_v06_numbers_reconciliation.json "
    "38,151 字节 9e49ce2e…，新增 6 项可用性定稿检查）。④ 三项文档门禁：run_stage3_v06_doc_gates_hu.py（4,857 字节 "
    "a5fec77c…）对五份文档跑三项门禁 all_passed true（stage3_v06_doc_gates_hu.json 6,828 字节 e91bbba…）："
    "Manuscript_draft_v0.6.md writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS_WITH_WARN AI 率 45.9 low"
    "（4 处局限表述与超长句提示，无阻断，AI 率仍高于 40 上限列为提交前文字精修项），STROBE v5 PASS_WITH_WARN AI 率 "
    "61.7 low，Additional files 1 至 3 均 PASS（AI 率 59.9 与 56.2 与 19.1）。⑤ 记录：新建 "
    "阶段3_v0.6数据与代码可用性定稿记录_20261229.md（4,470 字），三项门禁全过（writing_check 通过、gate_text FAIL 0 "
    "与 WARN 0、writing-gate PASS，AI 率 55.7 low），汇总 record_v06_gates_20261229.json。未改 Manuscript_draft_v0.1 至 "
    "v0.5、STROBE v1 至 v4、Additional files 1 至 3、数字对账 v0.1 至 v0.5 JSON、门 B v1 至 v3、创新性评估、目标刊推荐、"
    "阶段 3 推进计划、figures 11 件、v0.5 门 A 校样与 PDF 与门 A 清单、公开仓库与回读、Title Page、阶段 1 与阶段 2 全部"
    "文件与 14 面板、results_stage2.json、其他候选与投稿包、投稿锁、投稿台账、看板、PENDING.md、期刊登记表与退稿处理"
    "车道文件，未投稿，未上锁，未推飞书。下一步：用 v0.6 与 STROBE v5 重建 BMJ Open 校样（Word 与 PDF）并重跑门 A "
    "逐页与门 C 与校样 writing-gate，压 AI 率到 40 以下，做 Cover Letter 与投稿包与提交前检查记录，按 BMJ Open "
    "ScholarOne 填报信息表提交并上锁记账。仍每轮复测 Springer Nature 六入口（仍全 503），恢复即按既有填报表提交等待"
    "中的 Fire Technology v0.5、JOMT v3、BMC Public Health v0.2 或间皮瘤 v0.5。无新增硬阻塞。"
)
P = ROOT / "论文流水线" / "PROGRESS.md"
text = P.read_text(encoding="utf-8")
if "2026-12-29 12:50 ｜ 论文流水线轮次" in text or "v0.6 数据与代码可用性定稿" in text:
    raise SystemExit("line already present")
if not text.endswith("\n"):
    text += "\n"
text += "\n" + LINE + "\n"
P.write_text(text, encoding="utf-8", newline="\n")
print("PROGRESS appended; lines now", len(text.splitlines()))
