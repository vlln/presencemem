import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"
BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 200

def run_one(seed, variant):
    out = ROOT / f"results/llm/s{seed}-mckp-b{BUDGET}-{variant}.json"
    if out.exists(): return (seed, variant, "skip")
    extra = ["--disable-summary"] if variant == "s3lvl" else []
    log = ROOT / f"logs/lvl34-s{seed}-{variant}-b{BUDGET}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", "mckp",
                             "--budget", str(BUDGET), "--sessions", "7", "--out-tag", variant] + extra,
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, variant, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, v) for s in range(1, 11) for v in ("s4lvl", "s3lvl")]
print(f"total {len(jobs)} lvl34 runs @b{BUDGET}", flush=True)
t0 = time.time()
with ThreadPoolExecutor(5) as ex:
    for seed, variant, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{variant}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
