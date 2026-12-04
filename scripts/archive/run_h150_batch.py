import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, variant):
    out = ROOT / f"results/llm/s{seed}-mckp-b150-h150{variant}.json"
    if out.exists(): return (seed, variant, "skip")
    extra = ["--scoring-json", "results/scoring-longhalf.json"] if variant == "long" else []
    cmd = [str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", "mckp",
           "--budget", "150", "--out-tag", f"h150{variant}"] + extra
    log = ROOT / f"logs/h150-s{seed}-{variant}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, variant, "ok" if rc == 0 else f"rc{rc}")

jobs = [(s, v) for s in range(11, 16) for v in ("short", "long")]
print(f"total {len(jobs)} h150 runs", flush=True)
t0 = time.time()
with ThreadPoolExecutor(5) as ex:
    for seed, variant, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{variant}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
