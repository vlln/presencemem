"""PackPlan -> L1 文本（design-mvp.md §5）。操作系统式分层渲染。"""

from __future__ import annotations

from .schema import Level, MemoryItem, PackPlan


def render(plan: PackPlan, items_by_id: dict[str, MemoryItem]) -> str:
    fulls, summaries, pointers = [], [], []
    for e in plan.entries:
        item = items_by_id.get(e.item_id)
        if item is None:
            continue
        if e.level == Level.FULL:
            fulls.append(f"- [{item.id}] {item.content}")
        elif e.level == Level.SUMMARY:
            summaries.append(f"- [{item.id}] {item.summary}")
        elif e.level == Level.POINTER:
            pointers.append(f"- {item.pointer}")

    parts = []
    if fulls:
        parts.append("## 必须遵守的约束与纠错（原文常驻）\n" + "\n".join(fulls))
    if summaries:
        parts.append("## 偏好与要点摘要\n" + "\n".join(summaries))
    if pointers:
        parts.append(
            "## 记忆目录\n"
            "以下条目只有一行索引，需要详情时用 memory_fetch 传入方括号里的 id 取全文：\n"
            + "\n".join(pointers)
        )
    return "\n\n".join(parts)
