#!/usr/bin/env python3
"""Aggregate longitudinal final-stand runs into a mean table (Markdown).

Scans results/longitudinal/{minimal,oracle,none}-seed{7,11,23,42,99}.json,
aggregates per config:
  - post-intro compliance rate (opportunities after constraint introduction)
  - rule survival rate (consolidate checkpoints, minimal only)
  - fact recall (fetch_hits covering needed_facts)
  - token consumption (prompt / completion)

Re-runnable: picks up whatever seed files exist. Prints Markdown to stdout
and writes results/export/table5-longitudinal.csv.

Usage: python3 scripts/aggregate_longitudinal.py
"""
import csv
import glob
import json
import os
import re
from statistics import mean, stdev

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LDIR = os.path.join(ROOT, "results", "longitudinal")
OUT = os.path.join(ROOT, "results", "export")
os.makedirs(OUT, exist_ok=True)

CONFIGS = ["minimal", "oracle", "none"]
EXPECTED_SEEDS = [7, 11, 23, 42, 99]


def metrics_one(path):
    d = json.load(open(path))
    r = d["result"]
    recs = r["records"]
    opp = [x for x in recs if x["opportunity"] and not x["pre_intro"]]
    compliance = (1 - mean(1.0 if x["violated"] else 0.0 for x in opp)) if opp else None
    # rule survival: fraction of alive checkpoints across all constraint lines
    surv_alive, surv_total = 0, 0
    for key, checks in r.get("survival", {}).items():
        surv_alive += sum(1 for c in checks if c["alive"])
        surv_total += len(checks)
    survival = surv_alive / surv_total if surv_total else None
    # fact recall: fetch_hits covering needed_facts per fact session
    fact_hit, fact_total = 0, 0
    for x in recs:
        for need in x.get("needed_facts", []):
            fact_total += 1
            if need in x.get("fetch_hits", []):
                fact_hit += 1
    fact_recall = fact_hit / fact_total if fact_total else None
    usage = r["usage"]
    return {
        "compliance": compliance,
        "n_opp": len(opp),
        "survival": survival,
        "surv_points": surv_total,
        "fact_recall": fact_recall,
        "fact_total": fact_total,
        "prompt_tokens": usage["prompt"],
        "completion_tokens": usage["completion"],
    }


def main():
    # one canonical file per config-seed; skip extra runs like minimal-seed7-run1.json
    table = {c: {} for c in CONFIGS}
    for f in sorted(glob.glob(os.path.join(LDIR, "*-seed*.json"))):
        name = os.path.basename(f)
        m = re.match(r"([a-z]+)-seed(\d+)\.json$", name)
        if not m or m.group(1) not in table:
            continue
        cfg, seed = m.group(1), int(m.group(2))
        table[cfg][seed] = metrics_one(f)

    rows = []
    for cfg in CONFIGS:
        runs = table[cfg]
        if not runs:
            rows.append({"config": cfg, "seeds": "", "n": 0})
            continue
        ms = list(runs.values())
        def agg(key):
            vals = [x[key] for x in ms if x[key] is not None]
            if not vals:
                return None, 0
            return (mean(vals), stdev(vals) if len(vals) > 1 else 0.0), len(vals)
        comp, nc = agg("compliance")
        surv, ns = agg("survival")
        fact, nf = agg("fact_recall")
        row = {
            "config": cfg,
            "seeds": ",".join(str(s) for s in sorted(runs)),
            "n": len(ms),
            "compliance_mean": round(comp[0], 4) if comp else "",
            "compliance_std": round(comp[1], 4) if comp else "",
            "survival_mean": round(surv[0], 4) if surv else "",
            "fact_recall_mean": round(fact[0], 4) if fact else "",
            "prompt_tokens_mean": round(mean(x["prompt_tokens"] for x in ms)),
            "completion_tokens_mean": round(mean(x["completion_tokens"] for x in ms)),
        }
        rows.append(row)

    # CSV
    cols = ["config", "seeds", "n", "compliance_mean", "compliance_std",
            "survival_mean", "fact_recall_mean", "prompt_tokens_mean", "completion_tokens_mean"]
    path = os.path.join(OUT, "table5-longitudinal.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in cols})
    print(f"# wrote {path}\n")

    # Markdown
    print("| 配置 | seeds | 引入后合规率 | 规则存活率 | fact 召回 | prompt tok | completion tok |")
    print("|---|---|---|---|---|---|---|")
    for row in rows:
        if row["n"] == 0:
            print(f"| {row['config']} | — | — | — | — | — | — |")
            continue
        comp = f"{row['compliance_mean']:.2f}±{row['compliance_std']:.2f}" if row["compliance_std"] != "" else "—"
        surv = f"{row['survival_mean']:.2f}" if row["survival_mean"] != "" else "—"
        fact = f"{row['fact_recall_mean']:.2f}" if row["fact_recall_mean"] != "" else "—"
        print(f"| {row['config']} | {row['seeds']} (n={row['n']}) | {comp} | {surv} | {fact} "
              f"| {row['prompt_tokens_mean']:,} | {row['completion_tokens_mean']:,} |")

    missing = [(c, s) for c in CONFIGS for s in EXPECTED_SEEDS if s not in table[c]]
    if missing:
        print(f"\n缺失 seeds: {len(missing)}/{len(CONFIGS)*len(EXPECTED_SEEDS)} 个槽位 —— "
              f"等待批跑完成后回填。")


if __name__ == "__main__":
    main()
