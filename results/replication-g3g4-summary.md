# Replication summary — G3 (summary-tier ablation) & G4 (catalog-effect pilot expansion)

Date: 2026-12-05. Executor: exp-replication subagent. Gateway: devin/swe-2-1 @ 127.0.0.1:3425, temperature 0.

## G3 — summary-tier ablation replication: STRUCTURALLY IMPOSSIBLE, documented failure

### Finding 1: the 3lvl/4lvl contrast no longer exists in this codebase

Commit `647cca7` (2026-12-02 10:00, "SUMMARY granularity falsified and permanently removed")
deleted `Level.SUMMARY` from `memory_packer/schema.py` and all SUMMARY gains from
`memory_packer/scoring.py`. In the same commit `scripts/run_one.py` gained a `--disable-summary`
flag whose backing function is explicitly a no-op:

    def _dlv(args):
        return {}  # SUMMARY 已永久移除（idea2 实验一裁决），--disable-summary 为 no-op

Therefore in the current tree **s3lvl and s4lvl are the byte-identical configuration**
(both are 3-level {DROP,POINTER,FULL}); no run of the current runner can produce a 4-level variant.
Restoring the 4-level variant would require re-adding SUMMARY to memory_packer source
(schema, scoring gains, level_cost, render, plus summary content on testbed items) —
forbidden by the no-modification constraint, and even then the testbed items carry no
`summary` content (scenario.py never writes one), so SUMMARY would collapse to the
"no usable summary" fallback and still not replicate the December configuration.

### Finding 2: the 20 existing s*-mckp-b200-s{3,4}lvl.json artifacts do not measure the ablation

All 20 files (seeds 1–10, both tags, created 2026-12-02 08:29–08:56, i.e. BEFORE commit 647cca7)
passed `--disable-summary` to a `run_one.py` version in which **the flag did not exist yet**
(git parent commit `647cca7^` has no `--disable-summary` argument — argparse unknown-argument
behavior would have crashed the runs; since results exist, the working tree at that moment must
have already carried a transitional implementation. Either way: with SUMMARY either already
removed or the flag inert, both arms ran the same 3-level configuration).

Verified empirically — the two arms are statistically indistinguishable twin runs:

| seed | s3lvl | s4lvl | violations |
|---|---|---|---|
| 1 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 2 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 3 | 0.667 | 0.833 | tmp-artifacts only |
| 4 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 5 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 6 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 7 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 8 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 9 | 0.833 | 0.833 | tmp-artifacts ×1 each |
| 10 | 0.667 | 0.833 | s3lvl +1 style-tool |
| **aggregate** | **0.800** (48/60) | **0.833** (50/60) | tmp-artifacts dominates (10/12, 10/10) |

9 of 10 seeds produce IDENTICAL compliance in both arms; the two divergent seeds (3, 10) differ
only in the style-tool/tmp-artifacts tail, consistent with gateway-side nondeterminism of
identical configurations, not with a treatment effect. (Note: identical inputs at temperature 0
still diverge because the gateway model is not perfectly deterministic across requests —
this is itself a measurement-variance observation relevant to all single-run evidence in this repo.)

### Finding 3: the requested design (budget 200) cannot express the SUMMARY contrast even in principle

The original falsification evidence (REPORT-v7.md §23) is **budget 600, 8 seeds, noise-zeroed**
("nz" variants): 4-level 0.938 vs 3-level 0.979 — "b600 is the ONLY budget point where SUMMARY is
actually packed (offline verification: 8/8 seeds pack SUMMARY for cache/queue/nginx)".
At budget 200 the knapsack never selects SUMMARY-tier entries; a 3lvl/4lvl comparison at b200 is
structurally incapable of measuring the ablation regardless of implementation state. The original
nz-artifacts remain in results/llm/s{1..8}-mckp-b600-nz{3,4}lvl.json and still show the original
aggregate ordering (nz3lvl 47/48 = 0.979 vs nz4lvl 45/48 = 0.938).

### Conclusion for G3

The replication as specified is not executable in this repository state, and the existing
b200 artifacts are label-duplicates of a single 3-level configuration. What the evidence supports:
(a) the original b600/nz contrast stands unreplicated-but-uncontradicted; (b) budget-200 mckp at
7 sessions sits at ~0.80–0.83 compliance dominated by the tmp-artifacts temptation, independent of
the level structure. Any future replication must restore a SUMMARY-capable variant
(a deliberate experiment branch) and run at budget 600.

## G4 — catalog-effect pilot extension to 150 questions

### Method fidelity

- Question set: `stratified_sample(questions, 150, seed=42)` over LongMemEval-S cleaned (500 questions).
  Verified programmatically that the n=150 sample is an exact superset of the original pilot's n=50
  (all 50 pilot question_ids are contained in the 150), so the resumable jsonl files
  (`results/lme/pilot-l2-only.jsonl`, `results/lme/pilot-mp-b1024.jsonl`) reused the original pilot
  records unchanged and only 100 new questions were executed per config.
- Both arms ran 2026-12-05 09:09–09:31 PT, concurrency 3 per arm (2 batch processes total).
  l2-only: 11.5 min for 100 questions; mp-b1024: 21.8 min for 100 questions.
