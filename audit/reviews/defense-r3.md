# Defense Gate — Round 3 Review (independent, hostile)

Object: `paper/main-v2.tex` (1296 lines). Verifier: fresh persona simulation, no access to
prior rounds' findings. Every load-bearing number below was recomputed from the raw
artifacts before the review text was written (see Verification Trail).

## Summary of the paper (in the reviewer's words)

The paper argues that agent memory has been framed as a retrieval problem while
behavioral constraints are unknown-unknowns: violating agents never issue a search at
all, so retrieval quality is irrelevant. It behaviorally falsifies five sophistication
mechanisms (summaries, pointers, dense retrieval, knapsack packing, semantic-type
routing), audits Mem0 and letta mechanistically (593/593 ADD-only writes; zero-search
replication on a production system), factorizes the mem0-inject residual into pathway ×
presence-guarantee using two new directive-form cells, and validates a minimal
static-injection architecture at 1.00 ± 0.00 compliance over two independent 5-seed
longitudinal batches, at 16% lower token cost for the v3 routing variant.

This summary is accurate to what the paper claims — a sign the writing communicates its
intended thesis.

## Strengths

1. **The primed-control subsection is now excellent.** It is the kind of control a hostile
   reviewer would demand: it discriminates conception-failure from propensity, it reports
   the result against the authors' own headline (+0.05 n.s.), it discloses the authors'
   own checker loophole and quantifies what the loophole does to the number. Verified:
   0.683/0.633 recompute exactly from `s*-topk-b300-v10-prime.json` and v10 baselines.
2. **The new 2×2/presence-guarantee decomposition is real experimental work.** Both
   decisive cells are filled with genuinely orthogonal manipulations (same write path,
   same injection query, only stored form varies); audit files confirm design discipline.
   The selection audit (deploy-order injected 1/10, tmp-artifacts 0/10) is the single
   most interesting mechanistic number in the paper.
3. **Statistical honesty is visibly improved.** Sample std declared in table captions,
   the v3-vs-letta 90/86 comparison explicitly flagged as non-significant, pilot-grade
   evidence labeled as such, ceiling saturation admitted as limitation (iv).
4. **The load-bearing numbers I recomputed all match the raw artifacts** (see trail) —
   no copied-number drift since round 2 except the minor items below.

## Weaknesses — severity-tagged, defect layer (0=positioning, 1=evidence, 2=story, 3=defense-writing, 4=language)

### Fatal

**F1. fatal — "matches the oracle exactly at 1.00 ± 0.00" is powered by an opportunity
count the paper never reports prominently, and zero-variance proportions are quoted as
if precise. [layer 1]**
The headline longitudinal validation rests on 31 pooled post-introduction constraint
opportunities across 5 seeds (31/31 compliant — verified). At 31/31, the 95%
rule-of-three upper bound on the true violation rate is ≈ 9%. The paper never reports
per-opportunity counts in the main text (they appear only in Appendix per-seed rows, as
"x/y" fractions that many readers will not sum). Worse, opportunity counts *differ by
configuration in a direction that favors the authors*: none-seed7 had only 5
opportunities vs minimal's 8; opportunities are triggered by tool-use patterns, meaning
**the treatment itself influences how many chances to violate exist** — a compliant
agent that formats more often generates more opportunities, while a failing agent that
abandons tasks generates fewer. This is a post-treatment conditioning problem on the
denominator of the central measurement, and it is never discussed. A hostile reviewer
will ask: what is the compliance rate per session rather than per opportunity, and why
is the unit of analysis never justified?

**F2. fatal — the central dichotomy is partly definitional, and the paper does not close
this in writing. [layer 0/1]**
"A memory item is an unknown-unknown exactly when the retrieval pathway is unreachable
for it, which is observable … as the absence of any related search." The testbed then
*constructs* constraints that are never mentioned in task text, and measures that agents
don't search for them. The primed control was supposed to discriminate conception from
propensity — and it does — but the residual circularity remains: the classification is
defined by the same behavioral signature that constitutes the evidence. The paper's best
answer (the weak-model replication: 21/60 sessions with searches, all fact-topic — a
genuine dissociation) is present but buried in Limitations instead of being promoted to
the main mechanism section. The strongest single piece of evidence against the
circularity objection is presented as a limitation. That is a defense-writing error with
evidence-layer consequences.

### Major

**M1. major — abstract states "selected into the injection in as few as 0/10" — this is
the tmp-artifacts number; the deploy-order number (1/10) is the more honest lower bound
and the audit's own framing ("in only 1/10 … and 0/10") is sharper than the abstract's.
Minor calibration slip, but in the load-bearing sentence of the abstract. [layer 3]**
(Verified: audit/inject-directive-results.md — deploy-order 1/10, tmp-artifacts 0/10.)

