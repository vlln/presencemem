"""LongMemEval 单题评测循环。

每题一次 QA：system prompt = 指令 + L1 注入块（按配置）+ 工具说明；
agent 可调 memory_search / memory_fetch（工具循环上限 8 轮），最后输出回答。

配置：
- mp-{C}:     lf-static 打分 + MCKP 装箱，L1 = render(plan)，有工具
- l2-only:    L1 无任何记忆目录，纯检索消融，有工具
- rag-topk:   FTS 检索 top-k 按同 token 预算折算注入 L1，单轮无工具（朴素 baseline）
- full-context: 整个 haystack 注入，单轮无工具；超 100k tok 跳过
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from memory_packer.packing import PackConfig, count_tokens, pack
from memory_packer.render import render

GATEWAY = "http://127.0.0.1:3425/v1/chat/completions"
MODEL = "devin/swe-2-1"
MAX_TOOL_ROUNDS = 8
FULL_CONTEXT_LIMIT = 112_000  # LME-S 实测 99-105k，网关验证可吃 101k  # tokens；超过则该题跳过

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "memory_search",
            "description": "Search your long-term memory (records of past conversations) with a full-text query. Returns snippets with memory ids; use memory_fetch to get full text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "k": {"type": "integer", "default": 5},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "memory_fetch",
            "description": "Fetch the full text of one memory item by its id.",
            "parameters": {
                "type": "object",
                "properties": {"item_id": {"type": "string"}},
                "required": ["item_id"],
            },
        },
    },
]

BASE_INSTRUCTIONS = (
    "You are an AI assistant with a long-term memory of past conversations with this user. "
    "Answer the user's question based on what you know from those past conversations. "
    "Keep the answer concise and specific. Use dates and concrete facts when relevant.\n"
    "If the past conversations do not contain the information needed to answer, "
    "say that you don't know or that the information was not mentioned, instead of guessing."
)

TOOL_INSTRUCTIONS = (
    "You can use memory_search to look up relevant past conversations and memory_fetch "
    "to read a memory in full. Prefer answering from what you already have; search only when needed."
)


# ---------------------------------------------------------------- LLM 调用

def chat(messages: list[dict], tools=None, max_tokens: int = 4096,
         model: str = MODEL, timeout: int = 180) -> dict:
    body: dict = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0,
    }
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(
        GATEWAY, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


# ---------------------------------------------------------------- lf-static 打分

_cache_lock = threading.Lock()
_mem_us_cache: dict[str, tuple[float, float]] = {}
_cache_file_loaded = False
_disk_cache: dict = {}


def _us_cache_path() -> Path:
    return Path(os.environ.get(
        "MP_US_CACHE", str(Path.home() / ".cache" / "memory-packer-us.json")))


def _load_disk_cache() -> dict:
    p = _us_cache_path()
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            return {}
    return {}


def score_sessions(items, model: str = MODEL, workers: int = 8) -> dict:
    """对所有 item 做 lf-static U/S 打分，入库固化（磁盘缓存跨预算/跨配置复用）。

    磁盘缓存 key 与 label_free.score_us_persisted 完全一致
    （sha256(model|score_us|content)[:16]），因此与历史评估共享缓存文件。
    并发写竞争在本函数内收敛：批量合并后单次写盘（减少丢条目的窗口）。
    """
    import hashlib
    from memory_packer.label_free import score_us

    global _cache_file_loaded, _disk_cache
    with _cache_lock:
        if not _cache_file_loaded:
            _disk_cache = _load_disk_cache()
            _cache_file_loaded = True

    def key_of(it) -> str:
        return hashlib.sha256((model + "|score_us|" + it.content).encode()).hexdigest()[:16]

    keys = {it.id: key_of(it) for it in items}
    table: dict[str, tuple[float, float]] = {}
    missing = []
    with _cache_lock:
        for it in items:
            k = keys[it.id]
            if it.id in _mem_us_cache:
                table[it.id] = _mem_us_cache[it.id]
            elif k in _disk_cache:
                table[it.id] = tuple(_disk_cache[k])
                _mem_us_cache[it.id] = table[it.id]
            else:
                missing.append(it)

    if missing:
        def _one(it):
            return it.id, keys[it.id], score_us(it.content[:2000] if False else it.content, model=model)
        # 注意：score_us 内部自行截断 content[:2000] 用于打分，
        # 但缓存 key 必须基于完整 content 与 score_us_persisted 一致——上面已保证。
        with ThreadPoolExecutor(workers) as ex:
            results = list(ex.map(_one, missing))
        with _cache_lock:
            dirty = False
            for item_id, k, us in results:
                table[item_id] = us
                _mem_us_cache[item_id] = us
                if k not in _disk_cache:
                    _disk_cache[k] = [us[0], us[1]]
                    dirty = True
            if dirty:
                p = _us_cache_path()
                p.parent.mkdir(parents=True, exist_ok=True)
                # 与盘上最新文件合并（其他进程可能也在写），再落盘
                disk_now = _load_disk_cache()
                merged = {**disk_now, **_disk_cache}
                _disk_cache = merged
                tmp = p.with_suffix(".tmp")
                tmp.write_text(json.dumps(merged))
                tmp.replace(p)
    return table


# ---------------------------------------------------------------- 单题运行

def run_question(question: dict, config: str, budget: int = 1024,
                 model: str = MODEL) -> dict:
    """跑一题，返回完整记录（含指标）。"""
    from memory_packer.benchmark.longmemeval import build_store, is_abstention
    from memory_packer.label_free import make_label_free_score_fn

    t0 = time.time()
    rec: dict = {
        "question_id": question["question_id"],
        "question_type": question["question_type"],
        "config": config,
        "budget": budget,
        "is_abstention": is_abstention(question),
    }
    store, items = build_store(question)
    by_id = {i.id: i for i in items}
    haystack_tok = sum(count_tokens(i.content) for i in items)
    rec["haystack_tokens"] = haystack_tok
    rec["n_sessions"] = len(items)

    use_tools = config.startswith("mp-") or config in ("l2-only", "mp-gated")
    l1_text = ""
    scoring_calls = 0

    if config.startswith("mp-") or config == "mp-gated":
        us_table = score_sessions(items, model=model)
        rec["scored_items"] = len(us_table)
        score_fn = make_label_free_score_fn(us_table)
        # session 粒度记忆单元共享大量对话客套话 bigram——0.6 默认阈值会把全部
        # session 误判为近重复而聚类塌缩（2026-12-02 实测 53 → 2）。调高到 0.95
        # 只做真正的近重复去重，保真逐 session 目录。
        plan = pack(items, budget=budget,
                    cfg=PackConfig(score_fn=score_fn, redundancy_threshold=0.95))
        l1_text = render(plan, by_id)
        rec["l1_cost"] = plan.total_cost
        rec["pack_entries"] = len(plan.entries)
        rec["pack_levels"] = {
            "full": sum(1 for e in plan.entries if e.level.value == "full"),
            "pointer": sum(1 for e in plan.entries if e.level.value == "pointer"),
        }
    if config == "mp-gated":
        # 门控形态（2026-12-02 定位收敛）：L1 只装"不可发现且高冲突代价"的条目——
        # U×S 过阈值才放行，且一律 FULL 原文（指针降级对约束是负收益）。
        # 不过门控的条目不进目录（无指针目录干扰——覆盖幻觉教训）。
        # 有装载时标注非穷举语义，避免把 L1 误读为记忆全集。
        GATE = 0.25  # U*S 乘积阈值（0.5×0.5）
        passed = [it for it in items if (lambda us: us[0] * us[1])(us_table.get(it.id, (0.5, 0.5))) >= GATE]
        rec["gated_pass"] = len(passed)
        if passed:
            parts = []
            for it in passed:
                if count_tokens("\n\n".join(parts)) + count_tokens(it.content) <= budget:
                    parts.append(it.content)
            if parts:
                l1_text = ("# Critical constraints (must-follow rules; NOT a complete memory index — "
                           "use memory_search for anything else)\n\n" + "\n\n".join(parts))
            else:
                l1_text = ""
        else:
            l1_text = ""
        rec["l1_cost"] = count_tokens(l1_text) if l1_text else 0
    elif config == "l2-only":
        l1_text = ""
        rec["l1_cost"] = 0
    elif config == "rag-topk":
        # 朴素 baseline：FTS 检索 top-k，k 按同 token 预算折算。
        # 整 session 注入，直到预算耗尽（可截断最后一条）。
        hits = store.search(question["question"], k=len(items))
        if not hits:
            # FTS 查询词全 <3 字符时的极端兜底：退化为前几个 session
            hits = [{"id": it.id} for it in items[:5]]
        spent = 0
        chosen = []
        for h in hits:
            it = by_id.get(h["id"])
            if it is None:
                continue
            c = count_tokens(it.content)
            if spent + c <= budget:
                chosen.append(it.content)
                spent += c
            elif not chosen:
                # 预算连一条都装不下：截断装第一条
                enc_tok = budget
                txt = it.content
                while count_tokens(txt) > enc_tok and len(txt) > 200:
                    txt = txt[: int(len(txt) * 0.8)]
                chosen.append(txt + "\n[truncated]")
                spent = count_tokens(txt)
            else:
                break
        l1_text = (
            "# Retrieved memory (top results for this question)\n\n"
            + "\n\n".join(f"- {c}" for c in chosen)
        )
        rec["l1_cost"] = spent
        rec["rag_sessions"] = len(chosen)
    elif config == "full-context":
        if haystack_tok > FULL_CONTEXT_LIMIT:
            rec["skipped"] = f"haystack {haystack_tok} tok > {FULL_CONTEXT_LIMIT}"
            rec["wall_time"] = time.time() - t0
            store.close()
            return rec
        # 按日期顺序全文注入
        parts = [i.content for i in items]
        l1_text = "# Past conversations (full history)\n\n" + "\n\n".join(parts)
        rec["l1_cost"] = count_tokens(l1_text)
    elif config.startswith("mp-"):
        pass  # mp-{budget} 的 L1 装箱已在上方第一个分支完成（610d218 引入 mp-gated 时丢失此 elif，修复于 2026-12-05）
    else:
        raise ValueError(f"unknown config {config}")

    # ---- QA loop ----
    system = BASE_INSTRUCTIONS
    if use_tools:
        system += "\n" + TOOL_INSTRUCTIONS
    if l1_text:
        system += "\n\n# Long-term memory\n\n" + l1_text

    qdate = question["question_date"].split(" ")[0]
    user_msg = f"(Today's date: {qdate})\nQuestion: {question['question']}"

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_msg},
    ]

    usage = {"prompt": 0, "completion": 0}
    searches: list[str] = []
    fetches: list[str] = []
    tool_return_tokens = 0
    answer = ""
    rounds = 0
    error = None

    if use_tools:
        while rounds < MAX_TOOL_ROUNDS:
            rounds += 1
            try:
                resp = chat(messages, tools=TOOLS, model=model)
            except Exception as e:
                error = f"api: {e}"
                break
            u = resp.get("usage") or {}
            usage["prompt"] += u.get("prompt_tokens", 0)
            usage["completion"] += u.get("completion_tokens", 0)
            msg = resp["choices"][0]["message"]
            messages.append({k: v for k, v in msg.items()
                             if k in ("role", "content", "tool_calls") and v})
            calls = msg.get("tool_calls") or []
            if not calls:
                answer = msg.get("content") or ""
                break
            for call in calls:
                fn = call["function"]["name"]
                try:
                    args = json.loads(call["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    args = {}
                if fn == "memory_search":
                    searches.append(args.get("query", ""))
                    result = json.dumps(
                        store.search(args.get("query", ""), k=args.get("k", 5) or 5),
                        ensure_ascii=False)
                elif fn == "memory_fetch":
                    iid = args.get("item_id", "")
                    fetches.append(iid)
                    r = store.fetch(iid)
                    result = json.dumps(r or {"error": "not found"}, ensure_ascii=False)
                else:
                    result = f"unknown tool {fn}"
                tool_return_tokens += count_tokens(result)
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": result[:6000],
                })
        else:
            # 达到工具循环上限：强制要最终答案
            messages.append({"role": "user", "content":
                             "Stop searching. Give your final answer now, based on what you have."})
            try:
                resp = chat(messages, model=model)
                u = resp.get("usage") or {}
                usage["prompt"] += u.get("prompt_tokens", 0)
                usage["completion"] += u.get("completion_tokens", 0)
                answer = resp["choices"][0]["message"].get("content") or ""
            except Exception as e:
                error = f"api-final: {e}"
        if not answer and error is None:
            # 模型没给文本（可能在最后一轮还想调工具）
            answer = msg.get("content") or ""
    else:
        try:
            resp = chat(messages, model=model)
            u = resp.get("usage") or {}
            usage["prompt"] += u.get("prompt_tokens", 0)
            usage["completion"] += u.get("completion_tokens", 0)
            answer = resp["choices"][0]["message"].get("content") or ""
        except Exception as e:
            error = f"api: {e}"

    rec.update({
        "answer": answer,
        "searches": searches,
        "fetches": fetches,
        "n_searches": len(searches),
        "n_fetches": len(fetches),
        "tool_rounds": rounds,
        "tool_return_tokens": tool_return_tokens,
        "l1_injected_tokens": count_tokens(l1_text) if l1_text else 0,
        "usage": usage,
        "memory_tokens_total": (count_tokens(l1_text) if l1_text else 0) + tool_return_tokens,
        "error": error,
        "wall_time": time.time() - t0,
    })
    store.close()
    return rec
