"""暴露给 Agent 的三个工具（design-mvp.md §4.2）。

薄适配层：核心逻辑在 store.py，这里只定义工具签名与返回格式，
harness 对接（DSH 工具定义、MCP 等）各自包装这三函数即可。
"""

from __future__ import annotations

from .schema import Kind, MemoryItem
from .store import Store


def memory_search(store: Store, query: str, k: int = 5) -> list[dict]:
    """全文检索 L2，返回片段而非全文。Agent 据此决定是否 memory_fetch。"""
    return store.search(query, k=k)


def memory_fetch(store: Store, item_id: str) -> dict | None:
    """取单条原文——指针条目的落点。自动累计 fetch_count 统计。"""
    return store.fetch(item_id)


def memory_store(store: Store, kind: str, content: str, tags: list[str] | None = None) -> dict:
    """写入新记忆，直接落 L2（L1 本会话冻结，下次装载才参与 packing）。"""
    item = MemoryItem.create(Kind(kind), content, source="agent", tags=tags)
    store.add(item)
    return {"id": item.id}


# 工具 schema 描述（供 harness 生成工具定义）
TOOL_DESCRIPTIONS = {
    "memory_search": {
        "description": "在长期记忆库中全文检索，返回片段。需要完整内容时用 memory_fetch 取。",
        "params": {"query": "检索关键词（空格分隔多词）", "k": "返回条数，默认 5"},
    },
    "memory_fetch": {
        "description": "按 id 取一条记忆的完整原文。记忆目录中 [id] 开头的条目用这个取全文。",
        "params": {"item_id": "记忆条目的 id"},
    },
    "memory_store": {
        "description": "把值得长期记住的信息写入记忆库（约束/偏好/事实/流程）。下次会话生效。",
        "params": {"kind": "constraint|correction|preference|procedure|fact|episode",
                   "content": "记忆内容", "tags": "可选标签列表"},
    },
}
