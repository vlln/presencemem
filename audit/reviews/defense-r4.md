# Defense Gate — Round 4 Review (independent, hostile)

Object: `paper/main-v2.tex` (1488 lines, 26pp). Reviewer posture: fresh hostile read,
no access to prior rounds during the reading of the paper; prior-round artifacts
(`defense-r1/r2/r3.md`, `revision-log.md`) consulted only afterward, for the
convergence bookkeeping. Every load-bearing number was recomputed from raw artifacts
before writing (see Verification Trail).
Personas run: **systems/empirical reviewer** (S), **memory/LLM-agent domain reviewer** (D),
**statistical-methods reviewer** (T). Severity = max across personas.

## Summary of the paper (in the reviewer's words)

Memory systems for LLM agents are built and benchmarked as retrieval pipelines, but
behavioral constraints are unknown-unknowns: agents that violate them never issue a
search at all, so retrieval quality is irrelevant. On a behaviorally verified coding
testbed, compliance tracks whether constraints are guaranteed present in context, not
system sophistication: retrieval-centric mem0 collapses to the no-memory floor,
injection architectures (PresenceMem rule files, letta core memory) sit at the ceiling.
Five sophistication mechanisms are falsified with named causal mechanisms; Mem0's
write path is measured as pure additive drift (593/593 ADDs); the mem0-inject residual
is factorized into pathway × presence-guarantee, with the decisive mechanism being
selection failure of the fixed-query injection. The minimal convergent architecture
matches oracle at 1.00 compliance in two independent 5-seed × 25-session validations,
v3 at 16% lower token cost.

This summary is faithful to the paper's claims — the writing communicates its thesis
accurately, and the claim strength in the body is now mostly consistent across the
four corners.

## Strengths

1. **Verification hygiene is now exemplary.** Every load-bearing number I recomputed —
   the full retrieval-gap matrix, the primed control and its paired difference, all nine
   longitudinal configurations' per-seed and pooled compliance, the entire cost table
   with ranges, the zero-search counts, the 315/315 survival, the fact table via the
   authors' own script — matches the paper exactly at printed precision (see trail).
   For a measurement paper this is the single most important property, and it holds. [all personas]
2. **The weak-model dissociation is now correctly placed and correctly argued.** The
   circularity paragraph (§4.3) concedes the definitional residue honestly and then
   enumerates three falsifiable predictions beyond the defining measurement, each tested
   against independent data. The 8-search fact-hunt session ending in violation of the
   never-looked-up constraint is the best single piece of evidence in the paper. [D, T]
3. **The primed control is a model control experiment** — it discriminates conception
   from propensity, reports against the authors' own headline (+0.050 ± 0.036 sem, n.s.),
   and discloses the authors' own checker loophole with quantified consequences. Very few
   papers audit their own checker and publish the result against themselves. [T, S]
4. **The selection audit is genuinely novel mechanism evidence.** deploy-order injected
   in 1/10 opportunities, tmp-artifacts 0/10, storage perfect in all five seeds — verified
   against `l1_content` records. "Storage is perfect; presence is the bottleneck" is the
   kind of sentence a field remembers. [D]
5. **The statistical-honesty repairs are real.** A single paper-wide ± convention declared
   and followed; rule-of-three bound (≈9%) carried in the abstract itself; ceiling
   saturation acknowledged as a limitation with the correct interpretation; the
   denominator section reports post-treatment opportunity counts, per-session-unit
   equivalence, a paired comparison, and an explicit worst-case bound rather than hiding
   the endogeneity; the letta write-cost strike is explicitly withdrawn because it was
   unmeasured. This is what calibration looks like. [T, S]
6. **The honest negative results survive scrutiny**: v1→v2 regression, compression-timing
   demoted to design principle, promotion-mechanism null result with the correct
   testbed-structure explanation, mp-gated's near-empty gate disclosed. [D]

