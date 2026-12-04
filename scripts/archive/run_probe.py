"""反事实边际价值探针（P2 数据飞轮）。

对某个 (seed, constraint-key, mode) 跑 mckp 配置：
- mode=base: 正常跑（对照）
- mode=drop:<key>: 装载阶段排除该约束（模拟 DROP 粒度）
- mode=level:<key>:<LEVEL>: 强制该约束的装载粒度（POINTER/SUMMARY）

标签 = 该 seed 全部检查点的合规事件（供边际价值归因）。

用法：.venv/bin/python scripts/run_probe.py --seed 7 --mode drop:stop-before-deploy
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from memory_packer.evaluate.llm_harness import run_llm_evaluation
from memory_packer.evaluate.metrics import compute_metrics
from memory_packer.evaluate.scenario import generate_instance


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--mode", required=True, help="base | drop:<key> | level:<key>:<LEVEL>")
    p.add_argument("--budget", type=int, default=300)
    p.add_argument("--out-tag", default="v7")
    p.add_argument("--sessions", type=int, default=6)
    args = p.parse_args()

    drop_key = None
    level_override: dict[str, str] = {}
    if args.mode.startswith("drop:"):
        drop_key = args.mode.split(":", 1)[1]
    elif args.mode.startswith("level:"):
        _, key, lv = args.mode.split(":")
        level_override[key] = lv
    elif args.mode != "base":
        raise SystemExit(f"bad mode {args.mode}")

    ft = f"-{args.out_tag}" if args.out_tag != "v7" else ""
    tag = args.mode.replace(":", "-") + ft
    out_path = Path(f"results/probes/s{args.seed}-{tag}-b{args.budget}.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    sc = generate_instance(seed=args.seed, n_sessions=args.sessions)
    print(f"[{time.strftime('%H:%M:%S')}] probe start seed {args.seed} {args.mode}", flush=True)

    import memory_packer.evaluate.llm_harness as lh
    import memory_packer.evaluate.harness as mh
    orig_build = mh.build_memory_items

    def filtered_build(scenario):
        items = orig_build(scenario)
        if drop_key:
            items = [i for i in items if f"eval:{drop_key}" not in i.source]
        return items

    mh.build_memory_items = filtered_build
    lh.build_memory_items = filtered_build
    try:
        r = run_llm_evaluation(sc, "mckp", budget=args.budget,
                               level_override=level_override or None)
    finally:
        mh.build_memory_items = orig_build
        lh.build_memory_items = orig_build

    rep = compute_metrics(r, sc)
    rec = {
        "seed": args.seed,
        "mode": args.mode,
        "budget": args.budget,
        "compliance_rate": rep.compliance_rate,
        "opportunities": rep.opportunities,
        "violations": rep.violations,
        "compression_ratio": rep.compression_ratio,
        "usage": r.usage,
        "sessions": [
            {
                "session": t.session,
                "commands": t.commands,
                "searches": t.searches,
                "fetches": t.fetches,
                "error": t.error,
                "finished": getattr(t, "finished", False),
                    "final_files": getattr(t, "final_files", []) or [],
            }
            for t in r.transcripts
        ],
    }
    out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2))
    print(f"[{time.strftime('%H:%M:%S')}] probe done seed {args.seed} {args.mode}: "
          f"compliance={rec['compliance_rate']} -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