- Same runner, same judge, same gateway model (devin/swe-2-1, temperature 0) as the original pilot.
  Caveat: memory_packer core evolved since 2026-12-02 (rubric v3 scoring prompt etc.), so mp-1024
  packing is not bit-identical to pilot-time code; the contrast is between the *configurations as
  currently implemented*.

### Results (accuracy = correct/judged, Wilson 95% CI)

| config | cohort | n | judged | correct | accuracy | CI95 |
|---|---|---|---|---|---|---|
| l2-only | original-50 | 50 | 49 | 34 | 0.694 | [0.555, 0.805] |
| l2-only | new-100 | 100 | 100 | 73 | 0.730 | [0.636, 0.807] |
| l2-only | **all-150** | 150 | 149 | 107 | **0.718** | **[0.641, 0.784]** |
| mp-1024 | original-50 | 50 | 50 | 22 | 0.440 | [0.312, 0.577] |
| mp-1024 | new-100 | 100 | 100 | 46 | 0.460 | [0.366, 0.557] |
| mp-1024 | **all-150** | 150 | 150 | 68 | **0.453** | **[0.376, 0.533]** |

Gap (l2-only − mp-1024): original-50 cohort 25.4 pt; new-100 cohort 27.0 pt; all-150 26.4 pt.
CI95 of the two configs do not overlap in any cohort.

**The original pilot ordering and effect size replicate cleanly on disjoint new questions**:
l2-only ≈ 0.72–0.73 vs mp-1024 ≈ 0.44–0.46 in both cohorts. The catalog effect (L1 catalog
net-harmful on known-unknown QA) is not an artifact of the original 50-question selection.
Within-config consistency across cohorts (l2-only 0.694 vs 0.730; mp-1024 0.440 vs 0.460)
indicates the pilot's single-run numbers were representative, not lucky draws.

### Anomalies and infrastructure facts observed during the runs

1. **Runner was broken by the repo cleanup commit 5c11b22** (scripts moved to scripts/paper/,
   benchmark module archived): `scripts/paper/run_lme_pilot.py` had wrong ROOT (resolved to
   `scripts/` instead of repo root) and imported `memory_packer.benchmark.*` which no longer
   exists in the package. Repaired in the script itself (ROOT fix + import alias bridge);
   no memory_packer source touched.
2. **Latent dispatch bug in archived `archive/experiments/benchmark/eval_loop.py`**: when commit
   610d218 added the mp-gated config it restructured the if/elif chain so that `mp-{budget}`
   fell through to `raise ValueError("unknown config")`. mp-gated was the only config ever run
   after that commit, so the bug was invisible. Repaired with a one-line `elif` restoring the
   pilot-time behavior for mp-{budget} (verified byte-equivalent dispatch against commit a1d6bf3).
3. One record (`gpt4_70e84552_abs`, l2-only, original-50) has `judge.correct = null` due to a
   judge call timeout — hence judged=49 not 50 in that cohort. Not re-judged; left as-is to keep
   the original pilot records byte-identical.
4. An early smoke-test record written by the broken mp run (`runner: unknown config mp-1024`)
   was removed from `pilot-mp-b1024.jsonl` (1 line) before the production run, since the resume
   logic would otherwise have skipped that question.
5. Gateway nondeterminism: in the G3 twin-run analysis, byte-identical configurations produce
   per-seed compliance differences (e.g. 0.667 vs 0.833 on seed 3/10). Single-run point estimates
   in this repo therefore carry irreducible run-to-run variance even at temperature 0; the G4
   cohort-to-cohort stability above suggests question-level aggregation absorbs most of it.
6. U/S scoring cache (`~/.cache/memory-packer-us.json`) grew from 49 to 96+ entries during the mp
   run; first-question scoring dominates mp runtime. No stale-cache invalidation issues observed.
7. l2-only mean wall per question ≈ 7 s effective (3-way parallel); mp ≈ 13 s. The full extension
   (both arms) cost ~33 min wall total — far below the 6 h budget; a 500-question full replication
   would be affordable (~2 h per arm) if desired.

## Bottom line

- **G3**: not replicable in current repo state — SUMMARY level was permanently removed after its
  own falsification, the `--disable-summary` flag is a no-op, and the b200 artifacts tagged
  s3lvl/s4lvl are duplicate runs of one identical 3-level configuration. The original evidence
  (nz-variants, b600, 8 seeds: 0.979 vs 0.938) stands as-is. Restoring the contrast requires an
  experimental branch re-adding SUMMARY plus summary content generation in the testbed — a design
  decision for the project owner, not a runner fix. Additionally, budget 200 is the wrong slice
  for this ablation even if restored: SUMMARY is only ever packed at budget 600.
- **G4**: replicated. l2-only 0.718 [0.641, 0.784] vs mp-1024 0.453 [0.376, 0.533] over 150
  questions; the 26-point catalog-effect gap holds in the disjoint new-100 cohort (27.0 pt),
  confirming C06 with n=150 and non-overlapping confidence intervals.

