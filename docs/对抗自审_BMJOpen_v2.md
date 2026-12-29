# 对抗自审记录（Gate B v2）· 匈牙利 KSH 工作事故统计 1990–2025 测量审计

> 日期：2026-12-29 ｜ 候选：round-027 候选 1（匈牙利 KSH 工作事故统计 1990–2025 测量审计）｜ 目标刊：BMJ Open（Original research）｜ 起点稿：`Manuscript_draft_v0.3.md`（59,694 字节，SHA-256 `7368670383c12bfef6e95f8119772aa033f2e6111d4c36d807b95e9248308406`）与 `STROBE_checklist_en_v2_Hungary.md`（12,418 字节，SHA-256 `b0982089f9a227f33dec3fb3699d45085ef1a0df5349704b5ee4923ee82329a4`）及 Additional files 1 至 3 ｜ 结束状态：四家独立复评，P0_REMAINS 全部 no，Seed 判 Accept 且 P0 与 P1 均 none，DeepSeek 与 GLM 的两项 P1 已成立并在 v0.4 修订，GLM 的 1996 年单元格指认经复算不成立，待 v3 定向确认 P0 清零

## 一、门 B v2 设计

- 以 v0.3、STROBE v2 与 Additional files 1 至 3 为对象，未改文件。新建 `_src/round027_hungary/stage3/build_gateB_prompt_hu_v2.py`，生成四份独立复评 prompt，含 v1 五家结论与 v0.3 修订说明 A1 至 A16、BMJ Open 范围与硬项、完整 v0.3 正文、STROBE v2 与三份补充文件。四份 prompt 分别 101,744、102,212、101,320、100,883 字符，身份串断言 0 命中。
- 四家独立作答，均 `ok=true` 且 `finish_reason=stop`。原始回复、文本、prompt 与元数据存阶段 3 目录，汇总 `gateB_hu_v2_meta.json`。

| 键 | 厂商与角色 | 模型 | 耗时秒 | 文本字符 | 文本 SHA-256 前 16 位 | prompt SHA-256 前 16 位 |
|---|---|---|---:|---:|---|---|
| deepseek | DeepSeek，对抗复评 | deepseek-v4-pro | 263.0 | 9,037 | 1f5165f562ffeac5 | 197da6aec353acf2 |
| glm | 智谱，复核复评 | zai-org/GLM-5.3（SiliconFlow） | 909.9 | 13,127 | 32f4481268c4eaae | f729c378a9e4c273 |
| seed | 字节跳动，新增独立厂商 | ByteDance-Seed/Seed-OSS-36B-Instruct（SiliconFlow） | 67.7 | 4,916 | 4dbdeee0518e2984 | abc870e939283671 |
| ling | inclusionAI，快速独立复评 | inclusionAI/Ling-flash-2.0（SiliconFlow） | 44.1 | 7,311 | c1eacc3b31b79030 | 8afdc16346aaf349 |

## 二、四家独立结论汇总

| 厂商 | 总体建议 | P0 | P0_REMAINS | P1 条数 | P2 条数 | 四问要点 |
|---|---|---|---:|---:|---:|---|
| deepseek | Major revision | none | no | 2 | 5 | 贡献与基准成立，scope clear fit，行业层比较分子分母不一致与附件 2 缺稳健性表两项需修 |
| glm | Minor revision | none | no | 2 | 12 | 复算多数数字正确，指出附件 2 缺 23 项稳健性表与 1996 单元格问题，另 12 项文字与格式点 |
| seed | Accept | none | no | 0 | 3 | 贡献实质、结论未超证据、scope clear fit，仅 3 项澄清性 P2 |
| ling | Major revision | 自报 1 项措辞 P0 但 P0_REMAINS no | no | 3 | 3 | 认可贡献与范围，部分指认与 v0.3 原文不符 |

