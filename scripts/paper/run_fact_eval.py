"""事实类记忆终态产物正确性批跑：6 配置 × 5 seeds，fact-only 时间线。

每条运行：session_filter=[2,4,6,10,11,16]（fact-intro 必须跑，否则记忆库里没有事实），
结束后按 SessionRecord.wd 路径对 4/11/16 三个 fact-use session 的终态产物做确定性评分
（memory_packer/evaluate/fact_scoring.py，零模型裁判）。

用法：
  ./.venv/bin/python scripts/run_fact_eval.py --config minimal --seed 7      # 单条（pilot）
  ./.venv/bin/python scripts/run_fact_eval.py --workers 4                    # 全量 30 条
  ./.venv/bin/python scripts/run_fact_eval.py --workers 4 --configs minimal,oracle

落盘：results/longitudinal/facteval-{config}-seed{seed}.json
"""

import argparse
import json
import os
import sys
import tempfile
import time
import traceback

os.environ.setdefault("MEM0_TELEMETRY", "false")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from memory_packer.evaluate.longitudinal import run_longitudinal
from memory_packer.evaluate.scenario_long import FACT_TASKS, generate_long_scenario
from memory_packer.evaluate.fact_scoring import score_fact_session

FACT_SESSIONS = [2, 4, 6, 10, 11, 16]
ALL_CONFIGS = ["minimal", "oracle", "none", "mem0", "mem0-inject", "letta"]
ALL_SEEDS = [7, 11, 23, 42, 99]


def ser(o):
    if hasattr(o, "__dict__"):
        return {k: ser(v) for k, v in o.__dict__.items()}
    if isinstance(o, list):
        return [ser(x) for x in o]
    if isinstance(o, dict):
        return {k: ser(v) for k, v in o.items()}
    return o


def build_memory(config: str, project: str):
    """与 run_longitudinal_full.py 一致的实例化逻辑（抽取复用）。"""
    if config == "minimal":
        from memory_packer.minimal import MinimalMemory
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        return MinimalMemory(root, project), root
    if config == "minimal-v2":
        from memory_packer.minimal import MinimalMemory
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        return MinimalMemory(root, project, prompt_variant="v2"), root
    if config == "minimal-v3":
        from memory_packer.minimal import MinimalMemory
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        return MinimalMemory(root, project, prompt_variant="v3"), root
    if config == "minimal-v4":
        from memory_packer.minimal import MinimalMemory
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        mem = MinimalMemory(root, project, prompt_variant="v3")
        mem.promotion_enabled = True
        return mem, root
    if config in ("mem0", "mem0-inject"):
        from memory_packer.evaluate.mem0_adapter import Mem0MemorySystem
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        strategy = "none" if config == "mem0" else "query"
        return Mem0MemorySystem(root, project, inject_strategy=strategy), root
    if config == "letta":
        from memory_packer.evaluate.letta_adapter import LettaMemorySystem
        root = tempfile.mkdtemp(prefix=f"facteval-mem-{config}-")
        backend = os.environ.get("MP_LETTA_BACKEND", "library")
        return LettaMemorySystem(root, project, backend=backend), root
    return None, None  # oracle / none


def run_one(config: str, seed: int) -> dict:
    """单条运行：返回完整数据 dict（也用于落盘）。"""
    sc = generate_long_scenario(seed=seed)
    mem, audit_root = build_memory(config, sc.project)
    wdroot = tempfile.mkdtemp(prefix=f"long-wd-{config}-")
    t0 = time.time()
    err = None
    res = None
    try:
        res = run_longitudinal(
            sc, memory_config=config, memory=mem,
            workdir_root=wdroot, session_filter=FACT_SESSIONS,
        )
    except Exception:
        err = traceback.format_exc()
    wall = time.time() - t0

    # --- 终态产物评分：按 wd 路径补评分（mkdtemp 不清理，全部跑完后评分） ---
    fact_scores = {}
    if res is not None:
        for rec in res.records:
            fk = FACT_TASKS.get(rec.session)
            if not fk:
                continue
            if rec.wd and os.path.isdir(rec.wd):
                sc_result = score_fact_session(fk, rec.wd, project=sc.project)
                sc_result["session"] = rec.session
                sc_result["finished"] = rec.finished
                sc_result["error"] = rec.error
                fact_scores[fk] = sc_result
            else:
                fact_scores[fk] = {"hit": 0, "total": 0, "details": {},
                                   "error": f"wd missing for session {rec.session}",
                                   "session": rec.session}
    total_hit = sum(s.get("hit", 0) for s in fact_scores.values())
    total_total = sum(s.get("total", 0) for s in fact_scores.values())

    return {
        "config": config, "seed": seed, "scenario": sc.name, "project": sc.project,
        "wall_time": wall, "error": err,
        "fact_scores": fact_scores,
        "fact_total": {"hit": total_hit, "total": total_total,
                       "rate": total_hit / total_total if total_total else None},
        "result": ser(res) if res is not None else None,
        "audit_root": audit_root, "wdroot": wdroot,
    }


def run_and_save(config: str, seed: int, outdir: str = "results/longitudinal") -> str:
    out = os.path.join(outdir, f"facteval-{config}-seed{seed}.json")
    if os.path.exists(out):
        print(f"[skip] {config} seed{seed} already exists", flush=True)
        return out
    data = run_one(config, seed)
    os.makedirs(outdir, exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    os.replace(tmp, out)
    ft = data["fact_total"]
    print(f"[done] {config} seed{seed} wall={data['wall_time']/60:.1f}min "
          f"fact_hit={ft['hit']}/{ft['total']} err={'yes' if data['error'] else 'no'} -> {out}",
          flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--configs", default=",".join(ALL_CONFIGS))
    ap.add_argument("--seeds", default=",".join(str(s) for s in ALL_SEEDS))
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()

    if args.config and args.seed is not None:
        # 单条 pilot：前台跑，打印细节
        data = run_one(args.config, args.seed)
        print(json.dumps(data["fact_scores"], ensure_ascii=False, indent=2, default=str))
        print(f"fact_total={data['fact_total']} wall={data['wall_time']/60:.1f}min")
        if data["error"]:
            print("ERROR:", data["error"][-2000:])
        os.makedirs("results/longitudinal", exist_ok=True)
        out = f"results/longitudinal/facteval-{args.config}-seed{args.seed}.json"
        with open(out, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        print(f"saved -> {out}")
        return

    configs = args.configs.split(",")
    seeds = [int(s) for s in args.seeds.split(",")]
    jobs = [(c, s) for c in configs for s in seeds]
    print(f"batch: {len(jobs)} runs, workers={args.workers}", flush=True)

    if args.workers <= 1:
        for c, s in jobs:
            run_and_save(c, s)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(run_and_save, c, s): (c, s) for c, s in jobs}
            for fut in futs:
                pass  # 进度靠 run_and_save 内部 print
            for fut, (c, s) in futs.items():
                try:
                    fut.result()
                except Exception as e:
                    print(f"[fail] {c} seed{s}: {e}", flush=True)
    print("batch complete", flush=True)


if __name__ == "__main__":
    main()
