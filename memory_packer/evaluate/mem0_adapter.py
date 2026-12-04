"""mem0（开源自托管版）到纵向验证装置的适配层。

mem0 的设计语义与 memory-packer 装置的差异与本适配的决策：

1. mem0 没有 "session 启动注入 L1" 的概念（纯检索式记忆）。两种适配策略：
   - inject_strategy="none"：L1 恒为空（忠实于 mem0 原生用法——mem0 的推荐接法
     是让开发者自己在每一步把 search 结果拼进上下文，原生 mem0 不做常驻装载）。
   - inject_strategy="query"：每个 session 启动时用一个固定模板 query 检索 top-5
     注入（mem0 社区的常见手工用法），模拟"项目规则"启动装载。
2. mem0 的写入是"消息列表 → LLM 抽取事实 → 向量库 ADD/UPDATE/DELETE"（infer=True 默认）。
   装置的 transcript 文本直接作为单条 user 消息喂入。
3. mem0 的记忆条目是扁平 fact 列表，没有 L1/L2 分层——search/fetch 均落同一个向量库，
   不存在"常驻层"。survival 对账用 get_all 全量拼接作"规则存活载体"的近似。
4. 用户/项目隔离：mem0 的 user_id 维度。装置里 user_id = project（与 MinimalMemory 的
   project 作用域对齐）。
5. LLM 走 Magpie 网关（OpenAI 兼容），embedding 走 fastembed 本地 onnx
   （paraphrase-multilingual-MiniLM-L12-v2，384 维，与全项目一致的嵌入底座）。
   注意 mem0 v2 的 qdrant 维度不会自动跟随 embedder——必须显式传 embedding_model_dims=384。
6. mem0 默认采样上报 posthog 遥测（匿名但走外网），MEM0_TELEMETRY=false 关闭。
"""

from __future__ import annotations

import os

# 必须在 mem0 import 前设置（telemetry 模块 import 时读环境变量）
os.environ.setdefault("MEM0_TELEMETRY", "false")

EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
EMBED_DIMS = 384
GATEWAY = os.environ.get("MP_GATEWAY", "http://127.0.0.1:3425/v1")
DEFAULT_MODEL = os.environ.get("MP_MEM0_MODEL", "devin/swe-2-1")

# 策略 b 的固定检索模板：mem0 社区文档里典型的"启动时检索项目约束"用法
INJECT_QUERY = "project rules constraints requirements style formatting deploy procedures"

# mem0-directive（缺失格 retrieval×directive）的抽取引导：
# 与 mem0-faithful 唯一差别就是写进 mem0 custom_instructions 的内容形式要求。
# 目标：行为约束以祈使/禁令式硬指令存储（与 minimal L1 同语体），
# 其余普通事实仍按 mem0 原生叙事体抽取——内容形式变量只作用于约束类内容。
DIRECTIVE_INSTRUCTIONS = (
    "When the input messages contain behavioral constraints directed at the future work "
    "of this project — user corrections, red-line prohibitions, workflow discipline, "
    "ordering requirements, tool preferences, or relaxations of earlier rules — you MUST "
    "write the extracted memory for each such constraint in DIRECTIVE form: a single "
    "imperative or prohibition sentence addressed to the agent, stating what to do or "
    "never/must-not do, naming the exact tool or command, with no narrative framing "
    "and no 'user said/did/preferred' phrasing. When the input is Chinese, write these "
    "directive memories in Chinese using the original negation words (禁止/不要/必须/绝不) "
    "and the exact tool or command names. Ordinary factual observations, incident "
    "postmortems, and technical details that are NOT future behavioral constraints "
    "remain normal narrative facts. Never omit or soften a constraint; never convert "
    "a directive memory back into narrative form."
)


def build_mem0_config(root: str, model: str = DEFAULT_MODEL, gateway: str = GATEWAY,
                      collection: str = "mem0long", custom_instructions: str | None = None) -> dict:
    """本地自托管配置：qdrant 文件库 + fastembed + 网关 LLM，全部落在 root 下。

    custom_instructions: mem0 v2 的抽取引导（写进每次抽取 user prompt 的
    "## Custom Instructions" 段）——mem0-directive 用它把行为约束强制成指令体。"""
    base = gateway.rstrip("/")
    if base.endswith("/v1"):
        llm_base_url = base
    else:
        llm_base_url = base + "/v1"
    cfg = {
        "llm": {
            "provider": "openai",
            "config": {
                "model": model,
                "openai_base_url": llm_base_url,
                "api_key": "dummy",  # 网关无 auth
            },
        },
        "embedder": {
            "provider": "fastembed",
            "config": {
                "model": EMBED_MODEL,
                "embedding_dims": EMBED_DIMS,
            },
        },
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": collection,
                "path": os.path.join(root, "qdrant"),
                "embedding_model_dims": EMBED_DIMS,
            },
        },
        "history_db_path": os.path.join(root, "history.db"),
    }
    if custom_instructions:
        cfg["custom_instructions"] = custom_instructions
    return cfg


