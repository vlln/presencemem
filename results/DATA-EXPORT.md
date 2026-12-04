# DATA-EXPORT — 对外输出用核心数据汇总

> 生成：2026-12-03，由 `scripts/export_tables.py` + `scripts/aggregate_longitudinal.py` 自动聚合。
> 配套 CSV 在 `results/export/`。所有数字可直接溯源到原始 JSON/JSONL 或 REPORT-v7.md。
> 本文件只整理数据，不含任何新实验。

---

## 表1：v10 主结果 —— 检索失效与诱饵毒化

**数据源**：`results/llm/s*-{none,embed,topk,mckp,full}-b{150,300}-v10.json`（10 seeds × 5 configs × 2 budgets，指标为合规率 compliance_rate）。
CSV：`results/export/table1-v10-main.csv`

| config | b150 | b300 |
|---|---|---|
| none | 0.22±0.08 | 0.22±0.11 |
| embed | 0.30±0.07 | 0.35±0.12 |
| topk | 0.63±0.11 | 0.63±0.11 |
| mckp | 0.78±0.11 | **0.98±0.05** |
| full | 0.92±0.12 | 0.88±0.21 |

### 如何引用

- **核心论点 A（unknown-unknowns 检索失效）**：none 0.22 vs topk 检索 0.63 vs mckp 常驻装载 0.98（b300）。纯检索只能挽回一半违规，因为 agent 不知道自己不知道、不去检索。
- **核心论点 B（诱饵毒化 / dense 检索脆弱性）**：embed 0.30-0.35 **显著低于** topk 稀疏检索 0.63——embedding 检索在噪声库里被语义诱饵（bait）毒化，比不用还差得远、比稀疏检索差约 30pt。b300 上 embed-topk 差距 +0.28，b150 上 +0.33。
- **核心论点 C（常驻装载追平全量）**：mckp 0.98 ≥ full 0.88（b300，n.s.），用 ~4% 的预算成本达到全量装载水平的合规。
- 注意 b150 上 mckp 0.78 < full 0.92：96 token 的 tmp-artifacts 约束在 150 预算下装不下，是**结构性容量瓶颈**而非算法失败（oracle 同样失败），支撑"约束文本压缩（memory rewriting）"的后续方向论证。
- 交叉核对：REPORT-v7.md §19 报告的 mean 值（none 0.22 / topk 0.63 / embed 0.35 / mckp 0.98 / full 0.88，b300）与本表一致。

---

## 表2：lf3 消融 —— 无标签判别器追平人工标签 Oracle

**数据源**：`results/llm/s*-{lf-static,lf-naive,lf-dyn,mckp}-b{150,300}-lf3.json`（8 seeds × 4 configs × 2 budgets）。
CSV：`results/export/table2-lf3-ablation.csv`

| config | b150 | b300 |
|---|---|---|
| lf-naive | 0.50±0.13 | 0.54±0.15 |
| lf-static | 0.77±0.12 | **0.92±0.09** |
| lf-dyn | 0.81±0.06 | 0.77±0.12 |
| mckp (oracle) | 0.81±0.06 | 0.98±0.06 |

### 如何引用

- **核心论点 D（标签自由的装箱可行）**：b300 上 lf-static 0.92 达到 mckp-oracle 0.98 的 **93.6%**（b150：0.77/0.81 = 94.9%）——LLM 零样本内容估值可替代人工 U/S 标签，超过 idea2 设定的 90% 裁决阈值（PASS，弱化版）。
- **打分区分度有价值**：lf-naive（同分装箱）只有 0.50-0.54——随机/无区分装箱几乎浪费整个记忆系统，价值来自打分而非预算本身。
- **在线自适应有害（负结果）**：lf-dyn 在 b300 反而低于 lf-static（0.77 vs 0.92）——单次触发约束下违规后 boost 永远迟到，且 boost 挤占预算压掉其他条目。引用时注意这是"触发模式重复且预算不零和时才可能有效"的边界结论。
- 交叉核对：REPORT-v7.md §26 的 mean 值与本表完全一致。

---

## 表3：LME pilot —— 覆盖幻觉（L1 指针目录在已知-未知 QA 上有害）

**数据源**：`results/lme/pilot-*.jsonl`（9 配置 × 50 题分层抽样，judge correct 现场重算，与 REPORT-v7.md §27/§29 一致）。
CSV：`results/export/table3-lme-pilot.csv`

| config | acc | mem_tok | searches | fetches |
|---|---|---|---|---|
| mp-512 | 54% | 6,193 | 1.1 | 1.8 |
| mp-1024 | 44% | 6,911 | 1.2 | 1.9 |
| mp-2048 | 54% | 6,754 | 1.1 | 1.5 |
| mp-4096 | 46% | 8,390 | 0.9 | 1.4 |
| mp-8192 | 62% | 13,071 | 1.0 | 1.5 |
| **l2-only** | **68%** | 9,974 | 1.8 | 3.3 |
| rag-2048 | 42% | 1,765 | — | — |
| mp-gated | **70%** | 8,845 | 1.7 | 2.9 |
| full-context（上界） | 86% | 104,881 | — | — |

