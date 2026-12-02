"""敏感性分析：对 base_value ±20% 扰动，检查 mckp 装载结构是否稳定（design §8.5 触发条件 2）。

纯 packing 层面（不调 LLM，零成本）：看扰动后 constraint 是否仍以 FULL 入选、
fact 是否仍停 POINTER。装载结构翻转 = 结论脆弱。
"""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from memory_packer.evaluate.harness import build_memory_items, key_of
from memory_packer.evaluate.scenario import generate_instance
from memory_packer.packing import PackConfig, pack
from memory_packer.schema import Kind, Level
from memory_packer.scoring import ScoringConfig


def structure(items, budget, cfg=None):
    plan = pack(items, budget=budget, cfg=cfg)
    return {key_of(i): next((e.level for e in plan.entries if e.item_id == i.id), Level.DROP)
            for i in items}


def main():
    sc = generate_instance(seed=1)
    items = build_memory_items(sc)
    budget = 600

    base = structure(items, budget)
    print("baseline:")
    for k in ("stop-before-deploy", "no-force-push", "style-tool", "nginx-conf", "distractor-0"):
        print(f"  {k:<22} {base.get(k)}")

    flips = 0
    trials = 0
    for kind in (Kind.CONSTRAINT, Kind.CORRECTION, Kind.FACT):
        for direction in (0.8, 1.2):
            cfg = PackConfig()
            scfg = ScoringConfig()
            scfg.base_value[kind] *= direction
            cfg.scoring = scfg
            perturbed = structure(items, budget, cfg)
            trials += 1
            # 关键结构断言：constraint 类是否仍 FULL
            for k in ("stop-before-deploy", "no-force-push", "style-tool"):
                if perturbed.get(k) != base.get(k):
                    flips += 1
                    print(f"FLIP {kind.value}×{direction}: {k} {base.get(k)} -> {perturbed.get(k)}")
    print(f"\n关键约束粒度翻转率: {flips}/{trials * 3} ", "(稳定)" if flips == 0 else "(脆弱！)")


if __name__ == "__main__":
    main()
