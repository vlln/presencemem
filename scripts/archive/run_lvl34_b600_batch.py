import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, variant):
    out = ROOT / f"results/llm/s{seed}-mckp-b600-{variant}.json"
    if out.exists(): return (seed, variant, "skip")
    extra = ["--noise-zeroed"]
    if variant == "nz3lvl": extra.append("--disable-summary")
    log = ROOT / f"logs/nzlvl-s{seed}-{variant}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", "mckp",
                             "--budget", "600", "--sessions", "7", "--out-tag", variant] + extra,
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, variant, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, v) for s in range(1, 9) for v in ("nz4lvl", "nz3lvl")]
print(f"total {len(jobs)} nz-lvl34 runs @b600", flush=True)
t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    for seed, variant, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{variant}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
