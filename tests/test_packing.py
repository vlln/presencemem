"""packing 核心不变量：预算约束、互斥、确定性、凸包跨级、kind 差异化增益。"""

from memory_packer.packing import convex_hull, pack, PackConfig
from memory_packer.schema import Kind, Level, MemoryItem
from memory_packer.scoring import ScoringConfig


def mk(kind, content, summary=None):
    return MemoryItem.create(kind, content, summary=summary)


def test_convex_hull_removes_dominated():
    # cost, gain：SUMMARY(50, 5) 被 FULL(60, 10) 支配（边际性价比更低）
    pts = [(0, 0.0, Level.DROP), (10, 3.0, Level.POINTER), (50, 5.0, Level.SUMMARY), (60, 10.0, Level.FULL)]
    hull = convex_hull(pts)
    levels = [p[2] for p in hull]
    # POINTER->SUMMARY 边际 2/40=0.05 < POINTER 自身 0.3，但 FULL 跨级 (10-3)/(60-10)=0.14 > 0.05
    # 凸包必须剔除 SUMMARY 或保持斜率递减
    slopes = []
    for a, b in zip(hull, hull[1:]):
        slopes.append((b[1] - a[1]) / (b[0] - a[0]))
    assert all(s1 > s2 for s1, s2 in zip(slopes, slopes[1:])), f"slopes not decreasing: {slopes}"


def test_hull_allows_drop_to_full_jump():
    # α≈0 的 constraint：POINTER gain 接近 0，凸包应允许 DROP→FULL
    pts = [(0, 0.0, Level.DROP), (10, 0.5, Level.POINTER), (200, 10.0, Level.FULL)]
    hull = convex_hull(pts)
    levels = [p[2] for p in hull]
    assert Level.FULL in levels
    # POINTER 边际 0.05，FULL 从 POINTER 边际 9.5/190≈0.05——斜率非递减则 POINTER 应被剔除
    slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(hull, hull[1:])]
    assert all(s1 > s2 for s1, s2 in zip(slopes, slopes[1:])) or len(slopes) <= 1


def test_budget_never_exceeded():
    items = [mk(Kind.FACT, f"事实 {i} " * 30) for i in range(20)]
    plan = pack(items, budget=200)
    assert plan.total_cost <= 200


def test_constraint_prefers_full_over_pointer():
    """核心回归测试：统一 α/β 会把 constraint 饿死在指针层（design §3.2 反例）。"""
    cons = mk(Kind.CONSTRAINT, "禁止 force-push " * 20)  # ~200 tok 原文
    facts = [mk(Kind.FACT, f"配置细节 {i} " * 30) for i in range(10)]
    plan = pack([cons] + facts, budget=600)
    cons_entry = next((e for e in plan.entries if e.item_id == cons.id), None)
    assert cons_entry is not None, "constraint 被完全丢弃"
    assert cons_entry.level == Level.FULL, f"constraint 应为 FULL，实际 {cons_entry.level}"


def test_fact_stays_pointer():
    fact = mk(Kind.FACT, "nginx 的某个冷门配置细节 " * 30)
    cons = mk(Kind.CONSTRAINT, "禁止 rm -rf " * 10)
    # 预算紧张时 fact 应停在 POINTER 而非 FULL
    plan = pack([fact, cons], budget=300)
    fact_entry = next((e for e in plan.entries if e.item_id == fact.id), None)
    if fact_entry is not None:
        assert fact_entry.level in (Level.POINTER, Level.SUMMARY), \
            f"fact 不应升 FULL，实际 {fact_entry.level}"


def test_determinism():
    items = [mk(Kind.FACT, f"fact {i} " * 20) for i in range(10)] + \
            [mk(Kind.CONSTRAINT, "硬约束 " * 15)]
    p1 = pack(items, budget=300)
    p2 = pack(items, budget=300)
    assert [(e.item_id, e.level) for e in p1.entries] == [(e.item_id, e.level) for e in p2.entries]
    assert p1.total_cost == p2.total_cost


def test_exclusion_one_level_per_item():
    items = [mk(Kind.FACT, f"fact {i} " * 20) for i in range(5)]
    plan = pack(items, budget=1000)
    ids = [e.item_id for e in plan.entries]
    assert len(ids) == len(set(ids))


def test_stale_summary_removes_summary_level():
    item = mk(Kind.PREFERENCE, "偏好中文交流 " * 10, summary=None)
    item.summary_stale = True
    plan = pack([item], budget=10000)
    entry = next((e for e in plan.entries if e.item_id == item.id), None)
    if entry:
        assert entry.level != Level.SUMMARY


def test_redundancy_suppresses_duplicates():
    a = mk(Kind.FACT, "deepapi 部署在 43 端口 nginx 反代配置 " * 5)
    b = mk(Kind.FACT, "deepapi 部署在 43 端口 nginx 反代配置 " * 5)  # 完全重复
    b.id = a.id[:-1] + ("0" if a.id[-1] != "0" else "1")  # 不同 id，同内容
    plan = pack([a, b], budget=2000)
    levels = {e.item_id: e.level for e in plan.entries}
    # 两条重复记忆不应都升到高级别
    high = sum(1 for lv in levels.values() if lv in (Level.FULL, Level.SUMMARY))
    assert high <= 1


def test_recency_none_for_constraint():
    from datetime import datetime, timezone, timedelta
    from memory_packer.scoring import value, ScoreContext
    old = mk(Kind.CONSTRAINT, "旧约束")
    old.updated_at = (datetime.now(timezone.utc) - timedelta(days=365)).isoformat()
    cfg = ScoringConfig()
    v, breakdown = value(old, cfg, ScoreContext())
    assert breakdown["recency"] == 1.0, "constraint 不应时间衰减"


def test_recency_decays_fact():
    from datetime import datetime, timezone, timedelta
    from memory_packer.scoring import value, ScoreContext
    old = mk(Kind.FACT, "旧事实")
    old.updated_at = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    cfg = ScoringConfig()
    _, breakdown = value(old, cfg, ScoreContext())
    assert breakdown["recency"] < 0.6, "fact 30 天应衰减约半"
