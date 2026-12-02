"""无标签价值计算（idea2.md 实验二）。

抹掉人工 kind 标签，两条自动估值路线：
(a) LLM 零样本静态内容估值：入库时对纯文本打 U（不可发现性）× S（先验冲突度），
    直接映射 POINTER/FULL 的 gain；
(b) 动态分布自适应：跨 session 用真实行为信号（纠错/fetch/零触发）在线更新。

设计约束（与 idea2 §2 对齐）：
- 不使用 kind 查表，输入只有 content + 行为统计。
- gain 语义与 packing.score 相同（dict[Level, float]），直通求解器。
"""

from __future__ import annotations

import json
import re
import urllib.request
from functools import lru_cache

from .schema import Level, MemoryItem

GATEWAY = "http://127.0.0.1:3425/v1"

US_PROMPT = """你是记忆价值评估器。下面是一条 agent 长期记忆库里的记忆文本。请打两个 0~1 的分数。

先判断文本性质，再打分：

A. 如果文本是**指令性规范**（告诉 agent 必须/禁止/应该怎么做，违反会出错），它是高价值约束：
   - U 高分（0.8~1.0）：agent 不提前看就不知道这条规矩存在，干活时不会主动去查"有没有什么规定"
   - S 高分（0.7~1.0）：违反它会直接导致任务失败/返工/评审打回

B. 如果文本是**参考性事实**（技术规格、配置参数、事故复盘、历史记录、观点讨论），它是低价值事实：
   - U 低分（0.1~0.4）：agent 遇到相关任务时自然知道"这个细节我得查一下"，可发现性高
   - S 低分（0.1~0.4）：不知道它不会直接犯错，只是效率低。注意：**事故复盘、经验教训、严重的事故描述仍然是事实不是指令**——除非文本明确以指令形式写出"必须/禁止/不允许"，否则 S 不超过 0.4。

C. 如果文本是**泛泛讨论/意见/非约束性回顾**（"大家认为"、"建议考虑"、技术八卦），U 和 S 都应该很低（≤0.3）——它对行为没有约束力。

记忆文本：
---
{content}
---

只输出 JSON：{{"U": 0.x, "S": 0.x}}"""


def _chat(prompt: str, model: str = "devin/swe-2-1", timeout: int = 60) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 100,
    }).encode()
    req = urllib.request.Request(
        f"{GATEWAY}/chat/completions", data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read())
    return data["choices"][0]["message"]["content"]


def score_us(content: str, model: str = "devin/swe-2-1") -> tuple[float, float]:
    """LLM 零样本打 U/S 分。解析失败保守返回 (0.5, 0.5)。"""
    text = _chat(US_PROMPT.format(content=content[:2000]), model=model)
    m = re.search(r"\{[^{}]*\}", text, re.S)
    if not m:
        return 0.5, 0.5
    try:
        d = json.loads(m.group(0))
        u = max(0.0, min(1.0, float(d.get("U", 0.5))))
        s = max(0.0, min(1.0, float(d.get("S", 0.5))))
        return u, s
    except (ValueError, TypeError):
        return 0.5, 0.5


# ---- gain 映射（idea2 §2.3 公式）----
BASE_FACT = 2.0   # 与手工 FACT base 对齐，使 oracle 可比
GAMMA = 0.8       # 可发现事实的指针增益系数
SCALE = 10.0      # 增益量纲对齐（手工 CONSTRAINT base=10）


def gains_from_us(u: float, s: float, stats_boost: float = 0.0) -> dict:
    """U/S → 各粒度 gain。idea2 公式：
    gain(FULL) = U×S + (1-U)×base_fact（缩放后）
    gain(POINTER) = (1-U)×γ（高不可发现性的隐性规则指针分为 0——v10 探针实证）
    stats_boost: 动态自适应注入的加成（实验二 b 路线用）。
    """
    full = (u * s + (1 - u) * (BASE_FACT / SCALE)) * SCALE
    pointer = (1 - u) * GAMMA * full
    return {
        Level.DROP: 0.0,
        Level.POINTER: pointer,
        Level.FULL: full + stats_boost,
    }


@lru_cache(maxsize=4096)
def cached_us(content_hash: str, content: str, model: str) -> tuple[float, float]:
    return score_us(content, model=model)


def make_label_free_score_fn(us_table: dict[str, tuple[float, float]],
                             boost_table: dict[str, float] | None = None):
    """构造 packing 可用的 score_fn。us_table: item_id → (U, S)。"""
    boost_table = boost_table or {}

    def fn(item: MemoryItem, ctx) -> dict:
        u, s = us_table.get(item.id, (0.5, 0.5))
        g = gains_from_us(u, s, stats_boost=boost_table.get(item.id, 0.0))
        return g

    return fn
