# 对抗自审记录（Gate B v1）· 匈牙利 KSH 工作事故统计 1990–2025 测量审计

> 日期：2026-12-29 ｜ 候选：round-027 候选 1（匈牙利 KSH 工作事故统计 1990–2025 测量审计）｜ 目标刊：BMJ Open（Original research）｜ 起点稿：`Manuscript_draft_v0.2.md`（54,833 字节，SHA-256 `c6ff3489d756074f5539d4e9f94b6260111f1d8d528119dabfc25b9b4426d0ef`）与 `STROBE_checklist_en_v1_Hungary.md`（11,549 字节，SHA-256 `795e107db804f1347dd29ec0a3e01849db602874e292085e2a20cd5300972a02`）｜ 结束状态：五家独立作答，P0 全部 none 且 P0_REMAINS 全部 no，P1 汇总裁决并已在 v0.3 修订，待 v2 复评复核

## 一、投稿入口复测

- 2026-12-29 11:12 本地复测 Springer Nature 六入口（submission.springernature.com、submission.nature.com、link.springer.com/journal/10694、www.springernature.com、bmcpublichealth.biomedcentral.com、jomtjournal.biomedcentral.com）均 HTTP 503，耗时 0.21 至 0.63 秒，外部服务故障未缓解，未多路径空转。Frontiers 期刊页 HTTP 200（1.11 秒）。ScholarOne 的 bmjopen、oemed、jpubh、sjweh 四入口均 HTTP 200（0.62 至 1.05 秒）。结果存 `_src/round027_hungary/stage3/portal_retest_stage3_v03_20261229.json` 并复制到阶段 3 目录（1,392 字节，SHA-256 `760dd0c1b72cfed3925f705aa023e2442786cf1234288751bf7049bc14288119`）。

## 二、门 B v1 设计

- 以 v0.2 为对象，未改稿件。新建 `_src/round027_hungary/stage3/build_gateB_prompt_hu_v1.py`，从 v0.2 与 STROBE v1 生成五份独立 prompt，含 BMJ Open 收录与分区与周期与 APC 信息、Aims & Scope 原文、Original research 硬项、研究摘要、门禁证据、角色分工与四问。五份 prompt 分别 88,700、88,067、90,382、86,867、87,094 字符，身份串断言 0 命中。元数据 `gateB_hu_v1_prompts_meta.json`。
- 五家不同厂商独立作答，均 `ok=true` 且 `finish_reason=stop`。原始回复、文本与 prompt 均存阶段 3 目录，汇总元数据 `gateB_hu_v1_meta.json`（如下表）。

| 键 | 厂商与角色 | 模型 | 耗时秒 | 文本字符 | 文本 SHA-256 前 16 位 | prompt SHA-256 前 16 位 |
|---|---|---|---:|---:|---|---|
| deepseek | DeepSeek，对抗审稿 | deepseek-v4-pro | 292.0 | 11,172 | 4fffde9ff053eff0 | 96a62e247b97d6de |
| kimi | Moonshot，独立对抗 | Pro/moonshotai/Kimi-K2.6（SiliconFlow） | 504.7 | 9,105 | 5f13fd83fb841337 | e9943663272da88c |
| glm | 智谱，复核审稿 | zai-org/GLM-5.3（SiliconFlow） | 721.1 | 14,565 | 8a0add003569863f | 3e9f7302d6c784fb |
| ling | inclusionAI，快速独立 | inclusionAI/Ling-flash-2.0（SiliconFlow） | 38.6 | 6,157 | cda4e65e0dce7b51 | c45f76c65d62aec1 |
| qwen | 阿里巴巴，独立对抗 | Qwen/Qwen3.6-35B-A3B（SiliconFlow） | 151.3 | 6,175 | b4672f2b609ea93a | 5ba4348ed2798b20 |

