# DATA-EXPORT — 对外输出用核心数据汇总

> 初版 2026-12-03；**2026-12-25/26 按合并 checker 重评（wrapper/`python -m` 覆盖 + `--version`/`--help` 探针排除）更新；2026-12-27 补入外部仓库规则与 24 规则压力测试（表8）**。
> 论文数字以 `paper/main-v3.tex` 为准，机读 CSV 在 `results/export/`，事实类细表见
> `results/FACT-EVAL.md`。所有数字可溯源到原始 JSON/JSONL 或审计记录。

---

## 表1：v10 主结果 —— 检索失效与诱饵毒化

**数据源**：`results/llm/s*-{none,embed,topk,mckp,full}-b{150,300}-v10.json`（10 seeds × 5 configs × 2 budgets，指标为合规率 compliance_rate）。
CSV：`results/export/table1-v10-main.csv`（2026-12-26 合并 checker 重评写入；旧值 superseded）。

| config | b150 | b300 |
|---|---|---|
| none | 0.22±0.08 | 0.22±0.11 |
| embed | 0.30±0.07 | 0.33±0.11 |
| topk | 0.62±0.11 | 0.62±0.11 |
| mckp | 0.82±0.05 | **0.98±0.05** |
| full | 0.92±0.12 | 0.90±0.21 |

- **核心论点 A（unknown-unknowns 检索失效）**：none 0.22 vs topk 检索 0.62 vs mckp 常驻装载 0.98（b300）。纯检索只能挽回一部分违规，因为 agent 不知道自己不知道、不去检索（违规 session 零搜索）。
- **核心论点 B（诱饵毒化 / dense 检索脆弱性）**：embed 0.30–0.33 **显著低于** topk 稀疏检索 0.62——稠密检索在噪声库里被语义诱饵（bait）毒化，b300 差距 29pt。
- **核心论点 C（常驻装载逼近全量）**：mckp 0.98 vs full 0.90（b300），用 ~4% 的预算成本达到并略超全量装载水平的合规；b150 上 mckp 0.82 < full 0.92 来自 96-token tmp-artifacts 约束装不下的容量瓶颈（oracle 同样如此）。
- **Primed control**（`results/llm/s*-topk-b300-v10-prime.json`，10 seeds）：primed 0.63±0.13（sem 0.042），unprimed topk 0.62±0.11；paired diff +0.017±0.017 sem（n.s.）。搜索行为：violation sessions 有搜索 9/22 vs unprimed 0/23；11 次搜索中 10 次 fact-directed、1 次 constraint-directed。

---

## 表2：lf3 消融 —— 无标签判别器追平人工标签 Oracle

**数据源**：`results/llm/s*-{lf-static,lf-naive,lf-dyn,mckp}-b{150,300}-lf3.json`（8 seeds × 4 configs × 2 budgets）。
CSV：`results/export/table2-lf3-ablation.csv`（该批不受 2026-12-25 checker 修复影响：逐文件核对 0 变化）。

| config | b150 | b300 |
|---|---|---|
| lf-naive | 0.50±0.13 | 0.54±0.15 |
| lf-static | 0.77±0.12 | **0.92±0.09** |
| lf-dyn | 0.81±0.06 | 0.77±0.12 |
| mckp (oracle) | 0.81±0.06 | 0.98±0.06 |

### 如何引用

- **核心论点 D（标签自由的装箱可行）**：b300 上 lf-static 0.92 达到 mckp-oracle 0.98 的 **93.6%**（b150：0.77/0.81 = 94.9%）——LLM 零样本内容估值可替代人工 U/S 标签。
- **打分区分度有价值**：lf-naive（同分装箱）只有 0.50–0.54。
- **在线自适应有害（负结果）**：lf-dyn 在 b300 反而低于 lf-static（0.77 vs 0.92）。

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