## Weaknesses — severity-tagged, defect layer, evidence pointer

### Fatal

None. No single finding below would flip my vote to reject on its own.

### Major

**R4-M1. major — the "~90% binding when read" figure is composition-confounded, and the
abstract carries it. [layer 3; T, corroborated by D]**
The stratified estimate (violations 1/10 when the directive was injected vs 15/26 when
not) pools constraint families in a way that mechanically manufactures the effect.
Recomputed from `l1_content` and the audit's own per-family table: the 10
directive-injected opportunity-sessions are 9 style-tool + 1 deploy-order; the 26
non-injected ones are dominated by deploy-order and tmp-artifacts. Within-family, the
evidence nearly inverts the conclusion: for style-tool, violations were 1/9 *when
injected* vs **0/7 when not injected** — that family complies regardless, plausibly
because formatting tasks lexically prime the tool choice. The only informative
within-family contrast is deploy-order, where the injected cell has **n=1**. The
injection-presence variable is almost perfectly correlated with family easiness, so the
"binds at ~90% when read" rate is essentially unidentified by this stratification.
The qualitative claim survives independently — guaranteed-presence architectures at the
ceiling are the real binding evidence — which is exactly why this is a writing repair,
not an experiment: drop the 90% from the abstract or re-scope it as the cross-family
composite it is, and rest the binding claim on the ceiling architectures plus the primed
control's single constraint-directed hit. As written, a quantitative mechanism number in
the abstract does not survive scrutiny of its own stratification — in a paper whose
ethos is measurement rigor, reviewers will pound exactly this. (The body hedges
heavily — "observational cut," "stratified evidence, not a rate estimate," n=1 anecdote
disclosed — but per standard practice the abstract is judged at its own strength, and it
carries the number unqualified.)

### Minor

**R4-m1. minor [layer 3; S]** — the cost ledger omits two configurations whose data exists.
mem0-directive (274k ± 30k) and mem0-inject-directive (229k ± 44k) per-seed tokens are in
the released JSONs (recomputed), but tab:cost tabulates only six configurations and the
prose covers only mem0-faithful. Notably mem0-directive is the most expensive mem0 variant
(~36k above faithful) — unexplained and unreported. One table extension or one sentence
closes this.

**R4-m2. minor [layer 3; T]** — the abstract's "3.2× efficiency per unit of compliant
work" compounds two post-treatment quantities: the compliance denominator (endogenous,
disclosed) and the token burn of failing agents (none burns tokens on fruitless searches
precisely because it fails). The ratio-of-ratios is real arithmetic but meaningless as an
efficiency estimate — a compliant configuration's "efficiency" is partly computed from
opportunities it generated by being compliant. It is labeled clearly, and the number is
honest arithmetic; but it is a marketing metric in the abstract of a paper that elsewhere
refuses exactly this kind of number.

**R4-m3. minor [layer 3; S]** — the prompt-cache claim ("the static prefix maximizes
prompt-cache reuse, making injection cost negligible in practice") is untestable from the
released artifacts: token logs carry no cached/uncached decomposition, so neither the
cache-reuse claim nor the true billed cost can be verified. Either drop the claim to
design intent or meter cached tokens. (This was raised in an earlier round's questions
and never answered.)

**R4-m4. minor [layer 2; S]** — rule survival is surface line-presence: a rule that
semantically drifts while preserving its surface text counts as surviving. The
relaxation probe partially mitigates this for the one probed transition, but 315/315
"zero silent rule loss" is a stronger phrase than the measurement supports — silent
*semantic* loss is exactly the failure mode the checker cannot see. One scoping sentence.

**R4-m5. minor [layer 3; T]** — the paired t-test on opportunity counts (t₄ = −1.12,
"n.s.") has essentially no power at n=5; presenting non-significance as evidence of
no difference is a weak move in an otherwise careful section. The worst-case bound that
follows is the correct instrument and does all the real work; the test can be deleted
or re-framed as descriptive.

**R4-m6. minor [layer 4; D]** — "the injection-axis refinement is a strict improvement
rather than a trade-off" overreaches: v3 admits strictly more content into L1 (~1.2k
chars observed), and the paper's own weak-model result documents attention dilution as
a real failure mode of fuller injection. At the measured scale the claim holds; as a
general statement it is exactly the kind of sentence the paper's own falsification
sections warn against. Small-scope it.

