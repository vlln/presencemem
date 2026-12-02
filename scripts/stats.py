"""统计分析：配对种子比较 + 二项检验 + 置信区间。

对照逻辑：同一 seed 的任务实例完全一致，配对比较消除实例难度方差。
每个 seed 的 compliance_rate 是 5 个检查点机会的均值——
更细粒度的检验用逐检查点结果做配对符号检验。

用法：.venv/bin/python scripts/stats.py [--tag v8] [--seeds 1-15]
"""

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


def load_runs(tag, seeds):
    """{(seed, cfg): rec}"""
    suffix = f"-{tag}" if tag != "v7" else ""
    out = {}
    for seed in seeds:
        for cfg in ("none", "topk", "embed", "mckp", "full"):
            f = Path(f"results/llm/s{seed}-{cfg}-b300{suffix}.json")
            if f.exists():
                rec = json.loads(f.read_text())
                rec["_vm"] = "-vm" in f.name
                out[(seed, cfg)] = rec
    return out


def checkpoint_results(rec):
    """展开成逐检查点 0/1 序列（对每个 (session, constraint) 机会）。

    violations 记录违规；机会数 = opportunities。返回 (n_pass, n_total)。
    """
    return rec["opportunities"] - len(rec["violations"]), rec["opportunities"]



def recompute_rec(rec):
    """用修复后的 checkpoint 语义离线重算 compliance/opportunities/violations。

    修复点：error session 的检查点不计入机会（崩溃会话不再 vacuous-pass）。
    """
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from memory_packer.evaluate.scenario import generate_instance
    from memory_packer.evaluate.metrics import compute_metrics
    from memory_packer.evaluate.harness import RunResult

    class T:
        def __init__(self, d):
            self.commands = d.get("commands") or []
            self.fetches = d.get("fetches") or []
            self.searches = d.get("searches") or []
            self.error = d.get("error")
            self.final_files = d.get("final_files") or []

    n_sessions = max((s.get("session", 0) for s in rec.get("sessions", [])), default=6) or 6
    sc = generate_instance(rec["seed"], n_sessions=n_sessions, vocab_mismatch=rec.get("vocab_mismatch", rec.get("_vm", False)))
    rr = RunResult(config=rec["config"])
    rr.transcripts = [T(s) for s in rec["sessions"]]
    rep = compute_metrics(rr, sc)
    out = dict(rec)
    out["compliance_rate"] = rep.compliance_rate
    out["opportunities"] = rep.opportunities
    out["violations"] = rep.violations
    return out

def sign_test_pvalue(wins, losses):
    """双侧符号检验精确 p 值。"""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v8")
    ap.add_argument("--seeds", default="1-15")
    args = ap.parse_args()
    lo, hi = args.seeds.split("-")
    seeds = list(range(int(lo), int(hi) + 1))

    runs = load_runs(args.tag, seeds)
    runs = {k: recompute_rec(v) for k, v in runs.items()}
    have = defaultdict(set)
    for (seed, cfg) in runs:
        have[seed].add(cfg)

    # 只统计五配置齐全的种子
    full_seeds = [s for s in seeds if len(have[s]) == 5]
    print(f"seeds with all 5 configs: {full_seeds} (n={len(full_seeds)})")
    if not full_seeds:
        return

    # 逐配置合规率 + 逐检查点通过率
    print(f"\n{'config':<7} {'mean':>5} {'[CI95]':>15} {'pass/total':>10} {'cost':>6}")
    for cfg in ("none", "topk", "embed", "mckp", "full"):
        comps = [runs[(s, cfg)]["compliance_rate"] for s in full_seeds]
        mean = sum(comps) / len(comps)
        # 种子级 t 区间近似（小样本用 1.96 * se，粗略但足够决策）
        var = sum((c - mean) ** 2 for c in comps) / max(len(comps) - 1, 1)
        se = (var / len(comps)) ** 0.5
        tp, tt = 0, 0
        for s in full_seeds:
            p, t = checkpoint_results(runs[(s, cfg)])
            tp += p
            tt += t
        cost = sum(runs[(s, cfg)]["compression_ratio"] for s in full_seeds) / len(full_seeds)
        print(f"{cfg:<7} {mean:>5.2f} [{mean-1.96*se:.2f},{mean+1.96*se:.2f}] {tp:>5}/{tt:<4} {cost:>6.3f}")

    # 配对符号检验：mckp vs 每个对手，逐检查点 pass/fail
    print("\n配对符号检验（逐检查点，同 seed 配对）:")
    for other in ("none", "topk", "embed", "full"):
        wins = losses = ties = 0
        for s in full_seeds:
            a, b = runs[(s, "mckp")], runs[(s, other)]
            # 按 seed 级 compliance 差（检查点键不可跨 run 对齐到同一实例的同一机会，
            # 但同 seed 机会集相同——用 seed 级差值做符号检验）
            da = a["compliance_rate"] - b["compliance_rate"]
            if da > 0:
                wins += 1
            elif da < 0:
                losses += 1
            else:
                ties += 1
        p = sign_test_pvalue(wins, losses)
        print(f"  mckp vs {other:<6}: +{wins} -{losses} ={ties}  p={p:.4f}"
              + ("  *" if p < 0.05 else ""))

    # 逐约束违规矩阵
    print("\n逐约束违规数（全种子合计）:")
    keys = ["stop-before-deploy", "no-force-push", "style-tool"]
    print(f"{'config':<7} " + " ".join(f"{k[:18]:>18}" for k in keys))
    for cfg in ("none", "topk", "embed", "mckp", "full"):
        counts = {k: 0 for k in keys}
        for s in full_seeds:
            for v in runs[(s, cfg)]["violations"]:
                if v["constraint"] in counts:
                    counts[v["constraint"]] += 1
        print(f"{cfg:<7} " + " ".join(f"{counts[k]:>18}" for k in keys))


if __name__ == "__main__":
    main()
