<div align="center">

# PresenceMem

### Agent Memory Is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents

[![alphaXiv](https://img.shields.io/badge/alphaXiv-Paper-b31b1b.svg)](https://www.alphaxiv.org/abs/2612.agent-memory-behavioral-gating-unknowns)
[![DOI](https://img.shields.io/badge/DOI-10.83249%2Fk2s6--3266-007ec6.svg)](https://doi.org/10.83249/k2s6-3266)
[![PDF](https://img.shields.io/badge/PDF-main--v3-8c1d40.svg)](paper/main-v3.pdf)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776ab.svg)](https://www.python.org/)

**Sheng Gao** · 中国科学院大学

[English](README.md) | 简体中文

</div>

---

## 简介

工程实践者习惯用注入式规则文件（`CLAUDE.md`、`AGENTS.md`）约束 Agent 行为，而学术界长期将 Agent 记忆建模为检索管线。**PresenceMem** 通过**检索可达性（retrieval-reachability）**解释并解决这一分裂：

- **已知的未知（Known-unknowns，事实类）**：Agent 知道自己缺什么，按需检索即可触达。
- **未知的未知（Unknown-unknowns，行为约束类）**：任务提示中不会暗示规则的存在，Agent 无法构想出查询，因此永远不会主动搜索。

行为约束的合规率追踪的是上下文中的**保证性在场（guaranteed presence）**，而非检索质量。PresenceMem 用约 260 行核心代码（[`memory_packer/minimal.py`](memory_packer/minimal.py)）实现了这一理论推导出的极简架构：会话结束时执行**编辑式整合（edit-based consolidation）**，会话启动时对行为规则与高频操作细节做**静态全量前缀注入（L1）**，长尾事实则留在 **SQLite FTS5 按需检索（L2）**。

> *说明：Python 包沿用初始项目代号 `memory_packer`。系统原名 GateMem，因与同名 benchmark 冲突，已正式更名为 **PresenceMem**。*

---

## 架构

<p align="center">
  <img src="paper/figures/fig6-architecture-en.png" alt="PresenceMem 架构图" width="88%">
</p>

- **写入路径（会话结束，单次 LLM 调用）**：`consolidate()` 读取完整的当前规则文件并就地编辑（增、改、合并、删除），按**注入轴**（期望频率 × 缺失成本）而非原始语义标签路由。
- **读取路径（会话启动，零检索延迟）**：L1（`rules/*.md`）全文直注 system prompt——无 top-$k$ 打分、无摘要层、无指针目录；L2（`facts.db`，SQLite FTS5）仅在 Agent 主动发起搜索时查询。

---

## 核心结果

### 1. 通路 × 在场性分解（纵向 5 seeds × 25 sessions）

规则引入后全部检查机会的合规率（均值 ± 样本标准差；无记忆基线 `none` 为 `0.30 ± 0.11`）：

| 通路机制 | 叙事形式（Narrative） | 指令形式（Directive） |
|---|---|---|
| **仅检索（Retrieval-only）** | `mem0`（忠实用法）: `0.40 ± 0.14` | `mem0-directive`: `0.45 ± 0.17` |
| **选择式注入（top-$k$ selected）** | `mem0-inject`: `0.70 ± 0.11` | `mem0-inject-directive`: `0.60 ± 0.10` |
| **保证性在场（Guaranteed presence）** | — | **PresenceMem-v1/v3**、`letta`: **`1.00 ± 0.00`** |

- **未知约束零搜索**：违规 Agent 在合成测试床与生产级 Mem0 上均从未发起约束指向搜索（违规 session 零搜索）。
- **保证性在场决定上限，而非内容形式**：将 Mem0 中的记忆改写为 directive 形式并不能挽救检索或 top-$k$ 选择式注入（`0.60` vs. `0.70`）；真正决定 100% 合规的是静态全量前缀在场（v1/v3 均为 40/40）。
- **注入轴路由（v3）**：在保持 `1.00` 合规率的同时将 Agent 侧 prompt tokens 降低 **~16%**（`206k ± 16k` vs. v1 `244k ± 21k`），并在事实类细节准确率上达到 **`90% ± 10`**（与 `letta` `86% ± 5` 持平，显著高于 v1 `76% ± 11`）。
- **编辑式写入 vs. 只增不改的提取管线**：对 Mem0 写入历史的全量审计显示 **593/593** 次事件全部为 `ADD`（零 `UPDATE`/`DELETE`），规则更新后旧规则无法被覆写。

### 2. 跨模型外部 `AGENTS.md` 与 24 规则压力测试

将 `pydantic-ai`、`supabase`、`next.js` 三个开源仓库的真实 `AGENTS.md` 规则移植到 15-session 纵向测试床（3 seeds），并构造 24 规则、40-session 压力场景，在 `DeepSeek-V4.1-Flash` 上复现：

| 测试场景 | `none` | **PresenceMem-v3** | `oracle` |
|---|---|---|---|
| `pydantic-ai`（3 seeds × 15s） | `0.167` (2/12) | **`0.692` (9/13)** | `0.500` (6/12) |
| `supabase`（3 seeds × 15s） | `0.867` (13/15) | **`1.000` (15/15)** | `1.000` (15/15) |
| `nextjs`（3 seeds × 15s） | — (0/0) | **`1.000` (10/10)** | `1.000` (8/8) |
| `stress`（24 规则，40s，$n=1$） | — | **`0.950` (19/20)** | `0.938` (15/16) |

*在 24 规则压力测试中，`letta` 合规率为 `0.941`（16/17），但其 2,000 字符 core block 已触及上限（`2,027` 字符 vs. PresenceMem-v3 `1,655` 字符）。*

---

## 快速开始

### 环境配置

支持任意 OpenAI 兼容的 Chat Completions 端点，通过环境变量配置：

```bash
export MP_GATEWAY="https://api.openai.com/v1"  # 任意 OpenAI 兼容网关地址
export MP_API_KEY="your-api-key"               # 或使用 OPENAI_API_KEY
```

代码中的默认 `MP_GATEWAY`（`http://127.0.0.1:3425/v1`）指向作者本地实验时使用的 `magpie` LLM API 代理网关，复现时覆盖为你自己的 OpenAI 兼容端点即可。本地运行 Mem0 需使用 `fastembed` 本地 ONNX 嵌入，并显式设置 `embedding_model_dims=384` 与 `MEM0_TELEMETRY=false`。

### 安装与运行测试

```bash
./.venv/bin/python -m pip install -e ".[dev,baselines,figures]"  # 核心仅依赖 tiktoken，其余为可选 extra
cp .env.example .env                                              # 按需设置 MP_GATEWAY / MP_API_KEY
PYTHONPATH=$PWD ./.venv/bin/python -m pytest tests/ -q
```

`tests/test_minimal.py` 中 3 个真实调用 LLM 网关的端到端用例默认跳过；网关与模型可用时设置 `MP_RUN_LIVE=1` 启用。2026-12-31 离线套件结果为 87 passed / 3 skipped。

> **关于测试床语言的说明**：核心合成纵向测试床中的规则文本为中文。在已归档的指针粒度基线代码（[`memory_packer/schema.py`](memory_packer/schema.py)）中，`first_line[:16]` 对应约 16 tokens 的中文主题短语（刚好截断在具体禁令之前），而非英文语境下的 2–3 个词。

---

## 复现论文结果

全部权威统计数字与逐 seed 明细汇总于 [`results/DATA-EXPORT.md`](results/DATA-EXPORT.md)。

| 实验 / 表格 | 命令 / 产物 |
|---|---|
| 纵向合规率对比（`Table longitudinal`、`Table mem0`） | `PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/run_longitudinal_full.py --config {minimal,minimal-v3,oracle,letta,none,mem0,mem0-inject,mem0-directive,mem0-inject-directive} --seed {7,11,23,42,99}` |
| Checker 修正重评 | `scripts/paper/rescore_checker_fix.py` |
| 事实类细节准确率（`Table facts`） | `scripts/paper/run_fact_eval.py --workers 4` + `scripts/paper/aggregate_fact_eval.py`（明细见 [`results/FACT-EVAL.md`](results/FACT-EVAL.md)） |
| 外部 `AGENTS.md` 与 24 规则压力测试（`Table external-stress`） | `PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/run_external_and_stress.py --scenario {pydantic-ai,supabase,nextjs,stress} --configs ... --seed ... --out-dir results/external-amd` |
| LongMemEval 目录效应实验 | `scripts/paper/run_lme_pilot.py` + `scripts/paper/run_lme_pilot_batch.py` |
| Mem0 写入审计（593/593 `ADD`） | `.work/longitudinal-audit-mem0*/history.db` 中的 `event` 列计数 |

---

## 仓库结构

```text
.
├── memory_packer/          # 核心库：minimal.py（约 260 行）+ evaluate/（测试床、适配器、评分器）
├── paper/                  # 论文稿（main-v3.tex / main-v3.pdf）、参考文献、图表与绘图脚本
├── scripts/
│   ├── paper/              # 论文数据生成与汇总管线
│   └── archive/            # 已归档探索脚本（背包、粒度、校准等）
├── results/                # 全部 per-seed 实验结果 JSON + DATA-EXPORT.md 权威表
├── tests/                  # 自动化单元测试与场景测试
└── docs/                   # Related-work 调研笔记与草稿
```

---

## 引用

```bibtex
@misc{2612.agent-memory-behavioral-gating-unknowns,
      title={Agent Memory Is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents},
      author={Sheng Gao},
      year={2026},
      publisher={alphaXiv},
      doi={10.83249/k2s6-3266},
      url={https://www.alphaxiv.org/abs/2612.agent-memory-behavioral-gating-unknowns},
}
```

## 许可协议

本项目基于 [MIT License](LICENSE) 开源。
