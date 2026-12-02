"""MCKP 上凸包贪心求解器（design-mvp.md §3.2）。

纯函数：items + budget -> PackPlan。全程确定性（§3.3）：
无随机性，同分按 item id 字典序破。

redundancy 在贪心循环内动态扣减（§3.1：打分是纯函数，不含去重）。
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import tiktoken

from .schema import Level, MemoryItem, PackEntry, PackPlan, RejectEntry, utcnow
from .scoring import ScoreContext, ScoringConfig, score

_enc = None


def count_tokens(text: str) -> int:
    global _enc
    if _enc is None:
        _enc = tiktoken.get_encoding("cl100k_base")
    return len(_enc.encode(text))


def level_cost(item: MemoryItem, level: Level) -> int:
    if level == Level.DROP:
        return 0
    if level == Level.POINTER:
        return count_tokens(item.pointer)
    return count_tokens(item.content)


def convex_hull(points: list[tuple[int, float, Level]]) -> list[tuple[int, float, Level]]:
    """上凸包：剔除 LP-dominated 粒度点。

    输入 (cost, gain, level)，返回凸包顶点序列（含 DROP 起点）。
    性质：相邻顶点的边际性价比（Δgain/Δcost）严格递减——斜率不减的中间
    顶点要么在弦下（被支配）、要么阻挡跨级跳跃，一律剔除。
    """
    pts = sorted(points, key=lambda p: (p[0], -p[1]))
    # 同 cost 只留最高 gain
    dedup: list[tuple[int, float, Level]] = []
    for p in pts:
        if dedup and dedup[-1][0] == p[0]:
            if p[1] > dedup[-1][1]:
                dedup[-1] = p
            continue
        dedup.append(p)

    def slope(a, b) -> float:
        dc = b[0] - a[0]
        return (b[1] - a[1]) / dc if dc else float("inf")

    hull: list[tuple[int, float, Level]] = []
    for p in dedup:
        # gain 不随 cost 递增的点被支配，跳过
        if hull and p[1] <= hull[-1][1]:
            continue
        # 斜率非严格递减（新段斜率 >= 前段斜率）时，中间顶点被剔除
        while len(hull) >= 2 and slope(hull[-2], hull[-1]) <= slope(hull[-1], p):
            hull.pop()
        # 末点到新点斜率非正：增益无增长，无意义（除非 gain 更高但 cost 相同，已去重）
        hull.append(p)
    return hull


def token_set(text: str) -> set[str]:
    """字符 bigram 集合（CJK 友好）。用于 redundancy 重叠度估计。"""
    t = "".join(text.lower().split())
    return {t[i:i + 2] for i in range(len(t) - 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def containment(a: set[str], b: set[str]) -> float:
    """包含度：|a∩b|/min(|a|,|b|)。redundancy 用这个——
    近重复是一方几乎被另一方包含，Jaccard 会被长度差稀释漏检（实测 0.43 < 0.6 阈值）。"""
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


@dataclass
class PackConfig:
    scoring: ScoringConfig | None = None
    redundancy_threshold: float = 0.6
    constraint_floor: bool = False
    disabled_levels: frozenset = frozenset()  # 从求解器候选集屏蔽的粒度（SUMMARY 消融实验用）
    score_fn: object = None  # 可选：(item, ctx) -> dict[Level, float]，覆盖默认 score（无标签估值实验用）
    """约束地板（b150-v10 实测动机）：CONSTRAINT/CORRECTION 类条目在预算竞争开始前
    以最高粒度强制预留——unknown-unknown 约束 DROP 后检索兜底在行为上不存在
    （agent 不知道要搜，10/10 零搜索实测），约束被挤掉的代价高于事实丢失。
    约束总成本超预算时按 base value 降序尽量预留，plan 置 overflow 标志。"""


def cluster_near_duplicates(items: list[MemoryItem], threshold: float = 0.6) -> list[MemoryItem]:
    """装载前近重复聚类：containment >= threshold 的记忆只保留内容最全者。

    动机：贪心按密度选，更短的残缺副本密度更高、总被先选，
    canonical 随后被自己副本压制——压制机制方向反了（2026-12-01 实测）。
    聚类在装载前做，与顺序无关。
    """
    if len(items) < 2:
        return items
    tsets = {i.id: token_set(i.content) for i in items}
    # 按内容长度降序处理：长者优先成为代表
    order = sorted(items, key=lambda i: -len(i.content))
    killed: set[str] = set()
    reps: list[MemoryItem] = []
    for cand in order:
        if cand.id in killed:
            continue
        reps.append(cand)
        for other in order:
            if other.id == cand.id or other.id in killed or other is cand:
                continue
            if containment(tsets[other.id], tsets[cand.id]) >= threshold:
                killed.add(other.id)
    return reps


def pack(
    items: list[MemoryItem],
    budget: int,
    cfg: PackConfig | None = None,
    ctx: ScoreContext | None = None,
) -> PackPlan:
    cfg = cfg or PackConfig()
    ctx = ctx or ScoreContext()
    # 注意：cfg.redundancy_threshold 同时控制装载前聚类与贪心内压制。
    # 两者语义一致（越宽松的去重阈值 = 越激进的重复压制），但粗粒度记忆单元
    # （如整个对话 session 作一条）共享大量客套话 bigram，必须调高阈值——
    # 否则 0.6 的 containment 会把全部 session 误判为近重复（2026-12-02 LME 实测）。
    items = cluster_near_duplicates(items, cfg.redundancy_threshold)

    # 每条记忆：凸包顶点序列 + 全文 token 集（redundancy 用）
    hulls: dict[str, list[tuple[int, float, Level]]] = {}
    gains: dict[str, dict] = {}
    toksets: dict[str, set[str]] = {}
    pos: dict[str, int] = {}  # 当前所在凸包顶点下标

    for item in items:
        if getattr(item, "superseded", False):
            continue  # 过时记忆不参与装载（§7 作废语义）
        g = cfg.score_fn(item, ctx) if cfg.score_fn else score(item, ctx, cfg.scoring)
        gains[item.id] = g
        pts = [(level_cost(item, lv), g[lv], lv) for lv in g if lv not in cfg.disabled_levels]
        hull = convex_hull(pts)
        # 保证 DROP 在凸包起点
        if not hull or hull[0][2] != Level.DROP:
            hull = [(0, 0.0, Level.DROP)] + [p for p in hull if p[2] != Level.DROP]
        hulls[item.id] = hull
        pos[item.id] = 0
        toksets[item.id] = token_set(item.content)

    spent = 0
    selected: dict[str, Level] = {i.id: Level.DROP for i in items}

    floor_overflow = False
    if cfg.constraint_floor:
        # 约束地板：按 base value 降序强制升到凸包最高顶点，直到预算装不下
        from .schema import Kind as _K
        floor_items = sorted(
            (i for i in items if i.id in hulls and i.kind in (_K.CONSTRAINT, _K.CORRECTION)),
            key=lambda i: -(cfg.scoring.base_value.get(i.kind, 0.0) if cfg.scoring else 0.0),
        )
        for it in floor_items:
            hull = hulls[it.id]
            fi = max(range(len(hull)), key=lambda j: hull[j][1])
            cost = hull[fi][0]
            if spent + cost <= budget:
                spent += cost
                pos[it.id] = fi
                selected[it.id] = hull[fi][2]
            else:
                floor_overflow = True
    selected_toksets: list[tuple[str, set]] = []
    redundancy_killed: set[str] = set()

    def marginal(item_id: str) -> tuple[float, int, Level] | None:
        """当前凸包顶点→下一顶点的 (边际gain, 边际cost, 目标level)。"""
        hull = hulls[item_id]
        i = pos[item_id]
        if i + 1 >= len(hull):
            return None
        c0, g0, _ = hull[i]
        c1, g1, lv = hull[i + 1]
        return (g1 - g0, c1 - c0, lv)

    while True:
        best = None  # (ratio, item_id, dg, dc, level)
        for item in items:
            if item.id not in hulls:
                continue  # superseded 等被排除的条目
            m = marginal(item.id)
            if m is None:
                continue
            dg, dc, lv = m
            if dc <= 0 or dg <= 0:
                continue
            if spent + dc > budget:
                continue
            # redundancy 动态扣减：与已选集合重叠则折扣 gain
            eff = dg
            if item.id in redundancy_killed:
                continue
            max_overlap = max(
                (containment(toksets[item.id], s) for owner, s in selected_toksets if owner != item.id),
                default=0.0,
            )
            if max_overlap >= cfg.redundancy_threshold and selected_toksets:
                continue  # 整体冗余：本条不再升级
            eff = dg * (1.0 - max_overlap * 0.5) if selected_toksets else dg
            ratio = eff / dc
            key = (ratio, tuple(sorted([item.id]))[0])
            if best is None or ratio > best[0] or (ratio == best[0] and item.id < best[1]):
                best = (ratio, item.id, dg, dc, lv)
        if best is None:
            break
        _, item_id, dg, dc, lv = best
        spent += dc
        pos[item_id] += 1
        selected[item_id] = lv
        # 粒度达到 POINTER 及以上才算"已选集合"成员参与去重压制
        if lv != Level.DROP and not any(o == item_id for o, _ in selected_toksets):
            selected_toksets.append((item_id, toksets[item_id]))

    entries: list[PackEntry] = []
    rejected: list[RejectEntry] = []
    for item in sorted(items, key=lambda i: i.id):
        lv = selected[item.id]
        if lv == Level.DROP:
            reason = "预算不足或未通过凸包性价比竞争"
            rejected.append(RejectEntry(item_id=item.id, reason=reason))
            continue
        entries.append(PackEntry(
            item_id=item.id,
            level=lv,
            cost=level_cost(item, lv),
            score=gains[item.id][lv],
            score_breakdown={"kind": item.kind.value},
        ))

    snapshot = hashlib.sha256(
        json.dumps(
            sorted((i.id, i.content_hash) for i in items),
            ensure_ascii=False,
        ).encode()
    ).hexdigest()[:16]

    return PackPlan(
        created_at=utcnow(),
        budget=budget,
        memory_snapshot_hash=snapshot,
        entries=entries,
        rejected=rejected,
        total_cost=spent,
        constraint_floor_overflow=floor_overflow,
    )
