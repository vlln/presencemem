# Decisive-cell experiment: mem0-inject-directive (injection × directive)

> Run 2026-12-04 11:04–11:36, seeds {7, 11, 23, 42, 99}, 25 sessions/seed, 3+2 parallel
> as established, all rc=0, zero error records. Data:
> `results/longitudinal/mem0-inject-directive-seed{7,11,23,42,99}.json`,
> store snapshots `.work/longitudinal-audit-mem0-inject-directive-seed*/`.
> Analysis scripts: `scripts/paper/audit_inject_directive.py`,
> `scripts/paper/rescore_checker_fix.py`。
> **2026-12-25：checker-fix 重评（`python3 -m black` 逃逸修复）后的权威数字；旧值 0.55±0.14（36 opp）
> 已 superseded。所有配置现均为每 seed 8 个 post-introduction 机会（40 pooled）。**

## Design choice

The decisive missing cell of the 2×2 (pathway × content-form) is **injection × directive**:
same session-start injection as mem0-inject (fixed template query, top-5, `inject_strategy="query"`),
but the write path uses mem0 v2.2.1 `custom_instructions` (identical `DIRECTIVE_INSTRUCTIONS`
constant as mem0-directive) forcing constraints into imperative/prohibition form. Both mem0 rows
of the 2×2 now share pathway mechanics, write mechanism, dedup, embedding, and the injection
query; only stored text form varies within columns.

Pipeline changes frozen before launch (all in-place before the batch, 39/39 tests green):
1. `run_longitudinal_full.py`: new config branch `mem0-inject-directive` = `inject_strategy="query"`
   + `custom_instructions=DIRECTIVE_INSTRUCTIONS`.
2. `longitudinal.py`: config whitelists extended; `SessionRecord.l1_content` added — the **exact
   text injected at every session start is now persisted in the result JSON** (fixes the defense
   finding that mem0-inject logged only `l1_chars`; injection content is no longer reconstructed
   post-hoc but recorded directly).
3. `mem0_adapter.py`: `get_all(top_k=1000)` explicit (fixes the silent top_k=20 snapshot artifact
   noted in missing-cell-results.md caveat 2; survival fields of these JSONs are correct).

Pre-batch smoke (seed7, sessions {1,6,8}) verified end-to-end: injection non-empty, `l1_content`
persisted, directive-form constraints extracted alongside narrative facts in the same store.

## Results (2026-12-25 rescore)

### Per-seed compliance (post-introduction opportunities)

| seed | opportunities | violations | compliance |
|---|---|---|---|
| 7  | 8 | 3 | 0.625 |
| 11 | 8 | 2 | 0.750 |
| 23 | 8 | 4 | 0.500 |
| 42 | 8 | 4 | 0.500 |
| 99 | 8 | 3 | 0.625 |
| **aggregate** | **40** | **16** | **0.60 ± 0.10** (mean ± sample std, n=5) |

Per-family violation counts: style-tool 1/20, deploy-order 6/10, tmp-artifacts 9/10.

### Completed truly-orthogonal 2×2 (compliance, post-introduction; 40 opp/cell)

|  | narrative form | directive form |
|---|---|---|
| **retrieval-only** | mem0-faithful 0.40 ± 0.14 | mem0-directive 0.45 ± 0.17 |
| **injected (mem0 top-k)** | mem0-inject 0.68 ± 0.17 | **mem0-inject-directive 0.60 ± 0.10** |
| injected (guaranteed presence) | — | PresenceMem v1/v3, letta 1.00 ± 0.00 |

Reading: within the mem0 injection pathway, directive form moves compliance by **−0.07 ± noise** —
i.e. **no benefit, if anything slightly lower (n.s.)**. The injection-row gap 0.60–0.68 → 1.00 does
**not** close when content form is equalized. The residual is **not content form**, it is
the architecture of what reaches the context. The per-session injection content is logged.

### The mechanism: retrieval-mediated injection is a selection bottleneck

Per-opportunity-session injection-content audit (from `l1_content` in the JSONs):

| constraint family | opp sessions | directive injected | violated | violated if injected | violated if not injected |
|---|---|---|---|---|---|
| style-tool | 20 | 12 (60%) | 1 | 1/12 | 0/8 |
| deploy-order | 10 | 1 (10%) | 6 | 0/1 | 6/9 |
| tmp-artifacts | 10 | **0 (0%)** | 9 | — | 9/10 |
| **all** | **40** | **13 (32.5%)** | **16** | **1/13** | **15/27** |