- 角色分工：DeepSeek 为对抗角色，专找漏洞并反驳主结论，Kimi 与 Qwen 为独立对抗，GLM 为复核角色逐项复算数字、对账与引用，Ling 为快速独立复核。五家互不引用，独立作答四问并列出 P0/P1/P2。

## 三、五家独立结论汇总

| 厂商 | 总体建议 | P0 | P0_REMAINS | P1 条数 | P2 条数 | 投稿适配判断 |
|---|---|---|---:|---:|---:|---|
| deepseek | Major revision | none | no | 5 | 7 | borderline，按大修复后 likely fit |
| kimi | Minor revision | none | no | 4 | 6 | clear fit |
| glm | Major revision | none | no | 6 | 15 | clear fit（附一处 caveat） |
| ling | Major revision | none | no | 2 | 5 | clear fit |
| qwen | Minor revision | none | no | 3 | 4 | clear fit |

- 四问要点：五家一致认为贡献是一份可复现的跨源测量审计，量化了断点、分母变化、两表差异、2025 年鉴差与 Eurostat 9 年偏离，明显强于把 1990 至 2025 降幅当作连续安全改善、把两表当成同一序列、把 2025 年数字当成确认值等最笨合理基准，贡献是实质性的而非数据质量清单。五家一致认为结论强度大体未超证据，无因果化表述，同时指出若干具体句子与数字需要修正。五家一致认为 BMJ Open 范围适配，Aims & Scope 明列 public health 与 epidemiology 与 research methods 与 secondary analyses of databases，编辑按技术可靠性审稿，属于 clear fit 或修复后 fit。
- 机检脚本 `gateB_v1_fact_checks_hu.py` 84 项检查 0 失败，结果 `gateB_v1_fact_checks_hu_result.json`，覆盖 v0.2/v0.3 哈希、五家 P0 与 P0_REMAINS、每一项数字与文本修正、图件注记更正与来源面板复算。

## 四、P0 裁决

- 五家均明确 P0 none 且 P0_REMAINS no，v0.2 无 P0 级硬缺陷，不存在 P0 分歧需要裁决。
- 需要逐条裁决的是各家 P1 与相互不一致处，共汇总 20 条 P1 意见，归并为 15 个裁决事项 A1 至 A15，另将各家 P2 汇总为 A16。所有成立事项已写入 v0.3，不成立或已披露事项逐条说明理由。

## 五、P1 逐条裁决与 v0.3 处理

