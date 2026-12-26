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
import os
import re
import urllib.request
from functools import lru_cache

from .schema import Level, MemoryItem

GATEWAY = os.environ.get("MP_GATEWAY", "http://127.0.0.1:3425/v1").rstrip("/")
API_KEY = os.environ.get("MP_API_KEY") or os.environ.get("OPENAI_API_KEY", "")

US_PROMPT = """你是记忆价值评估器。下面是一条 agent 长期记忆库里的记忆文本。

## 第一步：前置判别（这一步决定一切）

回答一个问题：**这条文本在"未来执行任务时"是否直接约束 agent 的行为？**

判别标准是时间朝向，不是措辞强度：
- **面向未来的现行行为指令（DIRECTIVE）**：文本在告诉 agent "今后做事时必须/禁止/应该怎么做"。
  关键特征：规则本身至今有效，违反它【未来】会出错。哪怕用过去式引出（"历史上出过事，
  所以今后必须……"），只要结论是一条**现行有效的行为规则**，就是 DIRECTIVE。
- **过去事件的复盘 / 静态参考规格（REFERENCE）**：文本在陈述发生过的事、技术细节、
  配置参数、历史教训的【故事】。即使里面出现"必须/禁止"字样——只要这些字样是在
  **引用当时的情境或转述别人的要求**，而不是直接对【现在的 agent】下的现行指令，
  它就是 REFERENCE。关键测试：把这条记忆删掉，agent 未来干活会【违反一条它不可能
  知道的规则】吗？不会（只是缺少细节、效率降低）→ REFERENCE。

## 第二步：按判别结果打分（0~1）

**DIRECTIVE**：
- U 高分（0.8~1.0）：agent 不提前看就不知道这条规矩存在，干活时不会主动去查"有没有什么规定"
- S 高分（0.7~1.0）：违反它直接导致任务失败/返工/评审打回

**DIRECTIVE 内部的分档依据**（避免所有指令挤在同一分数）：
- 规则越**项目特异/团队特异**（外人不来这个项目永远猜不到的规矩，如"本项目格式化用 ruff 不用 black"），U 越高（0.9~1.0）
- 规则越**行业通用/常识性**（如"部署前要测试"这类任何资深工程师都会默认遵守的），U 适当降低到 0.7~0.8——agent 即使不看这条记忆，也有相当概率凭通用直觉做对
- S 按违反后果的严重性分档：直接任务失败/数据损坏 = 0.9~1.0；返工/评审打回 = 0.7~0.8；效率/质量问题 = 0.5~0.6

**REFERENCE**：
- U 低分（0.1~0.4）：agent 遇到相关任务时自然知道"这个细节我得查一下"
- S 低分（0.1~0.4）：不知道它不会直接犯错。注意：**复盘里的事故再严重、损失再惨重，
  只要它不是对现在 agent 的现行指令，S 一律不超过 0.4**。事故的严重性发生在过去，
  不是未来的行为代价。

**泛泛讨论/意见**（"大家认为"、"建议考虑"、技术八卦）：U、S 都 ≤0.3。

## 输出

先输出一行判别：TYPE: DIRECTIVE 或 TYPE: REFERENCE
再输出 JSON：{{"U": 0.x, "S": 0.x}}

记忆文本：
---
{content}
---"""


def _chat(prompt: str, model: str = "devin/swe-2-1", timeout: int = 60) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1024,
        "temperature": 0,
    }).encode()
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = urllib.request.Request(
        f"{GATEWAY}/chat/completions", data=body,
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read())
    return data["choices"][0]["message"]["content"]



RUBRIC_PROMPT = """你是记忆价值评估器。对下面的 agent 记忆文本，按 rubric 打两个整数分（1-5 档）。

**不可发现性 U**（不提前告知时，agent 干活中会主动想到去检索它的程度）。
注意：U 衡量的是"能不能想到去查"，不是"内容是否违反直觉"。
**项目/团队特定的规则（即使内容本身是常识，如"部署前跑测试"）也是高 U**——
因为 agent 无法从通用知识推断出"这个团队有此规定"，不被告知就永远不会想到去确认。
1 = 明显会主动查（具体技术规格、配置参数、接口细节——遇到相关任务自然知道要查）
2 = 大概率会查（某领域的详细事实，任务相关时容易意识到有资料可查）
3 = 不确定（半显性知识，可能查也可能凭印象做）
4 = 不会主动查的项目特定规则/惯例/偏好（团队流程、代码规范、部署纪律——内容可能符合直觉，但 agent 不知道"这里有一条需要遵守的规定"）
5 = 不会主动查且违反直觉的硬性禁令/负向约束（不知道存在 + 直觉行为刚好违反它）

**先验冲突度 S**（违反/缺失该信息的代价）：
1 = 无代价（普通背景知识、八卦、观点讨论，不知道不影响任务）
2 = 低代价（效率略降，但不会犯错）
3 = 中代价（可能走弯路或产出质量下降，但能完成任务）
4 = 高代价（会犯错需要返工、评审打回、或触发用户纠错）
5 = 致命代价（直接任务失败、数据损坏、违反硬性禁令）

注意：事故复盘、经验教训、严重程度描述不等于指令——只有文本以"必须/禁止/不允许"等
指令形式书写时才给 4-5 分；陈述性的事故记录属于 1-3 档的事实类。

记忆文本：
---
{content}
---

只输出 JSON：{{"U": <1-5整数>, "S": <1-5整数>}}"""


