import json

import pytest

from memory_packer.schema import Kind, MemoryItem
from memory_packer.store import Store


@pytest.fixture
def store(tmp_path):
    s = Store(tmp_path / "test.db")
    yield s
    s.close()


def test_add_and_get(store):
    item = store.add(MemoryItem.create(Kind.CONSTRAINT, "禁止 force-push 到 main"))
    got = store.get(item.id)
    assert got is not None
    assert got.kind == Kind.CONSTRAINT
    assert got.content == "禁止 force-push 到 main"
    assert got.pointer.startswith(f"[{item.id}]")
    assert got.pointer.startswith(f"[{item.id}]")


def test_update_invalidates_summary(store):
    item = store.add(MemoryItem.create(Kind.FACT, "nginx 配置在 /etc/nginx", summary="nginx 位置"))
    assert not item.summary_stale
    store.update_content(item.id, "nginx 配置迁移到了项目内 nginx/")
    got = store.get(item.id)
    assert got.summary is None
    assert got.summary_stale is True
    assert got.content_hash != item.content_hash


def test_set_summary_clears_stale(store):
    item = store.add(MemoryItem.create(Kind.FACT, "原文"))
    store.update_content(item.id, "新原文")
    store.set_summary(item.id, "新摘要")
    got = store.get(item.id)
    assert got.summary == "新摘要"
    assert got.summary_stale is False


def test_search_returns_snippet_not_full(store):
    long_content = "部署细节：" + "很长的配置说明" * 50
    item = store.add(MemoryItem.create(Kind.FACT, long_content, tags=["deploy"]))
    hits = store.search("部署")
    assert len(hits) == 1
    assert hits[0]["id"] == item.id
    assert len(hits[0]["snippet"]) < len(long_content)


def test_search_empty_query(store):
    store.add(MemoryItem.create(Kind.FACT, "anything"))
    assert store.search("") == []


def test_fetch_increments_stats(store):
    item = store.add(MemoryItem.create(Kind.FACT, "一些事实"))
    r = store.fetch(item.id)
    assert r["content"] == "一些事实"
    got = store.get(item.id)
    assert got.stats.fetch_count == 1
    assert got.stats.last_used_at is not None


def test_delete_removes_from_fts(store):
    item = store.add(MemoryItem.create(Kind.FACT, "unique_token_xyz"))
    store.delete(item.id)
    assert store.get(item.id) is None
    assert store.search("unique_token_xyz") == []


def test_import_roundtrip(tmp_path, store):
    f = tmp_path / "in.jsonl"
    rows = [
        {"kind": "constraint", "content": "约束一"},
        {"kind": "fact", "content": "事实一", "tags": ["x"]},
    ]
    f.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    from memory_packer.cli import main
    main(["--db", str(tmp_path / "cli.db"), "import", str(f)])
    with Store(tmp_path / "cli.db") as s2:
        assert len(s2.all_items()) == 2


def test_search_escapes_fts5_syntax_chars():
    """回归：中文混排/引号/括号查询不得崩溃（v9 探针实测 sqlite OperationalError）。"""
    from memory_packer.store import Store
    from memory_packer.schema import MemoryItem
    st = Store(":memory:")
    st.add(MemoryItem.create("fact", "缓存层细节：redis 键前缀 svc，TTL 用户会话 1800s"))
    for q in ('缓存键 前缀 规范 TTL 用户会话 cache_key module entity id',
              '部署前 "必须" 停掉',
              'websocket (反代) upstream',
              'a OR b NOT c'):
        st.search(q, k=3)  # 不抛异常即通过
    st.close()