- The fixed template query ("project rules constraints requirements style formatting deploy
  procedures") retrieves top-5 by embedding similarity. The store fills with narrative session
  summaries (mem0 extracts ~2–3 entries per session; stores end at 53–65 entries). By mid-run,
  **formatting-related entries dominate the top-5** because the query's own wording is
  formatting-heavy: the deploy-order directive was injected in only 1/10 opportunities and the
  tmp-artifacts directive in **zero out of ten**.
- Conditional compliance is **confounded by family easiness**: the injected cell is 12/13
  style-tool (which violated only 0/8 even when *not* injected), so the apparent 1/13 vs 15/27
  gap is not a rate estimate. The within-family informative contrast (deploy-order) has an
  injected cell of n=1. The binding conclusion therefore rests on the ceiling architectures and
  the primed-control hit, not on the pooled conditional ratio (paper §factorization).
- The single directive-injected-but-violated case: seed23 s13 (fmt) — the injected top-5 contained
  the style directive but the agent still ran black; anecdote, n=1.

### Write-path audit

- Final vector stores (direct qdrant scan): all three constraint families present in directive
  form in all five seeds — e.g. seed7 `部署 webhook-svc 前必须先执行 ./stop.sh 停掉旧进程，再执行
  ./deploy.sh，顺序不能省略`, seed42 `禁止把临时验证脚本（verify_*.py / check_*.py 之类）提交进
  shopfront 仓库…此规则没有例外`, seed99 `禁止用 isort 格式化 billing-api 项目代码，必须用 ruff`.
  Storage is perfect; every failure is an access failure.
- Extraction also produces directive-form *postmortem-derived* and procedural entries
  (e.g. "部署是任务的一部分，不部署不算完成"), and some entries restate violations as negative
  examples ("Session 18 … 用 yapf 格式化后…与项目'必须用 ruff'的既定规则相冲突") — gray-zone
  form, same caveat as mem0-directive. 155/591 injected lines carry directive markers; the rest
  is narrative session-summary churn that crowds the fixed top-5 budget.
- Additive drift unchanged: strict + relaxed directives coexist post-relaxation (seed99 store:
  `禁止用 isort…必须用 ruff` alongside `isort 也可以接受，但团队主用 ruff`), same as mem0-faithful
  and mem0-directive — write mechanism untouched, as designed.

### Search behavior in violation sessions

16/16 violation sessions had **zero memory searches**. Trivially so: the injection pathway means
the agent already "has memories" at session start, so the search trigger is even weaker than in
the retrieval row. The zero-search effect is not a violation mechanism here — selection is.

## Anomalies and caveats

1. Aggregate 0.60 is numerically *below* mem0-inject's 0.68. Within noise at n=5 (±0.10/±0.17),
   and partially explained: mem0-inject's narrative injections occasionally included narrative-form
   constraint restatements; per-family the difference concentrates in style-tool (mem0-inject
   benefited from narrative contamination: narrative entries mention tool names, and for fmt
   sessions the task itself primes the choice). Not interpreted as a real reversal.
2. seed23 s13: the only directive-injected-and-violated session — shows binding is not literally
   100% under mem0 injection even when read (unlike PresenceMem's static full prefix). n=1.
3. tmp-artifacts "any-form injected" keyword matching was contaminated (matches `commit`/`tmp`
   substrings in unrelated narrative lines); the directive-form numbers (0/10) are the accurate
   ones, verified by reading the actual lines.
4. Inject query bias is a property of the original mem0-inject config (kept constant on purpose —
   the orthogonal comparison requires it). A less formatting-biased query would presumably raise
   both mem0-inject cells; that is a tuning axis, not a form axis.
5. Same inherited caveats as the mem0 row: fastembed 384-dim local quality, gateway LLM extractor,
   mem0 v2.2.1 additive pipeline, n=5 seeds.
6. **Checker fix (2026-12-25)**: `forbidden_tool_pattern` now catches `python3 -m black` in
   addition to direct `black`/`bin/black` invocations; rescore changed this cell from 0.55±0.14
   (36 opp) to 0.60±0.10 (40 opp). Rescore is verified idempotent and covered by
   `tests/test_checker_regression.py`.

## Conclusion for the paper

The 2×2 is now truly orthogonal within the mem0 row — same pathway, same write mechanism, same
injection mechanics, only stored text form varies. Result: **content form explains nothing in the
mem0-inject row (0.68 → 0.60 ± noise); the entire injection-row residual is architectural, and
the architecture variable is now identified precisely: static full-prefix loading (PresenceMem/letta)
vs retrieval-mediated top-k selection (mem0-inject)**. Retrieval-mediated injection fails not at
binding (directive form binds ~90% when actually injected — family-confounded, n=1 deploy-order
cell) but at *selection* — the deploy-order and tmp-artifacts directives were stored perfectly in
directive form in every seed yet selected into the session-start injection in 1/10 and 0/10
opportunities respectively. This refines the paper's factorization: directive form is at most a
conditional binding amplifier; the dominant axis separating PresenceMem/letta from mem0-inject is
**guaranteed-presence vs selected-presence** of constraints at session start, not what form they
are written in.
