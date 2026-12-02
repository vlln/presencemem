import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, config):
    out = ROOT / f"results/llm/s{seed}-{config}-b150-lf2.json"
    if out.exists(): return (seed, config, "skip")
    log = ROOT / f"logs/lf2b150-s{seed}-{config}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", config,
                             "--budget", "150", "--sessions", "7", "--out-tag", "lf2"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, config, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, c) for s in range(1, 9) for c in ("mckp", "lf-static", "lf-dyn")]
print(f"total {len(jobs)} lf2-b150 runs", flush=True)
t0 = time.time()
with ThreadPoolExecutor(5) as ex:
    for seed, config, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{config}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
