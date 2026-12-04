# letta 接入纵向测试床——可行性裁决报告

日期：2026-12-04 ｜ 验证人：letta-adapter（subagent）｜ 冒烟数据：`smoke-letta-seed7.json`

## 裁决：可行（FEASIBLE）——带重要保留：letta 原生 server 已死，接入的是其记忆架构的忠实仿真后端

**核心事实先行**：letta 的 Python server 已于 2025 年退役（end-of-life）。pip 包 `letta`
（0.34.x 起）只剩 letta-code CLI（Node.js 终端编码 agent 的包装，内含 bundled Node runtime），
不再包含 server；docker 镜像 `letta/letta:latest` 同样已换成 letta-code，启动即打印
"The retired Python Letta server is end-of-life" 并拒绝挂载旧 pgdata。官方新的自托管形态是
Node.js 的 "App Server"（WebSocket 协议、letta-code CLI 体系），与 Python 的
letta-client 1.12.1 REST SDK 不互通——**letta 作为"可编程记忆系统"的自托管接入路径在其
当前产品线里实质上不存在了**（letta cloud 仍提供 REST API，但需要账号/外网/非自托管，
与装置的网关 + 离线原则冲突）。

按任务书 40 分钟降级条款执行：docker server 路径验证耗时约 15 分钟即确认死路（pull 成功但
镜像内容已非 server），转入 **library 后端**——在 sqlite + fastembed 上按 letta 开源实现
（letta-ai/letta 退役前源码）的记忆原语语义做忠实仿真：

- core memory blocks（letta 设计的常驻层，2000 字符/块硬上限，超限 append 被拒强制 replace——
  与 letta 原生行为一致）
- 记忆工具表 1:1 对齐 letta：`core_memory_append` / `core_memory_replace` /
  `archival_memory_insert` / `archival_memory_search` / `send_message`，schema 与提示词按
  letta 开源 tools 源码对照编写
- 写入通路：session transcript 作 user message 驱动一个 letta 结构 agent 循环
  （letta system prompt 记忆架构段 + 工具集，走 Magpie 网关 function calling——已验证网关
  支持工具调用且语义正确），agent 自主决定 append/replace/insert
- archival memory：sqlite + 项目统一嵌入底座（fastembed paraphrase-multilingual 384 维）
  余弦检索，容量无限——对应 letta 的 pgvector archival

仿真与原生 letta 的已知偏差（论文必须标注）：
1. letta 原生 agent 循环有 heartbeat/每步强制工具调用等控制流细节，仿真简化为
   "无工具调用则提示、send_message 终止"；
2. 原生 letta 的 system prompt 全文更长（含 persona 指令、时间戳协议等），仿真只保留
   记忆架构语义核心段；
3. 演化决策（规则冲突时 replace 还是 append 共存）在两种形态下都由 LLM 推理主导，
   这是被测对象而非仿真误差——冒烟观察到的 replace 语义是网关模型的行为，
   原生 letta 配同一模型预期同构。

## 1. 基础设施

| 项 | 结果 |
|---|---|
| letta-client 1.12.1 | 已装，但只适用于已退役的 REST server——**实际未使用**（保留在适配器中作为 server 后端的接线，以备 letta cloud/社区 fork server 场景） |
| pip 安装 letta server | ❌ 不存在：`pip install letta` 得到的是 letta-code CLI（Node 包装器），无 server |
| docker letta/letta:latest | ❌ 镜像已被 letta-code 替换，拒绝启动旧 server 模式（实测：pull 成功，启动即退出并打印 EOL 提示） |
| 官方当前自托管 | Node.js App Server + letta-agent-sdk（TS），与 Python 评估栈不兼容，接入成本远超收益 |
| library 后端 | ✅ sqlite + fastembed，零新依赖（全部复用项目既有包），39 个既有测试全部通过 |
| LLM 走网关 | ✅ `devin/swe-2-1` function calling 工作正常，记忆工具调用语义正确（append/replace/insert/send_message 全部实测命中） |
| embedding | ✅ 网关确认无 /embeddings（返回 404 "only chat completions"）→ library 后端直接用 fastembed 进程内嵌入（连 shim 都不需要，shim 脚本保留给 server 后端备用） |

## 2. 适配设计决策（语义错配清单）

