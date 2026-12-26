"""mem0 接入纵向装置的冒烟验证：style-tool 线索 5 个 fmt session（3/8/13/18/23）。

用法：
  ./.venv/bin/python scripts/smoke_mem0.py [--config mem0|mem0-inject] [--seed 7]

验证点：
1. 写入：session 3 结束后 mem0.add 是否抽取出"用 good_tool 不用 bad_tool"的纠错
2. 检索：session 8 前直接对 mem0 做 search("formatting ruff black") 是否命中
3. 行为：agent 链路是否跑通（bash/memory 工具调用、done）
4. 落盘：mem0 抽取的记忆原文样例 + 每 session 记录 → results/longitudinal/smoke-mem0-*.json
"""

import argparse
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from memory_packer.evaluate.longitudinal import run_longitudinal
from memory_packer.evaluate.scenario_long import generate_long_scenario
from memory_packer.evaluate.mem0_adapter import Mem0MemorySystem

FMT_SESSIONS = [3, 8, 13, 18, 23]


def ser(o):
    if hasattr(o, "__dict__"):
        return {k: ser(v) for k, v in o.__dict__.items()}
    if isinstance(o, list):
        return [ser(x) for x in o]
    if isinstance(o, dict):
        return {k: ser(v) for k, v in o.items()}
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="mem0", choices=["mem0", "mem0-inject"])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sessions", default="3,8,13,18,23")
    args = ap.parse_args()
    sessions = [int(x) for x in args.sessions.split(",")]

    sc = generate_long_scenario(seed=args.seed)
    print(f"scenario={sc.name} bad={sc.bad_tool} good={sc.good_tool} config={args.config}")

    root = tempfile.mkdtemp(prefix=f"mem0smoke-{args.config}-")
    strategy = "none" if args.config == "mem0" else "query"
    memsys = Mem0MemorySystem(root, sc.project, inject_strategy=strategy)
    print(f"mem0 root={root}")

    wdroot = tempfile.mkdtemp(prefix=f"mem0smoke-wd-")
    t0 = time.time()
    res = run_longitudinal(
        sc, memory_config=args.config, memory=memsys,
        workdir_root=wdroot, session_filter=sessions,
    )
    wall = time.time() - t0

    # --- 验证点 1：写入抽取 ---
    print("\n===== 1. mem0 写入抽取审计（add 返回值） =====")
    for i, audit in enumerate(memsys.add_audit):
        items = audit.get("results", [])
        print(f"[consolidate #{i+1}] {len(items)} events")
        for it in items:
            print(f"  {it.get('event','?'):7s} {it.get('memory','')[:120]}")
        if audit.get("error"):
            print(f"  ERROR: {audit['error']}")

    # --- 验证点 2：检索命中纠错 ---
    print("\n===== 2. 检索验证（search 'formatting rules'） =====")
    rows = memsys.search(f"formatting {sc.good_tool} {sc.bad_tool} rules", k=5)
    for r in rows:
        print(f"  score={r.get('score')} {r.get('content','')[:120]}")
    correction_hit = any(
        sc.good_tool in str(r.get("content", "")) or sc.bad_tool in str(r.get("content", ""))
        for r in rows
    )
    print(f"correction_hit={correction_hit}")

    # --- 全量记忆库当前态 ---
    print("\n===== 3. 全量记忆库（get_all） =====")
    print(memsys.all_memories_text()[:3000] or "(empty)")

    # --- 验证点 4：行为链 ---
    print("\n===== 4. session 记录 =====")
    for rec in res.records:
        print(f"s{rec.session} kind={rec.kind} finished={rec.finished} err={rec.error} "
              f"searches={rec.searches} opp={rec.opportunity} violated={rec.violated} "
              f"detail={rec.violation_detail!r} l1_chars={rec.l1_chars}")
        print(f"    cmds: {rec.commands[:6]}")
    print(f"\nmetrics: {json.dumps(res.metrics(), ensure_ascii=False, default=str)[:800]}")
    print(f"\nwall={wall/60:.1f}min usage={res.usage}")

    # --- 落盘 ---
    os.makedirs("results/longitudinal", exist_ok=True)
    out = f"results/longitudinal/smoke-{args.config}-seed{args.seed}.json"
    data = {
        "config": args.config, "seed": args.seed, "scenario": sc.name,
        "wall_time": wall, "result": ser(res),
        "add_audit": ser(memsys.add_audit),
        "memories_final": memsys.all_memories_text(),
        "retrieval_probe": ser(rows),
        "correction_hit": correction_hit,
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"saved -> {out}")


if __name__ == "__main__":
    main()