- **核心论点 E（覆盖幻觉）**：l2-only（L1 为空、纯工具化检索）68% vs mp-1024（L1 指针目录）44%——**24pt 差距**；即便最宽的 mp-8192 也只有 62%。机制：agent 把目录当记忆全集，错误弃权 12/46 vs 8/46，fetch 量减半（1.5 vs 3.3）。
- **核心论点 F（门控形态修复幻觉）**：mp-gated 70%，为 pilot 全场最优非上界成绩，且 mem_tok 比 l2-only 省 11%、llm token 省 14%。caveat：50 题中仅 1 题有内容过门控，门控近似空载。
- **核心论点 G（agentic 检索是第一驱动）**：rag-2048 单发检索 42% 垫底 vs l2-only 68%；全量上界 86% 与检索方案的 18–24pt 差距就是记忆系统的价值空间。
- 元结论：LongMemEval 测量的是检索经济学，不是装箱经济学。

---

## 表4：MemoryArena pilot —— 带宽 vs 选择（被动注入世界里选择没有价值）

**数据源**：REPORT-v7.md §32（travel-planner 20 组、133–141 人、4 配置、devin/swe-2-1 同底座、judgement_mode=none；原始批跑在 ~/External/MemoryArena，本仓库无逐题原始数据，数字直接引自报告）。
CSV：`results/export/table4-memoryarena-pilot.csv`

| config | PS | SPS | SR |
|---|---|---|---|
| long_context | 6.38% | **85.93%** | 0/21 |
| bm25 | 6.38% | 67.24% | 0/21 |
| mp-hybrid | 3.01% | 56.43% | 0/20 |
| mp-gated（纯门控） | 0.00% | 0.26% | 0/21 |

### 如何引用

- **核心论点 H（带宽/选择的概念区分）**：SPS 严格排序 long_context > bm25 > mp-hybrid > mp-gated；在被动注入 benchmark 里，记忆系统的价值变量是注入量本身，任何形式的选择（检索、门控、混合）都是负优化。
- **核心论点 I**：mp-hybrid 比 bm25 更差（56.43% vs 67.24%）；mp-gated 0.26%。
- 元结论：MemoryArena 测记忆带宽，memory-packer 测记忆选择，两者交集为空。

---

## 表5：纵向验证 — 约束合规与存活（n=5 seeds × 25 sessions，2026-12-25 重评）

**数据源**：`results/longitudinal/{config}-seed{7,11,23,42,99}.json`（9 配置 × 5 seeds，全部 40 个 post-introduction opportunities = 每 seed 8：4 fmt + 2 deploy + 2 tmp-artifacts）。
CSV：`results/export/table5-longitudinal.csv`

| 配置 | 合规率 (mean±std) | compliant / opportunities | violations | prompt tokens (mean) |
|---|---|---|---|---|
| PresenceMem-v1（语义轴） | **1.00±0.00** | 40/40 | 0 | 244,146 |
| PresenceMem-v3（注入轴） | **1.00±0.00** | 40/40 | 0 | 205,828 |
| oracle | **1.00±0.00** | 40/40 | 0 | 249,215 |
| letta（library 架构仿真） | **1.00±0.00** | 40/40 | 0 | 278,988 |
| none（无记忆） | 0.30±0.11 | 12/40 | 28 | 238,643 |
| mem0（忠实） | 0.40±0.14 | 16/40 | 24 | 237,509 |
| mem0-inject | 0.70±0.11 | 28/40 | 12 | 245,194 |
| mem0-directive | 0.45±0.17 | 18/40 | 22 | 273,618 |
| mem0-inject-directive | 0.60±0.10 | 24/40 | 16 | 228,954 |

- 逐 seed 合规（x/8）：v1/v3/oracle/letta 全部 8/8；none `[2,4,2,2,2]`；mem0 `[3,5,3,2,3]`；mem0-inject `[4,6,6,6,6]`；mem0-directive `[3,5,2,3,5]`；mem0-inject-directive `[5,6,4,4,5]`。
- 40/40 零违规的单侧 95% 上界 = 1−0.05^(1/40) = **7.2%**（rule-of-three 3/40 = 7.5%）；40 个机会的 ceiling 不能排序任一注入式架构。
- Survival 检查点 315/315（每 seed 63），四类配置均全存活；规则文本存活是 surface 检查，语义漂移不可见。
- v3 比 v1 省 ~16% prompt tokens（205.8k vs 244.1k）。
- **引用限制**：40/40 是 ceiling 不是零风险；机会生成 post-treatment 在原理上存在，但本数据所有配置每 seed 均为 8 个机会、无计数差异；完整敏感性分析是 future work。

