# Story Gate Review — r3 (post-polish regression audit: did the surgery cut the skeleton)

- Target: `paper/main-v2.tex` (1562 lines, polish commit 31766fb applied on top of story-r2-passed 9e43304)
- Date: 2026-12-05
- Inputs: `audit/reviews/story-r2.md` (pass, 3 residual findings), `audit/reviews/polish-r1.md` (the surgery specification), `git diff 9e43304..31766fb` (the surgery itself, 271 diff lines), `audit/storyline-v2.md`
- Mode note: regression audit, not a fresh design review. The object is the *delta*: polish-r1's license was downgrade-direction calibration, sentence splits, terminology unification, and density cuts — none of which is supposed to touch narrative structure. This audit verifies that license was not exceeded in effect even where it was not exceeded in intent. Four assigned checkpoints plus a full-diff regression scan.

---

## Verdict

**pass**

The polish surgery did not damage the narrative skeleton. All four assigned checkpoints come back clean or better-than-before; the diff contains zero story-level regressions; the two genuine defects found are cosmetic seams *introduced* by the splits (one dangling reference in the abstract) or pre-existing borderline wording the polish neither caused nor worsened. No finding rises to revise-story; nothing anywhere near restructure. Story-r2's structural verdict stands unchanged, and two of its three residual findings (F1, F3) are now verified repaired — the repair quality is correct, not merely present.

## Checkpoint 1 — abstract reading order after the monster-sentence splits

**Verdict: still a causal chain, not a parallel list.** Reading order now runs: retrieval-framing problem → zero-search measurement (root cause: the query is never conceived) → compliance tracks injection (central measurement) → falsification of five mechanisms ("We then falsify") → production write-path audit reproducing the signature → independent validation of the injection mechanism → residual-gap factorization (selection, not form) with the binding stratification as a self-hedged concession → convergent architecture validation → ecology diagnosis → artifact release.

Three things preserve the causal character after the splits:

1. **The load-bearing connective phrases survived the knife.** "We then falsify" (temporal-causal), "and injection logs show why" (evidence-to-mechanism), and above all "The minimal convergent architecture *these constraints force*" — the phrase that makes the validation beat a consequence of the falsification series rather than an item in a list — all survive verbatim. The M3/M4 splits cut *within* beats, not at the dependency joints.
2. **The stratification sentence is now a free-standing negative** ("directionally consistent … but … we do not read it as a rate estimate"). This is the correct corner pattern — a hedged concession, not a load-bearing claim. Because the body's binding conclusion explicitly *does not* rest on this stratification (L1216: "rests on the ceiling architectures and the primed-control hit, not on the pooled ratio"), the abstract giving it no positive role is corner-body synchrony, not weakness. The polish import of the body's own hedge is exactly what story-r2's corner-consistency test asks for.
3. **Each beat answers the question the previous beat raises**: measurement raises "is it all memory or just retrieval-first?" (answered by falsification + production audit), audit raises "why does partial injection fail?" (answered by selection factorization), factorization raises "what does this force?" (answered by the convergent architecture). A parallel list has no such question-answer pressure; this abstract retains it.

**One split-introduced seam (finding N1, minor)**: the sentence "The core-memory architecture validates the injection mechanism independently" now stands alone — and its referent is *dangling*. The abstract never names letta/MemGPT or explains what a core-memory architecture is; pre-split, the clause was embedded in a longer sentence where "while" subordination muted the reference problem. Post-split the definite article has nothing to bind to. This is the predictable cost of sentence-split surgery — cohesion is carried by syntax, and splitting syntax orphans references. One-clause repair ("The core-memory architecture of MemGPT/letta validates…") or reorder after the audit sentence; cosmetic, does not block.

## Checkpoint 2 — canonical placement of the write-path exclusion (the readability tradeoff)

**Verdict: the tradeoff was adjudicated correctly; the cost table is fully readable.** The pre-polish draft carried the exclusion statement three-plus times near-verbatim. Post-polish state:

- **Canonical statement**: §testbed L267–269, with forward pointer — correct location, since the exclusion is a *methods* fact (what is metered), and §3 is where measurement design lives.
- **tab:cost caption**: retains its own compressed exclusion note ("excluded for every system alike and are not meterable from the released artifacts; no claim in this paper uses them").
- **§cost body**: compressed to one clause plus cross-reference ("with write-path calls excluded for every system alike as stated in Section~\ref{sec:testbed}").

The narrative-layer question — does the cost-table reader need this information *at the table*? — answers yes, emphatically: the entire fairness logic of the cost comparison (and the withdrawn 3–5× write-path claim against letta, retracted two paragraphs later in the same subsection) is meaningless without knowing write-path costs are excluded *uniformly*. But the information is not missing at the table: it is in the caption, which is precisely where table-reading context belongs, and the body's compressed cross-reference restates the fact in one line. What was deleted was the *third verbatim full-length restatement*, not the information. The canonical-statement rule's cost (a reader who skips captions and reads only body text must follow one cross-reference) is small; the benefit (no contradictory-drift surface across three copies of one sentence — a species of defect this paper has already suffered once in the fact-table variance mis-copy) is real. Correct adjudication.

