"""极简记忆系统：L1 作用域 rules markdown + L2 SQLite FTS5 事实库 + 编辑式异步写入。

L1：{root}/rules/global.md + {root}/rules/{project}.md，只存现行硬约束（每条 15-30 token
短指令）。读取是全文确定性拼接进 system prompt，零检索零打分。
L2：{root}/l2.db 的 append-only 事实库（facts + facts_fts），只暴露 search/fetch 工具。
写入：session 结束后 consolidate() 一次 LLM 调用直接编辑 rules 文件（增/删/合并）+
事实抽取；一个动作同时解决切分/去重/冲突覆盖/压缩。
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from .packing import count_tokens

GATEWAY = os.environ.get("MP_GATEWAY", "http://127.0.0.1:3425/v1")
API_KEY = os.environ.get("MP_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
DEFAULT_MODEL = "devin/swe-2-1"
MAX_TRANSCRIPT_TOKENS = 8000

CONSOLIDATE_PROMPT = """你是一个 agent 的长期记忆整理器。下面是一次工作 session 的对话记录，
以及该项目现行的规则文件（L1，会全文注入未来每次 session 的 system prompt）。

## 项目：{project}

## 现行规则文件内容（可能是空的）

```
{rules_before}
```

## 对话记录（可能截断）

```
{transcript}
```

## 任务

(a) 编辑规则文件：如果对话中出现了**面向未来的现行行为约束**——用户纠错、红线禁令、
    流程纪律、工具偏好——直接编辑上面的规则文件。编辑方式包括：新增规则、合并重复规则、
    **删除被新信息明确推翻的旧规则**（冲突覆盖）。
    每条规则必须是一行 15-30 token 的短指令，以 "- " 开头，只写规则本身（做什么/不做什么、
    用什么工具/命令），不写背景故事、不写原因解释。
    **保护条款：除非新信息明确推翻某条规则，否则不得删除或弱化现有规则。
    合并时必须保留原规则的关键否定词（禁止/不要/不得）和具体命令/工具名。**
    如果对话中没有产生任何面向未来的行为约束（只有事实、技术细节、已完成的工作），
    规则文件保持不变。

(b) 提取事实：把对话中的客观事实、配置变更、技术决策、事件提取为事实条目，
    每条保留细节（具体参数、路径、版本、数字），独立于规则文件。这些是 L2 检索库的输入。

## 输出格式

只输出一个 JSON 对象（不要 markdown 代码块，不要解释）：

{{"rules_patch": <编辑后的完整规则文件内容字符串，或 null 表示无变化>, "facts": [<事实字符串>, ...]}}

