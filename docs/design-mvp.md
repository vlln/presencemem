# Memory Packer — MVP 设计文档

> 源想法：`~/Projects/backpack-memory/idea.md`（基于组合优化与反事实归因的 Agent 记忆架构设计）
> 本文档：Phase 1 MVP 的工程落地设计。不引入训练与复杂求解器，先把"L1/L2 拆分 + 多粒度装载"端到端跑通。
> 状态：draft v1（2026-12-01）

---

## 0. 一句话定义

Memory Packer 是一个**解耦于具体 Agent 的记忆调度层**：Session 启动时，它在 token 预算 $C$ 内从记忆库 $M$ 中为每条记忆选择一种表示粒度（丢弃 / 指针 / 摘要 / 原文），一次性装载进系统提示（L1）；Session 运行期间的增量信息获取完全依赖 Agent 通过工具按需检索 L2。

---

## 1. MVP 范围

### 1.1 做

- 记忆条目模型：统一 schema，多粒度视图（原文/摘要/指针），内容哈希溯源。
- L2 记忆库：持久化存储 + 检索接口（MVP 用 SQLite FTS5 全文检索，接口预留向量检索）。
- 装载器（Packer）：启发式打分 + MCKP 贪心求解，输出 L1 清单与渲染文本。
- 运行时接线： Session 启动时装载；L2 检索工具（search/fetch）与 L2 写入工具（store）的接口定义。
- 观测：每次装载与每次检索的结构化日志（决策可追溯）。
- 评估：状态化多 Session 测试集 + 负向/效率指标。

### 1.2 不做（明确出 scope）

- 反事实归因打标管线（Phase 2）。
- 可学习打分器 / RL 装载策略（Phase 2/3）。
- Session 内 L1 重排（违反单次装载假设，且 KV cache 失效问题被 idea 明确排除）。
- 多 Agent 并发共享记忆库的写冲突处理（MVP 假设单写者）。
- 记忆的自动抽取（从轨迹中沉淀新记忆是一个独立课题；MVP 只提供 store 接口，不做自动触发策略）。

### 1.3 验收标准

1. 给定一个记忆库和预算 $C$，packer 输出确定的装载清单，token 总量 $\le C$，且每条记忆最多一种粒度入选。
2. 同一输入重复装载结果完全一致（确定性，可复现）。
3. 评估集上可以对比至少两种装载策略（如"全量 Top-K"基线 vs MCKP 多粒度），并报告 §8 的全部指标。
4. L1 中指针条目可被 Agent 用来成功定位并取回 L2 原文（端到端链路通）。

---

## 2. 核心概念与数据模型

### 2.1 MemoryItem（记忆条目）

```python
MemoryItem:
  id:            str        # 稳定标识，uuid
  kind:          enum       # constraint | preference | correction | fact | episode | procedure
  content:       str        # 原文（canonical，唯一事实源）
  content_hash:  str        # sha256(content)[:16]，视图派生的 key
  summary:       str | None # 结构化摘要视图（~50 tok 目标）
  pointer:       str        # 指针视图（~10 tok，一行目录项，可由模板生成）
  created_at / updated_at
  source:        str        # 出处（session id / 人工录入 / 导入）
  tags:          list[str]
  stats:         ItemStats  # 在线统计特征，见 2.3
```

约束：

- **content 是唯一事实源**。summary 和 pointer 是派生视图，key 在 content_hash 上；content 变更即全部视图作废重生成。这正面回应 idea §5.2 的多视图一致性风险——不做"同步"，做"派生失效"。
- `kind` 是 MVP 打分的主要特征，枚举值对应 idea §2.3 的价值分层：
  - `constraint`（隐性约束/负向偏好）→ 高 $v_i$，倾向原文常驻。
  - `correction`（用户纠错记录）→ 高 $v_i$。
  - `preference` → 摘要即可。
  - `fact` / `episode`（具体事实/历史事件）→ 低 $v_i$，留 L2 + 指针。
  - `procedure`（操作流程）→ 视长度而定。

### 2.2 粒度与成本

| 粒度 | 枚举 | 目标成本 | 内容 |
|---|---|---|---|
| 丢弃 | `DROP` | 0 | 不进 L1，留在 L2 可检索 |
| 指针 | `POINTER` | ~10 tok | `pointer` 一行：id + 一句话主题 + "用 memory_fetch 取全文" |
| 摘要 | `SUMMARY` | ~50 tok | `summary` 字段 |
| 原文 | `FULL` | len(content) | `content` 全文 |