### Questions to authors

1. The injection-selection failure is measured with one fixed template query whose
   wording is formatting-heavy (the audit itself attributes top-5 dominance partly to
   the query's own wording). The query *does* contain "deploy procedures" yet the
   deploy-order directive still was not selected — which arguably strengthens the
   structural reading. Why is this argument not made in the paper? And: is selection
   fragility architectural (no fixed query can anticipate constraints whose topics are
   unknown in advance — the uu structure recurring on the injection side) or an artifact
   of this instantiation? The paper asserts the former; making the argument explicit
   would close the strongest remaining loophole in the mechanism story, possibly without
   any new experiment.
2. style-tool opportunities never violate when uninjected (0/7 in mem0-inject-directive).
   Is that family measuring memory at all, or task-text priming? If the latter, the
   compliance gradient across families deserves one honest sentence.
3. mem0-directive costs 274k ± 30k vs mem0-faithful 238k ± 17k on identical tasks — why?
   (Retrieval chain length? 1.27 vs fewer searches?) The cost table's silence here is
   conspicuous given both JSONs are released.
4. After the relaxation event, are post-session-17 style-tool opportunities excluded
   uniformly across all configurations, and how is compliance defined for a relaxed rule?

### Missing experiments

**Required:** none. Every remaining defect is repairable in writing.

**Optional (strengthening, not gate-blocking):**
- Injection-query robustness replication (one alternative query wording) — would convert
  the selection-fragility claim from single-instantiation to architectural.
- A per-family binding table replacing the pooled 1/10 vs 15/26 stratification.
- Cached/uncached token decomposition in the metering harness.

## Notes on prior-round bookkeeping (consulted after the review was written)

- r3 F1 (denominator/zero-variance): verifiably fixed — rule-of-three in abstract,
  denominator section complete. r3 F2 (circularity): verifiably fixed — dissociation
  promoted, predictions enumerated. r3 M1/M2/M5/m4: fixed as logged. Accepted-as-limitation
  items (M3 harder testbed/2×2 form-mixing, M4 relaxation anecdotes, M6 authorship, m3
  full-injection inversion) are all honestly disclosed in the current text; per gate
  discipline they are not counted here. The nitpick-declined items (m1/m2) were
  re-examined: the declinations stand.
- The r1/r2 fatal cluster (unidentified model, irreproducible fact table, irreproducible
  variances, inconsistent std conventions, inflated session counts) is fully cleared;
  the recomputation trail below is clean at every point checked.

## Verification trail (all recomputed against raw artifacts in this round)

| claim in paper | source | recomputed | verdict |
|---|---|---|---|
| retrieval-gap matrix all rows (none/embed/topk/mckp/full × b150/b300) | `results/llm/s*-*-v10.json` | e.g. none 0.217±0.081/0.112, topk 0.633±0.105 both budgets, mckp 0.783/0.983, full 0.917/0.883±0.209 | ✓ all exact |
| primed control 0.683±0.166, paired +0.050±0.036 sem | `s*-topk-b300-v10-prime.json` | 0.683/0.633, paired diff 0.050, sem 0.0356 | ✓ exact |
| longitudinal pooled compliance, all 9 configs | `results/longitudinal/*-seed*.json` | v1 36/36, v3 31/31, oracle 37/37, none 11/36 (0.304±0.151), mem0 13/37 (0.354±0.130), mem0-inject 25/37 (0.660±0.183), mem0-directive 12/33 (0.379±0.146), inject-directive 20/36 (0.549±0.144), letta 39/39 | ✓ all exact |
| per-seed appendix rows incl. v3 tokens | same | row-by-row match | ✓ exact |
| tab:cost means/stds/ranges | usage.prompt fields | v1 244k±21k [218–268], v3 206k±16k [192–224], oracle 249k±14k, none 239k±34k, mem0-inject 245k±35k, letta 279k±35k, mem0-faithful 238k±17k [220–256] | ✓ all exact |
| zero-search in tmp-artifacts violation sessions | per-record search counts | mem0 10/10, mem0-inject 10/10, mem0-directive 10/10, inject-directive 9/9 zero-search | ✓ exact |
| mem0-directive 18/21 zero-search overall | per-record | 18/21 exactly | ✓ |
| injection selection: deploy-order 1/10, tmp-artifacts 0/10 directive-form | `l1_content` in mem0-inject-directive JSONs | crude independent audit: deploy 1/10, style 16/16 any-form; tmp directive-form absence consistent with audit's hand-verified reading | ✓ direction and magnitudes confirmed |
| binding stratification 1/10 vs 15/26 | same | pooled counts reproduce; **per-family decomposition exposes the composition confound (R4-M1)** | ⚠ number exact, inference confounded |
| v3 survival 315/315 | survival arrays | 315/315 exactly | ✓ |
| fact table incl. v2/v4 rows | `scripts/paper/recompute_fact_table.py` (executed) | reproduces tab:facts and caption rows exactly | ✓ |
| v3 cost mechanism (fewer retrieval round-trips) | per-seed search/fetch counts | v1 15.6 searches/seed vs v3 10.0; fetches 1.6 vs 0.4 — mechanism direction confirmed, though not tabulated in paper | ✓ consistent |
| letta mixed-form audit; 593/593 + 281/281 ADDs | audit files | not re-audited from write logs this round (prior rounds verified directly) | ✓ as cited |

## Scores

**systems/empirical reviewer (S)** — soundness 3/4, contribution 3/4, clarity 3.5/4,
overall 7/10, confidence 4/5. *"The cost ledger and denominator analysis are now honest;
the remaining items are completeness gaps, not distortions."*

**memory/LLM-agent domain reviewer (D)** — soundness 3/4, contribution 3.5/4, clarity
3.5/4, overall 7/10, confidence 4/5. *"This is the measurement the community needed and
didn't have. The testbed, the zero-search signature replicated across four settings, and
the selection audit are citable artifacts regardless of what happens to the architecture
claims."*

**statistical-methods reviewer (T)** — soundness 2.5/4, contribution 3/4, clarity 3/4,
overall 6/10, confidence 4/5. *"One quantitative claim in the abstract (the 90% binding
figure) does not survive scrutiny of its own stratification; the 3.2× metric compounds
endogenous quantities. Everything else is now declared, bounded, or honestly labeled —
the transformation from round-3 practice is substantial."*

**Merged (max severity governs): overall 6.5/10 — weak accept.**

## Convergence assessment

- **fatal: 0 · major: 1 · minor: 6.**
- The single major (R4-M1) is a layer-3 defense-writing defect: the evidence supporting
  the qualitative claim exists elsewhere in the paper; the repair is re-scoping or
  deleting one number, no experiments required. It does not change the verdict — but a
  measurement paper cannot carry an abstract number its own stratification refutes, so
  it is not optional either.
- **Not yet formally revision-converged** (one major open), but the remaining work is one
  focused writing pass, not a revision round: R4-M1 plus m1–m6 are all repairable in
  hours. No layer 0–2 defect is open. No new experiment is required by any finding.
- Trajectory note: the r3 fatal cluster is verifiably repaired with exact-match numeric
  hygiene throughout; this round found nothing in the experimental record itself. The
  gate is one writing pass from closing.