**M2. major — cost accounting is internally inconsistent and the reader cannot audit it.
[layer 1/3]**
The token table caption excludes write-path costs "for all systems alike," then uses
letta's write-path cost (3–5× multiplier, "estimated") as a qualitative strike against
it. But letta pays that cost inside the same measurement and still reaches 1.00 — the
paper's own numbers show letta at 279k mean prompt tokens (recomputed), *higher* than
PresenceMem-v1's 244k and v3's 206k, and letta's per-seed tokens are reported in the
appendix while no aggregate letta row appears in Table 3. Meanwhile mem0-inject is
191k–277k across seeds — its mean (≈245k, recomputed) is never tabulated anywhere. Cost
comparison across six configurations is the kind of table a systems reviewer expects,
and it does not exist; costs are quoted selectively per configuration in prose.

**M3. major — the 2×2 table's third row is one cell, and that cell conflates two
systems with different content forms. [layer 3]**
"injected, guaranteed static full prefix — minimal/letta 1.00 ± 0.00" occupies only the
directive column, implicitly asserting letta's self-edited core memory is directive-form.
Was letta's stored form verified directive? The letta write loop is agentic and
uncontrolled — it may write narratives. If the third row's cell is actually mixed-form,
the clean "presence guarantee, not form" factorization survives only if letta's form is
audited; no such audit is cited. Also the narrative-form guaranteed-injection cell is
empty — acknowledged implicitly, but the table's visual completeness oversells a 5-cell
experiment as a factorial design plus ceiling.

**M4. major — the relaxation/evolution claim (§6.3) is n=5 anecdotes presented as
validation. [layer 1]**
"In all seeds the consolidated rule correctly softened" — one semantic transition per
seed, one event type, self-designed. Then "agents in fact switched tool choices
(selecting yapf at session 23)" — a single named session in a single unnamed seed. This
is the only evidence that edit-based consolidation handles *weakening* correctly — the
hardest write-path case and the paper's core differentiator vs Mem0's additive drift —
and it is thinner than the evidence for any other claim. No failure-mode probing (what
if the relaxation is ambiguous? partial? retracted?), no variance.

**M5. major — statistical conventions are still inconsistent across the paper despite
per-table declarations. [layer 3]**
Table 1 rows mix sample std (caption) with an sem-annotated primed comparison in the
same caption; the primecontrol section reports "0.683 ± 0.052 sem" — but the table row
"sparse top-k + generic prime — 0.68 ± 0.17" is std. The same quantity appears with two
different error-bar widths in adjacent places and a reader must reverse-engineer which
is which. The abstract's "1.00 ± 0.00" and "0.30 ± 0.15" carry no convention statement
at all. Separately: topk b150 vs b300 both print "0.63 ± 0.11" — recomputation confirms
the two budgets really do produce identical mean and near-identical std, but the paper
never notes that top-k injection is budget-independent at these budgets, which looks like
a copy error to any reviewer who checks.

**M6. major — surrogate testbed authorship threat is acknowledged but not actually
mitigated. [layer 1]**
The threats-to-validity paragraph offers two mitigations: programmatic verification and
anchored bounds. Neither addresses the actual threat: the authors designed the
constraint families, the injection-triggering opportunity structure, AND the system
whose write path must consolidate those exact corrections. The strongest available
mitigation — a constraint family or storyline the authors did not design (e.g., derived
from real CLAUDE.md files in the wild, which the introduction invokes as motivation!) —
is absent. The paper motivates with practitioner rule files but never tests on one.

### Minor

**m1. minor [layer 3]** — mem0-directive violation-session search count: the paper says
"18 of 21 violation sessions contained zero memory searches" — recomputation confirms
exactly (3/21 had searches). ✓ accurate; but the main text earlier claims "zero memory
searches in all 20 tmp-artifacts violation sessions" pooled across both Mem0 variants —
verified true for tmp-artifacts specifically (10/10 in each of mem0, mem0-inject,
mem0-directive), though mem0-faithful overall has 6/24 violation sessions *with*
searches. The scoping is correct in the final text but easy to misread.