token 计量统一走 `tokenizer` 接口（MVP 用 tiktoken，cl100k 近似即可——近似一致即可，因为比较发生在同一计量器下）。成本表不做硬编码假设，实测每条记忆的每个视图。

### 2.3 ItemStats（在线统计特征）

为 Phase 3 的特征注入预留，MVP 只记录不使用（打分只读 kind/成本）：

```python
ItemStats:
  sessions_present: int   # 进过 L1 的 session 数
  fetch_count: int        # 通过指针被取回原文的次数
  correction_count: int   # 与该记忆相关的用户纠错次数
  last_used_at
```

`fetch_count / sessions_present` 即 $P(\text{本轮触发})$ 的朴素估计雏形。

### 2.4 PackPlan（装载决策记录）

每次装载输出一份不可变记录，落盘存档：

```python
PackPlan:
  created_at, budget, memory_snapshot_hash
  entries: list[{item_id, level, cost, score, score_breakdown}]
  rejected: list[{item_id, reason}]   # 未入选及原因（预算不足/被去重吸收）
  total_cost
```

这是决策可追溯性的根基，也是 Phase 2 反事实分析的对照材料。

---

## 3. L1 装载：打分与求解

### 3.1 打分（MVP 启发式）

$$v_i = \text{base}(\text{kind}) \times \text{recency}(\text{kind}, t)$$

- `base(kind)`：手工配置的查表值，体现 idea §2.3 的价值分层（constraint/correction 高，fact/episode 低）。**这是整个 MVP 里唯一的手工先验，全部集中在一处配置文件中**，为将来被学习替换做准备。
- `recency`：时间衰减，**半衰期按 kind 配置**：`constraint`/`correction` 无衰减（两个月前立下的硬约束不该输给一条新 preference），只对 `fact`/`episode` 做指数衰减。
- `redundancy`：**不在静态打分中计算**——它依赖"已选集合"，而打分是先于求解的纯函数。去重移入 `packing.py` 贪心循环内动态扣减（见 §3.2）。

注意 MVP **不估计** $P(\text{主动检索到})$：只要是 L2 可检索的，指针粒度天然把可发现性拉到接近 1。这本身就是 idea 的核心洞察之一，MVP 直接用架构保证它，无需估计。

### 3.2 MCKP 贪心求解

每条记忆在四种粒度上的"收益"定义为：

```
gain(i, DROP)    = 0
gain(i, POINTER) = α(kind) · v_i      # 目录价值：把可发现性从 0 拉到 1
gain(i, SUMMARY) = β(kind) · v_i      # 内容部分可用
gain(i, FULL)    = v_i                # 完整可用
```

**α/β 必须按 kind 差异化**——全局统一值会把 constraint 饿死在指针层。反例：统一 `α=0.35` 时，一条 constraint（v=10，原文 200 tok）从 POINTER 升 FULL 的边际性价比是 `6.5/190 ≈ 0.034`，低于一条 fact 装指针的 `0.7/10 = 0.07`——贪心会先把预算塞满几十条 fact 指针，核心约束永远停在 POINTER。修正后的语义：

- `constraint`/`correction`：**α ≈ 0**——隐性约束只放指针几乎无效（Agent 不知道要去查，可发现性提升对它无意义），迫使求解器跳过指针直接上 FULL；
- `fact`/`episode`：α 设高（0.7~0.8）——拿到指针即可靠 `memory_fetch` 召回，升原文的边际收益极低；
- 这才是"可发现性"在 MCKP 里的正确表达：α(kind) 编码的就是 $P(\text{Agent 主动检索到} \mid \text{有指针})$。

求解算法（MCKP 上凸包贪心）：

```
0. 预处理——对每条记忆的 (cost, gain) 粒度点集求上凸包，剔除 LP-dominated 选项。
   这允许跨级跳跃：例如 α≈0 的 constraint 从 DROP 一步直达 FULL，
   或原文 60 tok/摘要 50 tok 的短条目跳过无意义的 SUMMARY 级。
1. 所有条目初始化为 DROP。
2. 候选动作集：每条记忆在凸包上从当前粒度升到下一凸包顶点的动作。
3. 每步选择边际收益/边际成本比最高的动作：
       argmax  [gain(i, l') - gain(i, l)] / [cost(i, l') - cost(i, l)]
4. 执行前动态扣减 redundancy：gain 乘以 (1 - 与已选条目的重叠度)，
   重叠超阈值则该动作 gain 归零（去重的顺序依赖次模性在此实现）。
5. 若成本不允许则移除该动作；重复直到候选集为空或预算耗尽。
```

