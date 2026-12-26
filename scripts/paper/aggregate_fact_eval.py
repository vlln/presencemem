"""汇总 facteval-*.json 成 results/FACT-EVAL.md 的数据表与机读 JSON。

用法：./.venv/bin/python scripts/aggregate_fact_eval.py
输出：results/fact-eval-aggregate.json（机读）+ stdout 打印 markdown 表格片段
（FACT-EVAL.md 的分析文字由人工/agent 补写，本脚本只管数据）。
"""

import glob
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

CONFIGS = ["minimal", "minimal-v3", "letta", "minimal-v2", "minimal-v4",
           "mem0-inject", "mem0", "oracle", "none"]
SEEDS = [7, 11, 23, 42, 99]
FACTS = ["nginx-conf", "cache-layer", "queue-spec"]
FACT_TOTALS = {"nginx-conf": 4, "cache-layer": 3, "queue-spec": 3}


def load_runs():
    runs = {}
    for path in sorted(glob.glob("results/longitudinal/facteval-*.json")):
        with open(path) as f:
            d = json.load(f)
        runs[(d["config"], d["seed"])] = d
    return runs


def rescore(runs):
    """用当前 fact_scoring 代码对保存的 wd 路径重评分（评分器迭代后免重跑 LLM）。
    wd 目录已消失的记录保留原评分。"""
    from memory_packer.evaluate.fact_scoring import score_fact_session
    n_rescored = 0
    for (cfg, seed), d in runs.items():
        if not d.get("result"):
            continue
        proj = d.get("project", "")
        for rec in d["result"]["records"]:
            fk = {"4": "nginx-conf", "11": "cache-layer", "16": "queue-spec"}.get(
                str(rec.get("session")))
            if not fk or not rec.get("wd") or not os.path.isdir(rec["wd"]):
                continue
            # tmp workspaces are cleaned by the OS; an empty dir is not evidence of 0 hits
            try:
                if not os.listdir(rec["wd"]):
                    continue
            except OSError:
                continue
            sc = score_fact_session(fk, rec["wd"], project=proj)
            sc["session"] = rec["session"]
            sc["finished"] = rec.get("finished")
            sc["error"] = rec.get("error")
            d.setdefault("fact_scores", {})[fk] = sc
            n_rescored += 1
        fs = d.get("fact_scores", {})
        th = sum(s.get("hit", 0) for s in fs.values())
        tt = sum(s.get("total", 0) for s in fs.values())
        d["fact_total"] = {"hit": th, "total": tt, "rate": th / tt if tt else None}
    return n_rescored


def agg(runs):
    """config -> fact -> {hit_rates: [...], mean, std, n} + overall。"""
    out = {}
    for cfg in CONFIGS:
        per_fact = {}
        all_rates = []
        detail_totals = {}
        for fk in FACTS:
            rates, hits = [], []
            criterion_hits = {}
            for seed in SEEDS:
                d = runs.get((cfg, seed))
                if not d:
                    continue
                s = (d.get("fact_scores") or {}).get(fk)
                if not s or s.get("total") == 0:
                    continue
                total = s.get("total") or FACT_TOTALS[fk]
                rates.append(s["hit"] / total)
                hits.append((seed, s["hit"], total))
                for ck, cv in (s.get("details") or {}).items():
                    if ck.startswith("_"):
                        continue
                    criterion_hits.setdefault(ck, []).append(bool(cv))
            if rates:
                per_fact[fk] = {
                    "mean": statistics.mean(rates),
                    "std": statistics.stdev(rates) if len(rates) > 1 else 0.0,
                    "n": len(rates),
                    "hit_detail": hits,
                    "criterion_hit_rate": {
                        ck: sum(v) / len(v) for ck, v in criterion_hits.items()
                    },
                }
                all_rates.extend(rates)
        # Paper convention: per-seed rate = (hit over all 3 fact tasks) / 10;
        # report mean and sample std (n-1) over the 5 seeds.
        seed_rates = []
        for seed in SEEDS:
            d = runs.get((cfg, seed))
            fs = (d or {}).get("fact_scores") or {}
            hit = sum((fs.get(fk) or {}).get("hit", 0) for fk in FACTS)
            total = sum((fs.get(fk) or {}).get("total", 0) for fk in FACTS)
            if total:
                seed_rates.append(hit / total)
        overall = {
            "mean": statistics.mean(seed_rates) if seed_rates else None,
            "std": statistics.stdev(seed_rates) if len(seed_rates) > 1 else 0.0,
            "n": len(seed_rates),
            "hit_detail": [
                (s, sum(((runs.get((cfg, s)) or {}).get("fact_scores") or {}).get(fk, {}).get("hit", 0) for fk in FACTS))
                for s in SEEDS if (cfg, s) in runs
            ],
        }
        # 记忆检索召回（fact_recall）与 wall time 顺带汇总
        recall, walls, errors = [], [], 0
        for seed in SEEDS:
            d = runs.get((cfg, seed))
            if not d or not d.get("result"):
                continue
            walls.append(d.get("wall_time", 0))
            if d.get("error"):
                errors += 1
            m = None
            try:
                recs = d["result"]["records"]
                fact_recs = [r for r in recs if r.get("needed_facts")]
                hitn = sum(1 for r in fact_recs if r.get("fetch_hits"))
                recall.append((hitn, len(fact_recs)))
            except Exception:
                pass
        out[cfg] = {"per_fact": per_fact, "overall": overall,
                    "recall": recall, "wall_mean_min": (statistics.mean(walls) / 60) if walls else None,
                    "errors": errors}
    return out


