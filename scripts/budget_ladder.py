"""预算梯度分析：聚合跨预算层的合规率（b40/b80/b150/b300 × v9/v10）。

只读已有结果文件，离线统计，不发 LLM 请求。
用法：.venv/bin/python scripts/budget_ladder.py
"""
import json
from collections import defaultdict
from pathlib import Path

def harvest():
    rows = []
    for f in sorted(Path("results/llm").glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except Exception:
            continue
        if "compliance_rate" not in d or "fatal" in d:
            continue
        rows.append({
            "file": f.name, "config": d["config"], "budget": d.get("budget"),
            "compliance": d["compliance_rate"], "seed": d["seed"],
        })
    return rows

def main():
    rows = harvest()
    # 按 (budget, config) 聚合 mckp/none/full 三配置（主战场）
    agg = defaultdict(list)
    for r in rows:
        if r["config"] in ("mckp", "none", "full", "topk", "embed"):
            agg[(r["budget"], r["config"])].append(r["compliance"])
    print(f"{'budget':>7} {'config':>7} {'n':>3} {'mean':>5}")
    for (b, c) in sorted(agg, key=lambda x: ((x[0] or 0), x[1])):
        rs = agg[(b, c)]
        if len(rs) >= 4:
            print(f"{b:>7} {c:>7} {len(rs):>3} {sum(rs)/len(rs):>5.2f}")

if __name__ == "__main__":
    main()