注意 rules_patch 是**编辑后的完整文件内容**（不是 diff），无变化时必须为 null。"""


CONSOLIDATE_PROMPT_V2 = CONSOLIDATE_PROMPT.replace(
    "(a) 编辑规则文件：如果对话中出现了**面向未来的现行行为约束**——用户纠错、红线禁令、\n    流程纪律、工具偏好——直接编辑上面的规则文件。",
    "(a) 编辑规则文件：如果对话中出现了**面向未来的现行行为约束**——用户纠错、红线禁令、\n    流程纪律、工具偏好，**以及程序性知识**（做完 X 后必须做 Y、操作顺序、\n    前置检查、改配置后必须重新渲染/重启/迁移等『改了不生效』型纪律）——\n    直接编辑上面的规则文件。",
).replace(
    "(b) 提取事实：把对话中的客观事实、配置变更、技术决策、事件提取为事实条目，\n    每条保留细节（具体参数、路径、版本、数字），独立于规则文件。这些是 L2 检索库的输入。",
    "(b) 提取事实：把对话中的客观事实、配置变更、技术决策、事件提取为事实条目。\n    **每个独立的细节单元（一个参数、一条命名规范、一个端口、一个 TTL）拆成独立条目**，\n    不要把多个细节合并成一段长文——检索命中精度依赖原子粒度。\n    每条保留完整细节（具体参数、路径、版本、数字），独立于规则文件。这些是 L2 检索库的输入。",
)
assert CONSOLIDATE_PROMPT_V2 != CONSOLIDATE_PROMPT, "v2 prompt 未生效"


CONSOLIDATE_PROMPT_V3 = CONSOLIDATE_PROMPT.replace(
    "(a) 编辑规则文件：如果对话中出现了**面向未来的现行行为约束**——用户纠错、红线禁令、\n    流程纪律、工具偏好——直接编辑上面的规则文件。",
    "(a) 编辑规则文件：如果对话中出现了**面向未来的现行行为约束**——用户纠错、红线禁令、\n    流程纪律、工具偏好——直接编辑上面的规则文件。\n    **此外，高频操作细节同样进规则文件**：项目特有的端口、命名格式、TTL、\n    目录约定、命令用法等——只要它是在同类任务中**每次都需要**的具体细节\n    （而非一次性事件记录），就以短指令形式写入。\n    程序性知识（做完 X 后必须做 Y、改配置后必须重新渲染/重启等）也进规则文件。\n    判据：未来同类任务中缺失它会导致错误吗？会，就进规则文件；\n    只是背景信息或一次性事实，进事实库。",
)
assert CONSOLIDATE_PROMPT_V3 != CONSOLIDATE_PROMPT


_RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}
_MAX_ATTEMPTS = int(os.environ.get("MP_CHAT_ATTEMPTS", "5"))


def _chat(prompt: str, model: str = DEFAULT_MODEL, gateway: str = GATEWAY,
          timeout: int = 180) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 4096,
        "temperature": 0,
    }).encode()
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        req = urllib.request.Request(
            f"{gateway}/chat/completions", data=body,
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read())
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code not in _RETRYABLE_STATUS or attempt == _MAX_ATTEMPTS:
                raise
            wait = min(60.0, 2.0 ** attempt)
            retry_after = e.headers.get("Retry-After") if e.headers else None
            if retry_after:
                try:
                    wait = min(60.0, max(wait, float(retry_after)))
                except ValueError:
                    pass
            print(f"[minimal] HTTP {e.code} attempt {attempt}/{_MAX_ATTEMPTS}; retry in {wait:.1f}s", flush=True)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt == _MAX_ATTEMPTS:
                raise
            wait = min(60.0, 2.0 ** attempt)
            print(f"[minimal] network error attempt {attempt}/{_MAX_ATTEMPTS}; retry in {wait:.1f}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def _extract_json(text: str) -> dict | None:
    """容错提取第一个完整 JSON 对象（字符串字面量内花括号不计深度）。"""
    start = text.find("{")
    if start < 0:
        return None
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        c = text[i]
        if esc:
            esc = False
            continue
        if c == "\\" and in_str:
            esc = True
        elif c == '"':
            in_str = not in_str
        elif not in_str:
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        return None
    return None


class MinimalMemory:
    """L1 rules + L2 FTS5 事实库的极简记忆系统。"""

    def __init__(self, root: str, project: str,
                 model: str = DEFAULT_MODEL, gateway: str = GATEWAY,
                 prompt_variant: str = "v1"):
        self.root = Path(root)
        self.project = project
        self.model = model
        self.gateway = gateway
        self.prompt_variant = prompt_variant
        (self.root / "rules").mkdir(parents=True, exist_ok=True)
        (self.root / "audit").mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.root / "l2.db"), check_same_thread=False)
        self._lock = threading.Lock()
        cur = self.conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS facts ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, project TEXT, content TEXT)"
        )
        try:
            cur.execute("ALTER TABLE facts ADD COLUMN fetch_count INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # 列已存在
        try:
            cur.execute(
                "CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts "
                "USING fts5(content, content='facts', content_rowid='id', "
                "tokenize='trigram')"
            )
        except sqlite3.OperationalError:
            pass
        self.conn.commit()

    # ---- 路径 ----
    def _rules_path(self) -> Path:
        return self.root / "rules" / f"{self.project}.md"

    def _read(self, p: Path) -> str:
        return p.read_text(encoding="utf-8") if p.exists() else ""

    # ---- L1 读取 ----
    def load_l1(self) -> str:
        """拼 global.md + {project}.md 全文，供 system prompt 注入。"""
        parts = []
        global_md = self._read(self.root / "rules" / "global.md")
        proj_md = self._read(self._rules_path())
        if global_md.strip():
            parts.append(global_md.strip())
        if proj_md.strip():
            parts.append(proj_md.strip())
        return "\n\n".join(parts)

    # ---- L2 读写 ----
    def append_fact(self, content: str, ts: str, project: str | None = None) -> int:
        with self._lock:
            cur = self.conn.cursor()
            cur.execute(
                "INSERT INTO facts (ts, project, content) VALUES (?, ?, ?)",
                (ts, project or self.project, content),
            )
            rowid = cur.lastrowid
            cur.execute("INSERT INTO facts_fts (rowid, content) VALUES (?, ?)",
                        (rowid, content))
            self.conn.commit()
            return rowid

    def search(self, query: str, k: int = 5) -> list[dict]:
        """三阶段检索（2026-12-03 纵向验证教训）：
        FTS5 多词查询默认 AND 语义——agent 的自然语言查询（"缓存键冲突怎么解决"）
        几乎必含一个不在文档里的词，导致全军覆没。策略：
        1. 原样查询（AND）——精度最高
        2. 分词后 OR 查询，bm25 排序——召回兜底（trigram 下中文按 3 字切片）
        3. 逐词尝试——最后手段
        片段给足 64 token 让 agent 能判断是否值得 fetch。
        """
        cur = self.conn.cursor()

        def _run(match_q: str):
            try:
                return cur.execute(
                    "SELECT f.id, snippet(facts_fts, 0, '[', ']', '…', 64), f.ts "
                    "FROM facts_fts JOIN facts f ON f.id = facts_fts.rowid "
                    "WHERE facts_fts MATCH ? ORDER BY bm25(facts_fts) LIMIT ?",
                    (match_q, k),
                ).fetchall()
            except sqlite3.OperationalError:
                return []

        rows = _run(query)
        if not rows:
            # OR 改写：英文/数字 token + 中文 2-4 字滑窗词（trigram 索引粒度）
            tokens = re.findall(r"[a-zA-Z0-9_\-]{2,}|[\u4e00-\u9fff]", query)
            # 中文单字太多会噪音爆炸——合并连续中文为 2-3 字片段
            merged: list[str] = []
            buf = ""
            for t in tokens:
                if re.fullmatch(r"[\u4e00-\u9fff]", t):
                    buf += t
                else:
                    if buf:
                        merged.append(buf)
                        buf = ""
                    merged.append(t)
            if buf:
                merged.append(buf)
            qparts = []
            for m in merged:
                if re.fullmatch(r"[\u4e00-\u9fff]+", m) and len(m) > 3:
                    # 长中文串切成 2-3 字片段取前几个
                    qparts.extend(m[i:i + 3] for i in range(0, min(len(m) - 2, 9), 3))
                else:
                    qparts.append(m)
            qparts = [p for p in qparts if len(p) >= 2][:8]
            if qparts:
                rows = _run(" OR ".join(f'"{p}"' for p in qparts))
        if not rows and qparts:
            for p in qparts[:4]:
                rows = _run(f'"{p}"')
                if rows:
                    break
        return [{"id": r[0], "snippet": r[1], "ts": r[2]} for r in rows]

    PROMOTE_THRESHOLD = 2  # fetch 达此次数的事实晋升进 L1（v4 晋升机制）

    def fetch(self, item_id: int) -> dict | None:
        cur = self.conn.cursor()
        row = cur.execute(
            "SELECT id, ts, project, content FROM facts WHERE id = ?", (item_id,)
        ).fetchone()
        if row is None:
            return None
        promoted = False
        if getattr(self, "promotion_enabled", False):
            cur.execute("UPDATE facts SET fetch_count = COALESCE(fetch_count,0) + 1 WHERE id = ?",
                        (item_id,))
            n = cur.execute("SELECT fetch_count FROM facts WHERE id = ?", (item_id,)).fetchone()[0]
            if n >= self.PROMOTE_THRESHOLD:
                self._promote_to_l1(item_id, row[3])
                promoted = True
            self.conn.commit()
        return {"id": row[0], "ts": row[1], "project": row[2], "content": row[3],
                "promoted": promoted}

    def _promote_to_l1(self, item_id: int, content: str) -> None:
        """零 LLM 晋升：事实被实践反复验证（重复 fetch）后成为 L1 常住民。
        L1 追加一行指令化文本，L2 删除（避免双通道不一致——同晋升的单写原则）。"""
        line = content.strip()
        if not line.startswith("- "):
            line = "- " + line
        path = self._rules_path()
        existing = self._read(path)
        if line not in existing:  # 幂等
            with open(path, "a", encoding="utf-8") as f:
                f.write(("\n" if existing and not existing.endswith("\n") else "") + line + "\n")
        cur = self.conn.cursor()
        cur.execute("DELETE FROM facts WHERE id = ?", (item_id,))
        cur.execute("INSERT INTO facts_fts(facts_fts, rowid, content) VALUES('delete', ?, ?)",
                    (item_id, content))

    # ---- 编辑式写入 ----
    def consolidate(self, transcript: str, model: str | None = None,
                    prompt_variant: str = "v1") -> dict:
        """一次 LLM 调用完成规则编辑 + 事实抽取。解析失败时安全失败（零写入）。"""
        model = model or self.model
        rules_before = self._read(self._rules_path())
        ts = time.strftime("%Y%m%d-%H%M%S")

        # 截断到 token 上限（按字符比例近似裁剪）
        n_tokens = count_tokens(transcript)
        if n_tokens > MAX_TRANSCRIPT_TOKENS:
            ratio = MAX_TRANSCRIPT_TOKENS / n_tokens
            transcript = transcript[:int(len(transcript) * ratio)]
            transcript += "\n…[truncated]"

        variant = getattr(self, "prompt_variant", prompt_variant)
        if variant == "v3":
            template = CONSOLIDATE_PROMPT_V3
        elif variant == "v2":
            template = CONSOLIDATE_PROMPT_V2
        else:
            template = CONSOLIDATE_PROMPT
        prompt = template.format(
            project=self.project,
            rules_before=rules_before or "(空)",
            transcript=transcript,
        )

        result = {"rules_changed": False, "n_facts": 0,
                  "rules_before": rules_before, "rules_after": rules_before}
        audit = {"ts": ts, "project": self.project, "model": model}

        try:
            raw = _chat(prompt, model=model, gateway=self.gateway)
        except Exception as e:
            result["error"] = f"llm_call_failed: {e}"
            audit["error"] = result["error"]
            self._write_audit(ts, audit)
            return result
        audit["raw_output"] = raw

        parsed = _extract_json(raw)
        if parsed is None or not isinstance(parsed, dict) \
                or not isinstance(parsed.get("facts", []), list):
            result["error"] = "parse_failed"
            audit["error"] = "parse_failed"
            self._write_audit(ts, audit)
            return result  # 安全失败：零写入

        patch = parsed.get("rules_patch")
        facts = [f for f in parsed.get("facts", []) if isinstance(f, str) and f.strip()]
        audit["rules_patch"] = patch
        audit["facts"] = facts

        if isinstance(patch, str) and patch.strip() and patch != rules_before:
            self._rules_path().write_text(patch, encoding="utf-8")
            result["rules_changed"] = True
            result["rules_after"] = patch

        fact_ts = time.strftime("%Y-%m-%d %H:%M:%S")
        for fact in facts:
            self.append_fact(fact.strip(), fact_ts)
        result["n_facts"] = len(facts)

        self._write_audit(ts, audit)
        return result

    def _write_audit(self, ts: str, audit: dict) -> None:
        for attempt in range(100):
            suffix = f"-{attempt}" if attempt else ""
            path = self.root / "audit" / f"{ts}{suffix}.json"
            if not path.exists():
                path.write_text(json.dumps(audit, ensure_ascii=False, indent=2),
                                encoding="utf-8")
                return