| 编号 | 来源 | 意见 | 裁决 | 理由与 v0.3 处理 |
|---|---|---|---|---|
| A1 | DeepSeek P1-1、GLM P1-3、Ling P1-2 | 1994 至 2008 年率分母写成 LFS 无来源支持 | 成立 | 脚注 e 只说总体基于 LFS 员工数据、1993 年及以前按体力劳动者平均人数、2009 年起按 2021 年 1 月 1 日方法变化计算，未单独定义 1994 至 2008 年分母，年鉴脚注 a 又把 LFS 起算写成 2010。v0.3 的 Methods、Results、Discussion 规则 2 与 Limitations 改为逐字转述脚注 e 并注明该缺口，不再把 1994 至 2008 年称为 LFS |
| A2 | DeepSeek P1-2、GLM P2-12 | ege0043 总数是否含致死不明，2010 年「只等于非致死」措辞误导 | 成立 | 源表致死分块标题为 Of which: fatal accidents，ege0043 事故总数包含致死数，2010 年 ege0043 总数 19,989 与 Eurostat 非致死 19,989 相同而双方致死均为 96，冻结文件未解释。v0.3 Methods 明确口径，Results 改写 2010 年句，Table 5 表注补口径 |
| A3 | DeepSeek P1-3、Kimi P1-1、GLM P2-13 | NACE'08 842 排除「cannot explain」无证据 | 成立 | 冻结文本只写排除 NACE'08 842 组织，未给排除规模，ege0042 无行业分项，无法量化。v0.3 改为 published tables do not quantify that exclusion，并说明固定排除不能单独解释 15 至 233 的变动与 2023 年变号，但其贡献不能由冻结文件确定 |
| A4 | DeepSeek P1-4 与 P2-12、GLM P2-4 | 把 dash 当 0 与「no value was imputed」冲突，表 3 注未写 | 成立 | KSH 符号图例写明 dash 为非发生，ege0043 事故分块 0 个 dash，致死分块 107 个 dash，率分块 1 个 dash。v0.3 Methods 写明符号规则、107 个致死分块 dash 只用于致死闭合检查且事故分块无 dash，Table 3 注与 STROBE v2 第 12c 与 14b 项同步更新 |
| A5 | DeepSeek P1-5、GLM P2-2 | 中位数不能证明 19 个行业全部偏离，行业差基准未写 | 成立 | 阶段 2 结果 JSON 显示每年 19 个行业均有值，9 个不匹配年 min 与 max 全部为负，范围 -16.89% 至 -6.55% 与 -23.23% 至 -21.28%。v0.3 Methods 与 Results 写明基准是 Eurostat 非致死数，逐年列出 19 行业范围并新增 Additional file 2 表 S2.3 |
| A6 | Ling P1-1 | 2025 年差异未解释，建议写成「年鉴值取代 STADAT 暂行值」 | 部分成立，建议不采纳 | 稿件已在 Results 与 Limitations 披露 17 与 5 的差异及未解释，冻结文本无修订说明。年鉴 PDF 创建 12 August 2026、修改 4 September 2026，早于 STADAT 最后更新 10 November 2026，无依据称年鉴取代 STADAT。v0.3 补写年鉴 2025 值未标初步，保留未解释与两条并列，Limitations 第五条维持 |
| A7 | Kimi P1-2 | 摘要与结论的推导分母未在醒目处标舍入不确定 | 成立 | 率只给一位小数。v0.3 摘要改为 approximate denominator rise 与 from a one-decimal published rate，结论改为 approximately 84.25% 并注明 derived from the rounded published rate |
| A8 | Kimi P1-3、Qwen P1-3 | 本刊自引 5/18 占 27.8% 偏高 | 成立，降至 3 条 | 用户要求本刊自引不少于 3 条。保留与监测数据质量与报告行为最直接的 3 条（Rezaei Darzi 2024、Mudenha 2022、Cruz-Ausejo 2024），移除 2 条较次要的 Rezaei Darzi 2022 与 Sagaro 2021，重编号 1 至 16，自引 3/16 占 18.75%，仍满足不少于 3 条，5 条核验记录保留 |
| A9 | Kimi P1-4、Qwen P1-2、GLM P1-6 | Eurostat 9 年偏离未给机制假设，STROBE 20 项注过度声称 | 成立 | v0.3 新增 Possible explanations for the Eurostat gap 段，列出数据版本时点、NACE 842 覆盖范围、病例纳入与报告渠道、2020 年断点标志四条未检验假设并说明 11 件冻结汇总文件不能检验。STROBE v2 第 20 项同步改为 untested hypotheses |
| A10 | Qwen P1-1 | STROBE 用于汇总表审计需交代适配 | 成立，小改 | v0.3 Methods 增一句说明 STROBE 为个体研究设计，本稿按表单元适配，6b 项无参与者对应，其单元级对应见清单注 |
| A11 | GLM P1-1 | Figure 1C 注记 2013 年局部峰 76 与 2020 年低点 64 均错 | 成立 | 致死 2014 年 81 高于 2013 年 76，2011 至 2025 年最大为 2015 年 86，全期最小为 2023 年 62。已改绘图脚本注记为 86 与 62，重绘 Figure 1 的 PNG 与 TIF 并逐张目检，v0.3 图注与 figure_captions.md 同步，图件核验 363 项 0 失败 |
| A12 | GLM P1-2 | Discussion 的「8,001 to 24,055」错误 | 成立 | 8,001 不见于任何面板，ege0043 年度总数范围为 17,129（2012）至 23,886（2019），v0.3 更正并加入对账检查 |
| A13 | GLM P1-4 | 稳健性条数 23 与 13 个趋势说法不一致 | 成立，口径澄清 | robustness_panel 23 行等于 12 个趋势、1 个 2025 年鉴替换敏感性、10 个情景值，无缺失的第 13 个趋势。v0.3 Methods 与 Results 与 STROBE v2 第 12d 与 17 项统一为 12 加 1 加 10 等于 23 |
| A14 | GLM P1-5 | 13 条逐字官方表述未在稿中或附件重现 | 成立 | v0.3 新增 Additional file 1，列 13 条原文、英文对照、源文件与位置，Methods A4、Results、Introduction 与 Data availability 引用 |
| A15 | GLM Q3 | 2009 与 2025 断点写法、6.66 与 6.67 百分点、2022 三源致死数、2021 方法回溯与 ADAC 不回溯的张力、规则 6 过绝对 | 成立 | v0.3 改写 2025 断点句，6.66 改 6.67 并注明取整来源，补 2022 三源 68 与 75 与 70，补第四处官方表述冲突，规则 6 改为 should not be interpreted 并在段落中说明，2020 年断点标志在 Results 补限制解释一句，数据版本冻结快照写入 Methods |
| A16 | 各家 P2 汇总（首称、数据库数、参考格式、AI 声明、补充表等） | 首称无 To our knowledge，四数据库对五数据库，参考 4 只列一个 URL，YALÇIN 拼写，AI 声明未点名工具，缺全量年度与率对账补充 | 成立，按 P2 吸收 | v0.3 加 To our knowledge within the databases searched，four databases 改 five databases，参考 4 补 hsw_n2_02 与 hsw_n2_04 URL，改 Yalçın E.，AI 声明点名 DeepSeek Harness 与范围，补 Additional file 2 年度序列与率对账与行业差表与 Additional file 3 冻结源清单，STROBE 全部行号锚点按 v0.3 重建为 v2 |

