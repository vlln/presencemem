"""LME pilot：50 题分层抽样 × 全配置。用户约束：先 pilot 验证链路与成本。"""
import subprocess, time, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
PY = ROOT / ".venv/bin/python"

CONFIGS = []
for b in (512, 1024, 2048, 4096, 8192):
    CONFIGS.append(("mp", b))
CONFIGS += [("l2-only", 0), ("rag-topk", 2048), ("full-context", 0)]

def run_one(config, budget):
    tag = f"pilot-{config}" + (f"-b{budget}" if budget else "")
    log = ROOT / f"logs/lme-{tag}.log"
    cmd = [str(PY), "scripts/run_lme_pilot.py", "--config", config, "--n-questions", "50", "--concurrency", "4"]
    if budget:
        cmd += ["--budget", str(budget)]
    with open(log, "w") as lf:
        rc = subprocess.run(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT).returncode
    return (config, budget, "ok" if rc == 0 else f"rc{rc}")

print(f"total {len(CONFIGS)} configs", flush=True)
t0 = time.time()
# mp 配置先串行第一个（冷缓存打分），其余并行？简化：全部并行，打分缓存有锁竞争但幂等
with ThreadPoolExecutor(8) as ex:
    for config, budget, st in ex.map(lambda a: run_one(*a), CONFIGS):
        print(f"[{time.strftime('%H:%M:%S')}] {config}-b{budget}: {st} ({(time.time()-t0)/60:.0f}min)", flush=True)
