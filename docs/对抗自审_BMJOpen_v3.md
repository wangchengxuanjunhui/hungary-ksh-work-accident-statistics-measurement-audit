# 对抗自审记录（Gate B v3 定向确认）· 匈牙利 KSH 工作事故统计 1990–2025 测量审计

> 日期：2026-12-29 ｜ 候选：round-027 候选 1（匈牙利 KSH 工作事故统计 1990–2025 测量审计）｜ 目标刊：BMJ Open（Original research）｜ 起点稿：`Manuscript_draft_v0.4.md`（60,777 字节，SHA-256 `8eeac8bed42c1b453a28dc594b0534e01ab3fb20b7b454fbef06e314347a445f`）与 `STROBE_checklist_en_v3_Hungary.md`（12,531 字节，SHA-256 `26523679bb7634f47ce050a2dd0f8dfb68f1372601afe9254574a40b355a789d`）｜ 结束状态：三家独立确认 P0 none、P1 none、P0_REMAINS 全部 no，v2 两项 P1 与 1996 单元格均复核成立，八项 P2 文字与元数据修正吸收进 v0.5，门 B 通过

## 一、门 B v3 设计

- 以 v0.4、STROBE v3 与 Additional files 1 至 3 为对象，未改文件。新建 `_src/round027_hungary/stage3/build_gateB_prompt_hu_v3.py`，生成三份定向确认 prompt，含 v2 结论与 v0.4 修订说明、BMJ Open 范围与硬项、完整 v0.4 正文、STROBE v3 与三份补充文件。三份 prompt 分别 105,193、105,793、104,782 字符，身份串断言 0 命中。
- 三家独立作答，均 `ok=true` 且 `finish_reason=stop`。原始回复、文本、prompt 与元数据存阶段 3 目录，汇总 `gateB_hu_v3_meta.json`。

| 键 | 厂商与角色 | 模型 | 耗时秒 | 文本字符 | 文本 SHA-256 前 16 位 | prompt SHA-256 前 16 位 |
|---|---|---|---:|---:|---|---|
| deepseek | DeepSeek，对抗确认 | deepseek-v4-pro | 208.3 | 7,784 | f7795eb6f3b0563d | 496b8a9f5edcb05d |
| glm | 智谱，复核确认 | zai-org/GLM-5.3（SiliconFlow） | 669.1 | 12,664 | aaa8dd9e8fc9ced5 | 12c5f6212144b3e8 |
| seed | 字节跳动，新增厂商确认 | ByteDance-Seed/Seed-OSS-36B-Instruct（SiliconFlow） | 50.7 | 3,166 | 18965c6120c1a482 | 912705f5c5d9f4e0 |

## 二、三家独立结论汇总

| 厂商 | 总体建议 | P0 | P1 | P0_REMAINS | P2 条数 | 关键确认 |
|---|---|---|---:|---:|---:|---|
| deepseek | Minor revision | none | none | no | 4 | 行业总口径比较、Table S2.4 的 23 项、1996 单元格、全部文字修正逐项确认，无阻断 P0 |
| glm | Minor revision | none | none | no | 8 | 复算 2010 至 2024 全部 15 个年度差与 19 行业新中位与范围、36 个反推分母与 STROBE 项均 0 失败，v2 两项 P1 确认修好 |
| seed | Accept | none | none | no | 2 | 行业总口径比较已为 like-for-like，23 项稳健性表与 1996 单元格正确，无 P0 与 P1 |

- 三家一致确认：v2 P1 行业层比较已改为与 Eurostat 总口径 like-for-like，9 个不匹配年 19 个行业全部为负，中位与范围与表 S2.3 逐项一致，5 个完全一致年 0.00%，2010 年 14 个负且中位 -0.23%，0 至 -2.44%。v2 P1 稳健性清单已在 Additional file 2 表 S2.4 列全 23 项。1996 年反推分母 2,972,115 经三家复算均正确，GLM 在 v2 的误读在 v3 自行更正并逐项复算全部 36 个反推分母 0 失败。三家一致认为 v0.4 无阻断 P0 与无 P1，BMJ Open 为 clear fit。
- 机检脚本 `gateB_v3_fact_checks_hu.py` 检查 0 失败，结果 `gateB_v3_fact_checks_hu_result.json`，覆盖三家 P0 与 P1 与 P0_REMAINS、36 个反推分母、行业总口径新中位与范围、Table S2.4、v0.5 全部 P2 修正、359 项对账与三项文档门禁。