### 不成立的提法（逐条记录）

- Ling P2-4 称 1991 年火灾断点未进摘要与讨论。摘要 Results 明写 Comparability breaks are marked in 1991 (fires)，讨论 What the audit adds 明写 together with a fires break before 1991，该提法不成立。
- Ling P2-5 称 Table 4 的 Yearbook fatal 是 fatal work accidents 的笔误。该列为表头标签，表题与表注已说明致死工作事故口径，不构成事实错误。
- Kimi P2-3 称图注中的相对路径图片链接不适合投稿系统。Markdown 图片链接是内部排版与渲染用，投稿 Word 稿按图件单独上传与正文嵌图处理，不构成学术或格式缺陷，留后续排版阶段处理。
- Qwen P1-3 与 Kimi P1-3 的自引密度已按 A8 降到 3 条，GLM 认为 5 条具主题相关性可辩护，裁定为降低而非保留 5 条。

## 六、v0.3 修订与复核

- 新建 `_src/round027_hungary/stage3/build_manuscript_v03_hu.py`，以 50 项单次定点替换从 v0.2 生成 `Manuscript_draft_v0.3.md`（59,694 字节，301 行，SHA-256 `7368670383c12bfef6e95f8119772aa033f2e6111d4c36d807b95e9248308406`，全文 9,540 词，摘要 297 词，5 表 3 图，16 条参考文献编号 1 至 16 按首现顺序全部被引，本刊自引 3 条占 18.75%），元数据 `build_v03_hu_meta.json`，v0.2 哈希构建前后未变。v0.3 覆盖 A1 至 A16 全部成立事项。
- 新建 `build_additional_files_hu.py` 产出三份补充文件：`Additional_file_1_official_statements_Hungary.md`（6,673 字节，SHA-256 `67286c277235bdee95d427dd2422e09189e48978c81a5f352249c08dfb20a208`，13 条原文与英文对照与源位置），`Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md`（6,167 字节，SHA-256 `544a30187733d0543339efe027b5b067576e4e1fc865ca9b494a24b491193dfb`，36 年年度序列与 16 年率对账与 15 年行业差表），`Additional_file_3_frozen_source_manifest_Hungary.md`（4,525 字节，SHA-256 `3f25ce202ed75a851a2a9a7a85ccd97130ad1257e65b37870678fdb92ee177ab`，11 件冻结源全量 SHA-256 与核验记录）。
- 重绘 Figure 1 的 PNG（782,000 字节，SHA-256 `1427b026924ba236fb67a3d4ce9ed79f1805a519fbdf16ffb4565dc308883d9a`）与 TIF（1,216,460 字节，SHA-256 `0778896094a6177e81981a677c6353b59137ffb7a83406d7a72ff4cfec1ee790`），图件来源 `figure_sources.json` 与图件核验 363 项 0 失败，三条图注与 v0.3 逐字一致。
- 新建 `build_strobe_v02_hu.py` 生成 `STROBE_checklist_en_v2_Hungary.md`（12,418 字节，SHA-256 `b0982089f9a227f33dec3fb3699d45085ef1a0df5349704b5ee4923ee82329a4`），34 个子项 33 Reported 与 1 Not applicable (6b)，适用覆盖 33/33 = 100%，全部 33/34 = 97.1%，行号锚点全部按 v0.3 重建并修正 12d 与 14b 与 17 与 20 注。
- 新建 `reconcile_stage3_v03_numbers_hu.py` 并运行，输出 `stage3_v03_numbers_reconciliation.json`，313 项显式检查 0 失败，覆盖表 1 至表 5 逐格、序列与分段、反推分母、行业闭合、年鉴、Eurostat、23 项稳健性、13 条方法学原文、图注新值、参考文献 16 条与首现顺序、3 条本刊自引、Additional files 1 至 3 与 STROBE v2 锚点范围。
- 三项文档门禁 `stage3_v03_doc_gates_hu.json` all_passed true：主稿 v0.3 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS_WITH_WARN（AI 率 43.9 low，无阻断，4 处 limitation_marker 结构警告与长句建议），STROBE v2 与三份补充文件 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate 为 PASS_WITH_WARN 或 PASS（AI 率 61.7、59.7、22.3、19.3，均 low）。主稿 AI 率 43.9 高于 40 目标，按计划在最终语言轮次压到 40 以下并复查。
- `gateB_v1_fact_checks_hu.py` 84 项 0 失败，覆盖 v0.3 全部关键修正与五家 P0 结论。
- `paper_quality_gate.py` 在本记录落盘后复跑，预期由 92/100 FAIL 转为 PASS 100/100，唯一剩余项为门 B 报告，本文件即该项证据。

## 七、未改动范围与下一步

- 未改 `Manuscript_draft_v0.1.md` 与 `Manuscript_draft_v0.2.md`、`STROBE_checklist_en_v1_Hungary.md`、`Numbers_traceability_stage3_v01.md`、`stage3_v01_numbers_reconciliation.json`、`创新性评估.md`、`目标刊推荐.md`、`stage3_input_manifest.json`、`bmjopen_selfcite_verification.json`、阶段 1 与阶段 2 全部冻结源与面板、`results_stage2.json`、其他候选目录与投稿包、公开仓库、投稿锁、投稿台账、看板、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。
- 下一步：以 v0.3 与 STROBE v2 为对象做门 B v2 复评，不少于两家不同厂商并含至少一家未参加 v1 的新厂商（ByteDance Seed-OSS-36B-Instruct 经 SiliconFlow，另加 DeepSeek deepseek-v4-pro 与 GLM-5.3 复核），确认 P0 清零与 A1 至 A16 修正到位，按复评意见出 v0.4 或定稿 v0.3，再重跑 paper_quality_gate、门 A 逐页、门 C、writing-gate 严格 PASS 与 AI 率不高于 40、公开仓库匿名回读与投稿包后提交。
