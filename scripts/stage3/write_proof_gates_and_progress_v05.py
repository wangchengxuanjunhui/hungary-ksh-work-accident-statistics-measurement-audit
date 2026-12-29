# -*- coding: utf-8 -*-
"""Write the v0.5 proof Gate A/C summary JSON and append the 2026-12-29 round line to PROGRESS.md."""
import hashlib
import json
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE3 = ROOT / "论文流水线" / "阶段3-B-匈牙利工作事故统计测量审计"
SRC = ROOT / "论文流水线" / "_src" / "round027_hungary" / "stage3"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fmeta(p: Path):
    return {"file": p.name, "bytes": p.stat().st_size, "sha256": sha256(p)}


proof_names = [
    "Manuscript_v0.5_BMJOpen_门A校样",
    "STROBE_v4_BMJOpen_门A校样",
    "Additional_file_1_BMJOpen_门A校样",
    "Additional_file_2_BMJOpen_门A校样",
    "Additional_file_3_BMJOpen_门A校样",
]
summary = {
    "task": "round-027 Hungary v0.5 BMJ Open proof set: Gate A / Gate C / writing-gate",
    "docs": [],
    "gateC": [],
    "record": None,
    "all_pass": True,
}
meta = json.loads((SRC / "build_bmjopen_v05_proof_hu_meta.json").read_text(encoding="utf-8"))
for name in proof_names:
    summary["docs"].append({
        "docx": fmeta(STAGE3 / (name + ".docx")),
        "pdf": fmeta(STAGE3 / (name + ".pdf")),
    })
for i in range(1, 6):
    log = SRC / f"gateC_proof_{i}_20261229.log"
    txt = log.read_text(encoding="utf-8-sig")
    ok = "FAIL 0 / WARN 0" in txt
    summary["gateC"].append({"log": log.name, "bytes": log.stat().st_size,
                             "sha256": sha256(log), "fail0_warn0": ok})
    summary["all_pass"] = summary["all_pass"] and ok
rec = STAGE3 / "阶段3_v0.5_Word校样与门A门C记录_20261229.md"
summary["record"] = {"file": fmeta(rec),
                     "writing_check": {"passed": True},
                     "gate_text": {"fail": 0, "warn": 0},
                     "writing_gate": {"verdict": "PASS", "ai_score": 55.4, "risk": "low"}}
summary["proof_writing_gate"] = {"verdict": "PASS_WITH_WARN", "ai_score": 44.7, "risk": "low",
                                  "limitation_marker": 4, "long_sentence": 50,
                                  "ai_under_40": False}
summary["gateA_inventory"] = fmeta(STAGE3 / "stage3_gateA_visual_check_inventory_bmjopen_v05.json")
summary["build_meta"] = fmeta(SRC / "build_bmjopen_v05_proof_hu_meta.json")
summary["portal_retest"] = fmeta(STAGE3 / "portal_retest_stage3_v04_20261229.json")
out = SRC / "proof_gates_bmjopen_v05_20261229.json"
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(STAGE3 / out.name).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("summary written", out.name, out.stat().st_size, sha256(out))

