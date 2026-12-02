"""MemoryItem / ItemStats / PackPlan 数据模型（design-mvp.md §2）。"""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class Kind(str, Enum):
    CONSTRAINT = "constraint"
    CORRECTION = "correction"
    PREFERENCE = "preference"
    PROCEDURE = "procedure"
    FACT = "fact"
    EPISODE = "episode"


class Level(str, Enum):
    DROP = "drop"
    POINTER = "pointer"
    SUMMARY = "summary"
    FULL = "full"


# 粒度升级顺序（凸包前的原始链）
LEVEL_ORDER = [Level.DROP, Level.POINTER, Level.SUMMARY, Level.FULL]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def new_id() -> str:
    return uuid.uuid4().hex[:12]


@dataclass
class ItemStats:
    sessions_present: int = 0
    fetch_count: int = 0
    correction_count: int = 0
    last_used_at: Optional[str] = None


@dataclass
class MemoryItem:
    id: str
    kind: Kind
    content: str
    content_hash: str
    pointer: str
    summary: Optional[str] = None
    summary_stale: bool = False
    superseded: bool = False  # 已被更新条目覆盖（过时记忆），packing 跳过
    created_at: str = field(default_factory=utcnow)
    updated_at: str = field(default_factory=utcnow)
    source: str = ""
    tags: list[str] = field(default_factory=list)
    stats: ItemStats = field(default_factory=ItemStats)

    @classmethod
    def create(
        cls,
        kind: Kind | str,
        content: str,
        summary: Optional[str] = None,
        source: str = "",
        tags: Optional[list[str]] = None,
    ) -> "MemoryItem":
        kind = Kind(kind)
        item_id = new_id()
        return cls(
            id=item_id,
            kind=kind,
            content=content,
            content_hash=content_hash(content),
            pointer=make_pointer(item_id, content),
            summary=summary,
            source=source,
            tags=tags or [],
        )

    def to_dict(self) -> dict:
        d = asdict(self)
        d["kind"] = self.kind.value
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "MemoryItem":
        d = dict(d)
        d["kind"] = Kind(d["kind"])
        d["stats"] = ItemStats(**d.get("stats", {}))
        d["tags"] = list(d.get("tags") or [])
        return cls(**d)


def make_pointer(item_id: str, content: str) -> str:
    """指针视图：纯模板。目录语义由分区标题统一交代（见 render.py），
    逐条不重复操作说明——否则短记忆的指针比原文还贵，粒度体系失效。"""
    first_line = content.strip().splitlines()[0] if content.strip() else ""
    # 指针必须便宜：中文每字约 1 token， snippet 超长会让指针逼近原文成本，
    # 粒度体系失效（实测 40 字符 ≈ 39 tok，比短原文还贵）。
    snippet = first_line[:16]
    return f"[{item_id}] {snippet}"


@dataclass
class PackEntry:
    item_id: str
    level: Level
    cost: int
    score: float
    score_breakdown: dict = field(default_factory=dict)


@dataclass
class RejectEntry:
    item_id: str
    reason: str


@dataclass
class PackPlan:
    created_at: str
    budget: int
    memory_snapshot_hash: str
    entries: list[PackEntry]
    rejected: list[RejectEntry]
    total_cost: int
    constraint_floor_overflow: bool = False  # 约束地板装不下全部约束时为真（调用方应升级预算或告警）

    def to_dict(self) -> dict:
        return {
            "created_at": self.created_at,
            "budget": self.budget,
            "memory_snapshot_hash": self.memory_snapshot_hash,
            "entries": [
                {
                    "item_id": e.item_id,
                    "level": e.level.value,
                    "cost": e.cost,
                    "score": e.score,
                    "score_breakdown": e.score_breakdown,
                }
                for e in self.entries
            ],
            "rejected": [asdict(r) for r in self.rejected],
            "total_cost": self.total_cost,
        }
