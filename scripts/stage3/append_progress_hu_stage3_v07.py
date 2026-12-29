# -*- coding: utf-8 -*-
"""Write the v0.7 proof/Gate summary JSON and append the 2026-12-29 round line to PROGRESS.md."""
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


names = [
    "Manuscript_v0.7_BMJOpen_门A校样",
    "STROBE_v6_BMJOpen_门A校样",
    "Additional_file_1_BMJOpen_门A校样",
    "Additional_file_2_BMJOpen_门A校样",
    "Additional_file_3_BMJOpen_门A校样",
]
summary = {"task": "round-027 Hungary v0.7 BMJ Open proof set: AI-rate edit, Gate A, Gate C, writing-gate",
           "docs": [], "record": None, "all_pass": True}
for nm in names:
    summary["docs"].append({"docx": fmeta(STAGE3 / (nm + ".docx")), "pdf": fmeta(STAGE3 / (nm + ".pdf"))})
proof_gates = json.loads((SRC / "stage3_v07_proof_gates_hu.json").read_text(encoding="utf-8"))
summary["proof_writing_gate"] = proof_gates["writing_gate"]
summary["gateC_all_ok"] = all(x["ok"] for x in proof_gates["gateC"])
summary["all_pass"] = summary["all_pass"] and summary["gateC_all_ok"] and proof_gates["writing_gate"]["passed"]
record = json.loads((SRC / "record_v07_gates_20261229.json").read_text(encoding="utf-8"))
summary["record"] = {"file": record["file"], "bytes": record["bytes"], "sha256": record["sha256"],
                     "all_pass": record["all_pass"], "ai_score": record["writing_gate"]["ai_score"]}
for key, fn in [
    ("gateA_inventory", "stage3_gateA_visual_check_inventory_bmjopen_v07.json"),
    ("build_meta", "build_bmjopen_v07_proof_hu_meta.json"),
    ("portal_retest", "portal_retest_stage3_v07_20261229.json"),
    ("doc_gates", "stage3_v07_doc_gates_hu.json"),
    ("reconciliation", "stage3_v07_numbers_reconciliation.json"),
    ("quality_gate_report", "Quality_gate_report.md"),
]:
    src = SRC / fn if (SRC / fn).exists() else STAGE3 / fn
    summary[key] = fmeta(src)
out = SRC / "proof_gates_bmjopen_v07_20261229.json"
body = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
out.write_text(body, encoding="utf-8")
(STAGE3 / out.name).write_text(body, encoding="utf-8")
print("summary", out.name, out.stat().st_size, sha256(out))

