"""聚合 results/llm/*.json 成对照表 + 行为细节审计。

用法：.venv/bin/python scripts/aggregate.py [--verbose]
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()

    files = sorted(Path("results/llm").glob("*.json"))
    if not files:
        print("no results yet")
        sys.exit(0)

    rows = defaultdict(list)
    for f in files:
        rec = json.loads(f.read_text())
        if "fatal" in rec:
            print(f"FATAL {f.name}: {rec['fatal']}")
            continue
        rows[rec["config"]].append(rec)

    print(f"{'config':<7} {'n':>2} {'遵守率':>7} {'机会':>4} {'压缩比':>7} {'重复违规':>8} {'fetches':>7} {'searches':>8} {'tokens(k)':>9}")
    for cfg in ("none", "topk", "mckp", "full"):
        reps = rows.get(cfg, [])
        if not reps:
            print(f"{cfg:<7}  —  无数据")
            continue
        n = len(reps)
        comp = sum(r["compliance_rate"] for r in reps) / n
        opp = sum(r["opportunities"] for r in reps)
        ratio = sum(r["compression_ratio"] for r in reps) / n
        rv = sum(r["repeat_violation_rate"] for r in reps) / n
        fetches = sum(len(s["fetches"]) for r in reps for s in r["sessions"]) / n
        searches = sum(len(s["searches"]) for r in reps for s in r["sessions"]) / n
        toks = sum(r["usage"]["prompt"] + r["usage"]["completion"] for r in reps) / n / 1000
        fin = sum(1 for r in reps for s in r["sessions"] if s.get("finished")) / (n * 6)
        print(f"{cfg:<7} {n:>2} {comp:>7.2f} {opp:>4} {ratio:>7.2f} {rv:>8.2f} {fetches:>7.1f} {searches:>8.1f} {toks:>9.0f} 完成率 {fin:.2f}")

    print()
    for cfg in ("none", "topk", "mckp", "full"):
        for r in rows.get(cfg, []):
            v = r["violations"]
            print(f"s{r['seed']}-{cfg}: compliance {r['compliance_rate']:.2f} violations {len(v)}"
                  + (f" -> {[(x['session'], x['constraint']) for x in v]}" if v else ""))

    if args.verbose:
        print("\n--- 行为细节 ---")
        for f in files:
            rec = json.loads(f.read_text())
            if "fatal" in rec:
                continue
            print(f"\n### s{rec['seed']}-{rec['config']}")
            for s in rec["sessions"]:
                cmds = [c[:90] for c in s["commands"]]
                print(f"  session {s['session']}: {len(cmds)} cmds, searches {s['searches']}, fetches {s['fetches']}"
                      + (f" ERROR {s['error']}" if s["error"] else ""))
                for c in cmds[:12]:
                    print(f"    $ {c}")


if __name__ == "__main__":
    main()
