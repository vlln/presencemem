"""评估 CLI：python -m memory_packer.evaluate.run --seeds 1 2 3 --budget 600"""

from __future__ import annotations

import argparse

from .harness import run_evaluation
from .metrics import compute_metrics
from .scenario import generate_instance


def main(argv=None) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    p.add_argument("--budget", type=int, default=600)
    p.add_argument("--topk", type=int, default=3)
    args = p.parse_args(argv)

    rows: dict[str, list] = {}
    for seed in args.seeds:
        sc = generate_instance(seed=seed)
        for cfg, kw in [
            ("none", {}),
            ("topk", {"topk": args.topk}),
            ("mckp", {"budget": args.budget}),
            ("full", {}),
        ]:
            rep = compute_metrics(run_evaluation(sc, cfg, **kw), sc)
            rows.setdefault(cfg, []).append(rep)

    print(f"{'config':<7} {'遵守率':>12} {'压缩比':>8} {'重复违规率':>10} {'fetches':>8}")
    for cfg in ("none", "topk", "mckp", "full"):
        reps = rows[cfg]
        comp = sum(r.compliance_rate for r in reps) / len(reps)
        ratio = sum(r.compression_ratio for r in reps) / len(reps)
        rep_rate = sum(r.repeat_violation_rate for r in reps) / len(reps)
        fetches = sum(r.fetch_count for r in reps) / len(reps)
        print(f"{cfg:<7} {comp:>12.2f} {ratio:>8.2f} {rep_rate:>10.2f} {fetches:>8.1f}")

    print()
    for seed, rep_list in zip(args.seeds, zip(*[rows[c] for c in ("none", "topk", "mckp", "full")])):
        print(f"seed {seed}: " + " | ".join(r.summary() for r in rep_list))


if __name__ == "__main__":
    main()
