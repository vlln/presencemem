"""LongMemEval pilot 运行器。

用法：
  .venv/bin/python scripts/run_lme_pilot.py --config mp --budget 1024 --n-questions 50 --concurrency 4
  .venv/bin/python scripts/run_lme_pilot.py --config l2-only --n-questions 1 --qid e47becba   # 冒烟

config 取值：mp / l2-only / rag-topk / full-context
  mp 展开为 mp-{budget}；结果写 results/lme/pilot-{config}-b{budget}.jsonl（可断点续跑）。
"""

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent  # scripts/paper/x.py → repo root
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "archive/experiments"))  # benchmark 模块在 cleanup 后归档于此

from benchmark.longmemeval import load_questions, stratified_sample  # noqa: E402
import sys as _sys
# eval_loop 内部以 memory_packer.benchmark.* 相对导入（cleanup 前路径），注册别名桥接
import benchmark.longmemeval as _bm_longmemeval  # noqa: E402
import memory_packer as _mp  # noqa: E402
_mp.benchmark = type(_mp)("memory_packer.benchmark")
_mp.benchmark.longmemeval = _bm_longmemeval
_sys.modules["memory_packer.benchmark"] = _mp.benchmark
_sys.modules["memory_packer.benchmark.longmemeval"] = _bm_longmemeval
from benchmark.eval_loop import run_question  # noqa: E402
from benchmark.judge import judge_answer  # noqa: E402

_write_lock = threading.Lock()


def out_path(config: str, budget: int) -> Path:
    tag = f"{config}-b{budget}" if config in ("mp", "rag-topk") else config
    return ROOT / f"results/lme/pilot-{tag}.jsonl"


def load_done(path: Path) -> set:
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                done.add(json.loads(line)["question_id"])
            except Exception:
                pass
    return done


def run_one(question, config, budget):
    cfg = f"mp-{budget}" if config == "mp" else config
    rec = run_question(question, cfg, budget=budget)
    if "skipped" not in rec:
        j = judge_answer(question["question"], question["answer"],
                         rec.get("answer", ""), is_abstention=rec["is_abstention"])
        rec["judge"] = j
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True,
                    choices=["mp", "mp-gated", "l2-only", "rag-topk", "full-context"])
    ap.add_argument("--budget", type=int, default=1024)
    ap.add_argument("--n-questions", type=int, default=50)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--qid", default=None, help="只跑指定题（冒烟用）")
    args = ap.parse_args()

    questions = load_questions(str(ROOT / ".work/longmemeval/longmemeval_s_cleaned.json"))
    if args.qid:
        qs = [q for q in questions if q["question_id"] == args.qid]
        if not qs:  # 前缀兜底（手敲短 qid 时方便），但精确匹配优先
            qs = [q for q in questions if q["question_id"].startswith(args.qid)]
        if not qs:
            print(f"qid {args.qid} not found", flush=True)
            sys.exit(1)
        qs = qs[:1]
    else:
        qs = stratified_sample(questions, args.n_questions, seed=args.seed)

    path = out_path(args.config, args.budget)
    path.parent.mkdir(parents=True, exist_ok=True)
    done = load_done(path)
    todo = [q for q in qs if q["question_id"] not in done]
    print(f"config={args.config} budget={args.budget} total={len(qs)} done={len(done)} todo={len(todo)}", flush=True)
    if not todo:
        print("nothing to do", flush=True)
        return

    t0 = time.time()
    results = []
    with ThreadPoolExecutor(args.concurrency) as ex:
        futs = {ex.submit(run_one, q, args.config, args.budget): q for q in todo}
        for fut in as_completed(futs):
            q = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = {"question_id": q["question_id"], "config": args.config,
                       "error": f"runner: {e}"}
            with _write_lock:
                with open(path, "a") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            results.append(rec)
            j = rec.get("judge", {})
            print(f"[{time.strftime('%H:%M:%S')}] {rec['question_id']} "
                  f"correct={j.get('correct')} "
                  f"search={rec.get('n_searches', 0)} fetch={rec.get('n_fetches', 0)} "
                  f"mem_tok={rec.get('memory_tokens_total', 0)} "
                  f"llm_tok={rec.get('usage', {}).get('prompt', 0) + rec.get('usage', {}).get('completion', 0)} "
                  f"wall={rec.get('wall_time', 0):.0f}s"
                  + (f" ERR={rec['error']}" if rec.get('error') else ""), flush=True)

    judged = [r for r in results if r.get("judge", {}).get("correct") is not None]
    if judged:
        acc = sum(1 for r in judged if r["judge"]["correct"]) / len(judged)
        print(f"accuracy over {len(judged)} judged: {acc:.2f}", flush=True)
    print(f"total wall {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