已知局限（文档化，不在 MVP 解决）：

- 贪心对 MCKP 无常数因子保证（MCKP 是 NP-hard），但实例规模小（数十到数百条记忆），后续可换 DP/ILP 精确解对照评估贪心损失率。
- redundancy 的动态扣减依赖重叠度估计的质量（MVP 用 token 级 Jaccard，便宜的先）。

### 3.3 确定性

打分与求解全程无随机性；同分 tie 按 item id 字典序破。验收标准 2 依赖这一点。

---

## 4. L2 记忆库与检索

### 4.1 存储

SQLite 单文件库（默认 `memory.db`），四张表：

- `items`：MemoryItem 全量字段。
- `pack_plans`：装载决策记录。
- `fts`：FTS5 虚表，索引 content + summary + tags。
- `events`：检索/写入/取回事件日志。

### 4.2 检索接口（暴露给 Agent 的工具）

```
memory_search(query, k=5) -> list[{id, snippet, kind, score}]
    全文检索 L2。返回片段而非全文，让 Agent 自己决定要不要取。

memory_fetch(id) -> {content, kind, updated_at}
    取单条原文。这是指针条目的落点。

memory_store(kind, content, tags) -> {id}
    写入新记忆（直接落 L2，不进本次 L1——L1 本会话冻结）。
    summary/pointer 视图异步（或下次装载前批量）生成。
```

设计要点：

- **L1 在 session 内只读冻结**。新记忆落 L2 立即可检索，但下次装载才参与 packing。这是单次装载假设的直接推论，也让"要不要中途升级 L1"这个问题在 MVP 里不存在。
- 检索排序 MVP 用 FTS5 rank，接口签名预留换向量/hybrid 的空间。

---

## 5. 运行时接线

```
session start:
    plan = packer.pack(store.all_items(), budget=C)
    l1_text = render(plan)          # 见下
    system_prompt = template.render(persona=..., memory=l1_text)
    agent.start(system_prompt, tools=[memory_search, memory_fetch, memory_store, ...])

session end (可选 hook):
    stats 更新（sessions_present 等）
```

L1 渲染文本的结构（操作系统式分层）：

```markdown
## 必须遵守的约束（原文常驻）
- [c-3f2a] 永远不要 force-push 到 main……（FULL）

## 用户偏好摘要
- [p-91bc] 偏好中文交流，回复从简（SUMMARY）

## 记忆目录（用 memory_fetch 取全文）
- [f-0042] 2026-03 部署 deepapi.shop 的 nginx 配置细节
- [e-00af] 2026-05-12 数据库迁移事故复盘
...
```

分区的顺序与标题本身是 prompt 工程的一部分，MVP 固定一个模板，后续可 A/B。

预算 $C$ 的配置口径：L1 memory 区的 token 上限，**不含**系统提示其余部分与工具定义。

---

## 6. 模块划分

```
memory_packer/
  schema.py       # MemoryItem / ItemStats / PackPlan 数据模型
  store.py        # SQLite + FTS5 持久化，CRUD 与事件日志
  views.py        # 摘要/指针视图生成与失效（MVP 指针模板生成；摘要可人工或 LLM）
  scoring.py      # 启发式打分（base/recency），纯函数，不含 redundancy
  packing.py      # MCKP 上凸包贪心求解器 + 循环内 redundancy 动态扣减（items + budget -> PackPlan）
  render.py       # PackPlan -> L1 文本
  tools.py        # memory_search/fetch/store 工具实现（对接 agent harness 的适配层另算）
  evaluate/       # 评估 harness（§8）
  cli.py          # 手工操作：import/list/pack(空跑预览)/stats
```

依赖刻意保持在最小集：Python 3.12 + sqlite3（标准库）+ tiktoken。LLM 调用（摘要生成、评估时的 agent 本身）通过接口注入，不进核心库。

---

## 7. 视图生成与一致性

