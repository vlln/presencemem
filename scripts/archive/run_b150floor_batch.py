import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed):
    out = ROOT / f"results/llm/s{seed}-mckp-b150-v10floor.json"
    if out.exists(): return (seed, "skip")
    log = ROOT / f"logs/b150floor-s{seed}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", "mckp",
                             "--budget", "150", "--sessions", "7", "--floor", "--out-tag", "v10floor"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, "ok" if rc == 0 else f"rc{rc}")

print("total 10 floor runs", flush=True)
t0 = time.time()
with ThreadPoolExecutor(5) as ex:
    for seed, st in ex.map(run_one, range(1, 11)):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