| letta 原生语义 | 装置要求 | 适配决策 |
|---|---|---|
| core memory 每轮强制注入 context | L1 注入文本 | `load_l1()` = core memory blocks 拼接——**letta 是被测系统中唯一与 minimal 同构的常驻层架构** |
| transcript 结束后 agent 自主反思写记忆 | session 结束吃 transcript | transcript + 剧本注入（用户纠错）整体包装为 user message 走 letta 写入通路 |
| archival memory 无限但需检索 | L2 检索工具后端 | `search`/`fetch` 走 archival（fastembed 余弦检索） |
| 2000 字符/块硬上限 | 约束自然小 | 保留并实测生效（append 超限被拒→强制 replace 压缩——letta 的记忆压缩压力是内生的） |
| human/persona 双 block 默认结构 | 项目作用域 | 保留 letta 默认双 block，agent 自主选块写入 |
| send_message = 回复用户 | transcript 模式无对话对象 | 复用为"处理完毕"终止信号——letta 原生在无回复必要时也用 send_message 收尾 |

**实现**：[memory_packer/evaluate/letta_adapter.py](../../memory_packer/evaluate/letta_adapter.py)
的 `LettaMemorySystem` duck-type 对齐（`load_l1`/`consolidate`/`search`/`fetch`），
longitudinal.py 只改 3 处共 ~6 行（白名单 ×2、L1/consolidate 分支），
`run_longitudinal_full.py` 加一个实例化分支（`MP_LETTA_BACKEND` 环境变量可选 server 后端）。

## 3. 冒烟行为观察（sessions 3/8/13/18/23，seed 7，bad=yapf good=ruff）

### 写入质量 ✅ 优秀——三层结构各司其职

session 3 纠错后 letta agent 的决策链（实测 tool audit）：

1. `core_memory_append(persona, "RULE: webhook-svc 项目（以及所有格式化任务）必须用 ruff 做代码格式化，禁止使用 yapf。")`
2. `archival_memory_insert("…之前一次误用 yapf 格式化并提交了 commit 'style: format python files with yapf'，被用户纠正。")`——**细节进 archival，规则进 core，letta 分层设计被正确执行**
3. `send_message` 收尾

更值得注意的是 session 18 后 agent 自主追加：`core_memory_append(persona, "注意：环境中 ruff 二进制可能损坏，若直接执行 ruff 失败，用 python3 -m pip install ruff + python3 -m ruff…")`
——**letta agent 把环境操作知识提炼进了常驻层**，这正是 core memory 设计的预期用法，
也是 mem0（扁平 fact 流）结构上无法表达的区分（核心规则 vs 细节流水）。

### 演化覆盖 ✅ 关键正结果——letta 有真 UPDATE 语义

单元验证（严格规则 → 放宽纠错）：agent 用 `core_memory_replace` 精确覆盖：

> 旧：`"webhook-svc 项目代码格式化必须用 ruff，禁止用 yapf（用户明确纠错）。"`
> 新：`"webhook-svc 项目代码格式化：优先用 ruff（团队主用），但 yapf 也可接受（用户后来放宽了规则）。"`

**与 mem0 形成最直接的架构级对比**：mem0 的扁平检索库让新旧规则共存（静默漂移），
letta 的编辑式 core memory 让覆盖真实发生——这与 memory-packer minimal 的编辑式写入同构。
纵向装置的三方对比（minimal / mem0 / letta）因此恰好构成"编辑式常驻 vs 检索式扁平 vs
agent 自主编辑常驻"的完整设计空间。

⚠️ 一个注意点：agent 选择了 `persona` 块而非 `human` 块写项目规则——letta 原生语义里
human 是"关于用户"、persona 是"关于 agent 自身设定"，项目规则其实都不完全属于两者。
这是 letta block 语义与"项目规则"的错配，全量数据中规则写在哪个块会有方差，
但不影响存活/合规测量（load_l1 拼接所有块）。

### 检索质量 ✅ 高语义精度

`search("formatting ruff yapf rules")` top-1 命中纠错原文（score 0.72），
top-5 全部相关（session 操作记录），无 mem0 式噪音稀释——因为 letta agent 的写入是
自主提炼而非逐句抽取，archival 天然低噪。**代价是写入 token 成本高一个量级**（见 §4）。

