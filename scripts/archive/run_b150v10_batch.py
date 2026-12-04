import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
CONFIGS = ["none", "topk", "embed", "mckp", "full"]

def run_one(seed, cfg):
    out = ROOT / f"results/llm/s{seed}-{cfg}-b150-v10.json"
    if out.exists(): return (seed, cfg, "skip")
    log = ROOT / f"logs/b150v10-s{seed}-{cfg}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", cfg,
                             "--budget", "150", "--sessions", "7", "--out-tag", "v10"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, cfg, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, c) for s in range(1, 11) for c in CONFIGS]
print(f"total {len(jobs)} b150-v10 runs", flush=True)
t0 = time.time()
done = 0
with ThreadPoolExecutor(5) as ex:
    for seed, cfg, st in ex.map(lambda a: run_one(*a), jobs):
        done += 1
        print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}-{cfg}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