- 机检脚本 `gateB_v2_fact_checks_hu.py` 55 项检查 0 失败，结果 `gateB_v2_fact_checks_hu_result.json`，覆盖四家 P0 与 P0_REMAINS、1996 单元格复算、行业层比较换基、Table S2.4 的 23 行、v0.4 全部文字修正、349 项对账与三项文档门禁。

## 三、P0 裁决

- DeepSeek、GLM 与 Seed 均明确 P0 none 且 P0_REMAINS no。
- Ling 自报 1 项 P0，内容是摘要称分母为近似而 Results 呈现精确整数，口径前后不一。经查 Limitations 与 Table 2 注此前已说明反推分母为近似，v0.3 摘要与结论也有近似措辞，问题属于 Results 句与表注的表述一致性问题而非致命缺陷。v0.4 在 Results 句与 Table 2 注补写 approximate 与来自一位小数率与取整计数的说明。该项不作为 P0，按措辞 P2 处理。
- 四家均 P0_REMAINS no，v0.3 经 v1 修订后已无 P0 级缺陷。

## 四、P1 逐条裁决与 v0.4 处理

| 编号 | 来源 | 意见 | 裁决 | 理由与处理 |
|---|---|---|---|---|
| B1 | DeepSeek P1-1 | 行业层比较把含致死的 ege0043 计数对 Eurostat 非致死数，不同口径 | 成立，已改 | 阶段 2 的 `industry_median_pct_diff_by_year` 确为对 hsw_n2_01 非致死数计算，与 v0.3 明确 ege0043 总数含致死的定义不一致。新建 `industry_total_comparator_hu.py`，以 Eurostat 总口径 hsw_n2_01 非致死加 hsw_n2_02 致死为主比较对象，先验证 hsw_n2_04 TOTAL 等于 hsw_n2_01 加 hsw_n2_02、且 hsw_n2_02 等于 hsw_n2_04 FAT 在 2008 至 2024 年全部行业 0 失配，得 19 项检查 0 失败，结果 `industry_total_comparator_result.json`（SHA-256 `f7f9f8fc722e32a5adc50fbf2c84c2de51e5e5b52338a073fedc658f2e1d5309`）。9 个不匹配年 19 个行业全部为负，中位数 2012 年 -16.65%、2013 年 -9.07%、2016 年 -16.66%、2017 年 -9.05%、2020 年 -16.67%、2021 年 -9.06%、2022 年 -16.61%、2023 年 -16.63%、2024 年 -23.03%，范围列逐年更新，5 个完全一致年 19 个行业全为 0 且中位 0.00%，2010 年 19 个中 14 个为负且中位 -0.23% 与范围 -2.44% 至 0.00%。v0.4 的 Methods A5、Results、Discussion、Additional file 2 表 S2.3 与 STROBE v3 全部换基并改写 |
| B2 | DeepSeek P1-2、GLM P1-2 | 稿中称 23 项稳健性与敏感性条目指向 Additional file 2，但附件 2 没有这 23 项的表，无法核验 | 成立，已改 | Additional file 2 新增表 S2.4，逐行列出 23 项：12 个趋势情景、1 个 2025 年鉴替换敏感性、10 个报告值，含情景名、类型、年份、年数、斜率、R² 与注记或数值，并与阶段 2 `robustness_panel.csv` 行名一一对应。Methods A6、Results 与 STROBE v3 第 12d 与 17 项同步指向表 S2.4 |
| B3 | GLM P1-1 | 称 Additional file 2 表 S2.1 的 1996 年反推分母为 2,971,115，少 1,000，与公式矛盾 | 不成立 | 源面板与附件 2 该行实际为 2,972,115，按 30,910 除以 10.4 乘 1,000 得 2,972,115.38，取整 2,972,115，与公式一致，GLM 把 2,972,115 误读为 2,971,115。不改数据，已在 v2 机检与记录中留痕，附件 2 该行在 v0.4 生成后仍为 2,972,115 |
| B4 | Ling 自报 P0 | Results 反推分母以精确整数呈现，与摘要的近似表述不一致 | 部分成立，按措辞 P2 处理 | v0.4 在 Results 1993 至 1994 句写 derived from the one-decimal published rate and rounded counts, rose approximately，在 Table 2 注写 implied denominator is approximate，Discussion 与 Conclusions 同步补近似措辞 |
| B5 | Ling P1 三项 | 称 Eurostat 假设段漏写数据版本时点、Table 3 注未说明 dash 为非发生、自引 3/16 仍超阈值并建议删除已在 v0.3 删除的 Sagaro 2021、称四段读法缺具体例子 | 不成立，不采纳 | 逐条核对：v0.3 的 Possible explanations 段首条即写 Eurostat 更新于 2026 年 9 月与 10 月、STADAT 更新于 11 月 10 日的数据版本假设，Table 3 注明写 dashes are non-occurrence symbols per the KSH legend (107 cells)，v0.3 参考文献已无 Sagaro 2021，3 条自引是用户要求的不少于 3 条下限且全部正文实质引用。Four worked consequences 已含 1993 至 1994、1994 至 2025、2010 至 2019、2019 至 2024 等具体数字。机检逐项留痕 |
| B6 | GLM P2-3 至 P2-14、DeepSeek P2-1 至 P2-5、Seed P2-1 至 P2-3 | 制造业主段落写 fell 实为 rise，2010 与非致死相等的措辞，2009 断点称分母而脚注为 calculation，方法学页归因 2010 未见于 M08，附件 1 语言说明与表格不符，Table 3 注与 2025 单元格不符，匹配年中位区间写法不精，STROBE 12c 与 14b 锚点与缺 '..' 说明，Yalcin 拼写，附件 3 图件核验 361 对 363，固定排除逻辑，LFS 起始年表述，fatal 源未写 hsw_n2_02，公开仓库未上线，附件 2 覆盖不够等 | 成立者已吸收，仓库项留后续 | v0.4 共 23 处定点修改：制造业主段落改 rose 与 then fell，摘要与结论改 in 2010 the ege0043 total equalled the Eurostat non-fatal count only，2009 句改 rate calculation (footnote e)，方法学页与 ADAC 归因分开写，附件 1 头部说明 M05 与 M06 为英文版、M12 与 M13 为年鉴英文脚注，Table 3 注改 (0 in 2025)，匹配年改 0.00% 并写 2010 年 14 个负与中位 -0.23%，Methods 补 '..' 与 fire 1990 至 1993 缺失说明并重锚 STROBE v3 12c 与 14b，正文改 Yalçın，附件 3 图件核验改 363 项并加行业总口径比较 19 项，固定排除改 even if the size of an excluded group varies over time, an exclusion cannot produce the negative 2023 difference，Methods 改 2010 为 2021 方法变化适用年，A5 写明 hsw_n2_02 与 hsw_n2_04 FAT 一致。公开仓库链接留待仓库建设后回填，属后续步骤 |
| B7 | Seed P2-1 至 P2-3 | 2025 年鉴是否初步已写、Figure 1C 注记可加 2019 年 83 对比、率换算不重取整已写 | 部分已覆盖，不另改 | Seed 的三项均已在 v0.3 有对应文字，图件注记与不重取整说明均在，未再增改。Seed 结论为 Accept 且无 P1 |

