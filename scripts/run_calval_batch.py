"""校准验证批（B2）：
- cal: seeds 11-15 mckp b300 with calibrated scoring（heldout）
- sweep: seeds 11-15 × budget 150 × {hand, cal}

用法：.venv/bin/python scripts/run_calval_batch.py
"""

import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
CAL = "results/scoring-calibrated.json"
PARALLEL = 5


def run_one(args):
    seed, tag, extra = args
    out = ROOT / f"results/llm/s{seed}-mckp-b300-{tag}.json" if tag == "cal" \
        else ROOT / f"results/llm/s{seed}-mckp-b150-{tag}.json"
    if out.exists():
        return (seed, tag, "skip")
    budget = "300" if tag == "cal" else "150"
    cmd = [str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", "mckp",
           "--budget", budget, "--out-tag", tag] + extra
    log = ROOT / f"logs/calval-s{seed}-{tag}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, tag, "ok" if rc == 0 else f"rc{rc}")


def main():
    jobs = []
    for seed in range(11, 16):
        jobs.append((seed, "cal", ["--scoring-json", CAL]))
        jobs.append((seed, "calb150", ["--scoring-json", CAL]))
        jobs.append((seed, "handb150", []))
    print(f"total {len(jobs)} calval runs", flush=True)
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for seed, tag, st in ex.map(run_one, jobs):
            done += 1
            print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}-{tag}: {st} "
                  f"({(time.time()-t0)/60:.0f}min)", flush=True)


if __name__ == "__main__":
    main()