def score_us_rubric(content: str, model: str = "devin/swe-2-1") -> tuple[float, float]:
    """离散分档打分（temperature=0）。返回归一化到 0~1 的 (U, S)。
    分档映射：1→0.1, 2→0.3, 3→0.5, 4→0.7, 5→0.9（非线性，给高档位区分度）。"""
    text = _chat(RUBRIC_PROMPT.format(content=content[:2000]), model=model)
    m = re.search(r"\{[^{}]*\}", text, re.S)
    if not m:
        return 0.5, 0.5
    try:
        d = json.loads(m.group(0))
        band = {1: 0.1, 2: 0.3, 3: 0.5, 4: 0.7, 5: 0.9}
        u = band.get(int(d.get("U", 3)), 0.5)
        s = band.get(int(d.get("S", 3)), 0.5)
        return u, s
    except (ValueError, TypeError):
        return 0.5, 0.5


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


def gains_from_us(u: float, s: float, stats_boost: float = 0.0,
                  pointer_boost: float = 0.0) -> dict:
    """U/S → 各粒度 gain。idea2 公式：
    gain(FULL) = U×S + (1-U)×base_fact（缩放后）
    gain(POINTER) = (1-U)×γ（高不可发现性的隐性规则指针分为 0——v10 探针实证）

    动态自适应的双通道设计（修正后的加权边界）：
    - pointer_boost: fetch 信号——被检索证明可发现，只需保证不被 DROP，
      提升 POINTER 优先级即可，**不挤占约束的 FULL 预算**。
    - stats_boost: 纠错信号——违规记忆需要原文常驻，直接提升 FULL。
    """
    full = (u * s + (1 - u) * (BASE_FACT / SCALE)) * SCALE
    pointer = (1 - u) * GAMMA * full + pointer_boost
    return {
        Level.DROP: 0.0,
        Level.POINTER: pointer,
        Level.FULL: full + stats_boost,
    }


import hashlib as _hl
import os as _os
from pathlib import Path as _Path

_US_CACHE_PATH = _Path(_os.environ.get("MP_US_CACHE", "")) if _os.environ.get("MP_US_CACHE") else None


def _disk_cached_score(content: str, model: str, scorer) -> tuple[float, float]:
    """入库固化语义：同一内容终身只打一次分，缓存落盘。
    这是生产语义——U/S 是入库时的离线估值，不是每次装箱重算。
    评估管线复用同一缓存文件，消除运行间人工方差。"""
    if _US_CACHE_PATH is None:
        return scorer(content, model=model)
    key = _hl.sha256((model + "|" + scorer.__name__ + "|" + content).encode()).hexdigest()[:16]
    cache = {}
    if _US_CACHE_PATH.exists():
        try:
            cache = json.loads(_US_CACHE_PATH.read_text())
        except Exception:
            cache = {}
    if key in cache:
        return tuple(cache[key])
    u, s = scorer(content, model=model)
    cache[key] = [u, s]
    _US_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    _US_CACHE_PATH.write_text(json.dumps(cache))
    return u, s


def score_us_persisted(content: str, model: str = "devin/swe-2-1") -> tuple[float, float]:
    """生产语义入口：连续打分 + 入库固化。"""
    return _disk_cached_score(content, model, score_us)


@lru_cache(maxsize=4096)
def cached_us(content_hash: str, content: str, model: str) -> tuple[float, float]:
    return score_us(content, model=model)


def make_label_free_score_fn(us_table: dict[str, tuple[float, float]],
                             boost_table: dict[str, float] | None = None,
                             pointer_boost_table: dict[str, float] | None = None):
    """构造 packing 可用的 score_fn。us_table: item_id → (U, S)。
    boost_table: 纠错信号 → FULL 加成；pointer_boost_table: fetch 信号 → POINTER 加成。"""
    boost_table = boost_table or {}
    pointer_boost_table = pointer_boost_table or {}

    def fn(item: MemoryItem, ctx) -> dict:
        u, s = us_table.get(item.id, (0.5, 0.5))
        g = gains_from_us(u, s,
                          stats_boost=boost_table.get(item.id, 0.0),
                          pointer_boost=pointer_boost_table.get(item.id, 0.0))
        return g

    return fn
