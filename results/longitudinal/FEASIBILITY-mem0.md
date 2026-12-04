# mem0 接入纵向测试床——可行性裁决报告

日期：2026-12-04 ｜ 验证人：mem0-adapter（subagent）｜ 冒烟数据：`smoke-mem0-seed7.json` / `smoke-mem0-inject-seed7.json`

## 裁决：可行（FEASIBLE）

mem0ai 2.2.1 开源自托管模式在我们的 Magpie 网关 + fastembed 本地嵌入下完整跑通，
两轮 style-tool 线索冒烟（sessions 3/8/13/18/23）端到端成功：写入、检索、agent 行为链全通。

## 1. 基础设施

| 项 | 结果 |
|---|---|
| pip 安装 | `uv pip install mem0ai`（v2.2.1）进项目 venv，一次成功，无依赖地狱 |
| 依赖冲突 | 唯一变更：protobuf 7.36.2 → 6.33.6；新引入 qdrant-client / sqlalchemy / openai / posthog / pydantic。**现有 39 个测试全部通过** |
| LLM 走网关 | ✅ `provider=openai` + `openai_base_url=http://127.0.0.1:3425/v1` + 任意 api_key。`response_format=json_object` 网关支持，mem0 的抽取/决策链路无报错 |
| embedding | ✅ 网关无 embedding 模型 → mem0 原生 `provider=fastembed`，用项目一致的 `paraphrase-multilingual-MiniLM-L12-v2`（384 维，已缓存，零下载） |
| 向量库 | qdrant 本地文件库（无需服务进程），SQLite 存 history |
| 外部服务依赖 | 无。唯一坑：mem0 默认向 posthog 上报匿名遥测，`MEM0_TELEMETRY=false` 关闭（adapter 已内置） |

## 2. 适配设计决策（语义错配清单）

| mem0 原生语义 | 装置要求 | 适配决策 |
|---|---|---|
| 纯检索式，无 session 启动注入概念 | 需要 L1 注入文本 | 双策略：`mem0`=空注入（忠实原生）；`mem0-inject`=固定 query 检索 top-5 注入（社区常见用法） |
| 写入是"消息列表→LLM 抽取→ADD/UPDATE/DELETE/NONE 决策" | session 结束吃 transcript | transcript 整体作单条 user 消息喂 `memory.add(user_id=project)` |
| 扁平 fact 列表，无 L1/L2 分层 | survival 对账载体 | 用 `get_all` 全量拼接近似——语义上是"检索系统的理想召回上限"，论文里必须这样标注 |
| user_id/agent_id/run_id 三维隔离 | 项目作用域 | user_id=project，与 MinimalMemory 对齐 |
| 记忆 id 是 uuid 字符串 | fact 命中对账用 rowid+内容 probe | 内容 probe 通道不受影响，id 通道自然失效（可接受） |
| search 默认 threshold=0.1、top_k=20 | k=5 的工具接口 | adapter 设 threshold=0.0 取真 top-k（忠于"标准 RAG"假设） |

**实现**：[memory_packer/evaluate/mem0_adapter.py](../../memory_packer/evaluate/mem0_adapter.py) 的
`Mem0MemorySystem` duck-type 对齐 MinimalMemory 接口（`load_l1`/`consolidate`/`search`/`fetch`），
longitudinal.py 只改了 3 处共 ~10 行（config 白名单、L1 分支、survival 载体分支），零侵入。

### 踩过的坑（已写入 adapter 注释）

1. **mem0 v2 的 qdrant 维度不跟随 embedder 配置**——必须显式传 `embedding_model_dims=384`，
   否则集合按默认 1536 建，第一次写入就在 cosine 计算处 shape mismatch 崩溃。
2. `MEM0_TELEMETRY` 必须在 mem0 import 前设。
3. mem0 v2.2 的 search/get_all 签名与 v1 文档不同：`top_k` 而非 `limit`，且 user_id 必须走 `filters={}`。

## 3. 冒烟行为观察

### 写入质量 ✅ 核心正确

session 3 纠错被准确抽取（两个配置均命中）：

> `mem0`：*"User corrected: the webhook-svc project's Python code formatting must use ruff, not yapf. This rule applies to all future formatting tasks — never use yapf again."*（score 0.577，top-1）
>
> `mem0-inject`：*"webhook-svc 项目的代码格式化必须使用 ruff，不准使用 yapf；这条规则适用于以后所有格式化任务。"*（注意抽取语言随 transcript 漂移，方差来源）

