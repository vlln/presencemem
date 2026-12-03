# memory-packer

**Agent 记忆的极简架构：260 行核心代码达到人工 Oracle 水平的约束遵守。**

> 我们从"记忆 = 多选背包优化"的数学假设出发，通过 30+ 轮对照实验亲手证伪了所有复杂设计，
> 最终收敛到一个简单到近乎无聊的架构：**一个 rules.md 文件 + 一个 SQLite 数据库 + 一次异步编辑**。

## 核心结论（TL;DR）

1. **Unknown-Unknowns 是行为铁律**：隐性约束不进 L1，Agent 主动检索它的概率行为上等于零；
   普通事实拿走，Agent 几乎 100% 能自己搜回来。记忆系统的唯一刚需是前者。
2. **复杂设计全部是负优化**：摘要粒度冗余、指针目录引发覆盖幻觉（LME 暴跌 14-24pt，取决于目录大小档位）、
   背包求解器多余、dense 检索在噪声库下毒化上下文。
3. **极简架构打平人工上限**：25 个连续 session 的纵向演化验证中，
   260 行核心代码实现 100% 约束合规（= 人工维护的完美规则文件）、
   315 次异步编辑检查点零规则丢失（n=5 seeds）。

## 架构

```
写入（session 结束，异步）          读取（session 启动，零延迟）
┌──────────────┐                 ┌─────────────────┐
│ 对话 transcript │──┐             │ rules/global.md  │
└──────────────┘  │             │ rules/{proj}.md │──► 全文拼进 system prompt
                  ▼             └─────────────────┘    （无检索、无打分、无目录）
        ┌────────────────┐
        │ consolidate()   │  一次 LLM 编辑调用，同时完成：
        │ （编辑式写入）   │  切分 / 去重 / 冲突覆盖 / 压缩
        └────────────────┘
           │           │
           ▼           ▼
     ┌──────────┐  ┌──────────────┐
     │ L1 rules  │  │ L2 l2.db     │◄── memory_search / memory_fetch
     │ .md 文件  │  │ (SQLite FTS5)│    （Agent 自主多轮检索，零干预）
     └──────────┘  └──────────────┘
```

**设计原则**：L1 只存"面向未来的现行行为约束"（unknown-unknowns），每条 15-30 token 短指令；
其余一切进 L2。L1 读取是确定性全文注入——零检索、零打分、零指针目录（杜绝覆盖幻觉），
顺带把 prompt cache 命中率拉满。L2 检索完全放手给 Agent 的多轮工具调用能力。

## 快速开始

```python
from memory_packer.minimal import MinimalMemory

mem = MinimalMemory(root=".agent-memory", project="my-project")

# session 启动：L1 全文注入 system prompt
system_prompt = base_prompt + "\n\n# 项目规则\n\n" + mem.load_l1()

# session 中：给 agent 暴露两个工具
# memory_search(query, k) -> mem.search(query, k)
# memory_fetch(id) -> mem.fetch(id)

# session 结束：异步整理（一次 LLM 调用）
mem.consolidate(transcript_text)
```

完整可运行 Demo：[`examples/quickstart.py`](examples/quickstart.py)

## 实验证据

| 证据 | 数据 | 文件 |
|---|---|---|
| v10 主结果：诱饵毒化与检索失效 | 10 seeds × 6 configs × 2 budgets | `results/export/` |
| lf3：无标签判别器达到 oracle 94% | lf-static vs mckp-oracle | `results/export/` |
| LME pilot：覆盖幻觉 -14~-24pt | l2-only 68% vs mp-2048 54% / mp-1024 44% | `results/export/` |
| MemoryArena：带宽 vs 选择 | SPS 严格正比于注入量 | `results/export/` |
| 纵向终局：100%±0 合规 vs none 30%±15，零丢失 | n=5 seeds × 25 sessions × 3 configs | `results/longitudinal/` |

完整实验报告（33 节）：[results/REPORT-v7.md](results/REPORT-v7.md)

## 目录结构

- `memory_packer/minimal.py` — **终态架构**（260 行核心，其余都是它的实验支撑）
- `experiments/` — 全部被证伪的设计与复现脚本（MCKP 求解器、粒度消融、benchmark 适配器）
- `results/` — 全部实验数据与报告

## 什么时候不该用这个架构

- 你的 agent 没有检索工具能力（纯 passive-injection 场景）——此时记忆问题退化为带宽问题，
  全量注入就是上限（MemoryArena 实验证实）
- 约束总量超过上下文预算（溢出态）——本架构的 scope-routing 维度尚未实现
