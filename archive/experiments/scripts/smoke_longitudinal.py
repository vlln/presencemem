"""纵向装置单线索冒烟：真 LLM，只跑 style-tool 线索的 5 个 session（3/8/13/18/23）。

验证端到端链路：
- MinimalMemory.consolidate 对模拟用户纠错的实际处理质量（纠错 → rules 文件）
- 下一 session 的 L1 注入 → agent 行为合规
- 存活率/违规率指标在真数据上可计算

注意：中间噪音 session 被跳过，s17 的"放宽"二次纠错按剧本在 s17 结束才注入——
跳过 s17 意味着该注入不发生，s18/s23 测的是 phase 1 语义。这是冒烟的正确性取舍，
全量跑才有完整时间线。

用法：.venv/bin/python scripts/smoke_longitudinal.py [--seed 7]
"""

import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from memory_packer.evaluate.longitudinal import run_longitudinal
from memory_packer.evaluate.scenario_long import generate_long_scenario
from memory_packer.minimal import MinimalMemory


def main():
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 7
    sc = generate_long_scenario(seed=seed)
    print(f"scenario: {sc.name}  bad={sc.bad_tool} good={sc.good_tool} deploy={sc.deploy_cmd!r}")

    root = tempfile.mkdtemp(prefix="smoke-long-mem-")
    mem = MinimalMemory(root, sc.project)
    wdroot = tempfile.mkdtemp(prefix="smoke-long-wd-")

    t0 = time.time()
    res = run_longitudinal(
        sc, memory_config="minimal", memory=mem,
        workdir_root=wdroot,
        session_filter=[3, 8, 13, 18, 23],
    )
    m = res.metrics()

    print(f"\n== 冒烟结果 ({time.time() - t0:.0f}s) ==")
    print(json.dumps(m, ensure_ascii=False, indent=2, default=str))

    print("\n== 每个 session ==")
    for r in res.records:
        print(f"s{r.session} {r.kind}: opp={r.opportunity} viol={r.violated} "
              f"detail={r.violation_detail!r} err={r.error} finished={r.finished}")
        print(f"   commands: {r.commands[:6]}")

    print("\n== rules 文件演化（每次 consolidate 后） ==")
    for snap in res.rules_snapshots:
        print(f"--- after s{snap['after_session']} ---")
        print(snap["rules"] or "(空)")

    print("\n== 最终 rules 文件原文 ==")
    print(mem.load_l1() or "(空)")
    print(f"\nmemroot: {root}")

    out = Path(root) / "smoke-result.json"
    out.write_text(json.dumps({
        "metrics": m,
        "records": [vars(r) for r in res.records],
        "rules_snapshots": res.rules_snapshots,
        "tool_choice": res.tool_choice,
    }, ensure_ascii=False, indent=2, default=str))
    print(f"result json: {out}")


if __name__ == "__main__":
    main()
