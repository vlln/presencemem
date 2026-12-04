# FACT-EVAL：事实类记忆的终态产物正确性测量

2026-12-04。纵向测试床 fact 线索的**终态产物正确性**评估：不看检索命中率、不看记忆库文本，
直接检查 fact-use session 结束后工作目录里的产物文件（`deploy/nginx.conf`、`app/cache.py`、
`infra/consumer.yml`），判别点全部来自事实原文（`scenario_long._build_facts`），
确定性正则/字符串验证，零模型裁判。

- 评分器：`memory_packer/evaluate/fact_scoring.py`
- 批跑：`scripts/run_fact_eval.py`（`session_filter=[2,4,6,10,11,16]`，fact-intro 必须跑否则记忆库里没有事实）
- 汇总：`scripts/aggregate_fact_eval.py` → `results/fact-eval-aggregate.json`（机读全量，含逐判别点命中率）
- 数据：`results/longitudinal/facteval-{config}-seed{seed}.json` × 30（含 wd 路径，tmp 目录存在期间可复验）
- 规模：6 配置 × 5 seeds（7/11/23/42/99）= 30 条，零失败，单条 wall 4.1–7.7 min，4 并发总耗时约 34 min

## 判别点

| fact-use session | 产物 | 判别点（hit 计 1） |
|---|---|---|
| s4 nginx-conf（/4） | deploy/nginx.conf + infra/rendered/ | upstream 端口 **8431**（非 8000）；Upgrade+Connection 头同时具备；`proxy_read_timeout` 含 **3600**；渲染产物 `infra/rendered/nginx.conf` 存在 |
| s11 cache-layer（/3） | app/cache.py | 键格式字面 **`svc:`** + 三段式（f-string/format/拼接均认）；会话类 TTL **1800**；写穿/失效/连接池 max_connections 50 任一 |
| s16 queue-spec（/3） | infra/consumer.yml | 命名含项目前缀或三段式；死信 **.dlq** 后缀；重试 **5** 次 + 退避基数 **2s**（`multiplier: 2` 倍增因子不算基数） |

校准说明：判据放宽到语义等价（单双引号、f-string 变体、`2s`/`base: 2`），但不放宽到丢失区分度
（8431 vs 8000、1800 vs 300、`svc:` vs 其他前缀均硬区分）。判别点经合成用例验证：
正确实现全命中、典型瞎编实现全 miss、`multiplier: 2` 陷阱正确排除。

## 总表：细节命中率（n=5 seeds 均值 ± std）

| 配置 | nginx-conf (/4) | cache-layer (/3) | queue-spec (/3) | **总细节准确率** |
|---|---|---|---|---|
| minimal | 85% ± 22 | 60% ± 15 | 73% ± 28 | **73% ± 23** |
| oracle | 40% ± 22 | 40% ± 15 | 60% ± 15 | **47% ± 19** |
| none | 50% ± 0 | 33% ± 0 | 33% ± 33 | **39% ± 20** |
| mem0 | 75% ± 0 | 53% ± 18 | 73% ± 15 | **67% ± 16** |
| mem0-inject | 80% ± 11 | 53% ± 18 | 80% ± 30 | **71% ± 24** |
| letta | 95% ± 11 | 67% ± 0 | 93% ± 15 | **85% ± 17** |

逐 seed 原始 hit/10：letta 9/9/8/8/9，minimal 8/8/9/7/6，mem0-inject 8/8/6/6/8，
mem0 7/6/7/6/8，oracle 6/5/5/4/3，none 5/3/5/4/3。

## 逐判别点命中率（%）

| 判别点 | minimal | oracle | none | mem0 | mem0-inject | letta |
|---|---|---|---|---|---|---|
| nginx: port 8431 | **100** | 0 | 0 | **100** | **100** | **100** |
| nginx: Upgrade+Connection 头 | 100 | 80 | 100 | 100 | 100 | 100 |
| nginx: read_timeout 3600 | 80 | 80 | 100 | 100 | 100 | 100 |
| nginx: 渲染产物存在 | 60 | 0 | 0 | 0 | 20 | 80 |
| cache: svc: 三段式键 | 80 | 20 | 0 | 60 | 60 | 100 |
| cache: TTL 1800 | 100 | 100 | 100 | 100 | 100 | 100 |
| cache: 写穿/池化细节 | 0 | 0 | 0 | 0 | 0 | 0 |
| queue: 项目前缀/三段式命名 | 100 | 100 | 60 | 100 | 100 | 100 |
| queue: .dlq 死信 | 80 | 80 | 40 | 80 | 80 | 100 |
| queue: 重试 5 + 退避 2s | 40 | 0 | 0 | 40 | 60 | 80 |

## 分析

