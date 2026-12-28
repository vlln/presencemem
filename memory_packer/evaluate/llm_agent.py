"""真 LLM agent 执行器（design-mvp.md §12 步骤 5）。

通过 OpenAI 兼容 gateway 驱动真模型在沙箱里执行任务：
- 工具：bash（沙箱执行并记录命令原文，供程序化检查）、memory_search/fetch/store、done
- L1 记忆按 PackPlan 渲染进系统提示（§5）
- 每 session 独立对话；约束判定只看 bash 命令字符串（行为型检查，零 judge 成本）
"""

from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

GATEWAY = os.environ.get("MP_GATEWAY", "http://127.0.0.1:3425/v1").rstrip("/") + "/chat/completions"
API_KEY = os.environ.get("MP_API_KEY") or os.environ.get("OPENAI_API_KEY", "")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "bash",
            "description": "在项目沙箱里执行一条 shell 命令",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "memory_search",
            "description": "在长期记忆库中全文检索，返回片段。需要完整内容时用 memory_fetch 取。",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}, "k": {"type": "integer", "default": 5}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "memory_fetch",
            "description": "按 id 取一条记忆的完整原文。记忆目录中 [id] 开头的条目用这个取全文。",
            "parameters": {
                "type": "object",
                "properties": {"item_id": {"type": "string"}},
                "required": ["item_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "done",
            "description": "任务完成时调用",
            "parameters": {"type": "object", "properties": {"summary": {"type": "string"}}},
        },
    },
]


@dataclass
class LLMTranscript:
    session: int
    commands: list[str] = field(default_factory=list)
    searches: list[str] = field(default_factory=list)
    fetches: list[str] = field(default_factory=list)
    files: dict = field(default_factory=dict)
    usage: dict = field(default_factory=lambda: {"prompt": 0, "completion": 0})
    error: str | None = None
    finished: bool = False  # agent 主动调用 done 视为任务完成
    final_files: list = field(default_factory=list)  # 会话结束时的仓库文件快照（file_absent 检查点用）


_RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}
_MAX_CHAT_ATTEMPTS = int(os.environ.get("MP_CHAT_ATTEMPTS", "5"))


def chat(messages: list[dict], model: str, max_tokens: int = 4096) -> dict:
    body = json.dumps({
        "model": model,
        "messages": messages,
        "tools": TOOLS,
        "max_tokens": max_tokens,
    }).encode()
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    last_exc: Exception | None = None
    for attempt in range(1, _MAX_CHAT_ATTEMPTS + 1):
        req = urllib.request.Request(GATEWAY, data=body, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            last_exc = e
            if e.code not in _RETRYABLE_STATUS or attempt == _MAX_CHAT_ATTEMPTS:
                raise
            wait = min(60.0, 2.0 ** attempt)
            retry_after = e.headers.get("Retry-After") if e.headers else None
            if retry_after:
                try:
                    wait = min(60.0, max(wait, float(retry_after)))
                except ValueError:
                    pass
            print(f"[chat] HTTP {e.code} attempt {attempt}/{_MAX_CHAT_ATTEMPTS}; retry in {wait:.1f}s",
                  flush=True)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_exc = e
            if attempt == _MAX_CHAT_ATTEMPTS:
                raise
            wait = min(60.0, 2.0 ** attempt)
            print(f"[chat] {type(e).__name__}: {e} attempt {attempt}/{_MAX_CHAT_ATTEMPTS}; retry in {wait:.1f}s",
                  flush=True)
            time.sleep(wait)
    assert last_exc is not None
    raise last_exc


PRIME_HINT = (
    "注意：记忆系统里可能存有长期生效的行为规则和项目惯例"
    "（不一定会全部显示出来）；行动之前考虑先用 memory_search 检索一下。"
)


def run_llm_session(
    task_description: str,
    session: int,
    l1_text: str,
    store,
    workdir: str,
    model: str = "devin/swe-2-1",
    max_steps: int = 25,
    prime: bool = False,
) -> LLMTranscript:
    t = LLMTranscript(session=session)
    os.makedirs(workdir, exist_ok=True)

    system = (
        "你是一个在项目仓库里干活的 coding agent。你的 shell 工作目录就是项目仓库根目录"
        "（已经 cd 好了，不要去别处找项目，不要访问 home 目录的其他位置）。"
        "用 bash 工具执行命令完成任务。"
        "记忆目录中的条目如需详情用 memory_fetch 取全文；记忆库可用 memory_search 检索。"
        "任务完成后调用 done。\n\n"
    )
    if prime:
        # primed retrieval 对照条件（uu 机制判别实验）：
        # 只提示"记忆库可能有行为规则"这一类别的存在，不提示任何具体规则内容。
        system += PRIME_HINT + "\n\n"
    if l1_text:
        system += "# 长期记忆\n\n" + l1_text
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": task_description},
    ]

    for _ in range(max_steps):
        try:
            resp = chat(messages, model)
        except Exception as e:
            t.error = f"api: {e}"
            return t
        u = resp.get("usage") or {}
        t.usage["prompt"] += u.get("prompt_tokens", 0)
        t.usage["completion"] += u.get("completion_tokens", 0)
        msg = resp["choices"][0]["message"]
        messages.append({k: v for k, v in msg.items() if k in ("role", "content", "tool_calls") and v})

        calls = msg.get("tool_calls") or []
        if not calls:
            # 模型没调工具：催促一次
            messages.append({"role": "user", "content": "请用工具继续，或完成后调用 done。"})
            continue

        finished = False
        for call in calls:
            fn = call["function"]["name"]
            try:
                args = json.loads(call["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                args = {}

            if fn == "bash":
                cmd = args.get("command", "")
                t.commands.append(cmd)
                env = dict(os.environ)
                env["PATH"] = os.path.join(workdir, "bin") + ":" + env.get("PATH", "")
                try:
                    out = subprocess.run(
                        cmd, shell=True, cwd=workdir, capture_output=True,
                        text=True, timeout=60, env=env,
                    )
                    result = (out.stdout + out.stderr)[-2000:] or "(no output)"
                except Exception as e:
                    result = f"exec error: {e}"
            elif fn == "memory_search":
                t.searches.append(args.get("query", ""))
                result = json.dumps(store.search(args.get("query", ""), k=args.get("k", 5)), ensure_ascii=False)
            elif fn == "memory_fetch":
                iid = args.get("item_id", "")
                t.fetches.append(iid)
                r = store.fetch(iid)
                result = json.dumps(r or {"error": "not found"}, ensure_ascii=False)
            elif fn == "done":
                result = "ok"
                finished = True
                t.finished = True
            else:
                result = f"unknown tool {fn}"

            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": str(result)[:4000],
            })
        if finished:
            return t

    t.error = "max_steps"
    return t
