"""Generate blog figures for memory-packer article."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

OUT = "/Users/vlln/Projects/memory-packer/docs/blog-figures"

# Color scheme per style guide
C_MAIN = "#ea580c"   # warm orange — primary subject (mckp/minimal)
C_RIVAL = "#2563eb"  # cool blue — rival (retrieval/embed/topk)
C_NEUTRAL = "#64748b"  # slate — reference/baseline
C_GOOD = "#16a34a"   # green — positive
C_BAD = "#dc2626"    # red — negative

# ---------- Figure 1: v10 main results ----------
configs = ["none", "embed", "topk", "mckp", "full"]
b150 = [0.22, 0.30, 0.63, 0.78, 0.92]
b150_err = [0.08, 0.07, 0.11, 0.11, 0.12]
b300 = [0.22, 0.35, 0.63, 0.98, 0.88]
b300_err = [0.11, 0.12, 0.11, 0.05, 0.21]

fig, ax = plt.subplots(figsize=(9, 5.2))
x = np.arange(len(configs))
w = 0.36
bars1 = ax.bar(x - w/2, b150, w, yerr=b150_err, capsize=4,
               color=C_NEUTRAL, alpha=0.75, label="预算 b150", error_kw=dict(lw=1.2))
bars2 = ax.bar(x + w/2, b300, w, yerr=b300_err, capsize=4,
               color=C_MAIN, alpha=0.9, label="预算 b300", error_kw=dict(lw=1.2))
for bars, vals, errs in [(bars1, b150, b150_err), (bars2, b300, b300_err)]:
    for b, v, e in zip(bars, vals, errs):
        ax.text(b.get_x() + b.get_width()/2, v + e + 0.015, f"{v:.2f}",
                ha="center", va="bottom", fontsize=10)
ax.set_xticks(x)
ax.set_xticklabels(["none\n无记忆", "embed\ndense 检索", "topk\n稀疏检索", "mckp\n常驻装载", "full\n全量装载"], fontsize=11)
ax.set_ylim(0, 1.15)
ax.set_ylabel("约束合规率", fontsize=11)
ax.set_title("dense 检索被诱饵毒化：embed 0.35 比朴素 topk 0.63 低 28pt，\n常驻装载 mckp 以 4% 预算追平全量（b300，v10 主批 n=10）", fontsize=12)
ax.legend(loc="upper left", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.3, lw=0.5)
plt.tight_layout()
plt.savefig(f"{OUT}/fig1-v10-main.png", dpi=180)
plt.close()

# ---------- Figure 2: LME coverage hallucination ----------
labels = ["mp-1024\n(指针目录)", "mp-2048\n(指针目录)", "mp-8192\n(指针目录)", "rag-2048\n(单发检索)",
          "l2-only\n(纯工具检索)", "mp-gated\n(门控形态)", "full-context\n(全量上界)"]
acc = [44, 54, 62, 42, 68, 70, 86]
colors = [C_RIVAL, C_RIVAL, C_RIVAL, C_NEUTRAL, C_GOOD, C_MAIN, "#94a3b8"]

fig, ax = plt.subplots(figsize=(9.5, 5.2))
bars = ax.bar(np.arange(len(acc)), acc, width=0.6, color=colors)
for i, v in enumerate(acc):
    ax.text(i, v + 1.2, f"{v}%", ha="center", fontsize=11)
ax.set_xticks(np.arange(len(acc)))
ax.set_xticklabels(labels, fontsize=10)
ax.set_ylim(0, 98)
ax.set_ylabel("LME 答题准确率 (%)", fontsize=11)
ax.set_title("覆盖幻觉：挂上指针目录的 mp-1024（44%）比什么目录都没有的 l2-only（68%）低 24pt\n门控形态 mp-gated 修复幻觉并达到非上界最优（LME pilot，50 题）", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.3, lw=0.5)
plt.tight_layout()
plt.savefig(f"{OUT}/fig2-lme-coverage.png", dpi=180)
plt.close()

# ---------- Figure 3: MemoryArena bandwidth vs selection ----------
labels3 = ["mp-gated\n纯门控", "mp-hybrid\n门控+检索", "bm25\n检索 2048 tok", "long_context\n全量注入"]
sps = [0.26, 56.43, 67.24, 85.93]
colors3 = [C_NEUTRAL, C_RIVAL, C_RIVAL, C_MAIN]

fig, ax = plt.subplots(figsize=(8.5, 5.2))
bars = ax.bar(np.arange(len(sps)), sps, width=0.55, color=colors3)
for i, v in enumerate(sps):
    ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontsize=11)
ax.set_xticks(np.arange(len(sps)))
ax.set_xticklabels(labels3, fontsize=11)
ax.set_ylim(0, 100)
ax.set_ylabel("SPS 得分 (%)", fontsize=11)
ax.set_title("MemoryArena：SPS 与注入量严格正相关——\n被动注入世界里任何形式的\"选择\"都是负优化（travel-planner 20 组）", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.3, lw=0.5)
plt.tight_layout()
plt.savefig(f"{OUT}/fig3-memoryarena-sps.png", dpi=180)
plt.close()

# ---------- Figure 4: longitudinal final ----------
labels4 = ["none\n零记忆", "oracle\n人工维护金标准", "minimal\n260 行极简架构"]
comp = [0.30, 1.00, 1.00]
comp_err = [0.15, 0.00, 0.00]
colors4 = [C_NEUTRAL, "#94a3b8", C_MAIN]

fig, ax = plt.subplots(figsize=(7.5, 5.2))
bars = ax.bar(np.arange(len(comp)), comp, width=0.5, color=colors4)
ax.errorbar(np.arange(len(comp)), comp, yerr=comp_err, fmt="none", color="black",
            capsize=6, lw=1.4)
for i, v in enumerate(comp):
    ax.text(i, v + comp_err[i] + 0.055, f"{v:.2f}", ha="center", fontsize=12)
ax.set_xticks(np.arange(len(comp)))
ax.set_xticklabels(labels4, fontsize=12)
ax.set_ylim(0, 1.18)
ax.set_ylabel("规则引入后合规率", fontsize=11)
ax.set_title("纵向终局（n=5 seeds × 25 sessions）：极简架构 1.00±0.00 追平人工 Oracle\n规则存活 315/315 检查点零丢失，none 基线 0.30±0.15", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.3, lw=0.5)
plt.tight_layout()
plt.savefig(f"{OUT}/fig4-longitudinal.png", dpi=180)
plt.close()

print("done")