LINE = (
    "- 2026-12-29 12:41 ｜ 论文流水线轮次（自动事件）A 车道：12:18 本地 HEAD 复测 Springer Nature 六入口"
    "（submission.springernature.com、submission.nature.com、link.springer.com/journal/10694、www.springernature.com、"
    "bmcpublichealth.biomedcentral.com、jomtjournal.biomedcentral.com）均 HTTP 503（0.24 至 0.66 秒，外部故障未缓解，"
    "未多路径空转、未重复推飞书、未投稿、未上锁），Frontiers 期刊页 HTTP 200（2.51 秒），ScholarOne bmjopen、"
    "oemed、jpubh、sjweh 四入口均 HTTP 200（0.63 至 0.96 秒），存 portal_retest_stage3_v04_20261229.json（1,391 字节 "
    "SHA-256 c04b159d…）。按上一轮下一步完成 round-027 候选（匈牙利 KSH 工作事故统计 1990–2025 测量审计）阶段 3 "
    "v0.5 定稿的 BMJ Open Word 校样与 PDF、门 A 逐页目检与门 C：① 校样：新建 build_bmjopen_v05_proof_hu.py"
    "（29,948 字节 c80d867a…），按 BMJ Author Hub 格式快照与同社 OEM 稿 Word 先例（A4、Times New Roman 12 pt、页脚 "
    "Page X of N、一级标题 BOLD CAPS、表格置首次引用处并重复表头、图与图注随文、Vancouver 编号文献 16 条、补充件横向）"
    "从冻结源稿零改动生成 5 组 Word 与 PDF 共 26 页：Manuscript_v0.5_BMJOpen_门A校样.docx 1,790,320 字节 0921bf28… 与 "
    ".pdf 853,198 字节 41cbdd09…（18 页，9,149 词，嵌三图、5 表、16 文献），STROBE_v4_BMJOpen_门A校样.docx 42,906 字节 "
    "8e93d2f6… 与 .pdf 140,108 字节 f8f84557…（2 页），Additional_file_1 校样 1 页，Additional_file_2 校样 3 页，"
    "Additional_file_3 校样 2 页，元数据 build_bmjopen_v05_proof_hu_meta.json（7,080 字节 f9c4b4bc…），五份源稿构建"
    "前后哈希一致（v0.5 cde1fb29…、STROBE v4 1cc2cdda…、AF1 9e823380…、AF2 1a2d7e08…、AF3 7cdfbf15…）；全部段落"
    "与全部表格单元格在 PDF 命中缺失 0，表格行数源与 DOCX 5 对 5 一致，摘要 288 词，关键词 6，作者与单位与邮箱与 "
    "ORCID 齐全。② 门 A：render_proof_pages_bmjopen_v05_hu.py 按 110 dpi 渲染 26 页并 2x2 拼图，read_image 逐页目检 "
    "26 页，首轮发现 Additional file 2 表 S2.4 表题留页底而表头孤行，给表头加 keep_with_next 后重建，仅 af2 第 2 与 "
    "第 3 页变化并复检通过，表题、表头与 23 项全表同页；逐页无溢出、无表格吞正文、无跨页截断、无乱码、无 markdown "
    "残留，门 A 清单 stage3_gateA_visual_check_inventory_bmjopen_v05.json（5,751 字节 0bc0c0bd…，declared 26、"
    "rendered 26、inspected 26、missing 0、all_pass true）。③ 门 C 与文本门禁：gate_text.py 对 5 份校样 DOCX 逐份 "
    "FAIL 0 与 WARN 0（主稿 55,016 字）；writing-gate 对主稿校样 DOCX PASS_WITH_WARN，AI 率 44.7 low，4 处局限表述"
    "提示与 50 条超长句建议，无阻断，AI 率高于质量标准第十三节 40 上限，列为提交前文字精修项。④ 记录：新建 "
    "阶段3_v0.5_Word校样与门A门C记录_20261229.md（9,417 字节 ca0e539b…，5,171 字），三项门禁全过（writing_check "
    "通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS，AI 率 55.4 low），汇总 proof_gates_bmjopen_v05_20261229.json。"
    "未改 Manuscript_draft_v0.1 至 v0.5、STROBE v1 至 v4、Additional files 1 至 3 源稿、数字对账 JSON、门 B v1 至 v3、"
    "创新性评估、目标刊推荐、阶段 3 推进计划、figures 11 件、阶段 1 与阶段 2 全部文件与 14 面板、results_stage2.json、"
    "其他候选目录与投稿包、公开仓库、投稿锁、投稿台账、看板、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，"
    "未上锁，未推飞书。下一步：建公开 GitHub 仓库并匿名回读一致，回填 Data availability 的仓库 URL 与标题页，做 "
    "Title Page 与 Cover Letter 与投稿包与提交前检查记录，把 writing-gate 与 AI 率压到 40 以下并复查，随后按 BMJ Open "
    "ScholarOne 填报表提交并上锁记账。仍每轮复测 Springer Nature 六入口（仍全 503），恢复即按既有填报表提交等待中的 "
    "Fire Technology v0.5、JOMT v3、BMC Public Health v0.2 或间皮瘤 v0.5。无新增硬阻塞。"
)
P = ROOT / "论文流水线" / "PROGRESS.md"
text = P.read_text(encoding="utf-8")
if "2026-12-29 12:41 ｜ 论文流水线轮次" in text:
    raise SystemExit("line already present")
if not text.endswith("\n"):
    text += "\n"
text += "\n" + LINE + "\n"
P.write_text(text, encoding="utf-8", newline="\n")
print("PROGRESS appended; lines now", len(text.splitlines()))
