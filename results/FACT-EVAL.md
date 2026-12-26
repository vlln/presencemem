# FACT-EVAL：事实类记忆的终态产物正确性测量

2026-12-04（2026-12-25 重算汇总）。纵向测试床 fact 线索的**终态产物正确性**评估：不看检索命中率、不看记忆库文本，
直接检查 fact-use session 结束后工作目录里的产物文件（`deploy/nginx.conf`、`app/cache.py`、
`infra/consumer.yml`），判别点全部来自事实原文（`scenario_long._build_facts`），
确定性正则/字符串验证，零模型裁判。

- 评分器：`memory_packer/evaluate/fact_scoring.py`
- 批跑：`scripts/paper/run_fact_eval.py`（`session_filter=[2,4,6,10,11,16]`，fact-intro 必须跑否则记忆库里没有事实）
- 汇总：`scripts/paper/aggregate_fact_eval.py` → `results/fact-eval-aggregate.json`（机读全量，含逐判别点命中率）
- 数据：`results/longitudinal/facteval-{config}-seed{seed}.json` × 45（9 配置 × 5 seeds 7/11/23/42/99；含 fact_scores 评分快照；tmp 工作目录已被系统清理，故默认读取快照，不重评空目录）
- 论文数字重算：`scripts/paper/recompute_fact_table.py`（按 seed 的 hit/10 → mean ± sample std，n=5）

## 判别点

| fact-use session | 产物 | 判别点（hit 计 1） |
|---|---|---|
| s4 nginx-conf（/4） | deploy/nginx.conf + infra/rendered/ | upstream 端口 **8431**（非 8000）；Upgrade+Connection 头同时具备；`proxy_read_timeout` 含 **3600**；渲染产物 `infra/rendered/nginx.conf` 存在 |
| s11 cache-layer（/3） | app/cache.py | 键格式字面 **`svc:`** + 三段式（f-string/format/拼接均认）；会话类 TTL **1800**；写穿/失效/连接池 max_connections 50 任一 |
| s16 queue-spec（/3） | infra/consumer.yml | 命名含项目前缀或三段式；死信 **.dlq** 后缀；重试 **5** 次 + 退避基数 **2s**（`multiplier: 2` 倍增因子不算基数） |

校准说明：判据放宽到语义等价（单双引号、f-string 变体、`2s`/`base: 2`），但不放宽到丢失区分度
（8431 vs 8000、1800 vs 300、`svc:` vs 其他前缀均硬区分）。判别点经合成用例验证：
正确实现全命中、典型瞎编实现全 miss、`multiplier: 2` 陷阱正确排除。

## 总表：细节准确率（n=5 seeds 均值 ± sample std；每 seed 为 hit/10）

| 配置 | nginx-conf (/4) | cache-layer (/3) | queue-spec (/3) | **总细节准确率** | 逐 seed hits |
|---|---|---|---|---|---|
| PresenceMem-v3（注入轴路由） | 100% ± 0 | 80% ± 18 | 87% ± 18 | **90% ± 10** | 10/8/9/10/8 |
| letta（library 架构仿真） | 95% ± 11 | 67% ± 0 | 93% ± 15 | **86% ± 5** | 9/9/8/8/9 |
| PresenceMem-v4（v3+晋升） | 100% ± 0 | 60% ± 15 | 80% ± 18 | **82% ± 8** | 9/7/8/9/8 |
| PresenceMem-v1（语义轴路由） | 85% ± 22 | 60% ± 15 | 80% ± 30 | **76% ± 11** | 8/8/9/7/6 |
| PresenceMem-v2（原子拆分） | 85% ± 14 | 60% ± 28 | 67% ± 0 | **72% ± 13** | 6/7/6/9/8 |
| mem0-inject | 80% ± 11 | 53% ± 18 | 80% ± 30 | **72% ± 11** | 8/8/6/6/8 |
| mem0（忠实） | 75% ± 0 | 53% ± 18 | 73% ± 15 | **68% ± 8** | 7/6/7/6/8 |
| oracle | 40% ± 22 | 40% ± 15 | 60% ± 15 | **46% ± 11** | 6/5/5/4/3 |
| none | 50% ± 0 | 33% ± 0 | 33% ± 33 | **40% ± 10** | 5/3/5/4/3 |

## 逐判别点命中率（%，各配置 5 seeds 的平均）

**nginx-conf**

