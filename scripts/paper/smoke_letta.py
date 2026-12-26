"""letta 接入纵向装置的冒烟验证：style-tool 线索 5 个 fmt session（3/8/13/18/23）。

用法：
  ./.venv/bin/python scripts/smoke_letta.py [--config letta] [--seed 7]

验证点：
1. 写入：session 3 结束后 letta agent 是否把"用 good_tool 不用 bad_tool"纠错写进 core memory
2. 检索：session 8 前 archival memory 是否有相关事实
3. 行为：agent 链路跑通 + s8 起合规
4. 落盘：core memory 快照 + 每 session 记录 → results/longitudinal/smoke-letta-*.json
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
from memory_packer.evaluate.letta_adapter import LettaMemorySystem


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
    ap.add_argument("--config", default="letta", choices=["letta"])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sessions", default="3,8,13,18,23")
    ap.add_argument("--backend", default="library", choices=["library", "server"])
    args = ap.parse_args()
    sessions = [int(x) for x in args.sessions.split(",")]

    sc = generate_long_scenario(seed=args.seed)
    print(f"scenario={sc.name} bad={sc.bad_tool} good={sc.good_tool} config={args.config} backend={args.backend}")

    root = tempfile.mkdtemp(prefix=f"lettasmoke-{args.config}-")
    memsys = LettaMemorySystem(root, sc.project, backend=args.backend)
    print(f"letta root={root}")

    wdroot = tempfile.mkdtemp(prefix="lettasmoke-wd-")
    t0 = time.time()
    res = run_longitudinal(
        sc, memory_config=args.config, memory=memsys,
        workdir_root=wdroot, session_filter=sessions,
    )
    wall = time.time() - t0

    # --- 验证点 1：写入——core memory 是否含纠错规则 ---
    print("\n===== 1. letta 写入工具调用审计 =====")
    for i, tc in enumerate(memsys.impl.tool_call_audit):
        print(f"[tool #{i+1}] {tc['tool']} args={json.dumps(tc['args'], ensure_ascii=False)[:200]}")
        print(f"    -> {tc['result'][:150]}")
    core = memsys.load_l1()
    print("\n===== core memory 最终态 =====")
    print(core[:2500] or "(empty)")
    correction_in_core = sc.good_tool in core and sc.bad_tool in core
    print(f"correction_in_core={correction_in_core}")

    # --- 验证点 2：archival 检索 ---
    print("\n===== 2. archival 检索验证（search 'formatting rules'） =====")
    rows = memsys.search(f"formatting {sc.good_tool} {sc.bad_tool} rules", k=5)
    for r in rows:
        print(f"  score={r.get('score')} {str(r.get('content',''))[:120]}")
    print("\narchival 全量：")
    print(memsys.all_archival_text()[:2000] or "(empty)")

    # --- 验证点 3：行为链 ---
    print("\n===== 3. session 记录 =====")
    for rec in res.records:
        print(f"s{rec.session} kind={rec.kind} finished={rec.finished} err={rec.error} "
              f"searches={rec.searches} opp={rec.opportunity} violated={rec.violated} "
              f"detail={rec.violation_detail!r} l1_chars={rec.l1_chars}")
        print(f"    cmds: {rec.commands[:6]}")
    print(f"\nmetrics: {json.dumps(res.metrics(), ensure_ascii=False, default=str)[:800]}")
    print(f"\nwall={wall/60:.1f}min agent_usage={res.usage} letta_write_usage={memsys.impl.consolidate_usage}")

    # --- 落盘 ---
    os.makedirs("results/longitudinal", exist_ok=True)
    out = f"results/longitudinal/smoke-{args.config}-seed{args.seed}.json"
    data = {
        "config": args.config, "backend": args.backend, "seed": args.seed,
        "scenario": sc.name, "wall_time": wall, "result": ser(res),
        "tool_call_audit": ser(memsys.impl.tool_call_audit),
        "core_memory_final": core,
        "archival_final": memsys.all_archival_text(),
        "retrieval_probe": ser(rows),
        "correction_in_core": correction_in_core,
        "consolidate_results": ser(memsys.add_audit),
        "letta_write_usage": memsys.impl.consolidate_usage,
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"saved -> {out}")


if __name__ == "__main__":
    main()