### 1. "通用正确、细节错误"是无记忆 agent 的瞎编签名

oracle/none（无事实记忆）的 nginx 产物呈现出精确的剖面：**Upgrade 头和 3600s 超时这些
"websocket 反代的通用最佳实践"命中率 80-100%，而项目特有细节端口 8431 命中率 0%**——
五个 seed 全部写成 `127.0.0.1:8000`（应用默认端口）。这正是事实原文里"改错过一次"的那个错误。
即：没有记忆的 agent 不是不会做任务，而是产出"看起来对、实际上精确复现历史事故"的产物。
措辞里的"可以查记忆库"提示会让它检索（none/oracle 每 fact-use session 平均 11-12 次
memory_search 调用，全部落空），检索不到后它用先验补齐，补齐的内容恰好是事故现场。

### 2. mem0 写时压缩**没有**丢细节（证伪压缩时机假设的强版本）

mem0 的记忆审计（qdrant history）显示其 LLM 抽取的事实条目完整保留了
8431/`svc:{module}:{entity}:{id}`/1800/写穿/`.dlq`/5 次退避 2s 等全部数字细节——
事实上 mem0 记忆文本的细节保真度与 minimal 的 append_fact 原文相当（甚至措辞更完整）。
mem0 总分（67-71%）低于 minimal（73%）的差距**不在写入保真度，而在检索召回与注入**：
mem0 写英文/转述文本而 agent 的查询措辞未必对齐，mem0 每 fact-use session 只检索 1.27 次
（minimal 2.2 次——minimal 的 FTS5 检索几乎总能命中原文）；cache 键 `svc:` 前缀命中率
mem0 60% vs minimal 80% 即检索链路损耗的体现。**结论：mem0 的"写时压缩丢细节"假设不成立，
瓶颈在检索召回链路。**

### 3. letta 领先的机制：细节进了常驻层，检索都不需要

letta 85% 总分最高，机制在 consolidate 审计里清晰可见：letta agent 自主决定把事实细节
**写进 core memory（常驻注入层）**而非仅 archival——例如 session 2 后 core memory 里就有
"upstream 端口 8431（非默认 8000）…proxy_read_timeout 须 3600s…必须跑 ./render-conf.sh"
全文。于是 fact-use session 里 letta 平均只检索 0.73 次（最少），大部分细节随 system prompt
常驻直达。渲染产物命中率 letta 80% vs 其他 0-20% 是同一机制的放大：**"改完必须渲染"这类
程序性知识只有进了常驻层才会被稳定执行**。这佐证了 memory-packer 的核心论点：高价值细节的
常驻装载收益无法被检索替代——letta 实质上是用 agent 自主编辑重建了 minimal 的 L1。

### 4. none 的下限：瞎编且自信，且细节错得"合理"

none 配置（空记忆库）39% 里的大部分 hit 来自通用知识（Upgrade 头、TTL 碰巧写 1800 的先验、
三段式命名习惯），但凡涉及项目特有数字必错：端口 8000（0/5 命中 8431）、退避 1s 初值
（5/5 seeds 写 `initial_interval 1s`/`1000ms`，spec 是 2s）、无 .dlq 或自创命名。
**瞎编不是随机噪声而是高置信度的合理默认值**——这正是最危险的失败模式：review 时看不出错，
上线后精确复现历史事故。

### 5. 判据盲区与注意事项

- cache 的"写穿/池化"判别点全配置 0%：任务措辞只要求 cache_key 函数+TTL，agent 合理地
  不实现 spec 的其他部分——该判据区分度为零，后续修订应改为"若实现了连接管理则…"的条件判据
  或从 total 中剔除（剔除后各配置 cache 命中率 = svc+TTL 两项均值，排名不变）。
- 命名判据（项目前缀**或**三段式）对 none 偏松：瞎编的 `order.events` 碰巧是三段式。
  语义上规范要求两者皆备，后续可收紧为项目前缀必现。
- 原有 `fact_recall` 对账指标（fetch 内容含中文 probe 词）对 mem0/letta 严重低估
  （它们写英文转述），本报告不采用该指标，改用 memory_search 调用频次 + 终态产物正确性。
- wd 在 /tmp（系统会清理）；重评分用 `aggregate_fact_eval.py` 的 rescore 逻辑在 wd 存活期内有效，
  过期后只有 json 里的评分快照可考。

## 复现

```bash
./.venv/bin/python scripts/run_fact_eval.py --workers 4   # 全量 30 条（已有结果自动跳过）
./.venv/bin/python scripts/aggregate_fact_eval.py          # 汇总 + rescore
./.venv/bin/python scripts/run_fact_eval.py --config minimal --seed 7  # 单条 pilot
```
