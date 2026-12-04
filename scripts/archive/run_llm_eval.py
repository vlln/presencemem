"""真 LLM 四组对照评估，结果落盘 JSON。用法：
.venv/bin/python scripts/run_llm_eval.py --seeds 1 --configs none mckp topk full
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
    p.add_argument("--seeds", type=int, nargs="+", default=[1])
    p.add_argument("--configs", nargs="+", default=["none", "topk", "mckp", "full"])
    p.add_argument("--budget", type=int, default=600)
    p.add_argument("--out", default="results/llm_eval.json")
    p.add_argument("--model", default="devin/swe-2-1")
    args = p.parse_args()

    out = []
    for seed in args.seeds:
        sc = generate_instance(seed=seed)
        for cfg in args.configs:
            print(f"[{time.strftime('%H:%M:%S')}] seed {seed} config {cfg} ...", flush=True)
            kw = {"budget": args.budget} if cfg == "mckp" else {}
            try:
                r = run_llm_evaluation(sc, cfg, model=args.model, **kw)
                rep = compute_metrics(r, sc)
                rec = {
                    "seed": seed,
                    "config": cfg,
                    "compliance_rate": rep.compliance_rate,
                    "opportunities": rep.opportunities,
                    "violations": rep.violations,
                    "compression_ratio": rep.compression_ratio,
                    "repeat_violation_rate": rep.repeat_violation_rate,
                    "usage": r.usage,
                    "sessions": [
                        {
                            "session": t.session,
                            "commands": t.commands,
                            "searches": t.searches,
                            "fetches": t.fetches,
                            "error": t.error,
                        }
                        for t in r.transcripts
                    ],
                }
            except Exception as e:
                rec = {"seed": seed, "config": cfg, "fatal": str(e)}
            out.append(rec)
            print(f"  -> compliance {rec.get('compliance_rate')} usage {rec.get('usage')}", flush=True)
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2))

    print("done ->", args.out)


if __name__ == "__main__":
    main()