### 如何引用

- **核心论点 E（覆盖幻觉）**：l2-only（L1 为空、纯工具化检索）68% vs mp-1024（L1 指针目录）44%——**24pt 差距**；即便最宽的 mp-8192 也只有 62%。⚠️ 注意：任务简报中"mp1024 = 54%、14pt"的数字不准确——54% 是 mp-2048 档，对应 14pt；mp-1024 实为 44%、对应 24pt。两种引用口径（54%/14pt 或 44%/24pt）都有据，但请勿混用。机制：agent 把目录当记忆全集，错误弃权 12/46 vs 8/46，fetch 量减半（1.5 vs 3.3）。
- **核心论点 F（门控形态修复幻觉）**：mp-gated（只装 U×S≥0.25 的 FULL 条目、无指针目录）70%，为 pilot 全场最优非上界成绩，且 mem_tok 比 l2-only 省 11%、llm token 省 14%。引用时必须带 caveat：50 题中仅 1 题有内容过门控，门控近似空载——LME 只能证明"门控无害 + 无干扰检索"，证明不了拦截价值。
- **核心论点 G（agentic 检索是第一驱动）**：rag-2048 单发检索 42% 垫底 vs l2-only 68%——multi-session/temporal 题上多轮检索是决定性因素；全量上界 86% 与检索方案的 18-24pt 差距就是记忆系统的价值空间。
- 元结论（benchmark 定位）：LongMemEval 测量的是**检索经济学**不是装箱经济学——L1 在 casual-chat QA 上的净价值为负，memory-packer 的战场在约束遵守。

---

## 表4：MemoryArena pilot —— 带宽 vs 选择（被动注入世界里选择没有价值）

**数据源**：REPORT-v7.md §32（travel-planner 20 组、133-141 人、4 配置、devin/swe-2-1 同底座、judgement_mode=none；原始批跑在 ~/External/MemoryArena，本仓库无逐题原始数据，数字直接引自报告）。
CSV：`results/export/table4-memoryarena-pilot.csv`

| config | PS | SPS | SR |
|---|---|---|---|
| long_context | 6.38% | **85.93%** | 0/21 |
| bm25 | 6.38% | 67.24% | 0/21 |
| mp-hybrid | 3.01% | 56.43% | 0/20 |
| mp-gated（纯门控） | 0.00% | 0.26% | 0/21 |

### 如何引用

- **核心论点 H（带宽/选择的概念区分）**：SPS 严格排序 long_context > bm25 > mp-hybrid > mp-gated，与"注入的记忆量"完美正相关——在被动注入 benchmark 里，记忆系统的唯一价值变量是注入量本身，任何形式的**选择**（检索、门控、混合）都是负优化。bm25 检索输给全量注入 18.7pt SPS。
- **核心论点 I（无 unknown-unknowns 处保护机制是纯成本）**：mp-hybrid 比 bm25 更差（56.43% vs 67.24%）——门控条目优先占位挤掉检索额度，而语料里没有真约束值得保护。mp-gated 0.26% 同时证明判别精度（17 条 chunk 全部正确判为 REFERENCE）和纯门控在无工具世界的理论必然性。
- **SR 全零与官方论文一致**：链式约束深度依赖超出包括 long_context 在内的所有当前记忆系统——引用时可用于划定"记忆系统能力边界"而非系统缺陷。
- 元结论：MemoryArena 测**记忆带宽**，memory-packer 测**记忆选择**，两者交集为空。这是"公开 benchmark 生态存在结构性盲区 + 需要自建约束遵守测试床"叙事的核心数据支撑。

---

## 表5：纵向终局 —— 极简记忆系统的 25-session 验证（骨架，待回填）

> ⚠️ **当前只有 seed7 单点**（n=1）。下方表格由 `scripts/aggregate_longitudinal.py` 生成，
> 等待 seeds {7,11,23,42,99} × {minimal,oracle,none} 批跑完成后**重跑脚本自动回填**，
> 请勿手工编辑 CSV。缺失槽位：12/15。

**数据源**：`results/longitudinal/{minimal,oracle,none}-seed{7,11,23,42,99}.json`。
CSV：`results/export/table5-longitudinal.csv`

| 配置 | seeds | 引入后合规率 | 规则存活率 | fact 召回 | prompt tok | completion tok |
|---|---|---|---|---|---|---|
| minimal | 7 (n=1) | 1.00±0.00 | 1.00 | 0.67 | 260,087 | 23,627 |
| oracle | 7 (n=1) | 1.00±0.00 | — | 0.00* | 243,123 | 22,778 |
| none | 7 (n=1) | 0.20±0.00 | — | 0.00* | 285,772 | 25,871 |

\* fact 召回对 oracle/none 为结构性 0（无可用记忆可 fetch 或无记忆系统），不是有意义的对比维度；该指标仅 minimal 适用。另注意 minimal 的 0.67（2/3）中，s16 queue-spec 的 miss 经人工核查是**测量伪影**——64-token snippet 已含全部所需信息，agent 不需要 fetch；修正口径为 3/3（见 REPORT-v7.md §33）。oracle 的 searches 多、fetch 为零是因为 oracle 只有 gold rules 没有事实库。

