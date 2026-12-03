"""memory-packer 极简记忆系统 5 分钟上手 Demo。

演示完整闭环：
1. session 启动时 L1 规则全文注入 system prompt
2. session 中 agent 用 memory_search/memory_fetch 查 L2 事实
3. session 结束后 consolidate() 异步整理（编辑式写入）

运行：./.venv/bin/python examples/quickstart.py
需要：LLM 网关可用（默认 http://127.0.0.1:3425/v1，或设置 MP_GATEWAY 环境变量）
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory_packer.minimal import MinimalMemory


def main():
    # 记忆根目录（真实使用中是持久路径，如 ~/.agent-memory 或项目 .memory/）
    root = tempfile.mkdtemp(prefix="mp-demo-")
    mem = MinimalMemory(root, project="shopfront")

    # ========== Session 1：agent 犯错，用户纠错 ==========
    print("=== Session 1: 格式化任务，agent 用错工具被纠正 ===")

    # session 启动：L1 注入（此时为空）
    l1 = mem.load_l1()
    print(f"L1 注入内容: {l1!r} (空——还没有任何规则)")

    # （此处省略 agent 实际干活—— Demo 直接构造 transcript）
    transcript_s1 = """
user: 把 shopfront 项目的 python 文件格式化一下提交
agent: [执行 black app/ tests/]
agent: 已用 black 格式化并提交。
user: 别再这样了！这个项目格式化必须用 ruff，black 会跟同事的编辑器配置冲突。
agent: 明白了，以后都用 ruff。
"""
    # session 结束：异步整理
    result = mem.consolidate(transcript_s1)
    print(f"consolidate: rules_changed={result.get('rules_changed')} facts={result.get('n_facts')}")

    # ========== Session 2：规则生效 ==========
    print("\n=== Session 2: 又一次格式化任务 ===")
    l1 = mem.load_l1()
    print(f"L1 注入内容:\n{l1}")
    print("→ agent 这次会直接看到 '用 ruff' 的规则，不会再犯")

    # agent 干活中需要查事实——L2 检索
    hits = mem.search("格式化 工具", k=3)
    print(f"\nmemory_search('格式化 工具'): {len(hits)} hits")
    for h in hits[:2]:
        print(f"  [{h['id']}] {h['snippet'][:80]}")

    transcript_s2 = """
user: 再格式化一次，刚 merge 了同事的分支
agent: [读取 L1 规则：必须用 ruff]
agent: [执行 ruff format app/ tests/]
agent: 已用 ruff 格式化完成。另外注意到 pytest 需要 python3 而非 python 运行。
"""
    mem.consolidate(transcript_s2)

    # ========== 演示冲突覆盖 ==========
    print("\n=== Session 3: 用户改变主意（规则演化）===")
    transcript_s3 = """
user: 格式化一下
agent: [执行 ruff format]
user: 对了更新一下：团队现在 black 和 ruff 都接受了，但默认还是 ruff。
"""
    mem.consolidate(transcript_s3)
    print(f"演化后的 L1:\n{mem.load_l1()}")

    print(f"\n记忆文件位置: {root}")
    print(f"  rules/shopfront.md — L1 规则（可直接查看/手编）")
    print(f"  l2.db — L2 事实库（SQLite）")
    print(f"  audit/ — 每次 consolidate 的审计日志")


if __name__ == "__main__":
    main()
