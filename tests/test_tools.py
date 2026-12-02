"""端到端链路：指针 → fetch 取回（验收标准 4）。"""

from memory_packer.packing import pack
from memory_packer.render import render
from memory_packer.schema import Kind, MemoryItem
from memory_packer.store import Store
from memory_packer.tools import memory_fetch, memory_search, memory_store


def test_end_to_end_pointer_chain(tmp_path):
    """验收标准 4：L1 中指针条目可用来成功定位并取回 L2 原文。"""
    with Store(tmp_path / "e2e.db") as store:
        # 准备记忆库
        cons = store.add(MemoryItem.create(Kind.CONSTRAINT, "部署前必须先停掉旧进程 " * 8))
        fact = store.add(MemoryItem.create(Kind.FACT, "deepapi.shop 的 nginx 反代配置细节 " * 20))

        # 装载
        items = store.all_items()
        plan = pack(items, budget=400)
        store.save_plan(plan)
        assert plan.total_cost <= 400

        # 渲染 L1
        by_id = {i.id: i for i in items}
        l1_text = render(plan, by_id)
        assert len(l1_text) > 0

        # 目录中的指针应能被 search 找到对应原文线索
        pointer_entries = [e for e in plan.entries if e.level.value == "pointer"]
        for e in pointer_entries:
            item = by_id[e.item_id]
            keyword = item.content[:6]
            hits = memory_search(store, keyword)
            assert any(h["id"] == item.id for h in hits), f"指针条目 {item.id} 检索不到"

        # fetch 取回原文
        got = memory_fetch(store, fact.id)
        assert got is not None and "nginx" in got["content"]

        # store 新记忆 → 直接落 L2 可查，但 stats 不影响本次 plan
        r = memory_store(store, "correction", "用户纠错：不要用 black 要用 ruff")
        assert memory_search(store, "ruff")
        got2 = memory_fetch(store, r["id"])
        assert "ruff" in got2["content"]

        # fetch 统计累计
        reloaded = store.get(fact.id)
        assert reloaded.stats.fetch_count >= 1


def test_plan_saved_and_stats_updated(tmp_path):
    with Store(tmp_path / "p.db") as store:
        item = store.add(MemoryItem.create(Kind.CONSTRAINT, "硬约束 " * 20))
        plan = pack(store.all_items(), budget=2000)
        store.save_plan(plan)
        n = store.conn.execute("SELECT COUNT(*) FROM pack_plans").fetchone()[0]
        assert n == 1
        if any(e.item_id == item.id for e in plan.entries):
            assert store.get(item.id).stats.sessions_present == 1
