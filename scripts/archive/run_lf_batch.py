import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

def run_one(seed, config):
    out = ROOT / f"results/llm/s{seed}-{config}-b300-lf2.json"
    if out.exists(): return (seed, config, "skip")
    log = ROOT / f"logs/lf2-s{seed}-{config}.log"
    with open(log, "w") as lf:
        rc = subprocess.run([str(PY), "scripts/run_one.py", "--seed", str(seed), "--config", config,
                             "--budget", "300", "--sessions", "7", "--out-tag", "lf2"],
                            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (seed, config, "ok" if rc == 0 else f"rc{rc}")

# oracle 用现有 mckp（有 kind 标签）——数据已有？v10 主批是 b600。补跑 mckp b300 作 oracle。
jobs = []
for s in range(1, 9):
    for c in ("mckp", "lf-naive", "lf-static", "lf-dyn"):
        jobs.append((s, c))
print(f"total {len(jobs)} lf2 runs", flush=True)
t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    for seed, config, st in ex.map(lambda a: run_one(*a), jobs):
        print(f"[{time.strftime('%H:%M:%S')}] s{seed}-{config}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