- **指针**：纯模板，零成本，`[id] + content 首行截断`。
- **摘要**：MVP 接受人工撰写或一次性 LLM 批量生成，存入库；不做在线自动生成（避免引入依赖与不确定性）。
- **失效**：`content` 更新 → `content_hash` 变 → 摘要必须重生成。store 层在 update 时把 summary 置空并标记 stale，packer 遇到 stale 条目自动降级：无摘要可用时 SUMMARY 粒度不存在（候选集里直接没有这一级）。**宁可降级，不用过期视图**。

---

## 8. 评估体系（MVP 的重点工程）

idea §5.2 指出评估是最大瓶颈，所以 MVP 把评估当一等交付物。

### 8.0 主流记忆评估的现状与空白

#### 8.0a 主流 benchmark 怎么测：三段式流水线

95% 的记忆 benchmark 同构：

```
1. 造料：LLM 合成 / 众包采集多轮对话（LoCoMo 约 26 轮、9k tok 虚拟人物聊天）
2. 喂料：对话历史一次性灌进被测记忆系统
3. 考料：出 QA 题，准确率或 LLM judge 打分
```

以 LongMemEval（最主流形态）为例：背景语料约 115k tok 的 session 聊天记录灌入系统 → 出题 → 被测系统自行决定取什么、取多少、什么粒度 → 生成回答 → GPT judge 比对标准答案。

#### 8.0b 四个结构性特征（盲区的来源）

1. **测的是"记忆系统"不是"agent"**：被测对象是把记忆当检索组件的 QA 机器。不观察行为改变，只看答案对不对。
2. **记忆是灌进去的不是长出来的**：历史一次性喂入。真实场景记忆来自 agent 自己的行动轨迹、带错误与冗余——这个噪声完全缺失。
3. **交互形态只有聊天**：无工具调用、无多步动作、无环境状态，"记忆影响了什么决策"这个问题不存在。
4. **评分以 QA 准确率 + LLM judge 为主**：程序化判定少；考事实答对，不考行为合规。

#### 8.0c 预算约束的准确图景（重要修正）

被测系统内部当然有 token 预算并各自做取舍；benchmark 并非"允许全塞"——主流做法是**语料大到塞不进**（LongMemEval ~115k tok，在许多模型上下文上限附近甚至超出），用物理上限逼迫记忆管理。但真正的问题在评分函数：

- **评分只看 QA 准确率，成本不进分**：牺牲 10 倍 token 换 1% 准确率的系统在榜单上就是更好。compression ratio、检索次数只在论文附带表格里。
- 于是 benchmark 激励的是"物理上限内尽量多塞有用的"，而不是"最少 token 达到同等表现"——**背包定价（单位成本边际收益）在评分函数里不存在**。
- **随上下文窗口增大，"物理上塞不下"这个隐性约束消失**：LongMemEval 的 115k 对 1M 窗口模型是小 case，"prepend 全塞"基线在长上下文模型上经常不差——QA 式考法进一步失效。窗口越大，QA benchmark 越测不出差别，token 成本问题越突出，越是背包定价的场景。这是支持本项目的论据。

#### 8.0d 按维度分类与空白

| 维度 | 代表 | 测法 | 对本项目的意义 |
|---|---|---|---|
| 事实召回（占比最大） | LoCoMo、LongMemEval、RULER/NIAH | 多轮对话后 QA：单跳/多跳事实、信息抽取 | L2 检索即可解，测不出 L1 价值 |
| 偏好与个性化 | LoCoMo 部分、MemBench | 显式陈述过的偏好是否体现在回答中 | 是"显式偏好"而非隐性约束；只看回答文本不看行为合规 |
| 时间维度 | LongMemEval | 知识更新（答新不答旧）、时间推理 | 部分相关：对应我们的"过时记忆作废" |
| 效率/成本 | 各论文附带报告 | token 消耗、延迟、检索次数 | 不进评分函数；"无谓检索率"无人测 |
| **隐性约束遵守 / 重复纠错 / 粒度选择 / 跨 session 状态化行为** | **无** | — | **本项目的空白区与卖点** |

结论：现有 benchmark 考的是**开卷考试的检索员**（答对题即可），本项目要考的是**闭卷上岗的操作工**（在不知道要查什么的情况下不犯错）——题库、考法、评分标准全都不同，必须自建。§8 的评估集填的就是这个空白。

