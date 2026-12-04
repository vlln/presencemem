#!/bin/bash
# 仓库重构：面向开源读者。在 seeds 批跑完成后执行。
# 原则：memory_packer/ 包结构不动（所有 results 引用它），
# 而是把"被证伪时代的实验资产"归档进 experiments/ 并更新 README 索引。
set -e
cd "$(dirname "$0")/.."

mkdir -p experiments

# 1. 实验脚本归档（scripts/ 下历史 eval runner）
mkdir -p experiments/scripts
for f in scripts/run_eval*.py scripts/run_v*.py scripts/smoke_*.py scripts/run_pilot*.py scripts/export_tables.py scripts/aggregate_longitudinal.py; do
  [ -f "$f" ] && git mv "$f" experiments/scripts/ 2>/dev/null || true
done

# 2. benchmark 适配层归档
[ -d memory_packer/benchmark ] && git mv memory_packer/benchmark experiments/benchmark 2>/dev/null || true

# 3. 早期设计文档归档
mkdir -p experiments/docs
for f in idea2.md design*.md; do
  [ -f "$f" ] && git mv "$f" experiments/docs/ 2>/dev/null || true
done

# 4. experiments README
cat > experiments/README.md <<'EOE'
# experiments/ — 被证伪的设计与复现脚本

这个目录保留了整个研究周期中**被实验证伪并砍掉的所有设计**，
以及支撑报告中负向结论的复现脚本。它们是论文叙事的一部分：
科学的减法需要证据，证据在这里。

## 内容

- `benchmark/` — LongMemEval / MemoryArena 适配器（结论：公开 benchmark 测的是检索带宽而非约束选择）
- `scripts/` — 各轮评估 runner（v8/v10 诱饵毒化、lf3 消融、LME pilot、纵向聚合）
- `docs/` — 早期设计文档（MCKP 背包建模、4-level 粒度体系——均已被证伪）

## 复现

每个脚本头部有原始运行方式。注意：多数脚本依赖当时的 memory_packer 内部 API
（packing/render/scoring），这些模块仍保留在仓库中但不再是推荐使用方式。
**推荐用法就是 `memory_packer/minimal.py` 一个文件。**
EOE

git add -A
echo "restructure done — review with git status before commit"
