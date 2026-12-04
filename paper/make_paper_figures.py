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
            data[(cfg, b)] = (float(np.mean(accs)), float(np.std(accs)))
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
    ax.set_title("Dense retrieval is decoy-poisoned: embed 0.35 trails naive topk 0.63 by 28pt;\ngated full-load (mckp) matches full injection at ~4% of budget (n=10 seeds)", fontsize=10.5)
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
    """compliance — will add mem0 configs when batch finishes; for now minimal/oracle/none"""
    agg = {}
    for f in sorted(glob.glob("results/longitudinal/*-seed*.json")):
        if "run1" in f or "smoke" in f or "FEASIB" in f: continue
        d = json.load(open(f))
        cfg = d["config"]
        recs = d["result"]["records"]
        opp = [r for r in recs if r.get("opportunity") and not r.get("pre_intro")]
        if not opp: continue
        rate = sum(1 for r in opp if not r.get("violated")) / len(opp)
        agg.setdefault(cfg, []).append(rate)
    order = {"none": 0, "mem0": 1, "mem0-inject": 2, "oracle": 3, "letta": 4, "minimal": 5}
    cfgs = sorted(agg, key=lambda c: order.get(c, 5))
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    xs = np.arange(len(cfgs))
    ms = [np.mean(agg[c]) for c in cfgs]; ss = [np.std(agg[c]) for c in cfgs]
    colors = [{"none": C_BASE, "mem0": C_BAD, "mem0-inject": C_BAD, "oracle": "#999999", "letta": "#a0a0a0", "minimal": C_MAIN}.get(c, C_BASE) for c in cfgs]
    ax.bar(xs, ms, yerr=ss, capsize=4, color=colors, width=0.58, error_kw=dict(lw=1.3))
    for xi, m, s, c in zip(xs, ms, ss, cfgs):
        ax.text(xi, m + s + 0.05, f"{m:.2f}\n(n={len(agg[c])})", ha="center", fontsize=9)
    ax.set_xticks(xs); ax.set_xticklabels(cfgs, fontsize=9.5)
    ax.set_ylabel("post-introduction compliance rate"); ax.set_ylim(0, 1.32)
    ax.set_title("Longitudinal validation (25 sessions/seed): the 260-line minimal architecture matches\nthe human oracle exactly; compliance tracks the injection mechanism, not system sophistication", fontsize=9.5)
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

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    fig1_v10(); fig2_lme(); fig3_arena(); fig4_longitudinal(); fig5_causal_ladder()
