"""v9 批矩阵：
1. 主批：seeds 1-10 × {none,topk,embed,mckp,full}（重测回归 + 事实多样性）
2. 事实探针：seeds 6-10 × drop {cache-layer, queue-spec}（条目级边际价值打标）

用法：.venv/bin/python scripts/run_v9_matrix.py [--phase main|probes]
"""

import argparse
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
PARALLEL = 5


def run_main(seed, cfg):
    out = ROOT / f"results/llm/s{seed}-{cfg}-b300-v9.json"
    if out.exists():
        return (seed, cfg, "skip")
    log = ROOT / f"logs/v9-s{seed}-{cfg}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(
            [str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", cfg,
             "--budget", "300", "--out-tag", "v9"],
            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, cfg, "ok" if rc == 0 else f"rc{rc}")


def run_probe(seed, key):
    out = ROOT / f"results/probes/s{seed}-drop-{key}-v9-b300.json"
    if out.exists():
        return (seed, key, "skip")
    log = ROOT / f"logs/v9probe-s{seed}-{key}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(
            [str(PY), "scripts/run_probe.py", "--seed", str(seed),
             "--mode", f"drop:{key}", "--out-tag", "v9"],
            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, key, "ok" if rc == 0 else f"rc{rc}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="main")
    args = ap.parse_args()
    t0 = time.time()
    if args.phase == "main":
        jobs = [(s, c) for s in range(1, 11) for c in ("none", "topk", "embed", "mckp", "full")]
        fn = lambda a: run_main(*a)
    else:
        jobs = [(s, k) for s in range(6, 11) for k in ("cache-layer", "queue-spec")]
        fn = lambda a: run_probe(*a)
    print(f"total {len(jobs)} v9 {args.phase} runs", flush=True)
    done = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for a, b, st in ex.map(fn, jobs):
            done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{a}-{b}: {st} "
                  f"({(time.time()-t0)/60:.0f}min)", flush=True)


if __name__ == "__main__":
    main()