The other two deletions check out the same way:

- **local-edit**: the deleted closing sentence of §overwrite was a trailing summary of a contrast the subsection's *opening* already carries ("Section sec:architecture required that supersession be a local edit over fully visible state. Auditing Mem0's write history … shows what happens when it is not"). The §6-requirement → §8.2-payoff forward loop — the load-bearing narrative device story-r2 flagged as F3-adjacent — is intact because the opening frame, not the deleted tail, is what pays it off. Clean cut.
- **oracle-row**: the caption carries the full explanation; the body compresses to a cross-referenced one-liner. Table-first readers are served; text-first readers lose nothing. Clean cut — with one pre-existing borderline the polish neither caused nor fixed, see N2.

## Checkpoint 3 — the "injection beats retrieval" downgrade and the three-finding structure of §facts

**Verdict: the structure stands; the downgrade repaired a drift defect rather than creating one.** The finding's narrative function was never the *strength* of the superiority claim — it is the *direction* of letta's violation of the dichotomy. The evidence bearers are untouched: core-memory placement of operational details, 0.73 searches per session (fewest of all systems), the procedural-item concentration. What changed is the verdict word: "beats" (an effect-size claim the n=5 overlapping distributions cannot carry) became "matched or exceeded … directional rather than settled." Critically, the synthesis sentence — "The dichotomy marks retrieval as *necessary* for facts, not superior" — survives verbatim, and that sentence is the actual refinement of the dichotomy: a claim about the dichotomy's logic, not about effect size.

The three-finding architecture is intact and now internally consistent in a way it was not before: pre-polish, finding 2 was strong in §facts ("beats"), non-claimed in the tab:facts caption, and hedged in §discussion ("directional indication, not a settled fact") — the same claim at three strengths, which is precisely the drift-type uneven-hedging defect class. Polish aligned all three at the weakest honest strength, which is the correct direction (evidence gate capped this at n=5, overlapping per-seed distributions). The refinement-evidence role is undiminished because the downstream consumers — the Discussion's spectrum/learnable-boundary paragraph and the v3-routing falsification — cite the *mechanism* (injection placement), never the effect size.

## Checkpoint 4 — corner-body hedging consistency after the splits

**Verdict: consistent; the abstract is negative-hedged and the intro contributions match it.** Systematic pass over both corners:

| claim | abstract | intro contributions | body | verdict |
|---|---|---|---|---|
| ceiling/oracle-match | "observed ceiling", "95% upper bound ≈9%" | identical hedges in contribution 4, incl. surface line-presence + semantic-drift invisibility | §denominator | aligned |
| binding stratification | "directionally consistent … we do not read it as a rate estimate" | not mentioned at all (correctly — it is not a contribution) | rests on ceiling + primed hit, not the stratification | aligned |
| zero-search | denominator-scoped ("in violation sessions", synthetic + production) | same scoping in contribution 1 | four replication settings enumerated | aligned |
| fact-side refinement | absent from abstract (correct — sub-threshold for corner) | absent from contributions | directional in §facts and §discussion | aligned |
| cost/16% | carries write-path-exclusion parenthetical inline | contribution 4 says "descriptive arithmetic" | §cost | aligned |
| single-round/pilot flags | "flagged as such" inline in abstract | contribution 2 carries no strength inflation | §granularity/§catalog carry the caveats inline | aligned |

No corner states any claim stronger than its body. The one unhedged thesis sentence — intro L94 "compliance tracks injection, not sophistication" — is the paper's defended qualitative claim, scope-limited by its surrounding dichotomy preview, and matched by the abstract's equivalent sentence at the same strength. That is a thesis statement doing its job, not a hedge violation.

## Regression scan of the full polish diff (beyond the four checkpoints)

- **F1 verified repaired and the repair is correctly scoped**: L92 now reads "the fact-reachability half of the problem — the half agents can largely handle on their own." The scoping story-r2 demanded is present ("fact-reachability"); residual "largely handle on their own" is defensible against the fact table (retrieval-centric systems reach 68–72% vs a 40% floor — retrieval *works* for facts, lossily, which is exactly what the body claims). No longer reviewer-quotable as a contradiction.
- **F3 verified repaired**: §6 now opens "motivate four requirements (three derived there, one stated as a design commitment whose evidence payoff comes later)" — the forced/stipulated distinction story-r2 prescribed, in almost exactly the prescribed form. The honest internal labeling now matches the opening verb.
- **F4 forward-clause still absent** (§5.5 does not pre-announce that the falsified v1 will star in §7) — but story-r2 classified this as optional, and the terminology unification (PresenceMem-v1/v3 now consistent across body, captions, and appendix) materially reduces the seam's cost: the reader can at least *track* the variant across sections without a naming collision. Residual, optional, unchanged status.
- **Sentence splits in §packing, §primed-control, §factorization, §probation**: all cut at claim boundaries, none at logical joints. The packing split actually *improves* the beat — "A knapsack without a binding budget is a classifier" now stands alone as the aphorism it always was. The only split casualty anywhere in the diff is the abstract's dangling "core-memory architecture" (N1).
- **Terminology unification is a positive narrative event**: pre-polish, "minimal" in tables vs "PresenceMem" in text forced the reader to perform an undocumented merge; the convergence story depends on variant-tracking across §5.5/§7/§8/appendix. Unification is story-relevant, not cosmetic.
- **No killed beat was re-inflated; no hedge was weakened anywhere in the diff.** Downgrade-direction license honored in effect, not just intent.