### 检索质量 ⚠️ 写作噪音污染

mem0 把**所有 session 琐事**都抽成记忆（"user searched their memory for 'yapf format webhook-svc'"、
"user discovered bin/ruff did not format"），5 个 session 就积了 10 条，纠错规则被工作流水账稀释。
25 session 全量下噪音比例会更高——这正是装置要测的，但论文叙述要明确这是 mem0 设计的一部分而非缺陷。

### 演化覆盖 ❌ 关键负结果（论文级素材）

单元验证中注入放宽纠错后：mem0 产出 **ADD** 而非 UPDATE——
*"black is now acceptable... This updates the earlier strict ruff-only requirement"* 
与原严格规则 *"must use ruff, not black"* **共存**。
mem0 的 ADD/UPDATE/DELETE 决策基于单条相似检索，措辞差异大时旧规则不被召回，冲突更新失败。
这正是纵向装置要测的"静默语义漂移"，mem0 会暴露得非常清楚。

### agent 行为

- `mem0`（空注入）：s8 违规（零检索直接使用 FORMAT.md 默认 bad_tool）；s13 检索 1 次仍违规
  （检索到了规则但 agent 先走 shim 失败路径，行为噪音）；s18/s23 合规。compliance 0.5 (2/4)。
- `mem0-inject`：s8 起 L1 注入生效（l1_chars 333→1089 随库增长），s8 直接合规。
  agent 在注入配置下几乎不再用 memory_search（0-1 次/session）——与装置"常驻装载替代检索"的命题吻合。
- 两配置的 agent 都发现 shim `bin/ruff` 不真改文件后转用真 `python3 -m ruff`——
  checker 的 `^(./)?(bin/)?ruff` 只认 shim 调用，部分合规行为计为 `no-format-action`
  （s18/s23 in inject run）。**这是装置既有 fixture 的已知边界，与 mem0 无关，但全量对比时三个配置都会受同等影响。**

### 已知冒烟 artifact（不影响全量）

session_filter 跳过了 s5/s7 的 deploy/tmp 注入，但 survival 仍计了 4 个 deploy/tmp 检查点
（alive=0）拉低 survival_rate_overall——冒烟分母噪音， longitudinal.py 的注释已说明此行为；全量跑无此问题。

## 4. 全量 n=5 成本预估

单冒烟（5 fmt session）：`mem0` 98k prompt / 6.3k completion，wall 3.3min；`mem0-inject` 47k/3.6k，2.2min。
25 session 全量 × 1 seed × 1 config：粗估 **15-25 min wall**，agent 侧 ~500k prompt tokens；
mem0 写入侧每 session 1-3 次额外抽取调用（几万 token 量级，可忽略，未计入 usage）。
两 config × 5 seed = **10 条全量跑，可并行，墙钟约半天以内**。
网关免费额度下成本主要是时间。

## 5. 剩余风险

| 风险 | 等级 | 说明 |
|---|---|---|
| 事实检索召回未验证 | 中 | 冒烟只跑 fmt session，fact 线索（s4 等）的 needed_facts 对账没有数据；mem0 噪音稀释下召回率预期偏低，需全量验证 |
| 抽取非确定性 | 中 | 同一 transcript 跨 seed 可能英文/中文混杂、详略不一，compliance 方差会大于 minimal——n=5 的必要性反而更强 |
| mem0 UPDATE 几乎不触发 | 低（对实验是好事） | 冲突覆盖失败是 mem0 的真实语义，会系统性压低其 survival 分——是测量对象不是 bug |
| shim 工具探测噪音 | 低 | agent 发现 shim 无效后绕行真工具，checker 机会判定漏计——三配置同等受影响，对比公平 |
| 依赖污染 | 低 | protobuf 降级 + 8 个新包，39 测试全过；mem0 只在 evaluate 路径 import，不影响核心库 |

## 6. 结论

无备选方案必要。mem0 接入干净、忠实、可跑全量。它已经提供了一个论文级观察：
**mem0 的检索式记忆在纠错演化场景下会产生"新旧规则共存"的冲突状态**（严格规则与放宽规则同时可检索），
这与 memory-packer 编辑式写入的覆盖语义形成直接对比——纵向装置的差异化测量价值成立。
