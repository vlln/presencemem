# memory-packer

> 上级：`~/Projects/AGENTS.md`

记忆管理即装箱：L1 常驻记忆按 MCKP（多选择背包）分层装载（FULL/SUMMARY/POINTER/DROP），
L2 SQLite FTS5 检索。评估证明常驻装载对 unknown-unknowns 类约束不可被检索替代。

## 状态（2026-12-01）

active。v8 证据链完整：mckp 4% 成本达 full 级合规，跨 3 个模型家族复现。
反事实飞轮首轮闭环（行为探针因果校准打分参数）。主报告 `results/REPORT-v7.md`。

## 关键事实

- 真 LLM 评估走 Magpie 网关 `http://127.0.0.1:3425/v1`（无 auth，OpenAI 兼容）；
  网关**全部模型不返回 logprobs**——logprob 反事实打标在此基础设施上不可行，用行为反事实替代。
- 跑批：`scripts/run_batch_v7.py --tag <tag> --seeds a-b`；单跑 `scripts/run_one.py`。
  每代评估修订后旧批次数据失效，必须换 tag 重跑——**批次启动后冻结管线代码**。
- 测试：`.venv/bin/python -m pytest tests/ -q`。
- embedding 模型用 fastembed `paraphrase-multilingual-MiniLM-L12-v2`（本地 onnx，已缓存）。

## 目录

| 路径 | 内容 |
|---|---|
| `memory_packer/` | 库本体（schema/store/scoring/packing/render）+ `evaluate/`（场景/双 harness/指标）|
| `scripts/` | 跑批与统计：run_one / run_batch_v7 / run_probe* / calibrate / stats / sensitivity |
| `results/` | REPORT-v6/v7 + 各代 JSON（llm/ 当前代，probes/ 探针，v6-llm/ 归档）|
| `docs/design-mvp.md` | 设计文档，§8.1c 评估陷阱清单（14 条，改动评估前必读）|

## 设计纪律

- 场景换皮参数必须受"检查点能否观测"约束（§8.1c #11）。
- 约束判定全程序化（行为型），不用 LLM judge。
- `superseded` 记忆：packing 跳过、检索基线也要过滤（生命周期语义是系统责任不是算法责任）。