## 五、v0.4 修订与复核

- 新建 `_src/round027_hungary/stage3/build_manuscript_v04_hu.py`，以 23 项单次定点替换从 v0.3 生成 `Manuscript_draft_v0.4.md`（60,777 字节，301 行，SHA-256 `8eeac8bed42c1b453a28dc594b0534e01ab3fb20b7b454fbef06e314347a445f`，全文 9,700 词，摘要 299 词，5 表 3 图，16 条参考文献按首现顺序全部被引，本刊自引 3 条占 18.75%），元数据 `build_v04_hu_meta.json`，v0.3 哈希构建前后未变。
- 新建 `industry_total_comparator_hu.py` 产出 `industry_total_comparator_result.json`（19 项检查 0 失败，含 2010 至 2024 年逐年 19 行业值）。
- 重建 Additional files 1 至 3：附件 1 `Additional_file_1_official_statements_Hungary.md`（6,921 字节，SHA-256 `52341b4878c3b82738b293e703ddadf40499d0198a94280f5a52628b864a37cb`，含语言说明更正与四源矛盾注），附件 2 `Additional_file_2_annual_series_and_rate_reconciliation_Hungary.md`（9,828 字节，SHA-256 `2fed0001bc622fa2d794cbd6387e99bec271da17545677d489ea9b10e7ff0b31`，表 S2.3 换 Eurostat 总口径并新增表 S2.4 的 23 项稳健性清单），附件 3 `Additional_file_3_frozen_source_manifest_Hungary.md`（4,839 字节，SHA-256 `40f4806efbbec663912064b6e207d0573a2e3adcaa3df0f948167f1daea5b2f3`，图件核验 363 项与行业总口径比较 19 项）。
- 新建 `build_strobe_v03_hu.py` 生成 `STROBE_checklist_en_v3_Hungary.md`（12,531 字节，SHA-256 `26523679bb7634f47ce050a2dd0f8dfb68f1372601afe9254574a40b355a789d`），34 个子项 33 Reported 与 1 Not applicable (6b)，摘要 299 词，行号锚点按 v0.4 校验，12a 与 12b 与 12c 与 14b 与 17 注同步总口径与 '..' 说明。
- 新建 `reconcile_stage3_v04_numbers_hu.py` 并运行，输出 `stage3_v04_numbers_reconciliation.json`，349 项显式检查 0 失败，覆盖表 1 至表 5、分段与反推分母、行业闭合、年鉴、Eurostat、新行业总口径中位与范围、23 项稳健性、13 条方法学原文、附件 1 至 3、STROBE v3 锚点范围与 v0.4 全部文字修正。
- 三项文档门禁 `stage3_v04_doc_gates_hu.json` all_passed true：主稿 v0.4 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate PASS_WITH_WARN（AI 率 46.0 low，无阻断），STROBE v3 与三份补充文件 writing_check 通过、gate_text FAIL 0 与 WARN 0、writing-gate 为 PASS_WITH_WARN 或 PASS（AI 率 61.7、59.9、56.2、19.1，均 low）。主稿 AI 率 46.0 仍高于 40 目标，留最终语言轮次压到 40 以下并复查。
- `gateB_v2_fact_checks_hu.py` 55 项 0 失败，覆盖 B1 至 B7 全部关键点与 349 项对账与三项门禁结论。
- `paper_quality_gate.py` 在本记录与 v1 记录落盘后为 PASS 100/100。

## 六、未改动范围与下一步

- 未改 `Manuscript_draft_v0.1.md` 至 `v0.3`、`STROBE_checklist_en_v1_Hungary.md` 与 `v2`、阶段 1 与阶段 2 全部冻结源与面板、`results_stage2.json`、其他候选目录与投稿包、公开仓库、投稿锁、投稿台账、看板、PENDING.md、期刊登记表与退稿处理车道文件，未投稿，未上锁，未推飞书。
- 下一步：以 v0.4 与 STROBE v3 为对象做门 B v3 定向确认，DeepSeek deepseek-v4-pro、GLM-5.3 与新增厂商 ByteDance Seed-OSS-36B-Instruct 三家独立确认 P0 清零与 B1 与 B2 修正到位，若仍有 P1 则按意见出 v0.5，否则以 v0.4 为定稿进入门 A 逐页、门 C、writing-gate 严格 PASS 与 AI 率不高于 40、公开仓库与投稿包阶段。
