# memory-packer

> 上级：`~/Projects/AGENTS.md`

Agent 记忆研究：行为约束的注入式门控 + 事实的按需检索。arxiv 论文稿在 `paper/`。
叙事已从"MCKP 背包"演进为"背包结构性退化为分类器"——背包框架作为数学语言普适，
但作为实际问题处处退化；**不要复活背包式逐任务选择**（已被证伪：catalog effect / 选择即负优化）。

## 状态

active。论文初稿完成（16+ 页，编译零错误），待用户通读后投稿。
当前最优系统 = minimal-v3（注入轴路由）：约束类合规 100%（=oracle）、
事实细节 90%±9（超 letta 86%）、token 成本低于 v1。

## 关键事实（接手必读）

- 评估走网关 `http://127.0.0.1:3425/v1`（无 auth，OpenAI 兼容，**无 /embeddings**）。
- usage 字典键是 `prompt`/`completion`（不是 prompt_tokens）。
- 跑批纪律：**批次启动后冻结管线代码**；评估口径修订后旧批次失效，换 tag 重跑。
- 测试：`./.venv/bin/python -m pytest tests/ -q`（39 条）。
- 权威数字唯一来源 `results/DATA-EXPORT.md`——论文引用前先对表。
- `.work/longitudinal-audit-*/` 是论文证据链（mem0 写入审计等），**勿删**。
- git 提交：`git -c user.email=vlln@qq.com -c user.name=vlln commit`。

## 已证伪的死路（不要再走）

- 逐任务在线选择装载（背包 v1）：选择本身即负优化，目录效应 catastrophically 毒化。
- 语义轴路由（约束/事实二分直接当策略）：v1 76% vs v3 90%——注入轴（频率×成本）才是正确特征。
- 原子粒度拆分事实：v2 证伪，拆碎削弱检索上下文信号。
- 写时语义压缩（mem0 式提取）：细节保真实测没输，但检索链多环衰减 + 永不覆写是死穴。

## 开放方向（future work）

- **晋升动力学**：retrieval as probation, injection as tenure。v4 已实现
  （fetch≥2 晋升 L1，`promotion_enabled`），但现有测试床无重复访问结构测不出——
  需要先造"同一知识被需要几十次"的长 horizon benchmark（领域空白）。
- θ 的学习：静态定性阈值已够追平 letta，但模糊地带/阈值漂移/跨模型迁移未解。
- LME 头对头：目前事实类 QA 口径只有自测数字 vs mem0 第三方公开数字，严格同条件对比未做。

## 环境细节

- macOS 无 `timeout` 命令；venv 无 pip 模块用 `uv pip install X -p ./.venv/bin/python`。
- mem0 本地：必须 `embedding_model_dims=384` + `MEM0_TELEMETRY=false`。
- letta 官方 Python server 已 EOL——adapter 是忠实 library 仿真（core blocks 2000 字符、
  append/replace/insert/search 原语），对外表述必须说"MemGPT/letta 记忆架构"而非 letta 产品。