## 三、P0 与 P1 裁决

- 三家均为 P0 none 与 P1 none 与 P0_REMAINS no，门 B 通过，无 P0 或 P1 分歧需要裁决。
- v3 提出的 P2 共 14 条（DeepSeek 4 条、GLM 8 条、Seed 2 条），逐条取舍如下。

## 四、P2 裁决与 v0.5 处理

| 编号 | 来源 | 意见 | 裁决 | 处理 |
|---|---|---|---|---|
| C1 | DeepSeek P2-1、GLM P2-1 | Additional file 2 表 S2.4 的 R07 行名写 ege0043，数值与注记实为 ege0042 参考序列 | 成立 | 补充文件显示层改名 R07_ege0042_accidents_2010_2024 并把注记改为 ege0042 series over the 2010-2024 window; reference for the ege0043 and Eurostat slopes，阶段 2 冻结 CSV 未改，对账脚本按显示名核验 |
| C2 | GLM P2-2 | Across the 1994 break 把 1994 至 2025 段内变化写成跨断点变化 | 成立 | v0.5 改为 After the 1994 break (1994 to 2025), the changes were -40.88% for accidents and -55.93% for the rate |
| C3 | DeepSeek P2-2、GLM P2-3 | Table 5 注用 hsw_n2_04 TOTAL，Methods A5 与表 S2.3 用 hsw_n2_01 加 hsw_n2_02，来源表述不统一 | 成立 | v0.5 的 Table 5 注补写 which equals hsw_n2_01 non-fatal plus hsw_n2_02 fatal in all 17 years from 2008 to 2024，两种表述明确为同一总口径 |
| C4 | GLM P2-4 | STROBE 第 1b 项称摘要 299 词，未写计数口径 | 成立 | STROBE v4 第 1b 项改为 299 words including section labels (287 excluding labels)，两种口径均不超过 300 |
| C5 | GLM P2-5 | STROBE 13c 与 14c 的 Section 列写 Not applicable 但 Status 为 Reported，与表头唯一 N/A (6b) 不一致 | 成立 | STROBE v4 把 13c 与 14c 的 Section 列改为实际章节与行号锚点，Status 仍为 Reported，全表仍 33 Reported 与 1 Not applicable (6b) |
| C6 | GLM P2-6 | Eurostat 2008 与 2009 数据在外比较中未用，也未说明原因 | 成立 | v0.5 的 Methods A5 补写 the external comparison was restricted to 2010 to 2024, the years covered by the ESAW-aligned ege0043 industry table, while Eurostat data for 2008 and 2009 were used only for the internal consistency checks |
| C7 | GLM P2-7 | Discussion 把 ESAW 起始年的表范围差异写成 conflict | 成立，措辞软化 | v0.5 把 conflict in four places 改为 differ in four places，并补写 methodology page distinguishes the ESAW-based NACE sector table from the combined table aligned from 2025 without stating ADAC's scope |
| C8 | GLM P2-8 | AI 使用声明写 only for language preparation, editing and formatting，未覆盖评审意见层面的使用 | 成立，如实扩写 | v0.5 改为 used for language preparation, editing, formatting and review comments，作者责任句保留 |
| C9 | DeepSeek P2-3 | 摘要 (+15 to +233; 2023 -33) 写法可更清晰 | 部分成立，不改 | 原文并未错误，2023 年 -33 已单列且与表 3 一致，摘要已 299 词接近上限，保留以免增词超限，记入校样备查 |
| C10 | DeepSeek P2-4、GLM P2-14、Seed Q4 | 公开仓库尚未上线，Data availability 仍为 to be deposited | 成立，属后续步骤 | 门 B 三版均以计划步骤处理，v0.5 未改声明，仓库建设与 URL 回填、标题页、门 A 逐页、门 C、投稿包为下一步 |
| C11 | Seed P2-1 与 P2-2 | 题名可加 2025 初步说明，摘要率换算可注转换 | 部分成立，不改 | 题名已写 1990 to 2025 并在摘要与正文多处标 2025 初步，摘要 Participants 与 Methods 已说明率换算与 per 100,000 口径，保留原题名与原句 |
| C12 | GLM P2-4 另提 | STROBE 行号无法从未编号正文独立核验 | 说明不成立 | 稿件为 Markdown 源稿，行号按源稿行号锚点，排版成 Word 后由门 A 与校样核对 |