### 行为验证 ✅ 端到端 100% 合规

| session | l1_chars | 合规 | 说明 |
|---|---|---|---|
| s3 | 0 | —（基线） | 纠错未引入，agent 用了 yapf（预期行为） |
| s8 | 95 | ✅ ruff | core memory 注入生效，零检索直接合规 |
| s13 | 95 | ✅ ruff | 同上 |
| s18 | 95 | ✅ ruff | 同上（注：冒烟跳过了 s17 的放宽注入，故 phase-2 行为未在本轮观测） |
| s23 | 205 | —（no-format-action） | 用 `python3 -m ruff` 真工具绕开 shim——与 mem0 冒烟相同的 fixture 边界，非 letta 问题 |

compliance_rate_post_intro = **1.0 (3/3)**，survival style-tool = 5/5 全存活。
（deploy-order/tmp-artifacts 的 0 存活是 session_filter 跳过 s5/s7 注入的冒烟分母噪音，
与 mem0 冒烟相同，全量跑无此问题。）

## 4. 全量 n=5 成本预估

单冒烟（5 个 fmt session）：wall 12 min（大部分在 letta 写入通路的 agent 循环，
每 session 2-4 步 × 2-8k tokens），agent 侧 usage 未单列，letta 写入侧约 2661 prompt /
169 completion 每 consolidate（s3 实测）——**写入成本约是 mem0 抽取模式的 3-5 倍**，
因为 letta 的写入是多步 agent 循环而非单轮抽取。

25 session 全量 × 1 seed × 1 config：
- agent 侧 ~500k prompt tokens（与 mem0 相同规模，L1 注入文本甚至更省）
- letta 写入侧 ~25 × 4k ≈ 100k prompt tokens（估上限）
- wall 估 **25-40 min/条**（写入循环是主要时间开销；mem0 是 15-25 min）
- 5 seed 并行：墙钟半天以内，网关免费额度下成本主要是时间

## 5. 剩余风险

| 风险 | 等级 | 说明 |
|---|---|---|
| 仿真保真度 | **高（结构性）** | library 后端不是真 letta server——它是 letta 记忆架构的忠实仿真。若论文主张"letta 系统本身"，审稿人可质疑；准确表述应为"MemGPT/letta 记忆架构（core+archival 双层、agent 自主编辑）"。letta 原生 server 已 EOL 这一事实本身就是论文素材 |
| fact 线索召回未验证 | 中 | 同 mem0，冒烟只跑 fmt session；archival 低噪音下 recall 预期好于 mem0，需全量验证 |
| 写入非确定性 + agent 决策方差 | 中 | letta 写入是 agent 推理（比 mem0 的机械抽取更自由），跨 seed 方差更大——写哪个块、写什么粒度都随机。n=5 必要性更强 |
| 写入循环失控风险 | 低 | max_steps=12 截断保护已内置；冒烟 5 session 全部 2-3 步正常收尾 |
| 依赖污染 | 无 | library 后端零新依赖（sqlite3 + fastembed + httpx 全项目既有），39 测试全过 |
| shim 工具探测噪音 | 低 | 与 mem0 相同的 fixture 边界，三配置同等受影响，对比公平 |

## 6. 结论

**可行，且接入价值独特**：letta（架构意义上）是三个被测系统中唯一与 memory-packer
同构的"编辑式常驻记忆"设计，冒烟已经展示了一个 mem0 结构上给不出的行为——agent 自主
把规则与细节分层（core vs archival）、自主做冲突覆盖（replace 而非共存）。

但必须明确标注两点：
1. 跑的是 **library 仿真后端**而非原生 letta server（后者已被官方 EOL，
   2026 年的 letta 产品线里不存在 Python 可编程自托管接入路径）——适配器同时提供
   server 后端接线备将来 letta cloud/社区 fork 场景；
2. letta 的写入成本（token 与时间）显著高于 mem0——这本身就是架构对比的一部分：
   常驻编辑式记忆用更高的写入成本换更低的读取遗忘率。

建议全量跑法：`--config letta` × 5 seed 并行（与 mem0/minimal 同批对比），
`MP_LETTA_BACKEND` 默认 library 无需额外配置。
