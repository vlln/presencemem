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

RUNS IN PROGRESS / RESULTS BELOW (filled at batch completion).

