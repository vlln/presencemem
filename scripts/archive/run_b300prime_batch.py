"""primed retrieval 对照批次：topk 配置 + 系统提示通用记忆存在提示。

对照设计（uu 机制判别实验）：
- 条件 = 与 v10 b300 topk 完全相同（检索装载、记忆库、场景、seed 族），
  唯一差异是系统提示里加入一句通用的"记忆系统可能存有长期生效的行为规则"提示。
- 结果文件：results/llm/s{seed}-topk-b300-v10-prime.json
  （沿用 v10 标签 + -prime 后缀，标记它与 v10 批次同配置族、同 seed）。
- seed 与 v10 批次一致：1..10。

判别逻辑：
- 若 primed  agents 在违规会话中开始检索且合规率追平 mckp，
  则 uu（无法 conceive 类别）需要限定——通用提示足以唤起检索。
- 若 primed  agents 仍不检索、或检索了但合规率仍低，
  则结构性零检索主张增强——问题不在"不知道有记忆"，而在更深的类别缺失。
"""

import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent  # scripts/archive/x.py → repo root
PY = ROOT / ".venv/bin/python"


def run_one(seed):
    out = ROOT / f"results/llm/s{seed}-topk-b300-v10-prime.json"
    if out.exists():
        return (seed, "skip")
    log = ROOT / f"logs/b300prime-s{seed}.log"
    with open(log, "w") as lf:
        rc = subprocess.run(
            [str(PY), "scripts/archive/run_one.py", "--seed", str(seed),
             "--config", "topk", "--budget", "300", "--sessions", "7",
             "--out-tag", "v10", "--prime"],
            cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
        ).returncode
    return (seed, "ok" if rc == 0 else f"rc{rc}")


jobs = list(range(1, 11))
print(f"total {len(jobs)} primed b300 runs", flush=True)
t0 = time.time()
done = 0
with ThreadPoolExecutor(5) as ex:
    for seed, st in ex.map(run_one, jobs):
        done += 1
        print(f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} s{seed}: {st} "
              f"({(time.time() - t0) / 60:.0f}min)", flush=True)
