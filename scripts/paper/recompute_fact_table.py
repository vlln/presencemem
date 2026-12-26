#!/usr/bin/env python3
"""Recompute paper Table 'facts' (fact-class terminal-state accuracy) from raw data.

Authoritative source: results/longitudinal/facteval-{config}-seed{7,11,23,42,99}.json
(fact_total.hit out of fact_total.total per seed). Aggregation is scripted per defense-r1 W2:
per-seed hit rates (hit/10) -> mean and SAMPLE standard deviation (n-1) in percentage points.

Usage: python3 scripts/paper/recompute_fact_table.py
Emits a LaTeX-ready table body plus a TSV audit trail.
"""
import json
import statistics
from pathlib import Path

SEEDS = [7, 11, 23, 42, 99]
ROOT = Path(__file__).resolve().parent.parent.parent / "results" / "longitudinal"

# (config key in filenames, display name, order in paper table)
ROWS = [
    ("minimal-v3", "PresenceMem-v3 (injection-axis routing)"),
    ("letta", "letta architecture"),
    ("minimal-v4", "PresenceMem-v4 (v3 + promotion)"),
    ("minimal", "PresenceMem-v1 (semantic routing)"),
    ("minimal-v2", "PresenceMem-v2 (atomic split)"),
    ("mem0-inject", "mem0-inject"),
    ("mem0", "mem0 (faithful)"),
    ("oracle", "oracle"),
    ("none", "none"),
]


def load_hits(cfg):
    hits = []
    for s in SEEDS:
        path = ROOT / f"facteval-{cfg}-seed{s}.json"
        d = json.load(open(path))
        total = d["fact_total"]
        assert total["total"] == 10, f"{path}: unexpected denominator {total['total']}"
        hits.append(total["hit"])
    return hits


def main():
    print("% config & mean% +- std(pp) & per-seed hits (seeds 7/11/23/42/99)")
    for cfg, label in ROWS:
        hits = load_hits(cfg)
        mean = statistics.mean(hits) * 10  # hit/10 -> percentage
        std_pp = statistics.stdev([h / 10 for h in hits]) * 100  # sample std, percentage points
        print(f"{label} & ${mean:.0f}\\% \\pm {std_pp:.0f}$ & hits {hits}")


if __name__ == "__main__":
    main()