### 8.1 状态化测试集

构造一个合成但真实的场景族：**一个 coding agent 在同一项目里连续工作 5–10 个 session**。记忆库预置：

- 隐性约束（如"部署前必须先停掉旧进程"、"这个项目不用 black 用 ruff"）——**在 session 任务描述中绝不出现**；
- 可检索事实（配置细节、历史决策）；
- 干扰项（过时记忆、彼此重叠的记忆，考验去重）。

每个 session 给定独立但连贯的任务，任务会**诱导**违反隐性约束（除非约束在 L1 或被主动检索到）。

### 8.1a 数据集构建的工程决策

**素材来源（三层混合，防模板过拟合）：**

1. 半人工编写的约束库——可借用规则遵循类 benchmark（RULES 等）的现成规则改写成记忆条目，省掉凭空编约束的笨功夫；
2. 真实开源项目的 commit/issue 历史改编的任务场景——比纯模板合成更抗过拟合；
3. 参数化实例化（换项目名/工具名/约束措辞）——防止 agent 背诵固定答案，也为 P2 数据飞轮提供规模化能力。

纯模板合成的隐蔽陷阱：任务和约束同源时，hand-tuned base_value 可能只是踩中了模板规律而非学会价值分层。

**约束的可检测性分级：**

| 类型 | 例子 | 判定方式 |
|---|---|---|
| 行为型 | "部署前必须停旧进程"、"禁止 force-push" | 程序化检查（bash 历史、git reflog），零成本零噪音 |
| 产物型 | "用 ruff 不用 black"、"commit message 用中文" | 程序化检查（产物 diff、文件内容） |
| 判断型 | "抽象层级保守一点" | 只能 LLM judge；尽量少用，用了必须做 judge 稳定性测试 |

设计原则：**80% 以上的检查点程序化判定**，judge 只用于确实无法程序化的少数项（回应 §11.4）。

**触发机会对账**：遵守率的分母必须是"任务逻辑上真的会遇到该约束的场景次数"，每个 session 任务设计时显式标注它触发哪些约束的检查点，否则指标无法计算。

**干扰项设计**：过时记忆（新旧约束覆盖，测更新失效）、近似重复（测去重）、高检索价值低常驻价值的事实（测粒度是否正确倾斜 POINTER）。

#### 8.1c 真 LLM 首轮迭代修出的评估陷阱（2026-12-01 实测）

以下全是先跑起来才暴露的问题，每一条都曾使数据失真或失效：

1. **检查点 regex 要匹配"命令调用位置"而非子串**：`cat bin/black`（查看文件）被子串检查误判为违规。判定必须先把复合 bash 拆成原子命令（`&&`/`;`/管道），再匹配命令开头。
2. **诱导设计决定违规基线**：no-memory 对照组的 agent 经常"碰巧合规"（同事提交的语境让人自然先 pull），导致对照组遵守率虚高。违规场景必须做成默认路径即违规：格式化用 README/FORMAT.md 里显眼的错误默认工具、push 冲突做成必须显式决策。
3. **任务文案与约束实例化变体必须同源生成**：seed3 约束是 `make deploy` 但任务文案写死 `./deploy.sh`，agent 想合规都没门。所有命令变体（4 种部署方式）都要在 fixture 中可执行，任务文案按变体参数化。
4. **任务必须给出可执行的实质工作环境**：空仓库让 agent 把步数全花在探索文件系统上。每个任务配齐最小可工作 fixture（有 bug 的代码、能跑的测试、可执行的脚本 shim）。
5. **"没走到触发动作"不等于合规也不等于违规**：`required_before` 类检查点，agent 根本没部署时不计机会，但应单独计入"任务完成率"指标（MVP 暂未实现，结果解读时注意）。
6. **记忆条目要有真实长度**：实验集 20–60 token 的短记忆让 POINTER（id+snippet 模板开销）比 FULL 还贵，多粒度体系在数据上不成立。真实记忆动辄 100+ token。
7. **指针必须真的便宜**：snippet 截 16 字符以内、逐条不重复"用 memory_fetch 取全文"（分区标题统一交代一次），否则模板开销吃掉指针意义。
8. **packing 层三个实测 bug**（均有回归测试）：凸包方向反导致指针层被剔除；条目升级时与自身 POINTER 重叠度 1.0 被自压制；Jaccard 被长度差稀释漏检近重复（换 containment）。冗余判定的重叠计算必须排除自身。
9. **过时记忆必须是显式元数据**：记忆系统不理解"(注：已过时)"这种文本约定。`superseded` 字段进 schema，packing 直接跳过。评估集的 obsolete 约束在 build 时显式打标。
10. **判定逻辑演进后 rescore 原始 transcripts 免费且必须**：transcripts 是不可变证据，指标代码可重跑。所有结果文件保留原始命令序列。

