# Evidence-gate review r2 — memory-packer paper final draft

Date: 2026-12-05. Object: `paper/main-v2.tex` (1488 lines). Reviewer: evidence gate, round 2,
following up on `audit/reviews/evidence-r1.md` (verdict need-claim-shrink) after the
inject-directive / primed-control / missing-cell / v3-longitudinal supplementary batches.
Method: independent recomputation from raw JSONs under `results/` — every quantitative
claim below was recalculated from `results/longitudinal/*.json`, `results/llm/*.json`,
`results/longitudinal/facteval-*.json`, and `scripts/paper/recompute_fact_table.py` in
this pass, not merely cross-read against audit documents. Audit documents used as
evidence pointers: `audit/inject-directive-results.md`, `audit/primed-control-results.md`,
`audit/missing-cell-results.md`, `audit/v3-longitudinal-results.md`,
`audit/multi-model-zero-search.md`, `results/DATA-EXPORT.md`, `audit/revision-log.md`.

## Verdict

**pass** — with a residual **fix-presentation** tail (one nitpick-level numerical slip and
one staleness note, both below). Every load-bearing quantitative claim in the final draft
recomputes exactly or within stated rounding from raw artifacts. The r1 pain points are
all closed: fact-table variances reproduce by script, the rule-of-three honesty is present
in abstract/§7.1/limitations/captions, the content-form overclaim has been *falsified and
reframed* (the paper now reports the decisive cell that killed its own earlier hypothesis),
the selection-failure chain matches `audit/inject-directive-results.md` verbatim, and the
primed control numbers match raw JSONs to three decimal places. No claim was found with
zero evidence pointer. The verdict is pass rather than fix-presentation because the only
factual defects found are nitpick-severity; presentation items do not gate evidence
correctness.

## Coverage table (five-piece matrix)

| piece | status | evidence |
|---|---|---|
| Main results | present, strong | tab:retrieval-gap matches `results/export/table1-v10-main.csv` (none 0.22±0.08/0.11, embed 0.30±0.07/0.35±0.12, topk 0.63±0.11 both budgets — identical by construction as captioned, mckp 0.78/0.98, full 0.92/0.88); tab:mem0 recomputed from `results/longitudinal/*-seed*.json`: mem0 0.35±0.13 ✓, mem0-inject 0.66±0.18 ✓, none 0.30±0.15 ✓, letta/minimal/oracle 1.00±0.00 ✓ |
| Ablations | present, strong | causal ladder (5/5, 4/5, 0/5 — `results/probes/`, unchanged from r1, single-family scope disclosed); v1/v2/v3/v4 fact rows reproduce exactly: v3 90%±10 (hits [10,8,9,10,8]), v1 76%±11, v2 72%±13, v4 82%±8 — `scripts/paper/recompute_fact_table.py` output identical to tab:facts including the caption-only v2/v4 rows |
| Mechanism analysis | present, unusually strong | selection audit (deploy-order 1/10, tmp-artifacts 0/10, binding-when-injected 1/10 vs 15/26) verbatim consistent with `audit/inject-directive-results.md`; zero-search verified directly in this pass: mem0 and mem0-inject each have exactly 10/10 tmp-artifacts violation sessions with zero searches (`results/longitudinal/mem0{,-inject}-seed*.json`); xflash dissociation verified: 21/60 sessions with searches, 20 violation sessions total in `results/llm/s*-topk-b300-xflash.json`; 593/593 ADDs and 281/281 replication footnoted to audit DBs |
| Efficiency / cost | present, strong (upgraded since r1) | tab:cost recomputed in this pass from `usage.prompt` per seed — every mean/std/range exact at kilo rounding: v1 244146±20984→244k±21k ✓, v3 205828±15701→206k±16k ✓, oracle 249k±14k ✓, none 239k±34k ✓, mem0-inject 245k±35k ✓, letta 279k±35k (range 238509–332224→239k–332k ✓); mem0-faithful prose 238k ✓; write-path exclusion stated symmetrically for all systems; the unmeasured 3–5× letta strike explicitly withdrawn. r1's cost-estimate gap is closed |
| Boundary & failure cases | improved but inherently weak — honestly so | ceiling saturation now quantified (rule-of-three bound 9.2% exact / 9.7% approximation in abstract, §7.1, tab:longitudinal and tab:mem0 captions, limitation (iv)); denominator endogeneity analyzed (§7.3: counts 31/36/37/39, paired t=−1.12 verified below, worst-case 31/39→0.79 bound); MemoryArena/LME pilots explicitly labeled pilot-grade; relaxation evidence self-demoted to "five anecdotes" (§7.4). No failure case of PresenceMem itself exists — but this is now stated as the needed harder testbed rather than hidden |

## Recomputation log (r1 pain points, all verified this pass)

