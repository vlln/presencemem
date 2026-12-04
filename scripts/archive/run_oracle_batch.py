import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed):
    out = ROOT / f"results/llm/s{seed}-oracle-b300-v8.json"
    if out.exists(): return (seed, "skip")
    log = ROOT / f"logs/oracle-s{seed}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed),
                             "--config", "oracle", "--budget", "300", "--out-tag", "v8"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, "ok" if rc == 0 else f"rc{rc}")

t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    for seed, st in ex.map(run_one, range(1, 11)):
        print(f"[{time.strftime('%H:%M:%S')}] oracle s{seed}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