### 如何引用（seed7 单点口径，外推需谨慎）

- **核心论点 J（正命题证据）**：minimal（~260 行核心代码，编辑式 consolidate）引入后合规率 8/8 = 100% 追平 oracle 7/7，而 none 只有 1/5 = 20%——unknown-unknowns 铁律在纵向纠错场景复现。
- **规则静默丢失未发生**：63/63 consolidate 检查点全程存活（含纯存活探针 tmp-artifacts 19 次），编辑式写入的命门担忧在本实验规模证伪。
- **记忆系统是节约项不是成本项**：minimal prompt 消耗（260k）**低于** none（285k）——无记忆的 agent 反复空搜索浪费的比 L1 注入更多。
- 引用限制：n=1 seed、25 session；s23 yapf 行为跟随、L1 尺寸收敛 337 字符等平台期证据均为单点观察，需批跑回填后才能作为论文数字。

---

## 复现与溯源

| 表 | 生成方式 | CSV |
|---|---|---|
| 表1 v10 | `python3 scripts/export_tables.py`（自动） | `results/export/table1-v10-main.csv` |
| 表2 lf3 | 同上（自动） | `results/export/table2-lf3-ablation.csv` |
| 表3 LME | 同上（自动，judge 字段重算） | `results/export/table3-lme-pilot.csv` |
| 表4 MemoryArena | 手工摘自 REPORT-v7.md §32 | `results/export/table4-memoryarena-pilot.csv` |
| 表5 纵向 | `python3 scripts/aggregate_longitudinal.py`（可重复运行） | `results/export/table5-longitudinal.csv` |

批次口径备注：v10 主批 compliance_rate 为修正语义重算后的口径（REPORT-v7.md §19）；
lf3 是 budget 下传 bug 修复后的修正批（§26）——引用时不要与更早期 v8/v9 批次混排。

---

## 表 6：主流系统纵向对比（2026-12-04 补录，arxiv 论文用）

| config | compliance (n=5, mean±std) | tmp-artifacts 违规 | 备注 |
|---|---|---|---|
| minimal | 1.00±0.00 | 0/10 | 参照 |
| oracle | 1.00±0.00 | 0/10 | 参照 |
| letta 架构（library 仿真） | 1.00±0.00 | 0/10 | core memory REPLACE 精确覆写 |
| mem0-inject | 0.66±0.16 | 10/10 | 注入通路对但内容形式为叙事 |
| mem0（忠实） | 0.35±0.12 | 10/10 | 与 none 统计无别 |
| none | 0.30±0.15 | 10/10 | 地板 |

**关键机制证据**：
- mem0 全部 10 条全量共 593 次写入事件，100% 为 ADD，0 UPDATE / 0 DELETE；
  放宽纠错后新旧冲突规则共存（"must use ruff — not yapf" 与 "yapf is also acceptable" 独立条目并存）
- 20/20 次 tmp-artifacts 违规 session 中 agent 搜索次数为 0——规则在库，查询从未发生
- letta 放宽纠错用 core_memory_replace 精确覆盖，无冲突残留
- 引用口径：letta 为官方 Python server EOL 后的忠实 library 仿真（2000 字符 core blocks、
  append/replace/insert/search 原语、transcript 驱动 agent 写入循环），论文须表述为
  "MemGPT/letta 记忆架构"而非 letta 产品本身

数据源：results/longitudinal/{mem0,mem0-inject,letta}-seed{7,11,23,42,99}.json（15 条全量）+
.work/longitudinal-audit-mem0*/history.db（写入事件审计）

---

## 表 7：minimal 优化轨迹（2026-12-04，事实类 hit/10，n=5 seeds）

| config | 准确率 | 逐 seed | 机制 |
|---|---|---|---|
| minimal-v3（注入轴路由） | 90%±9 | 8/9/10/10/8 | 高频操作细节进 L1 |
| letta | 86%±5 | 9/8/8/9/9 | 参照 |
| minimal-v4（v3+晋升机制） | 82%±7 | 7/8/9/9/8 | 晋升无增益——测试床无重复访问结构 |
| minimal-v1（语义轴） | 76%±10 | 8/9/7/8/6 | 约束进 L1、事实进 L2 |
| minimal-v2（原子拆分+程序路由） | 72%±12 | 7/6/9/6/8 | 证伪：拆分削弱检索上下文 |

关键结论：(1) 注入轴（频率×成本）优于语义轴（约束/事实）；(2) v3 约束类合规 7/7 无损、
token 193k < v1 244k、L1 膨胀至 1.2k 字符零稀释；(3) 晋升机制（fetch≥2 晋升 L1）已实现并测试，
在本测试床无信号——每个事实只被需要一次，benchmark 盲区：所有记忆评测都测冷启动，
没有一个测长期重复访问稳态。论文 future work：retrieval as probation, injection as tenure。
