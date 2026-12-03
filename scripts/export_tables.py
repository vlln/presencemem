#!/usr/bin/env python3
"""Aggregate v10 + lf3 batches (results/llm/) and LME pilot (results/lme/)
into results/export/*.csv. Pure data reshaping; no experiment runs."""
import csv
import glob
import json
import os
import re
from statistics import mean, pstdev, stdev

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LLM = os.path.join(ROOT, "results", "llm")
LME = os.path.join(ROOT, "results", "lme")
OUT = os.path.join(ROOT, "results", "export")
os.makedirs(OUT, exist_ok=True)


def load_batch(tag, configs, budgets):
    """Return {config: {budget: [compliance_rate per seed]}}."""
    data = {c: {b: [] for b in budgets} for c in configs}
    seeds = {c: {b: set() for b in budgets} for c in configs}
    for f in sorted(glob.glob(os.path.join(LLM, f"s*-{tag}.json"))):
        name = os.path.basename(f)
        m = re.match(r"s(\d+)-(.+)-b(\d+)-" + re.escape(tag) + r"\.json", name)
        if not m:
            continue
        seed, cfg, budget = int(m.group(1)), m.group(2), int(m.group(3))
        if cfg not in data or budget not in data[cfg]:
            continue
        d = json.load(open(f))
        assert d["config"] == cfg and d["budget"] == budget, name
        data[cfg][budget].append(d["compliance_rate"])
        seeds[cfg][budget].add(seed)
    return data, seeds


def fmt(vals):
    if not vals:
        return ""
    m = mean(vals)
    sd = stdev(vals) if len(vals) > 1 else 0.0
    return m, sd, len(vals)


def write_matrix(tag, configs, budgets, outname):
    data, seeds = load_batch(tag, configs, budgets)
    path = os.path.join(OUT, outname)
    rows = []
    for cfg in configs:
        row = {"config": cfg}
        for b in budgets:
            vals = data[cfg][b]
            if vals:
                m, sd, n = fmt(vals)
                row[f"b{b}_mean"] = round(m, 4)
                row[f"b{b}_std"] = round(sd, 4)
                row[f"b{b}_n"] = n
            else:
                row[f"b{b}_mean"] = row[f"b{b}_std"] = row[f"b{b}_n"] = ""
        rows.append(row)
    cols = ["config"]
    for b in budgets:
        cols += [f"b{b}_mean", f"b{b}_std", f"b{b}_n"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path}")
    # markdown echo
    for cfg in configs:
        cells = []
        for b in budgets:
            vals = data[cfg][b]
            if vals:
                m, sd, n = fmt(vals)
                cells.append(f"{m:.2f}±{sd:.2f} (n={n})")
            else:
                cells.append("—")
        print(f"  {cfg:12s} " + " | ".join(cells))
    return data


print("== v10 ==")
v10 = write_matrix("v10", ["none", "embed", "topk", "mckp", "full"], [150, 300], "table1-v10-main.csv")
print("== lf3 ==")
lf3 = write_matrix("lf3", ["lf-naive", "lf-static", "lf-dyn", "mckp"], [150, 300], "table2-lf3-ablation.csv")

# narrative numbers
e150 = mean(v10["embed"][150]); n150 = mean(v10["none"][150]); t150 = mean(v10["topk"][150])
e300 = mean(v10["embed"][300]); n300 = mean(v10["none"][300]); t300 = mean(v10["topk"][300])
print(f"v10 b150: none {n150:.2f} / embed {e150:.2f} / topk {t150:.2f}  (embed-topk gap {t150-e150:+.2f})")
print(f"v10 b300: none {n300:.2f} / embed {e300:.2f} / topk {t300:.2f}  (embed-topk gap {t300-e300:+.2f})")
ls300 = mean(lf3["lf-static"][300]); mc300 = mean(lf3["mckp"][300])
ls150 = mean(lf3["lf-static"][150]); mc150 = mean(lf3["mckp"][150])
print(f"lf3 b300: lf-static {ls300:.2f} vs mckp-oracle {mc300:.2f} -> {ls300/mc300*100:.1f}% of oracle")
print(f"lf3 b150: lf-static {ls150:.2f} vs mckp-oracle {mc150:.2f} -> {ls150/mc150*100:.1f}% of oracle")

# ---- LME pilot ----
print("== LME pilot ==")
CONFIG_LABEL = {
    "pilot-mp-b512": "mp-512", "pilot-mp-b1024": "mp-1024", "pilot-mp-b2048": "mp-2048",
    "pilot-mp-b4096": "mp-4096", "pilot-mp-b8192": "mp-8192", "pilot-l2-only": "l2-only",
    "pilot-rag-topk-b2048": "rag-2048", "pilot-mp-gated": "mp-gated", "pilot-full-context": "full-context",
}
rows = []
for f in sorted(glob.glob(os.path.join(LME, "pilot-*.jsonl"))):
    base = os.path.basename(f).replace(".jsonl", "")
    recs = [json.loads(line) for line in open(f) if line.strip()]
    n = len(recs)
    acc = mean(1.0 if r["judge"]["correct"] else 0.0 for r in recs)
    memtok = mean(r["memory_tokens_total"] for r in recs)
    searches = mean(r["n_searches"] for r in recs)
    fetches = mean(r["n_fetches"] for r in recs)
    prompt = mean(r["usage"]["prompt"] for r in recs)
    rows.append({
        "config": CONFIG_LABEL.get(base, base), "n": n,
        "accuracy": round(acc, 4), "mem_tokens_mean": round(memtok, 1),
        "searches_mean": round(searches, 2), "fetches_mean": round(fetches, 2),
        "prompt_tokens_mean": round(prompt, 1),
    })
    print(f"  {rows[-1]['config']:14s} acc {acc:.2f} mem_tok {memtok:.0f} s/f {searches:.1f}/{fetches:.1f} (n={n})")
rows.sort(key=lambda r: -r["accuracy"])
order = ["l2-only", "mp-512", "mp-1024", "mp-2048", "mp-4096", "mp-8192", "rag-2048", "mp-gated", "full-context"]
rows.sort(key=lambda r: order.index(r["config"]) if r["config"] in order else 99)
path = os.path.join(OUT, "table3-lme-pilot.csv")
with open(path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {path}")
d = {r["config"]: r for r in rows}
if "l2-only" in d and "mp-1024" in d:
    print(f"  coverage-illusion gap: l2-only {d['l2-only']['accuracy']:.0%} vs mp-1024 {d['mp-1024']['accuracy']:.0%} "
          f"= {(d['l2-only']['accuracy']-d['mp-1024']['accuracy'])*100:.0f}pt")
