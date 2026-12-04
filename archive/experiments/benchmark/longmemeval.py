"""LongMemEval 数据加载与 ingest。

粒度从简：haystack 直接按 session 级入库——一个 session = 一个 MemoryItem，
content = 日期头 + role 标注的拼接对话，pointer = 首条 user 消息前 100 字符。
l2-only / rag-topk / mp 各配置共享同一份 ingest（同 question_id 的 store 相同）。
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from memory_packer.schema import Kind, MemoryItem

DATA_PATH = ".work/longmemeval/longmemeval_s_cleaned.json"


def load_questions(path: str = DATA_PATH) -> list[dict]:
    return json.loads(Path(path).read_text())


def is_abstention(question: dict) -> bool:
    return question["question_id"].endswith("_abs")


def session_to_item(session: list[dict], date: str, session_id: str) -> MemoryItem:
    """一个 session → 一个 MemoryItem（kind=FACT，粗粒度基准）。"""
    lines = [f"[Session date: {date}]"]
    first_user = ""
    for turn in session:
        role = turn.get("role", "?")
        content = turn.get("content", "")
        lines.append(f"{role}: {content}")
        if role == "user" and not first_user:
            first_user = content
    content = "\n".join(lines)
    item = MemoryItem.create(
        kind=Kind.FACT,
        content=content,
        source=f"lme:{session_id}",
        tags=[session_id],
    )
    # pointer：日期 + 首条 user 消息前 100 字符（粗粒度下目录必须可导航）
    snippet = " ".join(first_user.split())[:100]
    item.pointer = f"[{item.id}] ({date.split(' ')[0]}) {snippet}"
    return item


def build_store(question: dict, store_cls=None):
    """该题的 haystack 全部入库，返回 (store, items)。store 为内存 SQLite。"""
    from memory_packer.store import Store
    store = store_cls() if store_cls else Store(":memory:")
    items = []
    for session, date, sid in zip(
        question["haystack_sessions"],
        question["haystack_dates"],
        question["haystack_session_ids"],
    ):
        it = session_to_item(session, date, sid)
        store.add(it)
        items.append(it)
    return store, items


def stratified_sample(questions: list[dict], n: int, seed: int = 42) -> list[dict]:
    """按题型比例分层抽样；abstention（question_id 以 _abs 结尾）单独保证配额。
    确定性：固定 seed，跨配置/预算取同一批题。"""
    rng = random.Random(seed)
    by_type: dict[str, list[dict]] = {}
    for q in questions:
        by_type.setdefault(q["question_type"], []).append(q)
    for v in by_type.values():
        rng.shuffle(v)

    n_abs_total = sum(1 for q in questions if is_abstention(q))
    n_abs = max(2, round(n * n_abs_total / len(questions)))

    total = len(questions)
    picked: list[dict] = []
    quotas = {
        t: max(1, round(n * len(qs) / total))
        for t, qs in by_type.items()
    }
    # 修正配额总和到 n（round 误差：先按缺口大的题型补）
    diff = n - sum(quotas.values())
    order = sorted(by_type, key=lambda t: -len(by_type[t]))
    i = 0
    while diff != 0:
        t = order[i % len(order)]
        if diff > 0:
            quotas[t] += 1
            diff -= 1
        elif quotas[t] > 1:
            quotas[t] -= 1
            diff += 1
        i += 1
        if i > 200:
            break

    for t, quota in quotas.items():
        picked.extend(by_type[t][:quota])

    # abstention 配额：不足则换入
    n_got_abs = sum(1 for q in picked if is_abstention(q))
    if n_got_abs < n_abs:
        abs_pool = [q for q in questions if is_abstention(q) and q not in picked]
        non_abs_picked = [q for q in picked if not is_abstention(q)]
        need = n_abs - n_got_abs
        for q in abs_pool[:need]:
            picked.append(q)
            # 换一个同题型的非 abstention 题出去，保持题型配额大致不变
            for j, p in enumerate(non_abs_picked):
                if p in picked and p["question_type"] == q["question_type"]:
                    picked.remove(p)
                    break
    elif n_got_abs > n_abs:
        # 超了没关系，abstention 是重点覆盖对象
        pass

    rng.shuffle(picked)
    return picked