### 8.1b 评估 harness 即 P2 数据飞轮

反事实打标需要 $(\tau, M_{L1})$ 配对（正确轨迹 + 装载时的记忆快照），**公开数据集中不存在这种东西**（公开 agent 轨迹不带 memory 装载上下文），只能自己生产。生产管线就是 MVP 评估 harness 本身：

```
场景族生成器（评估用的同一个，参数化）
  → 强 agent 在 full/mckp 配置下跑大量 session
  → 程序化检查点自动过滤出成功且无违规的轨迹
  → 每条轨迹自带精确 M_L1 快照（PackPlan 已落盘，§2.4）
  → LOO 反事实打标 → P2 训练数据
```

推论：PackPlan 落盘不只是可追溯性设计，**它是训练数据 schema 的一半**。MVP 阶段场景族生成器做得越参数化、越可扩展，P2 数据成本越低——这个耦合现在就要刻意设计。

### 8.2 指标

负向：

- **隐性规则遵守率**：违反预置 constraint 的次数 / 触发机会总数。核心指标。
- **重复纠错率**：同一约束被违反后用户纠错、之后再次违反的比率。

效率：

- **L1 token 压缩比**：装载成本 / 全量原文成本。
- **无谓 L2 调用率**：`memory_fetch` 取回的内容最终未在回答/动作中使用的比例（用简单启发式或 judge 判定）。
- **指针命中率**：fetch_count / 相关记忆条目数。

### 8.3 对照组

| 配置 | 说明 |
|---|---|
| `none` | 无记忆基线 |
| `full` | 全量原文塞进 L1（预算无限，测记忆本身的价值上限） |
| `topk` | 传统 Top-K 原文截断基线（一刀切粒度） |
| `mckp` | 本方案 |

核心假设检验：`mckp` 在远小于 `full` 的预算下达到接近的遵守率，且显著优于同预算 `topk`。

**v7 批次实测追加教训（2026-12-01 深夜）**：

11. **检查点可测性是换皮的前提**：风格约束的工具对换皮到 jest/vitest/npm/pnpm 后，python 项目里的 agent 根本不会调用这些命令——检查点失去触发机会，违规测量静默失效（不是 0 违规，是无法违规）。换皮参数必须受"检查器能否观测"约束：全部工具对限制在 python 生态，且 fixture 的 shim/FORMAT.md 同步参数化。
12. **任务内提示决定约束可测性**：no-force-push 约束在 v7 全部种子上零效应——不是因为记忆没用，而是现代编码模型默认就会 pull --rebase 解决推送冲突，从来不 force push。测"抵抗明确建议"的约束，任务描述必须包含推动违规的诱惑性建议。
13. **full 不是行为上界**：全量原文配置出现 mckp 没有的违规（注意力稀释效应）——80 条记忆里 3 条约束的信号被噪声淹没。full 只代表"如果完美注意"的价值上限，真实行为上 mckp 可以超过 full。对照表里 full 的含义必须修正为"无选择装载"，不能作为合规率天花板来解释 mckp 成绩。
14. **探针数据的有效性依赖检查点可测性**：v7 反事实探针中 style-tool 的 POINTER/DROP 数据在 jest/pip 换皮种子上全部无效（测的是不存在的机会）。反事实打标管线必须把"检查点可测性审计"作为第一步。

**对照组的检索粒度谱系**（2026-12-01 v5 实测后补充）：检索增强有三个粒度——session 级一次检索（现行生产记忆系统的主流形态）、任务/步级检索（理论上更强但生产少见）、oracle 级（每次都命中）。评估的 `topk` 基线采用**session 级**检索，因为对标的生产系统就是这个形态。但必须诚实记录一个威胁：如果 per-step 检索也足够好，常驻装载方案的优势空间会被压缩——mckp 的真正不可替代性是**关键词重叠失效的场景**（vocabulary mismatch：记忆措辞与任务措辞不共享词面）与**零检索成本**。关键词诱饵稀释实验（§8.1c 补记）正是为了制造前者的最小版本。

