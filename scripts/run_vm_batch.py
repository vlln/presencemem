"""词汇错配（vm）判别实验批：seeds × {topk, embed, mckp}。

用法：.venv/bin/python scripts/run_vm_batch.py [--seeds 1-10]
"""

import argparse
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
CONFIGS = ["topk", "embed", "mckp"]
PARALLEL = 4


def run_one(seed, cfg):
    out = ROOT / f"results/llm/s{seed}-{cfg}-b300-vm.json"
    if out.exists():
        return (seed, cfg, "skip")
    log = ROOT / f"logs/vm-s{seed}-{cfg}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(
            [str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", cfg,
             "--budget", "300", "--vm"],
            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
        ).returncode
    return (seed, cfg, "ok" if rc == 0 else f"rc{rc}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1-10")
    args = ap.parse_args()
    lo, hi = args.seeds.split("-")
    jobs = [(s, c) for s in range(int(lo), int(hi) + 1) for c in CONFIGS]
    print(f"total {len(jobs)} vm runs", flush=True)
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for seed, cfg, st in ex.map(lambda a: run_one(*a), jobs):
            done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}-{cfg}: {st} "
                  f"({(time.time()-t0)/60:.0f}min)", flush=True)


if __name__ == "__main__":
    main()
