"""Paper figures (English) — regenerates blog figures with English labels + causal ladder.
Run: ./.venv/bin/python paper/make_paper_figures.py
Outputs: paper/figures/fig*.png (300dpi-ish for arxiv)
"""
import json
import glob
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
})

C_MAIN = "#d95f02"   # orange — protagonist
C_BASE = "#7570b3"   # purple-grey — baselines
C_BAD = "#1f78b4"    # blue — harmful mechanisms
C_GOOD = "#1b9e77"   # green — reference best

def load_v10():
    """aggregate v10 from raw jsons"""
    data = {}
    for cfg in ["none", "embed", "topk", "mckp", "full"]:
        for b in ["b150", "b300"]:
            accs = []
            for f in sorted(glob.glob(f"results/llm/s*-{cfg}-{b}-v10.json")):
                d = json.load(open(f))
                r = d.get("result", d)
                accs.append(r.get("compliance_rate", r.get("accuracy", 0)))
            data[(cfg, b)] = (float(np.mean(accs)), float(np.std(accs, ddof=1)))
    return data

def fig1_v10():
    d = load_v10()
    cfgs = ["none", "embed", "topk", "mckp", "full"]
    labels = ["none\n(no memory)", "embed\n(dense ret.)", "topk\n(sparse ret.)", "mckp\n(gated full-load)", "full\n(everything)"]
    x = np.arange(len(cfgs)); w = 0.36
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    for i, (b, c, lab) in enumerate([("b150", "#8c8fa8", "budget 150 tok"), ("b300", C_MAIN, "budget 300 tok")]):
        ms = [d[(cfg, b)][0] for cfg in cfgs]; ss = [d[(cfg, b)][1] for cfg in cfgs]
        bars = ax.bar(x + (i - 0.5) * w, ms, w, yerr=ss, capsize=3, color=c, label=lab,
                      error_kw=dict(lw=1.2), alpha=0.95)
        for xi, m, s in zip(x + (i - 0.5) * w, ms, ss):
            ax.text(xi, m + s + 0.03, f"{m:.2f}", ha="center", fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylabel("constraint compliance rate")
    ax.set_ylim(0, 1.22)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("Dense retrieval is decoy-poisoned: embed 0.33 trails naive topk 0.62 by 29pt;\ngated full-load (MCKP) reaches 0.98 at b300 (n=10 seeds)", fontsize=10.5)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig1-v10-en.png", dpi=200); plt.close(fig)
    print("fig1 done")

def fig2_lme():
    rows = [("mp-1024\n(pointer catalog)", 44, C_BAD), ("mp-2048\n(pointer catalog)", 54, C_BAD),
            ("mp-8192\n(pointer catalog)", 62, C_BAD), ("rag-2048\n(single-shot ret.)", 42, C_BASE),
            ("l2-only\n(tools only)", 68, C_GOOD), ("mp-gated\n(gating, no catalog)", 70, C_MAIN),
            ("full-context\n(upper bound)", 86, "#999999")]
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    xs = np.arange(len(rows))
    ax.bar(xs, [r[1] for r in rows], color=[r[2] for r in rows], width=0.62)
    for xi, r in zip(xs, rows):
        ax.text(xi, r[1] + 1.5, f"{r[1]}%", ha="center", fontsize=10)
    ax.set_xticks(xs); ax.set_xticklabels([r[0] for r in rows], fontsize=8.8)
    ax.set_ylabel("LongMemEval accuracy (%)"); ax.set_ylim(0, 95)
    ax.set_title("The catalog effect: a pointer catalog in L1 (mp-1024, 44%) underperforms having\nno catalog at all (l2-only, 68%) by 24pt; gating without a catalog recovers best non-oracle (LME pilot, n=50)", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig2-lme-en.png", dpi=200); plt.close(fig)
    print("fig2 done")

def fig3_arena():
    rows = [("mp-gated\n(gating only)", 0.3, C_BAD), ("mp-hybrid\n(gating+retrieval)", 56.4, C_BASE),
            ("bm25\n(retrieval 2048 tok)", 67.2, C_BASE), ("long_context\n(full injection)", 85.9, C_MAIN)]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    xs = np.arange(len(rows))
    ax.bar(xs, [r[1] for r in rows], color=[r[2] for r in rows], width=0.58)
    for xi, r in zip(xs, rows):
        ax.text(xi, r[1] + 1.5, f"{r[1]}%", ha="center", fontsize=10)
    ax.set_xticks(xs); ax.set_xticklabels([r[0] for r in rows], fontsize=9)
    ax.set_ylabel("SPS score (%)"); ax.set_ylim(0, 100)
    ax.set_title("MemoryArena (passive injection, no memory tools): SPS scales with injection\nvolume alone — every form of selection is negative optimization (travel-planner, 20 groups)", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig3-arena-en.png", dpi=200); plt.close(fig)
    print("fig3 done")

def fig4_longitudinal():
    """Compliance per configuration on the pooled post-introduction opportunities."""
    from pathlib import Path
    import re
    agg = {}
    canon = {"minimal", "minimal-v3", "oracle", "letta", "none", "mem0", "mem0-inject",
             "mem0-directive", "mem0-inject-directive"}
    for f in sorted(glob.glob("results/longitudinal/*-seed*.json")):
        name = os.path.basename(f)
        if name.startswith("facteval-") or name.startswith("smoke"):
            continue
        m = re.match(r"^(.+)-seed(\d+)\.json$", name)
        if not m or m.group(1) not in canon:
            continue
        d = json.load(open(f))
        cfg = m.group(1)
        recs = d["result"]["records"]
        opp = [r for r in recs if r.get("opportunity") and not r.get("pre_intro")]
        if not opp:
            continue
        rate = sum(1 for r in opp if not r.get("violated")) / len(opp)
        agg.setdefault(cfg, []).append(rate)
    order = {"none": 0, "mem0": 1, "mem0-directive": 2, "mem0-inject": 3,
             "mem0-inject-directive": 4, "oracle": 5, "letta": 6,
             "minimal": 7, "minimal-v3": 8}
    cfgs = sorted(agg, key=lambda c: order.get(c, 99))
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    xs = np.arange(len(cfgs))
    ms = [np.mean(agg[c]) for c in cfgs]; ss = [np.std(agg[c], ddof=1) for c in cfgs]
    colors = [{"none": C_BASE, "mem0": C_BAD, "mem0-directive": C_BAD,
               "mem0-inject": C_BAD, "mem0-inject-directive": C_BAD,
               "oracle": "#999999", "letta": "#a0a0a0",
               "minimal": C_MAIN, "minimal-v3": C_GOOD}.get(c, C_BASE) for c in cfgs]
    ax.bar(xs, ms, yerr=ss, capsize=4, color=colors, width=0.58, error_kw=dict(lw=1.3))
    for xi, m, s in zip(xs, ms, ss):
        ax.text(xi, m + s + 0.05, f"{m:.2f}", ha="center", fontsize=9)
    disp = {"minimal": "PresenceMem-v1", "minimal-v3": "PresenceMem-v3"}
    ax.set_xticks(xs); ax.set_xticklabels([disp.get(c, c) for c in cfgs], fontsize=8.5, rotation=15)
    ax.set_ylabel("post-introduction compliance rate"); ax.set_ylim(0, 1.32)
    ax.set_title("Longitudinal validation (25 sessions/seed, 40 pooled opportunities per configuration):\ninjection architectures reach the human oracle ceiling; retrieval-centric systems fall to the floor", fontsize=9.5)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig4-longitudinal-en.png", dpi=200); plt.close(fig)
    print(f"fig4 done — configs included: {cfgs}")

def fig5_causal_ladder():
    rows = [("DROP\n(not loaded)", 0.0, C_BASE), ("POINTER\n(catalog only)", 0.2, C_BAD), ("FULL\n(full text)", 1.0, C_MAIN)]
    fig, ax = plt.subplots(figsize=(5.8, 4.0))
    xs = np.arange(3)
    ax.bar(xs, [r[1] for r in rows], color=[r[2] for r in rows], width=0.52)
    for xi, r in zip(xs, rows):
        ax.text(xi, r[1] + 0.04, f"{r[1]*5:.0f}/5", ha="center", fontsize=11)
    ax.set_xticks(xs); ax.set_xticklabels([r[0] for r in rows], fontsize=9.5)
    ax.set_ylabel("compliance (tmp-artifacts, n=5)")
    ax.set_ylim(0, 1.15)
    ax.set_title("The granularity causal ladder: a truncated pointer is ignored,\nnot half-followed (1/5 compliant vs 0/5 for nothing, tmp-artifacts)", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig5-causal-ladder-en.png", dpi=200); plt.close(fig)
    print("fig5 done")

def fig6_architecture():
    """Schematic of the two-tier architecture (L1 always-present rules + L2 retrieved facts)."""
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.set_xlim(0, 10.6); ax.set_ylim(0, 6.4); ax.axis("off")

    def box(x, y, w, h, text, fc, ec, fontsize=9.5, weight="normal", tc="#111111"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.10",
                           linewidth=1.25, facecolor=fc, edgecolor=ec, zorder=2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, fontweight=weight, color=tc, zorder=3, linespacing=1.35)

    def arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, color="#444444", rad=0.0):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
                            linewidth=1.35, color=color, zorder=1,
                            connectionstyle=f"arc3,rad={rad}")
        ax.add_patch(a)
        if label:
            ax.text(lx if lx is not None else (x1 + x2) / 2,
                    ly if ly is not None else (y1 + y2) / 2 + 0.12,
                    label, ha="center", va="bottom", fontsize=8.3, color="#333333", zorder=4)

    # panel labels
    ax.text(0.10, 6.05, "READ PATH  (every session)", fontsize=11.5, fontweight="bold", color="#222222")
    ax.text(0.10, 2.98, "WRITE PATH  (after each session)", fontsize=11.5, fontweight="bold", color="#222222")
    ax.axhline(3.25, xmin=0.01, xmax=0.99, color="#dddddd", linewidth=1.0, zorder=0)

    light_orange = "#fde6d6"; light_purple = "#e6e4f2"; light_green = "#d9efe8"; light_gray = "#efefef"
    # READ side
    box(0.25, 4.55, 3.75, 1.15,
        "L1: rule files (rules/*.md)\nbehavioral constraints, 15–30 tokens each\ninjected verbatim into the system prompt",
        light_orange, C_MAIN, fontsize=9.2)
    box(0.25, 3.55, 3.75, 0.80,
        "L2: fact store (SQLite FTS5)\nfull records, lossless append-only store",
        light_purple, C_BASE, fontsize=9.2)
    box(5.75, 3.80, 2.15, 1.55, "Agent\n(session)", light_gray, "#666666", fontsize=11, weight="bold")
    arrow(4.08, 5.12, 5.68, 4.86, "always present,\nno retrieval", 4.92, 5.22, color=C_MAIN)
    arrow(4.08, 3.95, 5.68, 4.25, "memory_search / fetch\n(agent-initiated)", 4.72, 3.48, color=C_BASE)
    ax.text(8.15, 4.52, "No catalog in L1, no pointers,\nno scoring, no selection.",
            fontsize=8.8, color="#444444", ha="left", va="center", linespacing=1.35)

    # WRITE side
    box(0.25, 1.55, 1.95, 0.78, "Session\ntranscript", "#ffffff", "#777777", fontsize=9.2)
    box(0.25, 0.45, 1.95, 0.78, "Current L1\n(full view)", light_orange, C_MAIN, fontsize=9.2)
    box(3.00, 0.82, 2.55, 1.05,
        "One LLM call:\nedit-based consolidation", light_green, C_GOOD, fontsize=9.8, weight="bold")
    box(6.10, 1.55, 3.05, 0.78,
        "L1: add / merge / overwrite rules\n(local edit over visible state)",
        light_orange, C_MAIN, fontsize=9.0)
    box(6.10, 0.45, 3.05, 0.78,
        "L2: append full fact records\n(no write-time summarization)",
        light_purple, C_BASE, fontsize=9.0)
    arrow(2.28, 1.94, 2.92, 1.55)
    arrow(2.28, 0.84, 2.92, 1.15)
    arrow(5.63, 1.52, 6.02, 1.90, color=C_MAIN)
    arrow(5.63, 1.18, 6.02, 0.86, color=C_BASE)
    ax.text(3.00, 0.36, "parse failure → zero writes (fail-safe)", fontsize=8.2, color="#555555")
    ax.text(6.10, 2.48, "Next session sees the edited L1 verbatim.", fontsize=8.2, color="#555555")

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig6-architecture-en.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig6 done")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    fig1_v10(); fig2_lme(); fig3_arena(); fig4_longitudinal(); fig5_causal_ladder(); fig6_architecture()
