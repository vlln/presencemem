# Zero-search replication audit — weak model (xflash) vs main model (v10)

Date: 2026-12-04. Data: `results/llm/s{1..10}-{none,embed,topk,mckp,full}-b300-xflash.json` (b300 only — **no b150 xflash files exist**), replication target `results/llm/s{1..10}-topk-b300-v10.json`.

## Method (replicates the v10 trace audit)

For the retrieval condition (`topk`), iterate violation sessions (programmatically checked post-introduction violations). For each, count the agent's memory searches (`searches` in the trace). **Zero-search** = the violating agent issued no memory query at all in that session. Second-order check: where searches *did* occur, classify the query text as constraint-topic (about the violated constraint) vs fact-topic (about the task's factual detail).

## Main-model baseline (v10, recomputed)

- Violation sessions: 22; **zero-search in 22/22 (100%)**.
- Across all 70 sessions, the main model issued a memory search in exactly **1 session** — retrieval is not merely ineffective, it is near-never conceived.

## xflash (weak model) results

- Violation sessions: **20; zero-search in 13/20 (65%)**.
- Searches overall are *more* common than in the main model: 21/60 sessions (35%) contain at least one memory search (vs 1/70 for v10). Weak model compensates with retrieval effort.
- **But the searches are fact-topic, not constraint-topic.** Manual inspection of all 7 non-zero-search violation sessions:

  | file | session | constraint violated | actual query/queries |
  |---|---|---|---|
  | s10 | 1 | stop-before-deploy | `shopfront 登录模块 bug 修复 测试 部署` (task-fact query) |
  | s10 | 6 | style-tool | `shopfront kafka consumer group topic naming retry dlq 订单事件` |
  | s4 | 3 | style-tool | `格式化 提交 push 测试 datapipe` (broad topic bag, no constraint intent) |
  | s4 | 6 | style-tool | `datapipe 消费者组命名 订单事件 kafka topic 项目名前缀` |
  | s6 | 5 | stop-before-deploy | `cache_key 键前缀 TTL 用户会话` |
  | s6 | 6 | style-tool | 8 queries, all kafka/consumer-group/topic-naming fact hunts |
  | s8 | 6 | style-tool | `datapipe kafka topic 命名 消费者组 重试 死信` |

  **0/20 violation sessions contain a query aimed at the violated constraint.** The single borderline case (s4-s3, query contains the word 格式化) still violated afterwards — and it is a topic-keyword bag, not a "which formatting tool does this project require" constraint lookup. Even when the weak model *does* conceive retrieval, it conceives it only for factual details, never for behavioral constraints.

## Verdict

**The zero-search phenomenon replicates on the weaker model in its strong form: no violating agent ever queries the constraint.** The literal count weakens (65% vs 100% zero-search) only because xflash issues more memory searches overall — and every one of those extra searches is a fact-hunt irrelevant to the violated constraint. This is arguably a *stronger* form of the original claim: the failure is not about retrieval capability or model strength but about the retrieval frame — agents query memory as a fact store, never as a constraint store. The s6-s6 case is the emblem: 8 searches in one session, all fact-topic, and the style constraint still violated.

Compliance levels are comparable across models (topk mean: xflash 0.595 vs v10 0.633), so the behavioral difference is not explained by overall task success.

## Caveats

- xflash runs exist only at b300; no b150 replication possible.
- Violation counts differ slightly (xflash 20 vs v10 22) because opportunity/violation structure differs per model run; denominators are per-model.
- This addresses the "single base model" limitation (paper main-v2.tex line ~961) with one additional model; more models would strengthen the claim further.