def md_table(data) -> str:
    lines = []
    lines.append("| 配置 | nginx-conf (s4, /4) | cache-layer (s11, /3) | queue-spec (s16, /3) | 总细节准确率 |")
    lines.append("|---|---|---|---|---|")
    for cfg in CONFIGS:
        row = data.get(cfg)
        if not row:
            continue
        cells = [cfg]
        for fk in FACTS:
            pf = row["per_fact"].get(fk)
            if pf:
                cells.append(f"{pf['mean']*100:.0f}% ± {pf['std']*100:.0f} (n={pf['n']})")
            else:
                cells.append("—")
        ov = row["overall"]
        if ov["mean"] is not None:
            cells.append(f"**{ov['mean']*100:.0f}% ± {ov['std']*100:.0f}** (n={ov['n']})")
        else:
            cells.append("—")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def criterion_table(data) -> str:
    """每个判别点 × 配置的命中率矩阵。"""
    rows = []
    for fk in FACTS:
        keys = []
        for cfg in CONFIGS:
            pf = data.get(cfg, {}).get("per_fact", {}).get(fk)
            if pf:
                for ck in pf["criterion_hit_rate"]:
                    if ck not in keys:
                        keys.append(ck)
        rows.append(f"\n**{fk}** 判别点命中率：\n")
        rows.append("| 判别点 | " + " | ".join(CONFIGS) + " |")
        rows.append("|---|" + "---|" * len(CONFIGS))
        for ck in keys:
            cells = [ck]
            for cfg in CONFIGS:
                pf = data.get(cfg, {}).get("per_fact", {}).get(fk)
                v = (pf or {}).get("criterion_hit_rate", {}).get(ck)
                cells.append(f"{v*100:.0f}%" if v is not None else "—")
            rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def main():
    # imported lazily so the module can be imported without package install
    runs = load_runs()
    missing = [(c, s) for c in CONFIGS for s in SEEDS if (c, s) not in runs]
    print(f"loaded {len(runs)} runs; missing {len(missing)}: {missing}")
    n = 0
    if "--rescore" in sys.argv:
        n = rescore(runs)
        print(f"rescored {n} fact-use session artifacts from preserved wds")
    else:
        print("using stored fact_scores snapshots (pass --rescore to re-score live wds)")
    data = agg(runs)
    os.makedirs("results", exist_ok=True)
    with open("results/fact-eval-aggregate.json", "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print()
    print(md_table(data))
    print()
    print(criterion_table(data))
    print()
    for cfg in CONFIGS:
        row = data.get(cfg, {})
        print(f"{cfg}: recall={row.get('recall')} wall_mean={row.get('wall_mean_min')}min errors={row.get('errors')}")
    print("\nsaved -> results/fact-eval-aggregate.json")


if __name__ == "__main__":
    main()