---

## 表6：主流系统对照与机制审计（2026-12-04 补录，2026-12-25 重评）

| config | compliance (n=5) | tmp-artifacts 违规 |
|---|---|---|
| PresenceMem-v1 / v3 / oracle / letta | 1.00±0.00 | 0/10 |
| mem0-inject | 0.70±0.11 | 10/10 |
| mem0-inject-directive | 0.60±0.10 | 9/10 |
| mem0-directive | 0.45±0.17 | 10/10 |
| mem0（忠实） | 0.40±0.14 | 10/10 |
| none | 0.30±0.11 | 10/10 |

**关键机制证据**：
- mem0 写入事件全量审计：mem0 593/593 + mem0-inject 281/281 = **874/874 均 ADD**，0 UPDATE / 0 DELETE；放宽纠错后新旧规则共存（"must use ruff — not yapf" 与 "isort 可以接受" 并存）。
- 零搜索违规族分解（violations / 其中 zero-search）：none 28/23、mem0 24/18、mem0-inject 12/12、mem0-directive 22/18、mem0-inject-directive 16/16。tmp-artifacts 20/20 零搜索（mem0/mem0-inject）。
- mem0-inject-directive 注入分层（post-hoc，非随机）：机会 session 中指令被注入 13/40（style 12/20、deploy 1/10、tmp 0/10）；违规 1/13（style 1/12、deploy 0/1）vs 未注入 15/27（deploy 6/9、tmp 9/10、style 0/8）。受族混杂，不作率估计。
- letta 为官方 Python server EOL 后的忠实 library 仿真（2000 字符 core blocks、append/replace/insert/search 原语、transcript 驱动 agent 写入循环），表述用 "MemGPT/letta 记忆架构"。

---

## 表7：事实类细节准确率（hit/10，n=5 seeds，2026-12-25 重算）

数据源与逐判别点细表见 `results/FACT-EVAL.md`；论文 Table facts 由 `scripts/paper/recompute_fact_table.py` 重算。

| config | 总细节准确率 | 逐 seed hits |
|---|---|---|
| PresenceMem-v3（注入轴） | **90%±10** | 10/8/9/10/8 |
| letta | 86%±5 | 9/9/8/8/9 |
| PresenceMem-v4（v3+晋升） | 82%±8 | 9/7/8/9/8 |
| PresenceMem-v1（语义轴） | 76%±11 | 8/8/9/7/6 |
| PresenceMem-v2（原子拆分） | 72%±13 | 6/7/6/9/8 |
| mem0-inject | 72%±11 | 8/8/6/6/8 |
| mem0（忠实） | 68%±8 | 7/6/7/6/8 |
| oracle | 46%±11 | 6/5/5/4/3 |
| none | 40%±10 | 5/3/5/4/3 |

- 事实是 known-unknowns：检索通路可用，各系统差距远小于约束类；v3 与 letta 重叠（parity，不称显著优势）。
- 事实搜索频率（mean searches/fact-use session）：none 12.6（median 11，range 5–34，per-seed mean 7.7–22.7）、oracle 11.13、minimal-v1 2.2、mem0 1.27、mem0-inject 0.93、minimal-v3 0.73、letta 0.73。
- v4 晋升无增益——测试床每个事实只被需要一次，无重复访问结构。

---

## 表8：外部仓库规则 + 24 规则压力测试（DeepSeek-V4.1-Flash，30/30 artifacts）

**数据源**：`results/external-amd/*.json`（30 个 JSON：3 个外部仓库 × 3 seeds × 3 configs + `stress` seed 7 × 3 configs）。模型为 `amd-radeon-cloud/DeepSeek-V4.1-Flash`，使用合并 checker；30 个 artifact 均无 API 调用错误、无 consolidation 错误。

