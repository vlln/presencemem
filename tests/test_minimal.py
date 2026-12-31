"""极简记忆系统（memory_packer.minimal）端到端测试。

test_e2e / test_conflict / test_facts_no_rules 会真实调用 LLM 网关
（devin/swe-2-1，每次 consolidate 约 10-30s），用独立 tmp_path 与 testproj 项目名。
这三个用例默认 skip；网关可用时以 MP_RUN_LIVE=1 启用（见 tests/conftest.py）。
"""

import json
import sqlite3
import time

import pytest

import memory_packer.minimal as minimal_mod
from memory_packer.minimal import MinimalMemory

PROJ = "testproj"

TRANSCRIPT_RUFF = """\
user: 帮我写个 Python 脚本处理日志
assistant: 好的，写好了，我用 black 格式化一下提交。
user: 不对！这个项目格式化必须用 ruff，绝对不要用 black。以后都这样。
assistant: 明白，改用 ruff format 重新格式化了。
user: 另外数据库迁移到 postgres 了，端口 5433，这个记一下。
assistant: 已记录。脚本测试通过，使用 pytest 跑了 12 个用例。
"""

TRANSCRIPT_NEUTRAL = """\
user: 查一下 nginx 配置在哪
assistant: 在 /etc/nginx/nginx.conf，另外 upstream 用的是 127.0.0.1:9000。
user: 好的，把 worker_processes 改成 4 了。
assistant: 已修改并重载，curl 返回 200。
"""

TRANSCRIPT_CONFLICT = """\
user: 跑一下格式化
assistant: 用 black 格式化完了。
user: 错了错了！这个项目现在改用 ruff 了，black 不要再用了，马上换。
assistant: 已改用 ruff format，提交完成。
"""


@pytest.fixture
def mem(tmp_path):
    return MinimalMemory(str(tmp_path / "memroot"), PROJ)


# ---- 真 LLM 端到端（MP_RUN_LIVE=1 启用）----

@pytest.mark.live
def test_e2e_rules_and_facts(mem):
    r = mem.consolidate(TRANSCRIPT_RUFF)
    assert "error" not in r, r.get("error")
    assert r["rules_changed"] is True
    rules = (mem.root / "rules" / f"{PROJ}.md").read_text()
    assert "ruff" in rules
    assert r["n_facts"] >= 1
    # facts 可检索
    hits = mem.search("postgres")
    assert hits, "postgres 事实应可被 FTS 检索到"
    # 审计文件存在
    audits = list((mem.root / "audit").glob("*.json"))
    assert audits, "审计日志应落盘"
    audit = json.loads(audits[0].read_text())
    assert audit["rules_patch"]


@pytest.mark.live
def test_conflict_override(mem):
    """核心测试：先有 black 规则，纠错后 black 规则被移除/替换为 ruff。"""
    rules_path = mem.root / "rules" / f"{PROJ}.md"
    rules_path.write_text("- 代码格式化必须使用 black，不要用其他工具\n", encoding="utf-8")

    r = mem.consolidate(TRANSCRIPT_CONFLICT)
    assert "error" not in r, r.get("error")
    assert r["rules_changed"] is True, "纠错应触发规则文件更新"
    after = rules_path.read_text()
    assert "ruff" in after, "新规则应含 ruff"
    # black 只允许出现在否定语境（不要用/禁止 black），不得再有肯定指令
    negations = ("不要", "不用", "禁止", "不再", "别用")
    for line in after.splitlines():
        if "black" in line:
            assert any(neg in line for neg in negations), \
                f"black 不得出现在肯定指令中: {line!r}"


@pytest.mark.live
def test_facts_no_rules(mem):
    """无约束对话：规则不变，事实仍提取。"""
    rules_path = mem.root / "rules" / f"{PROJ}.md"
    rules_path.write_text("- 禁止 force-push 到 main 分支\n", encoding="utf-8")
    before = rules_path.read_text()

    r = mem.consolidate(TRANSCRIPT_NEUTRAL)
    assert "error" not in r, r.get("error")
    assert r["rules_changed"] is False, \
        f"无约束对话不应改规则，实际 after: {r['rules_after']!r}"
    assert rules_path.read_text() == before
    assert r["n_facts"] >= 1


# ---- 离线测试 ----

def test_parse_failure_safe(mem, monkeypatch):
    """LLM 返回垃圾时：零写入。"""
    monkeypatch.setattr(minimal_mod, "_chat", lambda *a, **k: "这不是 JSON，模型崩了啊啊啊")
    r = mem.consolidate(TRANSCRIPT_RUFF)
    assert r.get("error") == "parse_failed"
    assert r["rules_changed"] is False
    assert r["n_facts"] == 0
    assert not (mem.root / "rules" / f"{PROJ}.md").exists(), "解析失败不得写规则文件"
    # facts 表为空
    row = mem.conn.execute("SELECT COUNT(*) FROM facts").fetchone()
    assert row[0] == 0
    # 审计仍落盘（故障可观测）
    assert list((mem.root / "audit").glob("*.json"))


def test_load_l1_concat(tmp_path):
    mem = MinimalMemory(str(tmp_path / "memroot"), PROJ)
    assert mem.load_l1() == ""
    (mem.root / "rules" / "global.md").write_text("- 全局规则：不要 rm -rf /\n")
    assert mem.load_l1() == "- 全局规则：不要 rm -rf /"
    (mem.root / "rules" / f"{PROJ}.md").write_text("- 项目规则：用 ruff 格式化\n")
    out = mem.load_l1()
    assert "全局规则" in out and "项目规则" in out
    assert out.index("全局规则") < out.index("项目规则"), "global 应在 project 之前"


def test_l2_search_fetch(mem):
    fid = mem.append_fact("数据库迁移到 postgres，端口 5433", time.strftime("%Y-%m-%d %H:%M:%S"))
    hits = mem.search("postgres")
    assert hits and hits[0]["id"] == fid
    full = mem.fetch(fid)
    assert full["content"].startswith("数据库迁移")
    assert mem.fetch(9999) is None