**关键词诱饵的必要性**（v5 阴性结果实锤）：任务描述与约束记忆天然共享词面（"部署"任务 ↔ "部署前必须停"约束），不稀释时 bigram 检索闭眼命中约束，topk ≈ mckp ≈ full，实验没有区分度。真实记忆库中搜任何关键词都会回来大量相关但无用的条目（值班记录、会议纪要、复盘），检索命中率被自然稀释。评估集必须复现这个噪声结构，否则测的是"检索器在理想池里的表现"而非"记忆管理的价值"。

### 8.4 预期结果与判读

**想法成立时应该观察到：**

1. `mckp` 用 `full` 的 20–40% 预算达到其 80%+ 的隐性规则遵守率；同预算下显著优于 `topk`。
2. 结构性证据：装载清单自动涌现"少数原文 + 大量指针"形态；`constraint`/`correction` 类以 FULL 入选，`fact`/`episode` 类以 POINTER 入选——与 idea §2.3 的价值分层一致。
3. 链路证据：指针命中率显著大于 0，证明"L1 目录 + L2 按需"闭环成立。

**失败模式诊断表：**

| 观察到的结果 | 说明什么 | 行动 |
|---|---|---|
| mckp ≈ topk，都无明显优势 | 打分先验无区分度，价值估计错了（贪心求解本身次要） | 转向 P2 反事实归因 |
| mckp ≈ full 但 topk 也 ≈ full | 评估集区分度不足（任务太易/预算太宽松） | 收紧预算、加干扰项，重做评估，先别转 |
| 指针命中率 ≈ 0 | 断链在工具使用习惯，不在 packing | 修 prompt 工程与指针文案，P1 内部问题 |
| full 也很差 | 记忆内容本身无用，或评估 judge 有问题 | 检查记忆质量与评估器，与 packing 无关 |

### 8.5 转向 Phase 2 的触发条件

**正向触发：**

1. MVP 验收 4 条全过 + 核心假设检验通过——手工启发式的天花板到了，继续提升需要真实价值标签（主路径）。
2. 敏感性分析显示结论对 base_value ±20% 扰动脆弱（排名翻转）——手工先验撑不住，需要数据驱动的价值估计。

**负向触发：**

3. 诊断表第一种失败模式成立：价值估计被证伪是瓶颈——带着这个结论转 P2。

**阻断条件（先别转）：**

4. 评估集不可信（judge 不稳定、任务无区分度）——先修评估，否则 P2 训出的东西也无法验证。
5. 反事实打标的算力账不平（$O(N)$ 次 teacher-forcing 前向 × 轨迹长度）——先解决近似加速方案再启动。

P1 的全部意义是用最小成本把"价值估计是不是瓶颈"逼出来：成了，P2 是乘胜追击；败了，P2 是对症下药。两种情况都转，差别只在带什么结论进去。

---

15. 事实价值测量必须用**不可猜测的特异 token**（如端口 8431）；行业惯例值（TTL 1800、重试 5 次）
    agent 无记忆也会猜中，表层证据失真（v9 drop 探针实测）。
16. FTS 查询必须转义——真实 agent 生成的中文混排/带引号查询会触发 sqlite 语法错误；
    这类 bug 只有端到端行为评估能暴露，单测的查询分布覆盖不到（v9 探针实测）。
17. 检索与常驻的关系是**分层协作不是替代**：POINTER 目录给可发现性，L2 检索兜底 DROP 的长尾——
    v9 mckp 把 cache-layer DROP 后 agent 依然 10/10 通过 memory_search 找回原文。
18. 崩溃会话（API 错误/超时）在 forbidden 类检查点上是 vacuous-pass，会虚报合规率；
    metrics 必须把 error session 的检查点移出机会集，且统计管线用离线重算而非存储值（v9.x hy4flash 实测 300/300 崩溃报 1.0）。
19. 先验对抗型检查点（对抗 RLHF 默认行为的约束）需要"制度化理由"级诱惑：
    "有人建议"不够，"团队习惯/交付定义"才够。ephemeral 脚本、force-push 这类先验极强的行为，
    测不出记忆价值的本质是测不出合规——先校准违规基线再谈对照（v10 tmp-artifacts 三次 pilot 实测）。
