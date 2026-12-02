"""启发式打分（design-mvp.md §3.1/§9）。

纯函数，不含 redundancy（去重在 packing 贪心循环内动态扣减）。
签名 Day 1 即 score(item, ctx) -> dict[Level, float]：MVP 用查表合成，
P2 换学习模型时 packing.py 零改动（§10）。
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .schema import Kind, Level, MemoryItem

DEFAULT_BASE_VALUE = {
    Kind.CONSTRAINT: 10.0,
    Kind.CORRECTION: 8.0,
    Kind.PREFERENCE: 5.0,
    Kind.PROCEDURE: 4.0,
    Kind.FACT: 2.0,
    Kind.EPISODE: 1.5,
}

# α/β 按 kind 差异化（§3.2：统一值会把 constraint 饿死在指针层）
DEFAULT_LEVEL_GAIN = {
    Kind.CONSTRAINT: {Level.POINTER: 0.05, Level.SUMMARY: 0.5},
    Kind.CORRECTION: {Level.POINTER: 0.05, Level.SUMMARY: 0.5},
    Kind.PREFERENCE: {Level.POINTER: 0.3, Level.SUMMARY: 0.7},
    Kind.PROCEDURE: {Level.POINTER: 0.3, Level.SUMMARY: 0.7},
    Kind.FACT: {Level.POINTER: 0.75, Level.SUMMARY: 0.9},
    Kind.EPISODE: {Level.POINTER: 0.75, Level.SUMMARY: 0.9},
}

# 半衰期天数；None = 无衰减（constraint/correction 不过期）
DEFAULT_HALFLIFE_DAYS = {
    Kind.CONSTRAINT: None,
    Kind.CORRECTION: None,
    Kind.PREFERENCE: 90.0,
    Kind.PROCEDURE: 60.0,
    Kind.FACT: 30.0,
    Kind.EPISODE: 30.0,
}


@dataclass
class ScoringConfig:
    base_value: dict = field(default_factory=lambda: dict(DEFAULT_BASE_VALUE))
    level_gain: dict = field(default_factory=lambda: {k: dict(v) for k, v in DEFAULT_LEVEL_GAIN.items()})
    halflife_days: dict = field(default_factory=lambda: dict(DEFAULT_HALFLIFE_DAYS))


@dataclass
class ScoreContext:
    now: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def value(item: MemoryItem, cfg: ScoringConfig, ctx: ScoreContext) -> tuple[float, dict]:
    """v_i = base(kind) × recency(kind, t)。返回 (值, 分解) 供 PackPlan 溯源。"""
    base = cfg.base_value[item.kind]
    halflife = cfg.halflife_days.get(item.kind)
    recency = 1.0
    if halflife:
        age_days = (ctx.now - _parse_ts(item.updated_at)).total_seconds() / 86400
        recency = math.pow(0.5, max(age_days, 0.0) / halflife)
    v = base * recency
    return v, {"base": base, "recency": recency}


def score(item: MemoryItem, ctx: ScoreContext, cfg: ScoringConfig | None = None) -> dict[Level, float]:
    """各粒度 gain。Day 1 签名即 dict[Level, float]，P2 直通（§10）。"""
    cfg = cfg or ScoringConfig()
    v, _ = value(item, cfg, ctx)
    gains = {Level.DROP: 0.0, Level.FULL: v}
    lg = cfg.level_gain[item.kind]
    gains[Level.POINTER] = lg.get(Level.POINTER, 0.3) * v
    gains[Level.SUMMARY] = lg.get(Level.SUMMARY, 0.7) * v
    # 无可用摘要（缺失或 stale）时 SUMMARY 粒度不存在（§7：宁可降级不用过期视图）
    if not item.summary or item.summary_stale:
        del gains[Level.SUMMARY]
    return gains
