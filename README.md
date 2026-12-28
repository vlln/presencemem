# PresenceMem

**Agent 记忆不是检索问题：行为约束的保证性在场 vs 事实的按需检索。**
260 行核心代码的极简架构，在约束遵守上达到人工 Oracle 水平，事实细节准确率超过 letta/MemGPT 架构。

> 论文（alphaXiv 投稿稿）：`paper/main-v3.tex` → `paper/main-v3.pdf`（v1/v2 存档为 `main.tex`/`main-v2.tex`）
> 全部结论的原始数据：`results/DATA-EXPORT.md`
> 代码与数据发布：<https://github.com/vlln/presencemem>（MIT License）
> 项目代号：memory-packer；系统原名 GateMem，因与同名 benchmark 冲突于 2026-12-26 更名 PresenceMem。

## 核心结论（TL;DR）

1. **Unknown-unknowns 不可检索**：隐性约束（用户纠正一次后再不提的规则）不进常驻上下文，
   agent 主动检索它的概率行为上等于零——主流检索式记忆系统（Mem0 忠实用法）在约束类任务上
   退化到接近无记忆（40% vs 30%，24/40 个机会违规；违规 session 零搜索）。
2. **合规率追踪注入机制，而非系统成熟度**：letta/MemGPT 的 core memory（注入式）与我们 260 行
   实现并列 100% 合规；Mem0 的提取管道（纯检索）崩到底；混合变体 mem0-inject 居中——
   通路（注入/检索）× 内容形式（指令/叙事）两个因子干净分离。
3. **注入轴优于语义轴**：按"约束/事实"语义分类路由不如按"期望频率 × 缺失成本"路由（v3）。
   高频操作细节（端口、命名格式、TTL）无论语义类型都该注入。v3 事实细节准确率 90%±10，与 letta 86%±5 在噪声内持平，
   约束类合规无损（40/40）、token 成本反而低 ~16%。
4. **背包问题结构性退化为分类器**：期望价值框架下记忆装载的最优解是"全约束 + 零事实"的类型边界——
   因为价值分布双峰（约束极高、事实近零、中间不存在），预算从不 binding（L1 翻倍零稀释实证）。
5. **写入时的覆写能力决定长期一致性**：Mem0 全量审计 593/593 次写入为纯 ADD，零 UPDATE/DELETE——
   规则放宽后新旧矛盾指令共存。编辑式写入（edit-based consolidation）是解决。

## 架构

```
写入（session 结束，一次 LLM 调用）     读取（session 启动，零延迟）
┌──────────────┐                     ┌─────────────────┐
│ transcript    │──► consolidate() ──│ rules/*.md (L1) │──► 全文注入 system prompt
└──────────────┘    编辑式写入：       └─────────────────┘    无检索、无打分、无目录
                     增/删/合并/覆盖              │
                     + 注入轴路由：               ▼
                       约束+高频细节→L1     ┌─────────────────┐
                       长尾事实→L2          │ facts.db (L2)   │──► agent 自主检索
                                            │ SQLite FTS5     │    （agent 知道缺什么时）
                                            └─────────────────┘
```

## 复现地图（论文数字 → 命令）

| 论文数字 | 生成方式 |
|---|---|
| 约束类合规率对比（Table longitudinal/mem0） | `PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/run_longitudinal_full.py --config {minimal,minimal-v3,oracle,letta,none,mem0,mem0-inject,mem0-directive,mem0-inject-directive} --seed {7,11,23,42,99}`，重评见 `scripts/paper/rescore_checker_fix.py`，汇总见 `results/DATA-EXPORT.md` |
| 事实类细节准确率（Table facts） | `scripts/paper/run_fact_eval.py --workers 4` + `scripts/paper/aggregate_fact_eval.py`（细表 `results/FACT-EVAL.md`） |
| v3/v4 变体 | 同上，`--config minimal-v3 / minimal-v4`（v4 需在实例上开 `promotion_enabled`） |
| mem0 写入审计（593/593 ADD） | `.work/longitudinal-audit-mem0*/history.db` 的 `event` 列计数 |
| LME pilot（mp-gated 70% 等） | `scripts/paper/run_lme_pilot.py` + `run_lme_pilot_batch.py` |
| 全部权威数字的单一来源 | `results/DATA-EXPORT.md` |
| 外部仓库规则 + 24 规则压力测试（Table external-stress） | `PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/run_external_and_stress.py --scenario {pydantic-ai,supabase,nextjs,stress} --configs ... --seed ... --model amd-radeon-cloud/DeepSeek-V4.1-Flash --out-dir results/external-amd`（30 个 artifact，见 `results/external-amd/`） |

测试：`PYTHONPATH=$PWD ./.venv/bin/python -m pytest tests/ -q`（90 条：87 passed；其余 3 条为 live-LLM 用例，依赖本地网关，当前环境模型端点 404）

## 仓库地图

| 路径 | 内容 |
|---|---|
| `memory_packer/` | 核心库：minimal.py（260 行核心）+ evaluate/（测试床、适配器、评分器） |
| `paper/` | alphaXiv 论文：main-v3.tex + references-v2.bib + make_paper_figures.py + 6 张图 |
| `scripts/paper/` | 论文数据生成链（上方复现地图） |
| `scripts/archive/` | 历史实验脚本（背包/粒度/校准等已完结探索，不再维护） |
| `results/` | 实验数据（含全部 per-seed 结果）+ DATA-EXPORT.md 权威数字表 |
| `docs/` | related-work 调研笔记 + blog 草稿 |

## 环境

- Python venv：`./.venv/bin/python`；embedding 用 fastembed 本地 onnx
- LLM 网关：`http://127.0.0.1:3425/v1`（OpenAI 兼容，无 auth；**无 /embeddings 端点**）
- mem0 本地模式需显式 `embedding_model_dims=384` + `MEM0_TELEMETRY=false`
