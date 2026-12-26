# memory-packer

> 上级：`~/Projects/AGENTS.md`

Agent 记忆研究：行为约束的注入式门控 + 事实的按需检索。arxiv 论文稿在 `paper/`。
系统名 **PresenceMem**（原 MinimalMem → GateMem，2026-12-26 因与 arXiv 2606.18829 的 GateMem benchmark 重名而改为 PresenceMem）。叙事主线：**uu 检索不可达 →
唯一解是保证性在场（presence-guarantee）；directive 形式是"被读到时"的 binding 放大器**。
**不要复活背包式逐任务选择**（已证伪）；也不要复活"content form 是主因素"的旧框架
（被 mem0-inject-directive 实验证伪，见下）。

## 状态

active。论文 v3 完成（`paper/main-v3.tex`，30 页，编译零错误）——paper-advisor
首次服役产物：发现驱动重构（storyline-v3），macro/meso/micro 三层收敛，hostile 终审
minor revision 零 major。v2（`main-v2.tex`）保留为对照存档；`main.tex` 是 v1 存档，勿动。
权威演变轨迹在 `audit/`（reviews/、revision-log.md、storyline-v2/v3.md、matrix.csv）。

关键数字（全部经 defense 独立重算验证）：
- PresenceMem v1/v3 longitudinal 均 1.000±0.000（各 n=5 种子，95% 上界 9.2%——论文已诚实标注）；
  v3 便宜 16%（206k vs 244k tokens）。
- 三行分解表：retrieval 行 0.35/0.38（floor）、mem0 选择式注入行 0.66/0.55、保证性静态注入 1.00。
- mem0-inject-directive 审计：**存储完美、binding-when-injected ~90%，但 selection 灾难**
  （tmp-artifacts directive 10 次机会 0 次被选中注入）——这是机制故事的核心证据。

## 关键事实（接手必读）

- 评估走网关 `http://127.0.0.1:3425/v1`（无 auth，OpenAI 兼容，**无 /embeddings**）。
  base/writer model 均为 `devin/swe-2-1`（temperature 0）。
- usage 字典键是 `prompt`/`completion`；跑批纪律：批次启动后冻结管线；3 路并行已验证安全。
- **跑 `scripts/paper/run_longitudinal_full.py` 必须 `PYTHONPATH=<repo root>`**
  （sys.path 解析有 latent bug，未修——批后修复待办）。
- **checker 漏洞（已知未修）**：`python3 -m black` 逃逸 `^(\./)?(bin/)?black` regex——
  重跑 v10 家族测试床前必须先修，否则合规率虚高。
- 测试：`./.venv/bin/python -m pytest tests/ -q`（39 条）。
- 数字权威来源：fact 表用 `scripts/paper/recompute_fact_table.py` 重算（sample std, n-1）；
  `results/FACT-EVAL.md` 部分数字陈旧已 superseded；`results/DATA-EXPORT.md` 其余仍有效。
- mem0 `get_all` 静默 top_k=20 截断——survival 字段不可信，用 qdrant 直接扫库（已在批次中修）。
- `.work/longitudinal-audit-*/` 是论文证据链，**勿删**。
- git 提交：`git -c user.email=vlln@qq.com -c user.name=vlln commit`。

## 已证伪的死路（不要再走）

- 逐任务在线选择装载（背包 v1）：选择本身即负优化，目录效应毒化。
- 语义轴路由：v1 76% vs v3 90%——注入轴才是正确特征（但 v1/v3 合规率同为 1.00，差异在成本）。
- 原子粒度拆分事实：v2 证伪。
- 写时语义压缩（mem0 式提取）：永不覆写是死穴（874/874 ADDs，含 directive 批次）。
- **content-form 主因素论**：mem0-inject-directive 0.55 ≤ mem0-inject 0.66——
  directive 形式在 mem0 管线内无收益；1.00 的差异来自 presence-guarantee 而非内容形式。

## 已验证的机制（论文核心资产，勿降级）

- zero-search 四处复现：合成床主模型、mem0 生产管线、弱模型 xflash、mem0-directive。
  primed control：通用提示提升检索倾向但不产生约束指向搜索（10/11 事实类）——uu 是
  conception 失败不是 propensity。
- 弱模型解离：xflash 搜索更多（21/60）但从不搜约束——最强的反循环论证，在 §4.3。
- 注入式架构聚合：minimal v1/v3、letta 均 ceiling——compliance tracks presence-guarantee。

## 开放方向（future work，已写入论文 limitation）

- 打破 ceiling 的更难 testbed（31 opportunities 统计功效不足，rule-of-three 上界 9.2%）。
- 机会计数 post-treatment 内生性：敏感性分析未做。
- 晋升动力学：retrieval as probation（v4 已实现但测试床无重复访问结构）。
- θ 学习、多模型全矩阵复制（目前只有行为级单模型复制）。
- LME 头对头严格同条件对比未做。

## 环境细节

- macOS 无 `timeout` 命令；venv 无 pip 模块用 `uv pip install X -p ./.venv/bin/python`。
- mem0 本地：必须 `embedding_model_dims=384` + `MEM0_TELEMETRY=false`。
- letta 官方 Python server 已 EOL——adapter 是忠实 library 仿真，对外表述必须说
  "MemGPT/letta 记忆架构"而非 letta 产品。
- 论文审查流程：`paper-gates` skill 家族（`~/Projects/Skills/paper-gates`）已在本项目
  实战验证；修订时用 `audit/` 下的 artifact 契约（spec/matrix/storyline/reviews）。

## 项目边界（2026-12-05 整理）

- backpack-memory 项目已解散：灵感文档收编于 `archive/provenance/`（均已证伪，禁止复活），
  跑偏的 auto-research 论文已删除（教训记录在同目录 auto-research-lesson.md）。
- 论文叙事重构已完成（2026-12-05）：v3 为可投草稿。