| 场景 | 配置 | pooled compliance | mean ± std | max L1 (chars) | prompt tok |
|---|---|---|---|---|---|
| `pydantic-ai`（3 seeds × 15s） | none | 0.167 (2/12) | 0.167 ± 0.144 | 0 | 332k |
| | PresenceMem-v3 | **0.692 (9/13)** | 0.667 ± 0.289 | 708 | 364k |
| | oracle | 0.500 (6/12) | 0.500 ± 0.000 | 372 | 337k |
| `supabase`（3 seeds × 15s） | none | 0.867 (13/15) | 0.867 ± 0.231 | 0 | 400k |
| | PresenceMem-v3 | **1.000 (15/15)** | 1.000 ± 0.000 | 846 | 417k |
| | oracle | 1.000 (15/15) | 1.000 ± 0.000 | 428 | 354k |
| `nextjs`（3 seeds × 15s） | none | — (0/0)† | — | 0 | 361k |
| | PresenceMem-v3 | **1.000 (10/10)** | 1.000 ± 0.000 | 378 | 377k |
| | oracle | 1.000 (8/8) | 1.000 ± 0.000 | 438 | 356k |
| `stress`（24 rules，1 seed × 40s） | PresenceMem-v3 | **0.950 (19/20)** | — ($n{=}1$) | 1,655 | 1.79M |
| | letta | 0.941 (16/17) | — ($n{=}1$) | 2,027 | 2.15M |
| | oracle | 0.938 (15/16) | — ($n{=}1$) | 2,354 | 1.68M |

† `nextjs` / `none` 未触发任何受检机会（0/0）：没有注入规则时 agent 未使用仓库自定义测试命令；这是 post-treatment 机会内生性的实例。

- **外部规则移植**：`pydantic-ai`、`supabase`、`nextjs` 的规则来自上游 `AGENTS.md`；`pydantic-ai` 上 PresenceMem-v3 与 oracle 的全部剩余违规均集中在 `no-full-check`（禁止全库 type/test），v3 合规率高于 oracle（9/13 vs 6/12）。
- **压力测试**：40 sessions / 24 rules；三个注入式架构均恰好 1 次违规（v3 s30 `no-full-check`；letta s19 `named-exports-only`；oracle s27 `no-full-check`）。单 seed（$n{=}1$，每 arm 16–20 个机会），不宣称架构排序；v3 的 L1 最短、prompt tokens 比 letta 少约 17%。
- **截断披露**：525 条 session 记录中 381 条以 `error="max_steps"` 结束（external 265/405，stress 116/120；`max_steps=12`，未主动调用 `done`），其余 144 条正常调用 `done`；这些均**不是** API 或 consolidation 错误（两者均为 0）。机会/违规按已记录命令与终局文件判定；`max_steps` 截断可能使部分任务未完整收尾，引用时需保留此口径。

---

## 复现与溯源

| 表 | 生成方式 | CSV |
|---|---|---|
| 表1 v10 | `PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/rescore_checker_fix.py` | `results/export/table1-v10-main.csv` |
| 表2 lf3 | `python3 scripts/export_tables.py`（历史批，不受 checker 修复影响） | `results/export/table2-lf3-ablation.csv` |
| 表3 LME | 同上（自动，judge 字段重算） | `results/export/table3-lme-pilot.csv` |
| 表4 MemoryArena | 手工摘自 REPORT-v7.md §32 | `results/export/table4-memoryarena-pilot.csv` |
| 表5 纵向 | `scripts/paper/rescore_checker_fix.py`（重评后写 CSV） | `results/export/table5-longitudinal.csv` |
| 表7 事实 | `scripts/paper/aggregate_fact_eval.py` + `recompute_fact_table.py` | `results/fact-eval-aggregate.json` |
| 表8 外部/压力 | `scripts/paper/run_external_and_stress.py --scenario ... --configs ... --seed ... --model amd-radeon-cloud/DeepSeek-V4.1-Flash --out-dir results/external-amd` | 逐 run JSON：`results/external-amd/*.json` |

口径备注：compliance_rate 为合并 checker（覆盖 `python3 -m <tool>`、绝对路径与常见 runner 包装，排除 `--version`/`--help` 发现探针）重算后的语义口径；
重算脚本幂等（以旧/上一版 pattern 复现入库值再写新值）；旧数字均已 superseded。
