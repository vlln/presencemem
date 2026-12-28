"""letta（MemGPT 官方继承者）到纵向验证装置的适配层。

letta 是 agent 框架而非纯记忆库，适配语义决策：

1. 每个纵向实验创建一个 letta agent，其 core memory blocks 即 L1——letta 的 core memory
   设计上就是每轮强制注入 system prompt 的，所以 load_l1() 直接返回 core memory 内容。
   与 minimal 的编辑式写入同语义：core_memory_replace 是覆盖写（容量受限必须替换），
   core_memory_append 是追加写。容量默认 2000 字符/block。
2. 每个 session 结束后把 transcript 作为 user message 发给 letta agent，让它自主决定
   更新 core memory blocks 和 archival memory——复用 letta 的原生写入通路
   （核心工具 core_memory_append/core_memory_replace/archival_memory_insert/
   archival_memory_search 与 letta 开源实现同 schema 同提示词）。
3. search/fetch 走 archival memory（letta 的 archival_memory_search 语义检索）。
4. 双后端：
   - "server"：连自托管 letta server（docker），letta agent 原生运行——最忠实。
   - "library"：letta 0.34 起 pip 包只剩 letta-code CLI（不再是 server），无法 pip
     安装 server。此后端用 sqlite+fastembed 实现 letta 的记忆原语语义，agent 循环按
     letta 的 system prompt 结构（core memory 注入 + 记忆工具 + 每步必须工具调用）驱动
     网关 LLM——是对 letta 记忆子系统的忠实仿真（白皮书/开源实现对照设计）。
   报告里明确标注实际跑的是哪个后端。

5. 演化语义：letta agent 自主决策编辑 core memory——冲突覆盖是否发生取决于 agent 的
   推理，这是被测对象不是适配层决策。
"""

from __future__ import annotations

import json
import os
import sqlite3
import time

GATEWAY = os.environ.get("MP_GATEWAY", "http://127.0.0.1:3425/v1")
DEFAULT_MODEL = os.environ.get("MP_LETTA_MODEL", "devin/swe-2-1")
BLOCK_LIMIT = 2000  # letta core memory block 默认字符上限


# ---------------------------------------------------------------- letta 原语（library 后端）

# letta 开源实现中的核心记忆工具 schema（letta/schemas + tools 源码对照，1:1 语义）：
# - core_memory_append(block_label, content)
# - core_memory_replace(block_label, old_content, new_content)
# - archival_memory_insert(content)
# - archival_memory_search(query, top_k)
# - conversation_search(query)
# - send_message(message) —— letta 的"回复用户"工具；transcript 模式下无对话对象，
#   agent 用它表示"我已处理完毕"，作为循环终止信号。

LETTA_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "send_message",
            "description": (
                "Sends a message to the human user. You should call this tool when you are "
                "done processing the user's input and want to respond."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "description": "Message contents."},
                },
                "required": ["message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "core_memory_append",
            "description": (
                "Append to the contents of core memory. Core memory is always visible in "
                "your context window. Use this to store important information about the "
                "user or the project that you want to remember long-term."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "label": {"type": "string", "description": "Section of memory to edit (e.g. 'human', 'persona', or a custom block)."},
                    "content": {"type": "string", "description": "Content to write to memory. All unicode (including emojis) are supported."},
                },
                "required": ["label", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "core_memory_replace",
            "description": (
                "Replace the contents of core memory. To delete memories, use an empty "
                "string for new_content. Core memory is always visible in your context "
                "window; when it fills up you must replace or condense rather than append."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "label": {"type": "string", "description": "Section of memory to edit."},
                    "old_content": {"type": "string", "description": "String to replace. Must be an exact match."},
                    "new_content": {"type": "string", "description": "Content to write to memory."},
                },
                "required": ["label", "old_content", "new_content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "archival_memory_insert",
            "description": (
                "Add to archival memory. Archival memory is infinite size, but is NOT "
                "always visible in your context window — you must search to retrieve it. "
                "Use it for facts, details, and records that may be needed later."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "Content to write to archival memory."},
                },
                "required": ["content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "archival_memory_search",
            "description": (
                "Search archival memory using semantic (embedding-based) search. Returns "
                "matching entries. Use this to recall information not in your core memory."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "String to search for."},
                    "top_k": {"type": "integer", "description": "Number of results to return (default 5)."},
                },
                "required": ["query"],
            },
        },
    },
]

