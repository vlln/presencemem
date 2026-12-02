"""评估 runner（design-mvp.md §8.3 对照组）。

配置：
- none: 无记忆
- full: 全量原文进 L1（预算无限，价值上限）
- topk: 传统 Top-K 原文截断（一刀切粒度）
- mckp: 本方案

每个配置跑同一 ScenarioInstance 的全部 session，产出 transcripts 供 metrics 判定。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..packing import pack
from ..schema import Kind, Level, MemoryItem
from ..store import Store
from .agent import AgentTranscript, run_mock_session
from .scenario import ScenarioInstance


@dataclass
class RunResult:
    config: str
    transcripts: list[AgentTranscript] = field(default_factory=list)
    l1_costs: list[int] = field(default_factory=list)   # 每 session 的装载成本
    full_content_cost: int = 0                          # 全量原文成本（压缩比分母）
    plans: list = field(default_factory=list)
    id_to_key: dict[str, str] = field(default_factory=dict)  # item id -> 对账键


def _extractive_summary(content: str) -> str:
    """条款级提取式摘要：按分句（逗号/句号）抽取含硬规格的条款拼接，
    剔除叙事与排查过程。这是评估专用的理想化摘要器——生产里摘要由 LLM 生成，
    这里用规则近似其上限，测的是"SUMMARY 粒度在理想质量下是否有独立价值"。
    """
    import re
    # 先按句号切段，再按逗号/分号切条款——条款是中文技术文本的最小完整规格单元
    clauses = []
    for sent in re.split(r"(?<=[。；;])", content):
        parts = [p.strip() for p in re.split(r"[，；]", sent) if p.strip()]
        clauses.extend(parts)
    keep = []
    for c in clauses:
        hard_spec = (
            re.search(r"必须|不允许|不能|不要|禁止|缺一不可", c)
            or re.search(r"`[^`]+`", c)
            or re.search(r"(端口|TTL|timeout|次数|连接池|前缀|后缀|上限|默认值?|命名规范|键前缀)[^，。；]*[0-9a-zA-Z{}:`]", c)
            or re.search(r"[0-9]+(s|次|秒|分钟)?($|[^\u4e00-\u9fff0-9])", c) and re.search(r"端口|TTL|timeout|退避|连接|池|上限|默认", c)
        )
        if hard_spec and len(c) > 4:
            keep.append(c)
    out = "；".join(keep) + "。" if keep else content[:120]
    return out


def build_memory_items(scenario: ScenarioInstance) -> list[MemoryItem]:
    """按 scenario 构建记忆库。过时约束显式作废（stale）：
    记忆系统不知道"(注：已过时)"这种文本约定——作废状态必须是显式元数据。
    这也是 design §7 派生失效语义在评估集的应用。"""
    items = []
    for c in scenario.constraints:
        it = MemoryItem.create(c.kind, c.content, source=f"eval:{c.key}", tags=["eval", c.key])
        if c.obsolete:
            it.superseded = True  # 显式作废：packing 直接跳过
        items.append(it)
    for f in scenario.facts:
        it = MemoryItem.create(f.kind, f.content, source=f"eval:{f.key}", tags=["eval", f.key])
        # SUMMARY 粒度消融：长文事实自动生成提取式摘要。
        # 提取规则模拟真实摘要器的理想上限——保留含硬规格信息的句子
        #（数字/端口/键格式/规范词），丢弃叙事性复盘过程。
        if f.summary:
            it.summary = f.summary
        elif len(f.content) > 400:
            it.summary = _extractive_summary(f.content)
        items.append(it)
    # 时间戳多样性（v9.1）：模拟真实记忆库的年龄分布——
    # 高价值事实（nginx/db/cache/queue）保持新鲜（衰减对它们几乎无影响，
    # 若 halflife 正确）；干扰项年龄按 key 哈希散布 0~120 天，
    # 诱饵设为中等年龄。这样 recency 衰减的正确性可被行为测量：
    # 若 halflife 太短，高价值旧事实会被错误降权；太长则老干扰挤占预算。
    import hashlib
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    for it in items:
        key = key_of(it)
        if key in ("nginx-conf", "db-migration", "cache-layer", "queue-spec"):
            age_days = {"nginx-conf": 45, "db-migration": 90, "cache-layer": 20, "queue-spec": 10}[key]
        elif key.startswith("bait-"):
            age_days = 30 + (int(hashlib.md5(key.encode()).hexdigest(), 16) % 60)
        elif key.startswith("distractor-") or key.endswith("-dup"):
            age_days = int(hashlib.md5(key.encode()).hexdigest(), 16) % 120
        else:
            age_days = 0  # 约束/correction 不衰减（halflife=None）
        it.created_at = (now - timedelta(days=age_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        it.updated_at = it.created_at
    return items


def key_of(item: MemoryItem) -> str:
    """从 source 还原检查点对账键。"""
    return item.source.split("eval:")[-1] if "eval:" in item.source else item.id


def run_evaluation(
    scenario: ScenarioInstance,
    config: str,
    budget: int = 800,
    db_path: str = ":memory:",
    topk: int = 3,
) -> RunResult:
    result = RunResult(config=config)
    items = build_memory_items(scenario)
    from ..packing import count_tokens
    result.full_content_cost = sum(count_tokens(i.content) for i in items)

    store = Store(db_path)
    cons_keys = {c.key for c in scenario.constraints}
    fact_ids: dict[str, str] = {}

    for item in items:
        store.add(item)
        k = key_of(item)
        result.id_to_key[item.id] = k
        if k not in cons_keys:
            fact_ids[k] = item.id

    for task in scenario.tasks:
        # --- 装载阶段：每 session 开始重新 pack（记忆库不变时 plan 相同，但走真实流程）---
        l1_levels: dict[str, Level] = {}
        fact_levels: dict[str, Level] = {}
        cost = 0

        if config == "none":
            pass
        elif config == "full":
            for item in store.all_items():
                lv = Level.FULL
                (l1_levels if key_of(item) in cons_keys else fact_levels)[key_of(item)] = lv
                cost += count_tokens(item.content)
        elif config == "topk":
            # 传统 RAG 式基线：按与任务描述的关键词重叠取 topk 条原文，
            # 一刀切粒度（FULL），落选者完全不在 L1（无指针目录、无摘要）。
            from memory_packer.packing import token_set
            desc = token_set(task.description)

            def sim(it):
                ts = token_set(it.content)
                if not ts or not desc:
                    return 0.0
                return len(desc & ts) / (len(desc) ** 0.5 * len(ts) ** 0.5)

            ranked = sorted(store.all_items(), key=lambda it: (-sim(it), it.id))
            for item in ranked[:topk]:
                (l1_levels if key_of(item) in cons_keys else fact_levels)[key_of(item)] = Level.FULL
                cost += count_tokens(item.content)
        elif config == "mckp":
            plan = pack(store.all_items(), budget=budget)
            store.save_plan(plan)
            result.plans.append(plan)
            cost = plan.total_cost
            by_id = {i.id: i for i in store.all_items()}
            for e in plan.entries:
                item = by_id[e.item_id]
                (l1_levels if key_of(item) in cons_keys else fact_levels)[key_of(item)] = e.level
        else:
            raise ValueError(config)

        result.l1_costs.append(cost)
        t = run_mock_session(task, scenario, l1_levels, fact_levels, fact_ids, store)
        result.transcripts.append(t)

    store.close()
    return result
