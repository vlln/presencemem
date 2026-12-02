"""评估批：seeds × 5 configs（none/topk/embed/mckp/full），并发调度。

用法：.venv/bin/python scripts/run_batch_v7.py [--tag v8] [--seeds 1-15]
结果落 results/llm/s{seed}-{cfg}-b300[-{tag}].json；日志 logs/{tag}-s{seed}-{cfg}.log。
"""

import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
SEEDS = list(range(1, 16))
CONFIGS = ["none", "topk", "embed", "mckp", "full"]
PARALLEL = 6


def run_one(seed, cfg, tag):
    log = ROOT / f"logs/{tag}-s{seed}-{cfg}.log"
    suffix = f"-{tag}" if tag not in ("", "v7") else ""
    out = ROOT / f"results/llm/s{seed}-{cfg}-b300{suffix}.json"
    if out.exists():
        return (seed, cfg, "skip")
    args = [str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", cfg, "--budget", "300"]
    if suffix:
        args += ["--out-tag", tag]
    with open(log, "w") as lf:
        rc = subprocess.run(args, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, cfg, "ok" if rc == 0 else f"rc{rc}")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v7")
    ap.add_argument("--seeds", default="1-15")
    args = ap.parse_args()
    lo, hi = args.seeds.split("-")
    seeds = list(range(int(lo), int(hi) + 1))
    (ROOT / "results/llm").mkdir(parents=True, exist_ok=True)
    (ROOT / "logs").mkdir(exist_ok=True)
    jobs = [(s, c) for s in seeds for c in CONFIGS]
    print(f"total {len(jobs)} runs, parallel {PARALLEL}, tag {args.tag}", flush=True)
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for seed, cfg, st in ex.map(lambda a: run_one(*a, args.tag), jobs):
            done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}-{cfg}: {st} "
                  f"({(time.time()-t0)/60:.0f}min)", flush=True)


if __name__ == "__main__":
    main()