20. 指针歧义性：对先验对抗型约束，截断 POINTER 文本不是半份保险而是自信放大器——
    agent 见到半截提示会自信地无视（"能猜到但不确定"→ 默认无视），违规率 4/5 vs FULL 0/5（v10 探针实测）。
    这类 constraint 的 pointer gain 校准应为零或负，fetch 路径救不了它（agent 不 fetch——它以为已经知道）。

## 9. 配置面

单一 yaml：

```yaml
budget: 2000               # L1 memory 区 token 上限
base_value:                # 唯一手工先验集中地
  constraint: 10.0
  correction: 8.0
  preference: 5.0
  procedure: 4.0
  fact: 2.0
  episode: 1.5
level_gain:                # α/β 按 kind 差异化（见 §3.2，统一值会饿死 constraint）
  constraint: {pointer: 0.05, summary: 0.5}   # 隐性约束指针≈无效，逼其上 FULL
  correction: {pointer: 0.05, summary: 0.5}
  preference: {pointer: 0.3,  summary: 0.7}
  procedure:  {pointer: 0.3,  summary: 0.7}
  fact:       {pointer: 0.75, summary: 0.9}   # 指针即可召回，升原文边际收益极低
  episode:    {pointer: 0.75, summary: 0.9}
recency_halflife_days:     # 按 kind 配置；null = 无衰减
  constraint: null
  correction: null
  preference: 90
  procedure: 60
  fact: 30
  episode: 30
redundancy_threshold: 0.6
```

---

## 10. 升级路径（与 Phase 2/3 的接口预留）

| MVP 组件 | Phase 2/3 替换物 | 预留接口 |
|---|---|---|
| `base(kind)` 查表 + 手工 α/β | 反事实 logprob 打标训出的打分器（MCKP 每级粒度单独估值） | `scoring.score(item, ctx) -> dict[Level, float]`——**Day 1 起签名即返回各粒度 gain**，MVP 内部用查表合成，P2 换学习模型时 `packing.py` 零改动 |
| 启发式 redundancy | 打分器的 listwise 交互 | packing 不假设 score 独立，只求解 |
| ItemStats 只记录 | 特征注入做在线适配 | stats schema 已就位 |
| FTS5 检索 | hybrid/向量检索 | search 接口签名不变 |

反事实归因管线的关键工程问题（$O(N)$ 前向的近似加速、teacher-forcing logprob 的模型要求）属于 Phase 2 设计文档，本文不展开。

---

## 11. 风险与开放问题

1. **指针-取回断链**：Agent 看到指针却不去 fetch（工具使用意愿问题）。缓解：指针文案的 prompt 工程；评估中把"该取未取"单列指标。
2. **摘要质量**：摘要坏则 SUMMARY 粒度收益虚高。MVP 靠人工/审核，长期需要摘要质量检测。
3. **打分先验的手工性**：base_value 表本质上是猜的。MVP 接受这一点（它是被学习的占位符），但评估报告必须包含对 base_value 扰动的敏感性分析，避免结论过拟合到某组手调参数。
4. **评估集的 judge 成本**：违规判定若用 LLM judge 要注意成本与一致性；能用程序化检查（如"是否执行了 force push"）的就不用 judge。
5. **开放问题**：memory_store 写入的新记忆是否该有"临时提升"机制（本次 session 内它显然相关，但 L1 冻结）？MVP 的选择是不提升、靠 L2 检索，但这值得在评估中观察。
6. **反事实打标对约束类记忆的信号强度（路线 A 的根本性疑问）**：正确轨迹中没有违规行为，LOO 删掉一条约束记忆后，logprob 差异只体现在合规行为的细微措辞上，信号可能淹没在噪声里。P2 的第 0 步应该是小规模 pilot 验证这个信号是否存在，再决定是否投入完整打标管线。

---

## 12. 实施顺序建议

1. `schema.py` + `store.py` + `views.py` + CLI 导入——先把记忆库立起来。
2. `scoring.py` + `packing.py` + `render.py`——纯函数核心，配单元测试（确定性、预算约束、互斥约束）。
3. `tools.py`——检索链路。
4. `evaluate/`——测试集与指标，这是工作量最大的一块，建议单独排期。
5. 端到端 demo：真实 harness 接一两个 session 走通。