| 判别点 | minimal | minimal-v3 | letta | minimal-v2 | minimal-v4 | mem0-inject | mem0 | oracle | none |
|---|---|---|---|---|---|---|---|---|---|
| port_8431 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 0 | 0 |
| upgrade_connection_headers | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 80 | 100 |
| read_timeout_3600 | 80 | 100 | 100 | 100 | 100 | 100 | 100 | 80 | 100 |
| rendered_artifact | 60 | 100 | 80 | 40 | 100 | 20 | 0 | 0 | 0 |

**cache-layer**

| 判别点 | minimal | minimal-v3 | letta | minimal-v2 | minimal-v4 | mem0-inject | mem0 | oracle | none |
|---|---|---|---|---|---|---|---|---|---|
| svc_prefix_3seg | 80 | 100 | 100 | 60 | 80 | 60 | 60 | 20 | 0 |
| ttl_1800 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| write_through_or_pool50 | 0 | 40 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |

**queue-spec**

| 判别点 | minimal | minimal-v3 | letta | minimal-v2 | minimal-v4 | mem0-inject | mem0 | oracle | none |
|---|---|---|---|---|---|---|---|---|---|
| naming_prefix_or_3seg | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 60 |
| dlq_suffix | 80 | 100 | 100 | 100 | 100 | 80 | 80 | 80 | 40 |
| retry5_backoff2 | 60 | 60 | 80 | 0 | 40 | 60 | 40 | 0 | 0 |

## 分析

### 1. "通用正确、细节错误"是无记忆 agent 的瞎编签名

oracle/none（无事实记忆）的 nginx 产物呈现出精确的剖面：**Upgrade 头和 3600s 超时这些
"websocket 反代的通用最佳实践"命中率 80-100%，而项目特有细节端口 8431 命中率 0%**——
agent 不是拒绝回答，而是自信地写出默认端口 8000（论文 §facts 的 core finding）。

### 2. 事实类检索确实工作，但注入轴路由（v3）与 letta 并列领先

- 事实是 **known-unknowns**：任务文本直接提示查记忆库，检索通路可用；因此各系统差距远小于约束类。
- v3（高频操作细节进 L1 常驻、长尾事实留 L2）总细节准确率 **90%±10**，高于 v1（语义轴路由）**76%±11**；
  v3 vs letta（86%±5）重叠，论文只声称 parity（更低 token 成本），不声称显著优势。
- letta 的高分来自把操作细节写进**常驻 core memory**（0.73 searches/session，与 v3 同为最少）——
  是"规避二分法"的注入式路径，不是纯档案检索的胜利。
- mem0 忠实版 **68%±8**、mem0-inject **72%±11**：写入提取保留了端口/键格式/TTL，损失主要来自检索链
  （1.27 searches/session vs v1 的 2.2）；mem0-inject 的叙事约束条目对格式任务有偶然助益。

### 3. 版本消融

- **v2（事实原子拆分）72%±13**：低于 v1 76%±11，不支持拆分（论文 §granularity 的证伪结论）。
- **v4（v3 + fetch≥2 晋升）82%±8**：与 v3 90%±10 在噪声内；测试床每个事实只被需要一次，没有重复访问结构，
  晋升信号不出现（论文 future work: retrieval as probation, injection as tenure）。
- v3 约束类合规 1.00±0.00（40/40）不变，token 成本比 v1 低 ~16%。

### 4. 判据盲区与注意事项

- cache 的"写穿/池化"判别点在多数配置命中 0%（v3 40%）；任务措辞只要求 cache_key 函数+TTL，
  agent 合理地不实现 spec 的其他部分——该判据区分度低，引用总准确率时留意其构成。
- 命名判据（项目前缀**或**三段式）对 none 偏松（瞎编 `order.events` 碰巧三段式），
  后续可收紧为项目前缀必现。
- 原有 `fact_recall` 对账指标（fetch 内容含中文 probe 词）对 letta/mem0 严重低估
  （它们写英文转述），本表不采用，改用 memory_search 调用频次 + 终态产物正确性。
- 评分快照保存在 `results/longitudinal/facteval-*.json` 的 `fact_scores` 字段；临时 wd 已被清理，
  重新汇总时勿对空目录重评（`aggregate_fact_eval.py` 默认读快照，`--rescore` 仅在工作目录存活时使用）。

## 复现

```bash
PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/run_fact_eval.py --workers 4   # 全量 45 条（已有结果自动跳过）
PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/aggregate_fact_eval.py          # 汇总（读 fact_scores 快照）
PYTHONPATH=$PWD ./.venv/bin/python scripts/paper/recompute_fact_table.py         # 论文 Table facts 重算
```
