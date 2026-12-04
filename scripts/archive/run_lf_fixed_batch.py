import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, config, budget):
    out = ROOT / f"results/llm/s{seed}-{config}-b{budget}-lf3.json"
    if out.exists(): return (seed, config, budget, "skip")
    log = ROOT / f"logs/lf3-s{seed}-{config}-b{budget}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", config,
                             "--budget", str(budget), "--sessions", "7", "--out-tag", "lf3"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, config, budget, "ok" if rc == 0 else f"rc{rc}")

jobs = []
for budget in (300, 150):
    for s in range(1, 9):
        for c in ("mckp", "lf-naive", "lf-static", "lf-dyn"):
            jobs.append((s, c, budget))
print(f"total {len(jobs)} lf3 fixed runs", flush=True)
t0 = time.time()
with ThreadPoolExecutor(6) as ex:
    for seed, config, budget, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{config}-b{budget}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