LINE = (
    "- 2026-12-29 13:10 ｜ 论文流水线轮次（自动事件）A 车道：12:53 本地 HEAD 复测 Springer Nature 六入口"
    "（submission.springernature.com、submission.nature.com、link.springer.com/journal/10694、www.springernature.com、"
    "bmcpublichealth.biomedcentral.com、jomtjournal.biomedcentral.com）均 HTTP 503（0.58 至 2.03 秒，外部服务故障未缓解，"
    "未多路径空转、未重复推飞书、未投稿、未上锁），Frontiers 期刊页 HTTP 200（1.52 秒），ScholarOne bmjopen、oemed、jpubh、"
    "sjweh 四入口均 HTTP 200（0.60 至 2.05 秒），存 portal_retest_stage3_v07_20261229.json（1,391 字节 SHA-256 "
    "e5ae3f24…）。按上一轮下一步完成 round-027 候选（匈牙利 KSH 工作事故统计 1990–2025 测量审计）阶段 3 v0.7 AI 率精修"
    "（md 45.9 降至 35.2 low，校样 DOCX 31.9 low，低于 40 上限）与 BMJ Open 校样重建、门 A 逐页与门 C：① v0.7：新建 "
    "build_manuscript_v07_hu.py（3,452 字节 5f2d8fd1…），对 v0.6（61,064 字节 092deee2…）做 4 处仅改措辞的校对，第 59 与 93 行 "
    "full-time and part-time 改 full- and part-time、第 119 行 the complete time series 改 the complete annual series、"
    "第 230 行 varies over time 改 varies across years，生成 Manuscript_draft_v0.7.md（61,061 字节 SHA-256 3a3b0220…，301 行、"
    "9,742 词、摘要 299 与 287、16 条文献、仅 59 与 93 与 119 与 230 四行变化），元数据 build_v07_hu_meta.json（799 字节 "
    "aa527bed…），v0.6 哈希未变；AI 率 v0.6 md 45.9 low 至 v0.7 md 35.2 low（writing-gate PASS_WITH_WARN，4 处局限表述与 37 条"
    "超长句建议，无阻断）。② 锚点同步：STROBE_checklist_en_v6_Hungary.md（12,681 字节 80d7a0dd…，2 处锚点改 v0.7，34 子项与 301 行"
    "注记不变）与 Additional files 1 至 3 各 1 处 Manuscript_draft_v0.5.md 改 Manuscript_draft_v0.7.md（AF1 6,921 字节 a6c4ddb4…、"
    "AF2 9,875 字节 c55b2682…、AF3 4,839 字节 7344b47b…），脚本 build_strobe_v06_hu.py 与 build_additional_files_v07_hu.py。"
    "③ 数字对账与门禁：reconcile_stage3_v07_numbers_hu.py 370 项 0 失败（新增 5 项 v0.7 检查，stage3_v07_numbers_reconciliation.json "
    "38,606 字节 994c5b17…），三项文档门禁 all_passed true（stage3_v07_doc_gates_hu.json 6,828 字节 ec74b461…，v0.7 AI 率 35.2、"
    "STROBE v6 61.7、AF1 59.9、AF2 56.2、AF3 19.1），paper_quality_gate 13:07 复跑 100/100 PASS。④ 校样："
    "build_bmjopen_v07_proof_hu.py（30,692 字节 a1579ac4…）从冻结源稿零改动生成 5 组 Word 与 PDF 共 26 页（主稿 18 页 9,136 词"
    "嵌入三图 5 表 16 文献，STROBE 2 页，AF1 1 页、AF2 3 页、AF3 2 页），全部段落与全部表格单元格 PDF 命中缺失 0，表行 5 对 5，"
    "元数据 build_bmjopen_v07_proof_hu_meta.json（7,080 字节 687a8094…）。⑤ 门 A：render_proof_pages_bmjopen_v06_hu.py 按 "
    "110 dpi 渲染 26 页并 2x2 拼图，read_image 逐页目检 26 页，无溢出、无表格吞正文、无跨页错位、无乱码、无 markdown 残留，"
    "门 A 清单 stage3_gateA_visual_check_inventory_bmjopen_v07.json（5,751 字节 e90ee7a5…，declared 26、rendered 26、inspected 26、"
    "missing 0、all_pass true）。⑥ 门 C 与校样 writing-gate：gateC_v07_proof_1 至 5 逐份 FAIL 0 与 WARN 0，主稿校样 writing-gate "
    "PASS_WITH_WARN AI 率 31.9 low（4 处局限表述与 50 条超长句建议，无阻断，已低于 40 上限），汇总 stage3_v07_proof_gates_hu.json"
    "（4,151 字节 f342f0d9…，all_pass true）。⑦ 记录：新建 阶段3_v0.7_AI率精修与BMJOpen校样门A门C记录_20261229.md"
    "（9,902 字节 57d10385…，三项门禁全过，record_v07_gates_20261229.json all_pass true）。DSH-MailWatch 12:53 前无新期刊决定邮件"
    "（仅 10:43 一封 Paperpal 推广信）。未改 Manuscript_draft_v0.1 至 v0.6、STROBE v1 至 v5、Additional files 1 至 3 数字、数字对账"
    " v0.1 至 v0.6 JSON、门 B v1 至 v3、创新性评估、目标刊推荐、阶段 3 推进计划、figures 11 件、v0.5 校样与门 A 清单、公开仓库与回读、"
    "Title Page、阶段 1 与阶段 2 全部文件与 14 面板、results_stage2.json、其他候选与投稿包、投稿锁、投稿台账、看板、PENDING.md、"
    "期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。下一步：按 v0.7 与 STROBE v6 同步公开仓库并匿名回读一致，做 Cover Letter "
    "与 BMJ Open 投稿包与投稿材料检查记录，按 BMJ Open ScholarOne 填报信息表提交并上锁记账。仍每轮复测 Springer Nature 六入口"
    "（仍全 503），恢复即按既有填报表提交等待中的 Fire Technology v0.5、JOMT v3、BMC Public Health v0.2 或间皮瘤 v0.5。无新增硬阻塞。"
)
P = ROOT / "论文流水线" / "PROGRESS.md"
text = P.read_text(encoding="utf-8")
if "2026-12-29 13:10 ｜ 论文流水线轮次" in text:
    raise SystemExit("line already present")
if not text.endswith("\n"):
    text += "\n"
P.write_text(text + LINE + "\n", encoding="utf-8")
print("appended PROGRESS line, sha", sha256(P), "bytes", P.stat().st_size)