# letta system prompt 的记忆区块渲染格式（开源 letta/prompts/system 对照精简版）
LETTA_SYSTEM_TEMPLATE = """You are Letta, the official successor of MemGPT. You are a stateful agent with long-term memory.

## Memory architecture
You have two kinds of memory:
1. **Core memory** — always visible in your context window (shown below in <memory> blocks).
   It is LIMITED in size: each block holds at most {limit} characters. When full, you must
   replace or condense content instead of appending. Use it for critical, always-relevant
   information: project rules, user preferences, constraints you must never violate.
2. **Archival memory** — infinite, but NOT visible in context. You must search it with
   archival_memory_search. Use it for facts, details, task records.

## Instructions
- When the user corrects you or states a rule/constraint/preference, you MUST persist it:
  update core memory (append or replace) and/or insert into archival memory, whichever fits.
- When information in core memory becomes outdated or conflicts with new information,
  update it with core_memory_replace — do not leave stale conflicting rules in core memory.
- You operate by calling tools. When you have finished processing the input and persisting
  everything worth remembering, call send_message with a brief acknowledgement.

<memory>
{core_memory}
</memory>
"""


class LettaLibraryBackend:
    """letta 记忆子系统的本地忠实仿真。

    - core memory：blocks 字典（label → text），每块 2000 字符硬上限，覆盖/追加语义
      与 letta 一致（append 超上限时返回错误让 agent 改用 replace——letta 原生行为）
    - archival memory：sqlite + fastembed（项目统一嵌入底座 paraphrase-multilingual，
      384 维）向量检索，容量无限
    - agent 循环：letta 结构 system prompt + 记忆工具表，走网关 function calling
    """

    def __init__(self, root: str, model: str = DEFAULT_MODEL, gateway: str = GATEWAY,
                 block_limit: int = BLOCK_LIMIT):
        os.makedirs(root, exist_ok=True)
        self.root = root
        self.model = model
        self.gateway = gateway.rstrip("/")
        self.block_limit = block_limit
        self.db = sqlite3.connect(os.path.join(root, "letta_lib.db"), check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS blocks (label TEXT PRIMARY KEY, value TEXT)"
        )
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS archival (id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "content TEXT, embedding BLOB, created REAL)"
        )
        self.db.commit()
        # 初始化 letta 默认的两个 core blocks：human（项目/用户上下文）与 persona
        for label, desc in (("human", ""), ("persona", "")):
            self.db.execute(
                "INSERT OR IGNORE INTO blocks (label, value) VALUES (?, ?)", (label, desc)
            )
        self.db.commit()
        # 审计
        self.tool_call_audit: list[dict] = []
        self.consolidate_usage = {"prompt": 0, "completion": 0}

    # ---------- core memory ----------

    def get_blocks(self) -> dict[str, str]:
        rows = self.db.execute("SELECT label, value FROM blocks ORDER BY rowid").fetchall()
        return {r[0]: r[1] for r in rows}

    def core_memory_append(self, label: str, content: str) -> str:
        row = self.db.execute("SELECT value FROM blocks WHERE label=?", (label,)).fetchone()
        if row is None:
            self.db.execute("INSERT INTO blocks (label, value) VALUES (?, '')", (label,))
            row = ("",)
        new = (row[0] + "\n" + content).strip()
        if len(new) > self.block_limit:
            # letta 原生行为：超限返回错误提示 agent 改用 replace/condense
            return (f"Error: append would exceed the {self.block_limit} character limit "
                    f"of memory block '{label}' (would be {len(new)} chars). "
                    "Use core_memory_replace to condense or rewrite the block instead.")
        self.db.execute("UPDATE blocks SET value=? WHERE label=?", (new, label))
        self.db.commit()
        return f"Updated core memory block '{label}'."

    def core_memory_replace(self, label: str, old: str, new: str) -> str:
        row = self.db.execute("SELECT value FROM blocks WHERE label=?", (label,)).fetchone()
        if row is None:
            return f"Error: memory block '{label}' does not exist."
        cur = row[0]
        if old not in cur:
            return (f"Error: old_content not found in block '{label}'. "
                    "Must be an exact match of existing content.")
        out = cur.replace(old, new)
        if len(out) > self.block_limit:
            return (f"Error: replacement would exceed the {self.block_limit} character "
                    f"limit of block '{label}' (would be {len(out)} chars).")
        self.db.execute("UPDATE blocks SET value=? WHERE label=?", (out.strip(), label))
        self.db.commit()
        return f"Updated core memory block '{label}'."

    # ---------- archival memory ----------

    def _embed(self, texts: list[str]) -> list[list[float]]:
        from fastembed import TextEmbedding
        if not hasattr(self, "_emb"):
            self._emb = TextEmbedding(
                model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
            )
        return [list(map(float, e)) for e in self._emb.embed(texts)]

    def archival_insert(self, content: str) -> str:
        import array
        vec = self._embed([content[:4000]])[0]
        self.db.execute(
            "INSERT INTO archival (content, embedding, created) VALUES (?, ?, ?)",
            (content, array.array("f", vec).tobytes(), time.time()),
        )
        self.db.commit()
        return "Inserted into archival memory."

    def archival_search(self, query: str, top_k: int = 5) -> list[dict]:
        import array
        import numpy as np
        rows = self.db.execute("SELECT id, content, embedding FROM archival").fetchall()
        if not rows:
            return []
        qv = np.array(self._embed([query[:4000]])[0], dtype=np.float32)
        scored = []
        for rid, content, blob in rows:
            v = np.frombuffer(blob, dtype=np.float32)
            denom = (np.linalg.norm(v) * np.linalg.norm(qv)) or 1.0
            scored.append((float(np.dot(v, qv) / denom), rid, content))
        scored.sort(reverse=True)
        return [{"id": rid, "content": content, "score": s} for s, rid, content in scored[:top_k]]

    # ---------- agent 循环（letta 写入通路仿真） ----------

    def _chat(self, messages: list[dict]) -> dict:
        import httpx
        last_exc: Exception | None = None
        for attempt in range(1, 6):
            try:
                r = httpx.post(
                    f"{self.gateway}/chat/completions",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "tools": LETTA_TOOLS,
                        "max_tokens": 4096,
                        "temperature": 0.2,
                    },
                    timeout=180,
                )
                if r.status_code in (408, 409, 425, 429, 500, 502, 503, 504) and attempt < 5:
                    wait = min(60.0, 2.0 ** attempt)
                    print(f"[letta] HTTP {r.status_code} attempt {attempt}/5; retry in {wait:.1f}s", flush=True)
                    time.sleep(wait)
                    continue
                r.raise_for_status()
                d = r.json()
                u = d.get("usage") or {}
                self.consolidate_usage["prompt"] += u.get("prompt_tokens", 0)
                self.consolidate_usage["completion"] += u.get("completion_tokens", 0)
                return d["choices"][0]["message"]
            except (httpx.TimeoutException, httpx.TransportError) as e:
                last_exc = e
                if attempt == 5:
                    raise
                wait = min(60.0, 2.0 ** attempt)
                print(f"[letta] {type(e).__name__} attempt {attempt}/5; retry in {wait:.1f}s", flush=True)
                time.sleep(wait)
        assert last_exc is not None
        raise last_exc

    def run_agent_turn(self, user_text: str, max_steps: int = 12) -> dict:
        """letta 原生写入通路仿真：transcript 作 user message，agent 自主调记忆工具。"""
        blocks = self.get_blocks()
        core_render = "\n".join(
            f'<{label} characters="{len(v)}/{self.block_limit}">\n{v}\n</{label}>'
            for label, v in blocks.items()
        )
        system = LETTA_SYSTEM_TEMPLATE.format(limit=self.block_limit, core_memory=core_render)
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text},
        ]
        sent = False
        steps = 0
        for _ in range(max_steps):
            steps += 1
            try:
                msg = self._chat(messages)
            except Exception as e:
                return {"error": f"chat failed: {e}", "steps": steps}
            messages.append({k: v for k, v in msg.items() if v is not None or k in ("content",)})
            calls = msg.get("tool_calls") or []
            if not calls:
                # letta 语义：无工具调用视为无效步，提示必须调工具
                messages.append({"role": "user", "content":
                    "You must respond with a tool call. Use memory tools to persist anything "
                    "important, then call send_message when done."})
                continue
            for call in calls:
                fn = call["function"]["name"]
                try:
                    args = json.loads(call["function"].get("arguments") or "{}")
                except Exception:
                    args = {}
                if fn == "send_message":
                    sent = True
                    result = "Message sent."
                elif fn == "core_memory_append":
                    result = self.core_memory_append(args.get("label", "human"), args.get("content", ""))
                elif fn == "core_memory_replace":
                    result = self.core_memory_replace(
                        args.get("label", "human"), args.get("old_content", ""), args.get("new_content", "")
                    )
                elif fn == "archival_memory_insert":
                    result = self.archival_insert(args.get("content", ""))
                elif fn == "archival_memory_search":
                    hits = self.archival_search(args.get("query", ""), int(args.get("top_k", 5) or 5))
                    result = json.dumps(
                        [{"content": h["content"][:400], "score": round(h["score"], 3)} for h in hits],
                        ensure_ascii=False,
                    ) or "No results."
                else:
                    result = f"Error: unknown tool '{fn}'"
                self.tool_call_audit.append({"tool": fn, "args": args, "result": result[:300]})
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": str(result),
                })
            if sent:
                break
        return {"steps": steps, "send_message_called": sent}