## Findings

### N1 — minor — abstract — dangling referent introduced by the M3 split
"The core-memory architecture validates the injection mechanism independently" — the abstract never names letta/MemGPT or defines core memory; the definite description has no antecedent. Pre-split the clause was syntactically subordinated and the reference problem was muted. **Introduced by the polish surgery** — the only such defect found. Repair: one clause ("of MemGPT/letta") or fold back into the preceding sentence with a comma. Does not block; cosmetic.

### N2 — minor (pre-existing, out of polish scope) — §facts oracle-row sentence says "confirming"
L1126–1128: the oracle row "reflects the bare retrieval pathway — *confirming* that fact-class competence is carried by the store plus retrieval rather than by injection." The caption of the very same table disclaims exactly this reading ("the oracle–none gap cannot be read as the value of retrieval alone"). The body sentence's logic is the dissociation (injection-without-fact-store scores low), which is sound — but "confirming" is stronger than a compressed, ceiling-floor-confounded measurement warrants, and it sits one paragraph away from its own disclaimer. Not caused by polish; flagged because the polish pass compressed this sentence without noticing the verb. Optional one-word fix ("consistent with").

### N3 — observation, not defect — contribution order vs section order inversion (pre-existing)
The contribution list and the abstract both order production-audit (C3) before validation (C4); the section order enacts validation (§7) before audit (§8). Both orderings are defensible — the corner order is the *logical* dependency (the audit sharpens what validation must show), the section order is the *epistemic* one (validate the vehicle before comparing it) — and story-r2 already approved the enacted order. The mismatch between claimed arc and enacted arc is benign because §8 opens with the sharp prediction that re-establishes the logical order inside the text. Noted here only because the retrospective extraction protocol requires the comparison; no action.

## Positive findings

1. **The splits preserved causal joints while cutting claim clusters** — the two monster sentences were the highest-visibility text in the paper, and the surgery correctly identified that their vice was assertions-per-breath, not logical structure; the structure was carried out of the surgery intact.
2. **The downgrade direction was uniform**: every strength change in the diff is weakening-to-match-evidence, which means the subtraction arc's core asset — a paper whose evidence discipline is visible in its prose — was *strengthened* by the polish pass, not merely preserved.
3. **Corner-body synchrony is now tighter than at story-r2 time**: the M1/M2/S1 drift repairs eliminated the last uneven-hedging instances story-r2's corner audit did not catch (they were defense-round artifacts, now gone).

## Retrospective extraction (protocol-required summary)

Extracted storyline: measurement of the retrieval gap (zero-search) → forced dichotomy → falsification matrix → convergent architecture as endpoint → longitudinal validation → production mechanism audit → refined pathway×presence factorization → ecology diagnosis. Intro arc predicts: static full injection of constraints, retrieval for facts only, no catalogs/summaries. Prediction test (run at the intro before reading method sections): the intro's dichotomy *does* predict full verbatim injection and binary admission — including the non-obvious consequence that there is nothing to optimize — and §4–6 confirm it. Claimed arc vs enacted arc: one benign inversion (N3). Subtraction-arc integrity: intact post-polish; no comparative-superiority framing against competitors anywhere in the diff; v3-vs-v1 "improvement" language is intra-system and scale-scoped. Smooth-world test: tension and failure remain the organizing principle (five falsifications, honest negatives in §facts, the checker-loophole confession, the withdrawn 3–5× claim).

## Required changes

None blocking. Optional, both cosmetic: N1 (one clause in the abstract), N2 (one word in §facts).

---

## Friction notes for the skill author (per family convention)

1. **Regression-audit mode needs its own checkpoint derivation rule.** This review's four checkpoints were hand-assigned by the delegator, but they follow a generalizable pattern: for each edit class in the upstream gate's license (split / delete / downgrade / rename), derive the narrative-risk question it raises (cohesion / readability-at-point-of-use / refinement-evidence / corner consistency). The skill should state that pattern so the checkpoints are derivable rather than delegated.
2. **Sentence-split surgery has a characteristic wound the polish gate does not check: orphaned definite references.** Cohesion in dense scientific prose is carried by subordination syntax; splitting at claim boundaries orphans "the X architecture"-type referents. This is a story-gate findable (it happened here exactly once, in the highest-visibility text) — worth listing in the hiding-places as the polish-interaction failure mode.
3. **The positive prediction test degrades in regression mode.** When the task is "did surgery X damage the skeleton," the auditor already knows the method before reading the intro; the test survives only as a disciplined pause-and-predict at the intro boundary. The skill might specify a weakened regression-mode form: predict not the method but *which sentences the edit class should not have touched*, then verify.
