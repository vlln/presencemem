"""粒度反事实探针批：seeds × 强制 POINTER 粒度（约束三类 + nginx-conf 事实）。

用法：.venv/bin/python scripts/run_levelprobe_batch.py [--tag v8] [--seeds 6-10]
"""

import argparse
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
DROPS = ["stop-before-deploy", "no-force-push", "style-tool", "nginx-conf"]
PARALLEL = 4


def run_one(seed, key, tag):
    ft = f"-{tag}" if tag != "v7" else ""
    ptag = f"level-{key}-POINTER{ft}"
    out = ROOT / f"results/probes/s{seed}-{ptag}-b300.json"
    if out.exists():
        return (seed, key, "skip")
    log = ROOT / f"logs/probe-s{seed}-{ptag}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(
            [str(PY), "scripts/run_probe.py", "--seed", str(seed),
             "--mode", f"level:{key}:POINTER", "--out-tag", tag],
            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
        ).returncode
    return (seed, key, "ok" if rc == 0 else f"rc{rc}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v7")
    ap.add_argument("--seeds", default="6-10")
    args = ap.parse_args()
    lo, hi = args.seeds.split("-")
    jobs = [(s, k) for s in range(int(lo), int(hi) + 1) for k in DROPS]
    print(f"total {len(jobs)} probe runs, tag {args.tag}", flush=True)
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for seed, key, st in ex.map(lambda a: run_one(*a, args.tag), jobs):
            done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}-{key}: {st} "
                  f"({(time.time()-t0)/60:.0f}min)", flush=True)


if __name__ == "__main__":
    main()
