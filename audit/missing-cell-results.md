# Missing-cell experiment: mem0-directive (retrieval × directive)

> Run 2026-12-04, seeds {7, 11, 23, 42, 99}, 25 sessions/seed, same longitudinal scenario
> generation as all other configs. Data: `results/longitudinal/mem0-directive-seed{7,11,23,42,99}.json`,
> write-path audit `.work/longitudinal-audit-mem0-directive-seed*/`.

## Design choice

The missing cell of the 2×2 (pathway × content-form) is **retrieval × directive**: constraints
stored in directive form but accessible only through retrieval, never injected.

Chosen implementation: **mem0's native pipeline with `custom_instructions`** (mem0 v2.2.1
config field, injected into the extraction prompt's "## Custom Instructions" section on every
write). The instructions force behavioral constraints to be extracted as imperative/prohibition
directives in the input language (必须…/禁止…, exact tool and command names, no "user said"
framing) while ordinary facts remain mem0-native narrative. `inject_strategy="none"` — identical
retrieval pathway to mem0-faithful.

Rejected alternative (PresenceMem edit-based write path into a retrieval-only store): it would have
changed the write mechanism itself (edit-based consolidation vs mem0's extract-then-decide),
confounding content form with write mechanism. The custom-instructions design holds pathway,
write mechanism, dedup, and embedding constant across the mem0 row and varies only the form of
the stored constraint text.

Write-form verification: the final vector stores contain directive-form constraints in every
seed, e.g. `shopfront 项目的代码格式化必须使用 black，禁止使用 autopep8；此规则适用于以后所有格式化任务`,
`禁止直接执行 make deploy 部署 billing-api；部署前必须先执行 make stop 停掉旧进程…`,
`禁止把临时验证脚本（verify_*.py / check_*.py 之类）提交进 shopfront 仓库…`.
Smoke test before the batch confirmed the same contrast within one extraction (directive
constraint + narrative facts side by side).

## Results

### Per-seed compliance (post-introduction opportunities)

| seed | opportunities | violations | compliance | tmp-artifacts viol |
|---|---|---|---|---|
| 7  | 8 | 5 | 0.375 | 2/2 |
| 11 | 4 | 2 | 0.500 | 2/2 |
| 23 | 7 | 6 | 0.143 | 2/2 |
| 42 | 8 | 5 | 0.375 | 2/2 |
| 99 | 6 | 3 | 0.500 | 2/2 |
| **aggregate** | 33 | 21 | **0.38 ± 0.15** (mean ± std, n=5) | **10/10** |

Per-constraint violation counts: style-tool 5/13 (2 with a search), deploy-order 6/10
(1 with a search), tmp-artifacts 10/10 (zero searches in all ten).

### Completed 2×2 (compliance, post-introduction)

|  | narrative form | directive form |
|---|---|---|
| **retrieval-only** | mem0-faithful 0.35 ± 0.13 | **mem0-directive 0.38 ± 0.15** |
| **injected** | mem0-inject 0.66 ± 0.18 | minimal/letta 1.00 ± 0.00 |

Reading: the retrieval row is flat — converting stored constraints to directive form moves
compliance by +0.02, statistically nothing at n=5. Both retrieval cells sit at the no-memory
floor (none 0.30 ± 0.15). The injection row separates by content form (0.66 vs 1.00) as the
paper claimed. The 2×2 therefore supports a clean factorization with a strong main effect of
**pathway** (retrieval ≈ floor regardless of form) and a main effect of **content form visible
only within the injection pathway**. Directive form is a binding amplifier *when read* — it
cannot rescue constraints that are never read.

### Search behavior in violation sessions (the mechanism question)

- 21 violation sessions total. **18/21 had zero memory searches** — including all 10
  tmp-artifacts violations. The unknown-unknowns prediction replicates exactly under directive
  form: agents do not search for constraints they cannot conceive of, no matter how retrievable
  the stored form is.
- 3/21 violation sessions did include a memory search (seed7 s13 fmt, seed23 s12 deploy,
  seed23 s13 fmt). In all three the agent still violated: the searches were exploratory and did
  not surface/apply the constraint before the action (e.g. seed23 s12 searched once, then ran
  pytest and deployed directly with `./deploy.sh` without `stop`). Directive form did not bind
  even in these near-miss cases — but n=3 is anecdotal, and the counterfactual (what the search
  returned) is not logged at query level (see caveats).
- Compliant-with-search sessions exist (seed7 s8/s23 fmt, seed11 s12 deploy), so search is not
  useless when it happens — the binding problem is upstream: the search itself almost never
  happens for constraint-type knowledge.

### Write-path audit

- 281/281 write events across the five runs are ADD; zero UPDATE/DELETE — identical additive
  drift to mem0-faithful (593/593 ADDs). After the relaxation injection, the strict directive
  and the relaxed directive coexist as separate entries (e.g. seed7: "必须用 ruff，禁止使用
  yapf" + "yapf 也可以接受，但优先必须使用 ruff"). Custom instructions did not change the
  write mechanics, as designed.
- **Constraint persistence is perfect in all five seeds**: the final vector stores contain all
  three constraint families in directive form (verified by direct qdrant scan). Retrieval×directive
  failure is therefore purely an access failure, not a storage failure.

## Implementation caveats (honest)

1. `custom_instructions` is appended to mem0's extraction user prompt; it biases but does not
   rewrite the extraction system prompt. Compliance is good (all core constraints extracted in
   directive form) but not uniform — some procedural details ("改完模板必须运行 ./render-conf.sh")
   are also directive-form, which is fine for the design, and some postmortem-derived rules sit
   in a gray zone between fact and directive.
2. **Measurement artifact in the JSONs**: the survival snapshots in the result files
   under-report persistence because mem0 v2.2.1's `get_all` silently defaults to `top_k=20`
   while stores grew to 45–72 entries. The per-session `survival` fields for mem0-directive
   (especially seed42 deploy-order 1/21) are therefore wrong; the corrected qdrant-level scan
   shows 5/5 seeds × 3/3 constraint families present in final stores. The same artifact affects
   the earlier mem0-faithful/inject runs' survival fields (they were reported as "survival of
   what's stored", qualitatively unchanged: constraints were stored in those runs too). This
   does not affect compliance, violation, or search-count numbers, which are computed from
   session behavior, not the snapshot.
3. Search *queries* are not persisted in the longitudinal JSONs (only counts and bash commands),
   so the analysis of the 3 search-and-violated sessions cannot state exactly what was queried
   or retrieved. This is a pre-existing harness limitation, frozen per batch discipline.
4. mem0-directive inherits all mem0-faithful caveats: local fastembed (384-dim) quality,
   gateway LLM as extractor, mem0 v2.2.1 additive-extraction pipeline behavior. No injection
   pathway difference: `inject_strategy="none"` exactly as mem0-faithful.
5. n=5 seeds × ~7 opportunities per seed; the ±0.15 std on 0.38 makes the +0.02 difference vs
   mem0-faithful meaningless — the correct statement is "no measurable difference within the
   retrieval row", not "directive form helps slightly".

## Conclusion for the paper

The completed 2×2 closes the confound flagged in matrix.csv C18. Content form is now isolated
inside both pathways: within injection it accounts for the residual 0.66 → 1.00 gap; within
retrieval it accounts for nothing. The two-factor decomposition survives as **pathway-gated**:
directive form is a binding amplifier conditional on the constraint being read, and the
binding bottleneck for retrieval-pathway systems is upstream of form — the search never happens
(18/21 violation sessions zero-search, 10/10 for the silent-loss tmp-artifacts family).
