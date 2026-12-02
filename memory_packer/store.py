"""SQLite + FTS5 持久化（design-mvp.md §4）。

四张表：items / pack_plans / fts(FTS5 虚表) / events。
视图一致性：content 更新 → content_hash 变 → summary 置 stale（§7，派生失效而非同步）。
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from .schema import Kind, MemoryItem, PackPlan, content_hash, make_pointer, utcnow

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    pointer TEXT NOT NULL,
    summary TEXT,
    summary_stale INTEGER NOT NULL DEFAULT 0,
    superseded INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT '',
    tags TEXT NOT NULL DEFAULT '[]',
    stats TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS pack_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    plan_json TEXT NOT NULL
);

-- trigram：CJK 子串匹配的最小可用 tokenizer（unicode61 把连续中文当
-- 单个不可分 token，中文子串查询全部落空）。代价：FTS 查询要求 ≥3 字符，
-- 更短的查询在 search() 里走 LIKE 兜底。
CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(
    item_id UNINDEXED,
    content,
    summary,
    tags,
    tokenize = 'trigram'
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    type TEXT NOT NULL,
    item_id TEXT,
    detail TEXT NOT NULL DEFAULT '{}'
);
"""


class Store:
    def __init__(self, path: str | Path = "memory.db"):
        self.path = str(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # ---- CRUD ----

    def add(self, item: MemoryItem) -> MemoryItem:
        self.conn.execute(
            """INSERT INTO items
               (id, kind, content, content_hash, pointer, summary, summary_stale,
                superseded, created_at, updated_at, source, tags, stats)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                item.id, item.kind.value, item.content, item.content_hash,
                item.pointer, item.summary, int(item.summary_stale),
                int(item.superseded), item.created_at, item.updated_at, item.source,
                json.dumps(item.tags, ensure_ascii=False),
                json.dumps(vars(item.stats)),
            ),
        )
        self._index_fts(item)
        self._log("store", item.id, {"kind": item.kind.value})
        self.conn.commit()
        return item

    def get(self, item_id: str) -> Optional[MemoryItem]:
        row = self.conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        return self._row_to_item(row) if row else None

    def all_items(self) -> list[MemoryItem]:
        rows = self.conn.execute("SELECT * FROM items ORDER BY created_at").fetchall()
        return [self._row_to_item(r) for r in rows]

    def update_content(self, item_id: str, new_content: str) -> Optional[MemoryItem]:
        """更新原文：content_hash 变 → summary 置空并标 stale（§7 派生失效）。"""
        item = self.get(item_id)
        if item is None:
            return None
        item.content = new_content
        item.content_hash = content_hash(new_content)
        item.pointer = make_pointer(item_id, new_content)
        item.summary = None
        item.summary_stale = True
        item.updated_at = utcnow()
        self._save(item)
        self._log("update", item_id, {})
        return item

    def set_summary(self, item_id: str, summary: str) -> None:
        item = self.get(item_id)
        if item is None:
            raise KeyError(item_id)
        item.summary = summary
        item.summary_stale = False
        item.updated_at = utcnow()
        self._save(item)

    def delete(self, item_id: str) -> None:
        self.conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self.conn.execute("DELETE FROM fts WHERE item_id = ?", (item_id,))
        self._log("delete", item_id, {})
        self.conn.commit()

    # ---- 检索 ----

    def search(self, query: str, k: int = 5) -> list[dict]:
        """FTS5 trigram 全文检索，返回片段而非全文（§4.2）。

        trigram 要求每个查询词 ≥3 字符；不足时该项走 LIKE 兜底。
        """
        terms = [t.strip() for t in query.split() if t.strip()]
        if not terms:
            return []
        fts_terms = [t for t in terms if len(t) >= 3]
        like_terms = [t for t in terms if len(t) < 3]

        out: list[dict] = []
        seen: set[str] = set()

        if fts_terms:
            # FTS5 查询转义（2026-12-01 v9 探针实测 bug）：裸 token 里的引号/
            # 括号/运算符会被当 FTS5 语法解析，中文混排查询直接
            # "no such column" 崩溃。双写内嵌引号是 FTS5 标准转义。
            def _q(t: str) -> str:
                return '"' + t.replace('"', '""') + '"'
            match = " OR ".join(_q(t) for t in fts_terms)
            rows = self.conn.execute(
                """SELECT f.item_id,
                          snippet(fts, 0, '', '', '…', 24) AS snippet,
                          rank
                   FROM fts f
                   WHERE fts MATCH ?
                   ORDER BY rank
                   LIMIT ?""",
                (match, k),
            ).fetchall()
            for r in rows:
                item = self.get(r["item_id"])
                if item is None or item.id in seen:
                    continue
                seen.add(item.id)
                out.append({
                    "id": item.id,
                    "snippet": r["snippet"],
                    "kind": item.kind.value,
                    "score": -r["rank"],
                })

        for t in like_terms:
            rows = self.conn.execute(
                "SELECT id, content FROM items WHERE content LIKE ? LIMIT ?",
                (f"%{t}%", k),
            ).fetchall()
            for r in rows:
                if r["id"] in seen:
                    continue
                item = self.get(r["id"])
                if item is None:
                    continue
                seen.add(item.id)
                idx = r["content"].find(t)
                snippet = r["content"][max(0, idx - 10): idx + len(t) + 14]
                out.append({
                    "id": item.id,
                    "snippet": snippet,
                    "kind": item.kind.value,
                    "score": 0.0,
                })

        out = out[:k]
        self._log("search", None, {"query": query, "hits": len(out)})
        return out

    def fetch(self, item_id: str) -> Optional[dict]:
        item = self.get(item_id)
        if item is None:
            return None
        item.stats.fetch_count += 1
        item.stats.last_used_at = utcnow()
        self._save(item, commit=False)
        self._log("fetch", item_id, {})
        self.conn.commit()
        return {
            "id": item.id,
            "content": item.content,
            "kind": item.kind.value,
            "updated_at": item.updated_at,
        }

    # ---- PackPlan / stats ----

    def save_plan(self, plan: PackPlan) -> None:
        self.conn.execute(
            "INSERT INTO pack_plans (created_at, plan_json) VALUES (?,?)",
            (plan.created_at, json.dumps(plan.to_dict(), ensure_ascii=False)),
        )
        # sessions_present 统计：入选条目 +1
        for e in plan.entries:
            self.conn.execute(
                """UPDATE items SET stats = json_set(stats, '$.sessions_present',
                       COALESCE(json_extract(stats, '$.sessions_present'), 0) + 1)
                   WHERE id = ?""",
                (e.item_id,),
            )
        self.conn.commit()

    # ---- 内部 ----

    def _save(self, item: MemoryItem, commit: bool = True) -> None:
        self.conn.execute(
            """UPDATE items SET kind=?, content=?, content_hash=?, pointer=?, summary=?,
               summary_stale=?, superseded=?, created_at=?, updated_at=?, source=?, tags=?, stats=?
               WHERE id=?""",
            (
                item.kind.value, item.content, item.content_hash, item.pointer,
                item.summary, int(item.summary_stale), int(item.superseded), item.created_at,
                item.updated_at, item.source,
                json.dumps(item.tags, ensure_ascii=False),
                json.dumps(vars(item.stats)),
                item.id,
            ),
        )
        self.conn.execute("DELETE FROM fts WHERE item_id = ?", (item.id,))
        self._index_fts(item)
        if commit:
            self.conn.commit()

    def _index_fts(self, item: MemoryItem) -> None:
        self.conn.execute(
            "INSERT INTO fts (item_id, content, summary, tags) VALUES (?,?,?,?)",
            (
                item.id,
                item.content,
                item.summary or "",
                " ".join(item.tags),
            ),
        )

    def _log(self, type_: str, item_id: Optional[str], detail: dict) -> None:
        self.conn.execute(
            "INSERT INTO events (ts, type, item_id, detail) VALUES (?,?,?,?)",
            (utcnow(), type_, item_id, json.dumps(detail, ensure_ascii=False)),
        )

    def _row_to_item(self, row: sqlite3.Row) -> MemoryItem:
        return MemoryItem.from_dict({
            "id": row["id"],
            "kind": row["kind"],
            "content": row["content"],
            "content_hash": row["content_hash"],
            "pointer": row["pointer"],
            "summary": row["summary"],
            "summary_stale": bool(row["summary_stale"]),
            "superseded": bool(row["superseded"]) if "superseded" in row.keys() else False,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "source": row["source"],
            "tags": json.loads(row["tags"]),
            "stats": json.loads(row["stats"]),
        })
