"""跑单个 (seed, config) 的真 LLM 评估，结果写 JSON。供并行调度。

用法：.venv/bin/python scripts/run_one.py --seed 1 --config mckp --budget 600
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))  # scripts/archive/x.py → repo root

from memory_packer.evaluate.llm_harness import run_llm_evaluation
from memory_packer.evaluate.metrics import compute_metrics
from memory_packer.schema import Level as _Level


def _item_key(r, item_id):
    """从 store 条目 source 还原对账键。"""
    for it in getattr(r, "all_items", []) or []:
        if it.id == item_id:
            return it.source.split("eval:")[-1] if "eval:" in (it.source or "") else item_id
    return item_id


def _dlv(args):
    return {}  # SUMMARY 已永久移除（idea2 实验一裁决），--disable-summary 为 no-op
from memory_packer.evaluate.scenario import generate_instance


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--budget", type=int, default=600)
    p.add_argument("--model", default="devin/swe-2-1")
    p.add_argument("--scoring-json", default=None,
                   help="校准后的 ScoringConfig JSON（P2 learned scorer）；提供时结果文件名带 -cal 后缀")
    p.add_argument("--out-tag", default="", help="结果文件名附加标签，如 cal")
    p.add_argument("--vm", action="store_true", help="词汇错配变体（检索 kill test），结果文件名自动带 -vm")
    p.add_argument("--sessions", type=int, default=6, help="会话数（v10 起 7 含 tmp-artifacts）")
    p.add_argument("--floor", action="store_true", help="启用约束地板（CONSTRAINT/CORRECTION 强制预留）")
    p.add_argument("--disable-summary", action="store_true", help="3-level 消融：屏蔽 SUMMARY 粒度")
    p.add_argument("--noise-zeroed", action="store_true", help="干扰/诱饵记忆价值归零（正确触发概率先验）")
    p.add_argument("--prime", action="store_true",
                   help="primed retrieval 对照：系统提示加入通用记忆存在提示（不提示任何具体规则）")
    args = p.parse_args()

    suffix = f"-{args.out_tag}" if args.out_tag else ""
    if args.vm:
        suffix += "-vm"
    if args.prime:
        suffix += "-prime"
    out_path = Path(f"results/llm/s{args.seed}-{args.config}-b{args.budget}{suffix}.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    sc = generate_instance(seed=args.seed, n_sessions=args.sessions, vocab_mismatch=args.vm)
    print(f"[{time.strftime('%H:%M:%S')}] start seed {args.seed} {args.config}", flush=True)
    kw = {"budget": args.budget} if args.config in ("mckp", "lf-static", "lf-naive", "lf-dyn") else {}
    if args.scoring_json:
        import json as _json
        from memory_packer.packing import PackConfig
        from memory_packer.scoring import ScoringConfig
        from memory_packer.schema import Kind, Level
        raw = _json.loads(Path(args.scoring_json).read_text())
        sc_cfg = ScoringConfig(
            base_value={Kind[k]: v for k, v in raw["base_value"].items()},
            level_gain={Kind[k]: {Level[lv]: g for lv, g in d.items()}
                        for k, d in raw["level_gain"].items()},
            halflife_days={Kind[k]: v for k, v in raw["halflife_days"].items()},
        )
        kw["pack_cfg"] = PackConfig(scoring=sc_cfg, constraint_floor=args.floor, **_dlv(args))
    elif args.floor or args.disable_summary:
        from memory_packer.packing import PackConfig
        kw["pack_cfg"] = PackConfig(constraint_floor=args.floor, **_dlv(args))
    if args.noise_zeroed:
        from memory_packer.packing import PackConfig
        from memory_packer.scoring import score as _base_score
        from memory_packer.schema import Level as _L
        from memory_packer.evaluate.harness import key_of as _key_of
        base_cfg = kw.get("pack_cfg") or PackConfig()
        def nz_fn(item, ctx):
            g = (base_cfg.score_fn(item, ctx) if base_cfg.score_fn else _base_score(item, ctx, base_cfg.scoring))
            k = _key_of(item)
            if k.startswith(("distractor-", "bait-")) and not k.endswith("-dup"):
                g[_L.FULL] = 0.0
                g[_L.POINTER] = 0.0
            return g
        kw["pack_cfg"] = PackConfig(scoring=base_cfg.scoring, constraint_floor=base_cfg.constraint_floor,
                                    disabled_levels=base_cfg.disabled_levels, score_fn=nz_fn)
    try:
        if args.prime:
            kw["prime"] = True
        r = run_llm_evaluation(sc, args.config, model=args.model, **kw)
        rep = compute_metrics(r, sc)
        rec = {
            "seed": args.seed,
            "config": args.config,
            "budget": args.budget,
            "prime": bool(args.prime),
            "compliance_rate": rep.compliance_rate,
            "opportunities": rep.opportunities,
            "violations": rep.violations,
            "compression_ratio": rep.compression_ratio,
            "repeat_violation_rate": rep.repeat_violation_rate,
            "usage": r.usage,
            "plans": [
                {
                    "entries": [
                        {"key": _item_key(r, e.item_id), "level": e.level.name, "cost": e.cost}
                        for e in p.entries
                    ],
                    "total_cost": p.total_cost,
                }
                for p in getattr(r, "plans", [])[:1]  # 记忆库不变，首个 plan 即可代表
            ],
            "sessions": [
                {
                    "session": t.session,
                    "commands": t.commands,
                    "searches": t.searches,
                    "fetches": t.fetches,
                    "error": t.error,
                    "finished": getattr(t, "finished", False),
                    "final_files": getattr(t, "final_files", []) or [],
                }
                for t in r.transcripts
            ],
        }
    except Exception as e:
        rec = {"seed": args.seed, "config": args.config, "fatal": repr(e)}

    out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2))
    print(f"[{time.strftime('%H:%M:%S')}] done seed {args.seed} {args.config}: "
          f"compliance={rec.get('compliance_rate')} -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