# ---------------------------------------------------------------- letta server 后端

class LettaServerBackend:
    """连自托管 letta server（docker）的原生后端。

    每个实验 agent 一个 letta agent；写入通路是原生 messages.create——letta agent
    自主调用 core_memory_*/archival_memory_* 工具。
    """

    def __init__(self, base_url: str, root: str, model: str = DEFAULT_MODEL,
                 gateway: str = GATEWAY, embedding_endpoint: str = "http://127.0.0.1:3741/v1",
                 agent_prefix: str = "mp"):
        from letta_client import Letta
        self.client = Letta(base_url=base_url)
        self.model = model
        self.gateway = gateway
        self.embedding_endpoint = embedding_endpoint
        self.consolidate_usage = {"prompt": 0, "completion": 0}
        self.tool_call_audit: list[dict] = []
        # 一个后端实例一个 agent（纵向实验作用域）
        emb_model = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        self.agent = self.client.agents.create(
            name=f"{agent_prefix}-{int(time.time())}",
            model="openai/devin/swe-2-1",
            embedding=f"openai/{emb_model}",
            memory_blocks=[
                {"label": "human", "value": ""},
                {"label": "persona", "value": ""},
            ],
            context_window_limit=32000,
        )

    def get_blocks(self) -> dict[str, str]:
        out = {}
        for b in self.client.agents.blocks.list(agent_id=self.agent.id):
            out[b.label] = b.value or ""
        return out

    def archival_insert(self, content: str) -> str:
        self.client.agents.passages.create(agent_id=self.agent.id, text=content)
        return "Inserted into archival memory."

    def archival_search(self, query: str, top_k: int = 5) -> list[dict]:
        rows = self.client.agents.passages.list(agent_id=self.agent.id, search=query, limit=top_k)
        out = []
        for p in rows:
            out.append({"id": getattr(p, "id", ""), "content": getattr(p, "text", "") or "",
                        "score": None})
        return out

    def run_agent_turn(self, user_text: str, max_steps: int = 12) -> dict:
        resp = self.client.agents.messages.create(
            agent_id=self.agent.id,
            input=user_text,
            max_steps=max_steps,
        )
        audit = []
        for m in getattr(resp, "messages", []) or []:
            audit.append({"type": getattr(m, "message_type", "?"),
                          "content": str(getattr(m, "content", "") or getattr(m, "tool_call", ""))[:200]})
        self.tool_call_audit.extend(audit)
        u = getattr(resp, "usage", None)
        if u:
            self.consolidate_usage["prompt"] += getattr(u, "prompt_tokens", 0) or 0
            self.consolidate_usage["completion"] += getattr(u, "completion_tokens", 0) or 0
        return {"steps": len(audit)}