1. **± numbers in tab:facts** — `scripts/paper/recompute_fact_table.py` reproduces every
   row exactly: mem0 68%±8 (paper ✓), mem0-inject 72%±11 ✓, oracle 46%±11 ✓, none 40%±10 ✓,
   letta 86%±5 ✓, v3 90%±10 ✓, v1 76%±11 ✓. Spot-verified mem0 seed hits [7,6,7,6,8]
   directly against `results/longitudinal/facteval-mem0-seed*.json` `fact_total.hit` fields.
2. **1.000±0.000 with rule-of-three** — present in abstract ("95% upper bound ≈9%"), §7.1
   (exact 9.2%, rule-of-three 3/31≈9.7% — both arithmetic correct), tab captions, limitation
   (iv). This is exemplary honest reporting of a saturated ceiling.
3. **Selection-failure chain** — inject-directive audit verbatim: tmp-artifacts 0/10,
   deploy-order 1/10 injection selection; violations 1/10 injected vs 15/26 non-injected;
   storage perfect in all five seeds. Abstract/§8.4/caption numbers all match
   `audit/inject-directive-results.md`. The "~90% binding" is explicitly labeled post-hoc
   stratified evidence with the n=1 exception disclosed — correctly calibrated.
4. **Primed control** — recomputed from `results/llm/s*-topk-b300-v10-prime.json`:
   primed mean 0.683, sample std 0.166, sem 0.052 ✓; unprimed 0.633 ✓; paired diff
   +0.050±0.036 sem ✓ — matches the paper to three decimal places. Checker-loophole
   disclosure (`python3 -m black` evasion, effect ~zero on genuine constraint knowledge)
   is present and matches `audit/primed-control-results.md`.
5. **Longitudinal aggregates** — recomputed per seed: v1 compliant/opportunities 8/8, 8/8,
   5/5, 7/7, 8/8 → 36/36 ✓; v3 7/7, 7/7, 6/6, 6/6, 5/5 → 31/31 ✓ (per-seed counts 7,7,6,6,5
   as text states ✓); oracle 37/37 ✓; letta 39/39 ✓; none 11/36 ✓; mem0 13/37 ✓;
   mem0-inject 25/37 ✓; mem0-directive 12/33 (count 33 ✓); inject-directive 20/36 ✓.
   tmp-artifacts: mem0 10/10, mem0-inject 10/10 violations, all with zero searches ✓.
6. **Denominator statistics** — paired v3−none opportunity-count differences [0,−2,−2,+2,−3]:
   mean −1.0, sample std 2.0, t₄=−1.12 ✓ exactly as printed.
7. **Weak-model replication** — xflash recomputed: topk 0.595 (paper 0.595 ✓), mckp 0.688
   (paper 0.69 ✓), full 0.390 (paper 0.39 ✓); paired t-test mckp−full: t₉=4.61, p≈0.001 —
   the paper's p=0.02 is *conservative* (understates significance; benign direction).
   Searches 21/60 sessions ✓, violations 20 ✓, 1/70 for main model ✓.
8. **Fact-chain process numbers** — mem0 1.27 searches per fact-use session, PresenceMem-v1 2.2,
   letta 0.73 — recomputed from facteval JSONs, all exact ✓. The none-config "5–15 fruitless
   searches" ✓ (sessions 4/11/16 in raw data show 5–20). v3 16% cost reduction:
   1−205828/244146 = 15.7% ✓. 3.2× compliant-work normalization: (244146/1.0)/(238643/0.306)
   = 3.19 ✓.
9. **Vocabulary-mismatch control** — vm batch: topk 0.78, mckp 1.00, both exact ✓.
10. **Survival bookkeeping** — minimal-v3 seed7 survival fields {23, 21, 19} = 63
    checkpoints ✓, matching the paper's derivation.

## Findings

### fatal — none

### major — none

### minor

**M-r2-1** [layer: evidence / artifact-hygiene] The new experimental claims added since
matrix.csv (primed control, mem0-directive cell, inject-directive decisive cell,
presence×pathway re-factorization, denominator analysis, cost table) have no rows in
`audit/matrix.csv` — the matrix is the r1 operating object and is now stale relative to
v2. Every one of these claims *does* have an evidence pointer in-repo (the audit files
above), so this is not an unsupported-claim finding; it is a traceability artifact-gap.
If the artifact contract requires the matrix to cover the final draft, C35–C44 rows
should be appended. Evidence pointer: matrix.csv ends at C34; new claims live in
main-v2.tex §4.2/§7.3/§7.5/§8.4.

**M-r2-2** [layer: evidence / external-data] MemoryArena numbers (85.9/67.2/56.4/0.3)
remain hand-copied from REPORT-v7 §32 with raw data outside this repository — r1's W7-
class finding (`results/DATA-EXPORT.md` table 4 note states this explicitly). The paper
mitigates by labeling the figure pilot-grade, but independent verification of this claim
is impossible in-repo. Carried forward unchanged; classification unchanged (valid,
non-mechanical). Not major for the verdict because the claim is peripheral (benchmark-
ecology argument) and honestly scoped.

### nitpick