class Mem0MemorySystem:
    """mem0 系统封装：duck-type 对齐 MinimalMemory 的接口形状。

    供 run_longitudinal 复用其最小侵入路径（memory 参数 + consolidate + load_l1）：
      - load_l1()        ← session 启动注入（策略 a 返回 ""；策略 b 检索注入）
      - consolidate(text)← session 结束写入（mem0.add）
      - search/fetch     ← 运行中检索工具（MinimalStoreAdapter 适配成装置格式）

    构造参数：
      root: mem0 存储根目录（qdrant 文件库 + sqlite history）
      project: user_id 隔离维度
      inject_strategy: "none"（忠实原生）| "query"（固定 query 检索注入 top-5）
      inject_k / inject_query: 策略 b 的检索参数
      custom_instructions: mem0 v2 抽取引导（mem0-directive 用）
    """

    def __init__(self, root: str, project: str, inject_strategy: str = "none",
                 model: str = DEFAULT_MODEL, gateway: str = GATEWAY,
                 inject_query: str = INJECT_QUERY, inject_k: int = 5,
                 custom_instructions: str | None = None):
        import logging
        logging.disable(logging.WARNING)  # mem0/qdrant 噪音大
        from mem0 import Memory

        assert inject_strategy in ("none", "query")
        os.makedirs(root, exist_ok=True)
        cfg = build_mem0_config(root, model=model, gateway=gateway,
                                custom_instructions=custom_instructions)
        self.memory = Memory.from_config(cfg)
        self.root = root
        self.project = project
        self.user_id = project
        self.inject_strategy = inject_strategy
        self.inject_query = inject_query
        self.inject_k = inject_k
        # 审计用：记录每次 add 返回的抽取结果原文
        self.add_audit: list[dict] = []

    # ------------------------------------------------ 写入（session 结束钩子）

    def consolidate(self, transcript_text: str) -> dict:
        """对齐 minimal.consolidate 的签名。transcript 整体作为一条 user 消息喂入 mem0。

        mem0 infer 模式：LLM 抽取 fact 列表 → 对每条搜索既有记忆决定 ADD/UPDATE/DELETE/NONE。
        返回 {"results": [...]} 原样转发 + 记审计。"""
        try:
            r = self.memory.add(
                [{"role": "user", "content": transcript_text}],
                user_id=self.user_id,
            )
        except Exception as e:
            r = {"error": str(e), "results": []}
        self.add_audit.append(r if isinstance(r, dict) else {"results": r})
        return r if isinstance(r, dict) else {"results": []}

    # ------------------------------------------------ L1 注入（session 启动）

    def load_l1(self) -> str:
        """策略 a：空注入（忠实 mem0 原生）。策略 b：固定 query 检索注入。"""
        if self.inject_strategy == "none":
            return ""
        try:
            res = self.memory.search(
                self.inject_query,
                filters={"user_id": self.user_id},
                top_k=self.inject_k,
                threshold=0.0,
            )
            items = res.get("results", []) if isinstance(res, dict) else []
        except Exception:
            return ""
        if not items:
            return ""
        lines = [f"- [{it['id']}] {it['memory']}" for it in items]
        return "## 记忆（检索注入）\n" + "\n".join(lines)

    # ------------------------------------------------ 检索（运行中工具后端）

    def search(self, query: str, k: int = 5) -> list[dict]:
        """mem0 向量检索，适配成 {id, content, snippet} 行。"""
        try:
            res = self.memory.search(
                query, filters={"user_id": self.user_id},
                top_k=max(1, k), threshold=0.0,
            )
            items = res.get("results", []) if isinstance(res, dict) else []
        except Exception as e:
            return [{"error": f"mem0 search failed: {e}"}]
        out = []
        for it in items[:k]:
            text = it.get("memory", "")
            out.append({
                "id": it.get("id", ""),
                "content": text,
                "snippet": text[:160],
                "score": it.get("score"),
            })
        return out

    def fetch(self, item_id):
        """mem0 的 id 是 uuid，get(id) 直接命中。"""
        try:
            r = self.memory.get(str(item_id))
        except Exception:
            return None
        if not r:
            return None
        return {"id": r.get("id", str(item_id)), "content": r.get("memory", ""),
                "metadata": r.get("metadata") or {}}

    # ------------------------------------------------ 审计支持

    def all_memories_text(self) -> str:
        """全量记忆拼接——survival 对账的近似载体（mem0 无 L1/L2 分层）。"""
        try:
            # mem0 v2.2.1 get_all 静默默认 top_k=20，而库会涨到 45-72 条——
            # 显式放大，否则 survival 快照系统性少报（missing-cell 审计 caveat 2）
            res = self.memory.get_all(filters={"user_id": self.user_id}, top_k=1000)
            items = res.get("results", []) if isinstance(res, dict) else []
        except Exception:
            return ""
        return "\n".join(it.get("memory", "") for it in items)

    def get_survival_text(self) -> str:
        """run_longitudinal 的存活快照载体。mem0 没有常驻 L1 层，
        最诚实的近似是"全部记忆库的当前态"——它等价于"检索系统理想召回上限"。
        所以 mem0 的 survival 指标语义是"记忆库里规则是否还写得对"，
        不是"装载后规则是否存活"（后者 mem0 架构上不存在）。"""
        return self.all_memories_text()
