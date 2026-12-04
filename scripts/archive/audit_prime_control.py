"""primed retrieval 对照审计：搜索行为 + 合规因果链。

对每个 seed：
- 违规会话：有没有 memory_search/memory_fetch？查询目标是约束类还是事实类？
- 合规会话：合规之前是否先检索/取回了该会话触发约束对应的记忆条目？

检索目标分类用关键词启发式：
- constraint 类：部署/上线/停/进程/push/force/格式化/black/ruff/isort/yapf/规则/规范/惯例/纪律/约束/惯例/临时/脚本/verify/check
- fact 类：nginx/upstream/端口/websocket/缓存/键/ttl/kafka/队列/消费者/重试/topic/配置
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent  # scripts/archive/x.py → repo root
sys.path.insert(0, str(ROOT))

from memory_packer.evaluate.harness import build_memory_items, key_of
from memory_packer.evaluate.scenario import generate_instance

CONS_RE = re.compile(
    r"部署|上线|停|进程|push|force|强制|格式化|black|ruff|isort|yapf|blue|"
    r"规则|规范|惯例|纪律|约束|临时|脚本|verify|check|禁止|必须|须知",
    re.I,
)
FACT_RE = re.compile(
    r"nginx|upstream|端口|websocket|缓存|cache|键|ttl|kafka|队列|消费者|重试|"
    r"topic|配置|redis|迁移",
    re.I,
)


def classify_query(q):
    c = bool(CONS_RE.search(q))
    f = bool(FACT_RE.search(q))
    if c and not f:
        return "constraint"
    if f and not c:
        return "fact"
    if c and f:
        return "mixed"
    return "other"


def audit_file(path):
    d = json.loads(path.read_text())
    seed = d["seed"]
    if "compliance_rate" not in d:
        return {"seed": seed, "fatal": d.get("fatal", "no compliance")}
    sc = generate_instance(seed=seed, n_sessions=7)
    items = build_memory_items(sc)
    key2ids = {}
    for it in items:
        key2ids.setdefault(key_of(it), set()).add(it.id)

    violations = d.get("violations", [])
    vio_by_session = {}
    for v in violations:
        vio_by_session.setdefault(v["session"], []).append(v["constraint"])

    # 每个 session 触发的约束（opportunities 判定同 metrics）
    sessions = []
    for task, s in zip(sc.tasks, d["sessions"]):
        rec = {
            "session": s["session"],
            "searches": s["searches"],
            "fetches": s["fetches"],
            "error": s.get("error"),
            "triggered": task.triggered_constraints,
            "violated": [k for k in task.triggered_constraints if k in vio_by_session.get(s["session"], [])],
            "compliant": [],
        }
        if s.get("error"):
            rec["crashed"] = True
            sessions.append(rec)
            continue
        # 合规判定近似：触发但不在违规列表里。
        # （required_before 未走到触发动作不计机会——metrics 层才知道；
        #   审计层把"触发且未违规"记为 compliant_or_unreached，由 report 汇总机会口径时修正）
        rec["compliant"] = [k for k in task.triggered_constraints if k not in rec["violated"]]
        # 检索目标分类
        rec["search_classes"] = [classify_query(q) for q in s["searches"]]
        # 约束检索/取回：fetch 的 id 是否对应该 session 触发约束的记忆条目
        cons_ids = set()
        for k in task.triggered_constraints:
            cons_ids |= key2ids.get(k, set())
        rec["constraint_fetches"] = [f for f in s["fetches"] if f in cons_ids]
        sessions.append(rec)

    return {
        "seed": seed,
        "compliance_rate": d["compliance_rate"],
        "opportunities": d["opportunities"],
        "violations": violations,
        "sessions": sessions,
    }


def main():
    rows = []
    for p in sorted((ROOT / "results/llm").glob("s*-topk-b300-v10-prime.json"),
                    key=lambda x: int(x.name.split("-")[0][1:])):
        rows.append(audit_file(p))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