**m2. minor [layer 4]** — "the injection row is flat … −0.11 within noise" — direction
of the point estimate is negative and the prose handles it correctly ("we do not claim
directive form hurts"), good; but the abstract's "leaves compliance unmoved" is slightly
cleaner than the data.

**m3. minor [layer 3]** — Figure/table internal tension: full injection 0.88 ± 0.21 at
b300 *worse* than mckp 0.98 with huge variance — never explained in main v2 text beyond
the weak-model attention-dilution result. At the strong model this inversion is
unexplained.

**m4. minor [layer 3]** — PresenceMem-v4/promotion row (82%) exists in the recompute script
and is discussed in Discussion but absent from Table 4 — a reader comparing the script
output to the table will wonder; one-line footnote would fix.

## Questions to authors

1. What is the confidence interval on the true violation rate for minimal/v3, and why is
   the opportunity-count asymmetry across configurations (a post-treatment variable) not
   analyzed?
2. Was letta's core-memory content audited for directive vs narrative form? If it is
   narrative, does the presence-guarantee factorization change?
3. Per-session (not per-opportunity) compliance rates for Table 3/4 — do the orderings
   survive?
4. The opportunity counts depend on agent behavior (violation sessions end tasks
   early?). Is opportunity count itself a treatment effect? Show the distribution.
5. Why is the weak-model zero-search replication — arguably the strongest anti-circularity
   evidence — in Limitations?
6. mem0-directive seed 11 had only 4 opportunities (vs 6–8 elsewhere) — what happened?

## Missing experiments

**Required:**
- Confidence intervals on zero-violation proportions; per-session-unit analysis;
  opportunity-count-as-treatment-effect analysis.
- Audit of letta's stored content form (closes M3).
- Relaxation/edit-semantics stress test beyond one transition per seed (M4).
- Full cost table across all six configurations including write-path cost estimates,
  uniformly applied (M2).

**Optional:**
- Externally-sourced constraint families (real CLAUDE.md rules transplanted) (M6).
- Narrative-form static-injection cell to complete the 2×2's third row.
- Replication of the selection bottleneck with a different injection query to show the
  0/10 isn't an artifact of the particular template wording.

## Verification trail (what was recomputed, all against raw artifacts)

| claim in paper | source | recomputed | verdict |
|---|---|---|---|
| retrieval-gap matrix (none/embed/topk/mckp/full × b150/b300) | `results/llm/s*-*-v10.json` | e.g. mckp b300 0.983±0.053, none 0.217±0.081/0.112, full b300 0.883±0.209 | ✓ all match |
| primed control 0.683 vs 0.633, +0.050 n.s. | `s*-topk-b300-v10-prime.json`, `audit/primed-control-results.md` | 0.683±0.166 std confirmed; table row uses std, text uses sem (M5) | ✓ numbers match; convention muddle confirmed |
| longitudinal compliance all configs (1.00/0.30/0.35/0.66/0.38/0.55) | `results/longitudinal/*-seed*.json` | minimal 1.0, none 0.304±0.151, mem0 0.354±0.130, inject 0.659±0.183, directive 0.379±0.146, inject-directive 0.549±0.144, letta 1.0 | ✓ all match |
| per-seed tokens (appendix) & means 244k/206k/239k/249k | usage fields | 244/206/239/249 means exact; letta mean 279k (untabulated, M2) | ✓ match + M2 |
| zero-search in tmp-artifacts violation sessions | per-record searches | 10/10 in each of mem0, mem0-inject, mem0-directive | ✓ confirmed |
| mem0-directive 18/21 zero-search | records | 18/21 exactly | ✓ |
| inject-directive per-seed compliance | records | 0.625/0.714/0.333/0.5/0.571 vs audit 0.625/0.714/0.333/0.5/0.571 | ✓ |
| inject-directive tmp-artifacts violations | records | 9/10 (audit says 9/10; 2×2 table's "0/10 selection" refers to injection presence, not violations — consistent but see M1) | ✓ |
| deploy-order 1/10 vs tmp 0/10 selection | audit/inject-directive-results.md | abstract says "as few as 0/10" — M1 calibration | ⚠ |
| fact table (90/86/76/72/68/46/40) | `scripts/paper/recompute_fact_table.py` | script reproduces table exactly, incl. promotion row 82% missing from table (m4) | ✓ |
| weak-model replication (mckp 0.69, full 0.39, topk 0.595) | `s*-xflash.json` | 0.688/0.390/0.595 confirmed; mckp−full paired t=4.61 (p=0.02 plausible) | ✓ |
| weak-model zero-search | audit/multi-model-zero-search.md | **paper says "0/20 constraint-directed" — accurate but note literal zero-search is only 13/20; paper's framing is honest but compressed** | ✓ with compression |
| 593/593 ADDs; 281/281 ADDs | audit files + footnote | not independently re-audited from write logs (counted in audit files only) | ✓ as cited |

## Scores (per persona, then merged)

**method reviewer** — soundness 2.5/4 (F1/F2 unaddressed), contribution 3/4, clarity 3/4,
overall 5/10, confidence 4/5
**systems/empirical reviewer** — soundness 2/4 (denominator conditioning, cost accounting),
contribution 3/4, clarity 2.5/4, overall 4.5/10, confidence 4/5
**skeptical generalist** — soundness 2/4 (circularity partly definitional; ceiling-saturated
headline), contribution 3.5/4, clarity 3/4, overall 5/10, confidence 4/5
**domain reviewer** — soundness 3/4, contribution 3/4 (testbed + factorization are the kind
of artifact this community needs), clarity 3/4, overall 5.5/10, confidence 3/5

**Merged (max severity governs): overall 4.5/10 — reject in current form; potentially
accept after one more revision round.**

No fatal finding is unrepairable: F1 is mostly a reporting/analysis repair (the data
exists), F2 is partly a writing repair (the dissociation evidence exists but is
misplaced). Both are layer ≤1 defects, so polish remains prohibited per the gate rules.

## Convergence assessment

Round 3 verdict: **not yet converged.** Layer 0–3 defects remain open (F1, F2, M1–M6).
The delta from what a round-3 paper should look like: the verification hygiene is now
good (numbers recompute exactly; the orthogonal cells are real; honesty disclosures are
present), and what remains is concentrated in (a) statistical framing of the headline
zero-violation result, (b) the denominator/opportunity-structure analysis nobody has
done, (c) cost accounting uniformity, and (d) placement of the strongest evidence.
All repairs are cheap relative to another experimental round — except M4/M6, which need
real experiments.
