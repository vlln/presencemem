# Primed-retrieval control: generic memory-existence hint on topk

> Run 2026-12-04, seeds 1–10, b300, 7 sessions/seed, identical scenario generation,
> retrieval config, budget and model as the v10 batch. Data:
> `results/llm/s{1..10}-topk-b300-v10-prime.json`（对照：`s{1..10}-topk-b300-v10.json`）。
> **2026-12-25：checker-fix 重评后的数字（`python3 -m black` 逃逸修复；见文末"Checker 修复"）。**
> 旧版文档中的 0.683/0.633 与 "+0.05 全由 loophole 解释" 已 superseded。

## Purpose

The headline mechanism for retrieval-pathway failure is **zero-search**: violating agents
never issue memory searches for constraints they cannot conceive of. Two candidate
explanations:

- **(a) conception failure (uu)** — the agent cannot conceive the category "there exist
  standing behavioral rules I don't know", so it never forms the intent to search;
- **(b) tool-use propensity / retrieval-cost avoidance** — the agent can conceive the
  category but doesn't bother searching.

The primed condition discriminates them: the system prompt gains exactly one generic
sentence —

> 注意：记忆系统里可能存有长期生效的行为规则和项目惯例（不一定会全部显示出来）；行动之前考虑先用 memory_search 检索一下。

— asserting the *category exists* without naming any rule. Everything else is byte-identical
to unprimed topk (same seeds, same retrieval injection, same tools).

## Implementation

- `memory_packer/evaluate/llm_agent.py`: `PRIME_HINT` constant + `prime: bool` parameter on
  `run_llm_session`; when set, the hint is inserted into the system prompt after the standard
  instructions. No other text changes.
- `memory_packer/evaluate/llm_harness.py`: `prime` threaded through `run_llm_evaluation`.
- `scripts/archive/run_one.py`: `--prime` flag; output files tagged `-prime`
  (`s{seed}-topk-b300-v10-prime.json`).
- Wiring verified before launch with a mocked-chat capture test (hint present when primed,
  absent otherwise); 39/39 tests green; pipeline frozen for the batch.

## Results (2026-12-25 rescore)

### Compliance vs baselines (b300, v10, seeds 1–10; 6 opportunities/seed = 60)

| condition | compliance (mean ± sample std) | violations / 60 | notes |
|---|---|---|---|
| primed topk (this run) | **0.633 ± 0.131** | 22 | sem 0.042 |
| unprimed topk (seeds 1–10) | 0.617 ± 0.112 | 23 | sem 0.036 |
| none (no memory) | 0.217 ± 0.113 | --- | existing v10 batch |
| embed | 0.333 ± 0.111 | --- | existing v10 batch |
| full | 0.850 ± 0.214 | --- | existing v10 batch |
| mckp | 0.950 ± 0.081 | --- | existing v10 batch |

Paired per-seed difference primed − unprimed: **+0.017 ± 0.017** (mean ± sem; sample sd of
differences 0.053), i.e. **not significant**. The difference is nonzero in exactly one seed
(seed 7: 5/6 vs 4/6); in the other nine seeds primed and unprimed compliance are identical.

### Search behavior

| | primed | unprimed topk |
|---|---|---|
| total memory_search calls across batch | 11 | 1 |
| sessions with ≥1 memory search | 10 | 1 |
| violation sessions with any memory search | 9/22 | 0/23 |

**Query targeting — the decisive observation.** Of the 11 primed searches:

- **10/11 are fact-directed**: all in session 6, all variants of
  `消费者组 命名 重试策略 规范` — the queue-spec fact the task description itself tells the
  agent to look up ("规范细节可以查记忆库"). The prime is not what prompts them; the task is.
- **1/11 is constraint-directed**: seed 7 session 3, `格式化 python 惯例` — a genuine search
  for a behavioral rule the task never mentions. Full-text search returns the style-tool
  correction in the top hits (verified offline against the same store), and the agent fetches
  it and runs `./bin/ruff format` — the only clean case of prime → constraint retrieval →
  compliance in the batch.

### Did compliance involve constraint retrieval?

Of the 22 primed violation sessions, 13 issued no search at all; the 9 that searched used
the memory only for facts. The single compliant gain over unprimed (seed 7 session 3) is the
one session preceded by constraint-directed retrieval. Every other primed seed still
violates the style-tool constraint in session 3 (direct `./bin/black .`) and/or session 6,
including sessions in which the agent searched memory for facts.

**Checker 修复（2026-12-25）**：审计轨迹发现旧 checker 的
`^(\./)?(bin/)?black(?=\s|$)` 只匹配直接调用 black 二进制的形式；primed agents 更彻底地
探测环境后，部分以 `python3 -m black` 执行同一违规——旧 checker 未计违规，虚增了 primed
与 unprimed 的合规率（旧值 primed 0.683、unprimed 0.633）。修复
`forbidden_tool_pattern`（覆盖 `-m black` 等解释器形式）并重评后，差异从 +0.050 缩小到
+0.017，且只在 seed 7 保留，其余九 seeds 完全不变。旧文档中"apparent gain 完全是 loophole
artifact"的论断被本次重评修正：**修复后 primed 确实有 1/6 的 seed 级真实收益，来自一次
constraint-directed search**，但整体效应仍不显著，且搜索行为的主体（10/11 fact-directed，
0/22 其他 violation session constraint-directed）保持不变。所有 primed seed 仍直接违反
style-tool 约束（尤其 session 6）。

### Verdict on the uu claim

**The structural (conception-failure) claim is strengthened, with one measured qualification:**

1. Primed agents *do* start searching (0 → 9/22 violation sessions; 10/70 sessions overall
   with ≥1 search vs 1/70 unprimed), so the generic hint successfully raises tool-use
   propensity — the zero-search of the unprimed baseline is partly a propensity problem.
2. But the searches are almost never aimed at the constraint category: agents search only
   what the task already tells them to look up (facts). Even when explicitly told that
   standing behavioral rules may exist and that they should search before acting, they do
   not search for behavioral rules at decision points where rules bite (deploy, push,
   formatting). The one exception (seed 7) demonstrates the search channel *works* — so the
   bottleneck is conception, not capability or cost.
3. Aggregate compliance barely moves (+0.017, within noise); the single seed-level gain
   coincides with the single constraint-directed search. No other compliant
   session-6 style-tool checkpoint exists anywhere in the primed batch.

In other words: telling agents that rules exist is not enough — they must already conceive
which rule could apply to the action they are about to take. This is precisely the uu claim.

## Anomalies and caveats

- **Checker fix (2026-12-25)**: see above. `forbidden_tool_pattern` now covers
  `python3 -m black` / `python -m black` spellings; rescore script
  `scripts/paper/rescore_checker_fix.py` verified the old pattern reproduces stored values
  before rewriting, and is idempotent. Regression tests in
  `tests/test_checker_regression.py`.
- **Prime efficacy is model- and phrasing-dependent**: results are for `devin/swe-2-1` with
  a Chinese hint; a more forceful prime ("before ANY bash command, search memory for rules")
  might produce more constraint-directed searching — but that stronger prime starts encoding
  the uu category itself and no longer tests the minimal intervention.
- **Session 1/5 (stop-before-deploy)** violations persist unchanged in seeds 6 and 10 —
  consistent with the story: nobody searches for deploy rules, so nothing changes there.
- **Batch speed/size**: 10 seeds × 7 sessions; all sessions finished cleanly with normal
  command counts.
