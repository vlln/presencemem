import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, mode):
    tag = mode.replace(':', '-')
    out = ROOT / f"results/probes/s{seed}-{tag}-v10-b300.json"
    if out.exists(): return (seed, mode, "skip")
    log = ROOT / f"logs/v10probe-s{seed}-{tag}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_probe.py", "--seed", str(seed),
                             "--mode", mode, "--out-tag", "v10", "--sessions", "7"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, mode, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, m) for s in range(1, 6) for m in ("drop:tmp-artifacts", "level:tmp-artifacts:POINTER")]
print(f"total {len(jobs)} v10 probes", flush=True)
t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    for seed, mode, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{mode}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