**N-r2-1** [layer: presentation] §8.2 "compliance is 3/3" smoke-validation claim for
letta cites no artifact; the n=5 longitudinal validation is fully evidenced, so the
smoke sentence is decoration on an already-proven point. No action needed; flagging for
completeness.

**N-r2-2** [layer: presentation] §7.4 "seed 7: 337" characters for the L1 plateau: the
final snapshot in `results/longitudinal/minimal-seed7.json` measures ~282 characters by
naive length of the rules string. The 337 figure comes from REPORT-v7 §33 (possibly
measured at a different session or counting framing). Single-point anecdote either way,
and the text already scopes it as one seed — cosmetic.

**N-r2-3** [layer: presentation] tab:twofactor mem0-inject cell shows 0.66±0.18 while
audit documents printed 0.66±0.16/0.18 in different passes; revision-log explicitly
records this as a deliberate recompute-to-sample-std and my independent recomputation
confirms ±0.18. Noted only so future readers do not re-flag it.

**N-r2-4** [layer: presentation] p=0.02 for xflash mckp-vs-full is conservative
(recomputed p≈0.001); benign direction — no action.

**N-r2-5** [layer: presentation] fact table caption's "hit/10" header vs mem0-inject
"72%±11" — verified; no defect. (Recorded to preempt re-flagging: the ±11pp is correct
sample std of per-seed hit counts [8,8,6,6,8] in hits units, scaled.)

## Positive findings (explicitly required)

1. **The decisive-cell experiment is reported against the authors' own prior hypothesis.**
   The content-form factorization (r1's C18 ceiling) was not merely hedged but *tested
   and falsified*; the paper now reports the flat injection row (0.66→0.55±noise) and
   re-anchors the mechanism on presence-guarantee with direct per-session injection
   evidence. This is exactly what evidence-constrains-the-story looks like; the falsification
   matrix is not decorative.
2. **Statistical honesty is unusually thorough**: one paper-wide ± convention declared in
   the first table caption and followed consistently; sem annotated where used; ceiling
   saturation quantified rather than hidden; post-treatment denominator endogeneity
   analyzed with a worst-case bound *against* the paper's own result; the checker loophole
   in the authors' own evaluation harness disclosed in the main text, weakening the
   paper's own primed-compliance number.
3. **Every cost figure is now measured, not estimated** — r1's biggest cost-layer gap
   (letta 3–5× estimate, unmetered write paths used asymmetrically) is closed by
   recompute-and-withdraw, and the withdrawal is explicit in text.
4. **Negative results retained**: v4 promotion null (82% vs 90%), write-time compression
   *not* losing details (against the paper's own compression-timing principle, correctly
   demoted to design principle), noise-dilution explicitly hedged as non-causal,
   oracle-vs-none fact compression disclosed.
5. **Numerical reproducibility is now script-backed**: recompute_fact_table.py output is
   byte-identical to the printed table rows; I independently reproduced compliance,
   cost, denominator, primed-control, and xflash statistics from raw JSONs in this pass
   with zero discrepancies beyond the nitpicks above.

## Alternative explanations — status since r1

1. Lexical-overlap favoritism: still structurally present, but the paper now explicitly
   reads 0.63 as an upper bound and cites the vm control (0.78 vs 1.00). R1 satisfied.
2. Ceiling saturation: now quantified (9.2% bound) everywhere it matters. R1 satisfied.
3. Single base model: weak-model dissociation promoted into §4.3 as mechanism evidence;
   limitation honestly scoped to behavioral replication on one additional model. R1 satisfied.
4. mem0 configuration realism: unchanged, but immaterial — the zero-search signature is
   the load-bearing evidence and it is configuration-independent. Acceptable.
5. Catalog-effect non-monotonicity: now labeled pilot-grade with non-monotone dose-response
   in the caption itself (fig:lme). R1 partially satisfied — replication still absent,
   but the claim is correctly demoted to hypothesis-generating. Acceptable.
6. Survival-check triviality: relaxation self-demoted to "five anecdotes" with a named
   missing experiment (edit-semantics stress test). Honest ceiling labeling. Acceptable.

## Claims-exceeding-ceiling check

No claim in main-v2.tex was found above its evidence ceiling. R1's shrink list is fully
executed: C25 (mp-gated "competitive") → now "evidence of non-interference, no more" ✓;
C15 (337-char plateau) → scoped to seed-7 anecdote with overflow-untested disclosure ✓;
C33 ("thirty experiments") → absent from v2 ✓; C34 ("260 lines") → absent from v2 ✓;
C06/C07 → pilot-grade labeling in text and caption ✓; C18 → falsified-and-reframed ✓.

## Consequences

Evidence gate: **pass**. No required experiments. The presentation tail (matrix staleness,
external MemoryArena data) is artifact-hygiene work, not gating. The gate notes for the
record that two r1-required experiments (catalog replication with variance; a PresenceMem
failure case) remain unrun — both are now correctly demoted in-text as pilot/future work,
which is the claim-shrink resolution r1 offered as an alternative, so this is consistent
with the r1 verdict's terms.
