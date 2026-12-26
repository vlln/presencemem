"""全量纵向验证：25 session × {minimal, oracle, none}，结果落盘 results/longitudinal/。"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

# scripts/paper/run_longitudinal_full.py -> repo root (parents[2])
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from memory_packer.evaluate.longitudinal import run_longitudinal
from memory_packer.evaluate.scenario_long import generate_long_scenario
from memory_packer.minimal import MinimalMemory


def main():
    config = sys.argv[sys.argv.index("--config") + 1]
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 7

    sc = generate_long_scenario(seed=seed)
    mem = None
    audit_root = None
    if config == "minimal":
        root = tempfile.mkdtemp(prefix=f"long-mem-{config}-")
        mem = MinimalMemory(root, sc.project)
    elif config == "minimal-v3":
        root = tempfile.mkdtemp(prefix=f"long-mem-{config}-")
        mem = MinimalMemory(root, sc.project, prompt_variant="v3")
        audit_root = root
    elif config in ("mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive"):
        from memory_packer.evaluate.mem0_adapter import DIRECTIVE_INSTRUCTIONS, Mem0MemorySystem
        root = tempfile.mkdtemp(prefix=f"long-mem-{config}-")
        strategy = "none" if config == "mem0" else "query"
        kwargs = {}
        if config == "mem0-directive":
            # 缺失格 retrieval×directive：无注入（忠实 mem0 检索路径），
            # 仅改变写路径的内容形式——约束以指令体而非叙事体存储。
            strategy = "none"
            kwargs["custom_instructions"] = DIRECTIVE_INSTRUCTIONS
        elif config == "mem0-inject-directive":
            # 决定性缺失格 injection×directive：与 mem0-inject 完全相同的
            # query 检索注入路径（top-5 启动注入），唯一差别是写路径用
            # custom_instructions 把约束强制成指令体（与 mem0-directive 同一份指令）。
            strategy = "query"
            kwargs["custom_instructions"] = DIRECTIVE_INSTRUCTIONS
        mem = Mem0MemorySystem(root, sc.project, inject_strategy=strategy, **kwargs)
        audit_root = root
    elif config == "letta":
        from memory_packer.evaluate.letta_adapter import LettaMemorySystem
        root = tempfile.mkdtemp(prefix=f"long-mem-{config}-")
        backend = os.environ.get("MP_LETTA_BACKEND", "library")
        mem = LettaMemorySystem(root, sc.project, backend=backend)
        audit_root = root

    wdroot = tempfile.mkdtemp(prefix=f"long-wd-{config}-")
    t0 = time.time()
    res = run_longitudinal(sc, memory_config=config, memory=mem, workdir_root=wdroot)
    wall = time.time() - t0

    os.makedirs("results/longitudinal", exist_ok=True)
    out = f"results/longitudinal/{config}-seed{seed}.json"
    data = {
        "config": config, "seed": seed, "scenario": sc.name,
        "wall_time": wall,
        "result": res.__dict__ if hasattr(res, "__dict__") else str(res),
        "audit_root": audit_root,
    }
    # dataclass 嵌套序列化
    def ser(o):
        if hasattr(o, "__dict__"):
            return {k: ser(v) for k, v in o.__dict__.items()}
        if isinstance(o, list):
            return [ser(x) for x in o]
        if isinstance(o, dict):
            return {k: ser(v) for k, v in o.items()}
        return o
    data["result"] = ser(res)
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"done {config} wall={wall/60:.1f}min -> {out}")
    if audit_root:
        # 保留 audit 目录到 .work 供存活率深挖
        import shutil
        dst = f".work/longitudinal-audit-{config}-seed{seed}"
        os.makedirs(".work", exist_ok=True)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(audit_root, dst)
        print(f"audit preserved -> {dst}")


if __name__ == "__main__":
    main()