## 五、v0.5 修订与复核

- 新建 `_src/round027_hungary/stage3/build_manuscript_v05_hu.py`，以 5 项单次定点替换从 v0.4 生成 `Manuscript_draft_v0.5.md`（61,141 字节，301 行，SHA-256 `cde1fb2930b12b2b37a83c5434faf935397b2585ad6691ca722f472d32e08ca6`，全文 9,755 词，摘要 299 词含小节标签与 287 词不含标签，5 表 3 图，16 条参考文献按首现顺序全部被引，本刊自引 3 条占 18.75%），元数据 `build_v05_hu_meta.json`，v0.4 哈希构建前后未变，v0.5 与 v0.4 的数值、表、图与文献完全一致，仅 P2 文字与元数据修订。
- 重建 Additional files 1 至 3：附件 1 `Additional_file_1_official_statements_Hungary.md`（6,921 字节，SHA-256 `9e82338077d1781a6bddfbb933eb8a6bbace025db32ad1a0a271ec1838376c73`），附件 2 `Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md`（9,875 字节，SHA-256 `1a2d7e080de9aa0670738d95b0e86ebd98b099265a77d5dfc64eabf4de4c98b8`，R07 显示名与注记更正），附件 3 `Additional_file_3_frozen_source_manifest_Hungary.md`（4,839 字节，SHA-256 `7cdfbf156ab33737e441a10183733e2cb52b883fb76e5a61050aade15c8ce448`）。
- 新建 `build_strobe_v04_hu.py` 生成 `STROBE_checklist_en_v4_Hungary.md`（12,681 字节，SHA-256 `1cc2cdda2323e5b69c5bf72c872d9555dc97a5390d937f0f7c274b3afe6577ec`），34 个子项 33 Reported 与 1 Not applicable (6b)，第 1b 与 13c 与 14c 修正，其余 v3 覆盖保留。
- 新建 `reconcile_stage3_v05_numbers_hu.py` 并运行，输出 `stage3_v05_numbers_reconciliation.json`，359 项显式检查 0 失败，覆盖 v0.4 全部 349 项加 10 项 v0.5 新修正检查。
- 三项文档门禁 `stage3_v05_doc_gates_hu.json` all_passed true：主稿 v0.5 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS_WITH_WARN（AI 率 45.9 low，无阻断），STROBE v4 与三份补充文件 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate 为 PASS_WITH_WARN 或 PASS（AI 率 61.7、59.9、56.2、19.1，均 low）。主稿 AI 率 45.9 仍高于 40 目标，留最终语言轮次压到 40 以下并复查。
- `gateB_v3_fact_checks_hu.py` 检查 0 失败，覆盖三家 P0 与 P1 与 P0_REMAINS、36 个反推分母、新行业中位与范围、Table S2.4、v0.5 全部 P2 修正、359 项对账与三项门禁。
- `paper_quality_gate.py` 在本记录落盘后复跑为 PASS 100/100。

## 六、未改动范围与下一步

- 未改 `Manuscript_draft_v0.1.md` 至 `v0.4`、`STROBE_checklist_en_v1_Hungary.md` 至 `v3`、阶段 1 与阶段 2 全部冻结源与面板、`results_stage2.json`、其他候选目录与投稿包、公开仓库、投稿锁、投稿台账、看板、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。
- 下一步：以 v0.5 为定稿制作 Word 校样与 PDF，跑门 A 逐页目检与门 C 机械检查，建公开 GitHub 仓库匿名回读一致后回填 Data availability 的仓库 URL 与标题页，制作 Title Page 与 Cover Letter 与投稿包与提交前检查记录，把 writing-gate 与 AI 率压到 40 以下并复查，随后按 BMJ Open ScholarOne 填报信息表提交并上锁记账。