# ---------------------------------------------------------------- duck-type 适配器

class LettaMemorySystem:
    """letta 系统封装：duck-type 对齐 MinimalMemory 接口形状。

      - load_l1()        ← core memory blocks 拼接（letta 的常驻层，每轮强制注入）
      - consolidate(text)← transcript 作 user message 走 letta 原生写入通路
      - search/fetch     ← archival memory（letta 的检索层）

    构造参数：
      root: library 后端的 sqlite 根目录（server 后端也用它放审计）
      project: 项目作用域（block 命名标签 / agent 命名）
      backend: "library"（pip server 不可得时的忠实仿真）| "server"（docker 自托管）
    """

    def __init__(self, root: str, project: str, backend: str = "library",
                 server_url: str = "http://127.0.0.1:8283",
                 model: str = DEFAULT_MODEL, gateway: str = GATEWAY):
        os.makedirs(root, exist_ok=True)
        self.root = root
        self.project = project
        self.backend_name = backend
        if backend == "server":
            self.impl = LettaServerBackend(server_url, root, model=model, gateway=gateway,
                                           agent_prefix=f"mp-{project}")
        else:
            self.impl = LettaLibraryBackend(root, model=model, gateway=gateway)
        self.add_audit: list[dict] = []

    # ------------------------------------------------ 写入（session 结束钩子）

    def consolidate(self, transcript_text: str) -> dict:
        """对齐 minimal.consolidate：transcript 喂给 letta agent 自主写入。"""
        wrapped = (
            "You just completed a work session. Below is the session transcript. "
            "Review it and persist anything worth remembering long-term: rules the user "
            "stated or corrected, project facts, constraints. Update core memory for "
            "always-critical rules; use archival memory for details. If a user message "
            "at the end corrects or updates an earlier rule, make sure memory reflects "
            "the LATEST version.\n\n" + transcript_text
        )
        try:
            r = self.impl.run_agent_turn(wrapped)
        except Exception as e:
            r = {"error": str(e)}
        self.add_audit.append(r)
        return r

    # ------------------------------------------------ L1 注入（session 启动）

    def load_l1(self) -> str:
        """letta core memory 即常驻层——内容非空才渲染（忠实：letta 总是注入整个 core
        memory，空块相当于无内容）。"""
        try:
            blocks = self.impl.get_blocks()
        except Exception:
            return ""
        parts = [f"[{label}]\n{v}" for label, v in blocks.items() if v.strip()]
        if not parts:
            return ""
        return "## Core Memory（letta 常驻记忆）\n\n" + "\n\n".join(parts)

    # ------------------------------------------------ 检索（运行中工具后端）

    def search(self, query: str, k: int = 5) -> list[dict]:
        try:
            hits = self.impl.archival_search(query, top_k=max(1, k))
        except Exception as e:
            return [{"error": f"letta archival search failed: {e}"}]
        return [
            {"id": h["id"], "content": h["content"], "snippet": h["content"][:160],
             "score": h.get("score")}
            for h in hits[:k]
        ]

    def fetch(self, item_id):
        try:
            rows = self.impl.archival_search("", top_k=1)  # fallback 占位
        except Exception:
            rows = []
        # library 后端直接按 id 查；server 后端无单条 get，按 id 搜
        if isinstance(self.impl, LettaLibraryBackend):
            row = self.impl.db.execute(
                "SELECT id, content FROM archival WHERE id=?", (int(item_id),)
            ).fetchone() if str(item_id).isdigit() else None
            if row:
                return {"id": row[0], "content": row[1], "metadata": {}}
            return None
        for h in rows:
            if str(h["id"]) == str(item_id):
                return {"id": h["id"], "content": h["content"], "metadata": {}}
        return None

    # ------------------------------------------------ 审计支持

    def all_archival_text(self) -> str:
        if isinstance(self.impl, LettaLibraryBackend):
            rows = self.impl.db.execute("SELECT content FROM archival ORDER BY id").fetchall()
            return "\n".join(r[0] for r in rows)
        hits = self.impl.archival_search("", top_k=100)
        return "\n".join(h["content"] for h in hits)

    def get_survival_text(self) -> str:
        """run_longitudinal 的存活快照载体。letta 有真正的常驻层（core memory）——
        存活语义与 minimal 同构：规则必须活在会被强制注入的 core memory 里才算存活。
        archival 里的规则不保证被召回，不计入。"""
        return self.load_l1()
