# Defense Gate — Round 6 Review (post-polish hostile pass, doctrine v0.3.0)

Object: `paper/main-v2.tex` (1562 lines, 27pp, polish-r1 applied). Round brief: r5
confirmed revision-converged (~7.0–7.5); the healthy expectation for this round is
*few findings*, and any finding count must be justified against (a) shallow review or
(b) nitpick inflation. Method: full hostile re-read of the polished text, line-by-line
inspection of the polish diff (`git diff 9e43304 31766fb`) as a first-class attack
surface, and independent recomputation of a sample of load-bearing numbers.
Personas run: **systems/empirical reviewer** (S), **skeptical generalist** (G),
**memory/LLM-agent domain reviewer** (D). Severity = max across personas; attribution
kept per finding.

## Summary of the paper (in the reviewer's words)

Memory systems are built and benchmarked as retrieval engines, but behavioral
constraints — rules the agent cannot know it doesn't know — are never searched for,
so retrieval quality is irrelevant for them. The paper shows this on a
programmatically verified coding-agent testbed (zero constraint-directed searches in
violation sessions, replicated across synthetic bed, weak model, and production mem0
in three storage forms), falsifies five sophistication mechanisms with named causal
mechanisms, audits mem0's write path (593/593 ADDs, never overwrites), factorizes
mem0's residual failure as *selection* rather than content form, and validates the
forced minimal architecture (static full-text injection of constraints, retrieval for
facts, edit-based consolidation) at the oracle ceiling over two longitudinal
variants, with the ceiling's statistical resolution (95% upper bound ~9%) disclosed.
A benchmark-ecology analysis explains why the literature missed this. The paper is
unusually self-aware: nearly every weakness a hostile reader can construct is already
named in the text with its evidence grade.

## What is done well / already calibrated

- The denominator section (§6.3) is the best piece of statistical writing in the
  paper: post-treatment opportunity counts disclosed per configuration, the
  worst-case bound argument explicitly labeled as a bound rather than a sensitivity
  analysis, and the inference load correctly placed on it rather than on
  non-significance at n=5.
- The primed-control section (§4.2) reports a loophole in *its own checker* that
  inflates the very number being interpreted — the opposite of hiding it.
- The binding stratification is now consistently refused as a rate estimate, in
  abstract, body, and table caption. The two-decisive-cells design of §7.5 is
  described with its actual orthogonality limits (letta cannot serve as the clean
  directive corner).
- Threats-to-validity leads with the strongest attack (authorship of the testbed)
  rather than with trivia, and names the missing mitigation (externally sourced
  rules) as required future work rather than a caveat.
- TellOnce positioning (§2) is the correct shape: complementary segments of one
  chain, plus the 55% external-validity bound turned against the paper's own
  binding claim.

## Verification trail (recomputed this round, against raw artifacts)

| # | Claim | Paper | Recomputed | Verdict |
|---|---|---|---|---|
| 1 | Compliance mean±sample-std, all 9 longitudinal configs | Tab. 3/4/5/6 | exact reproduction of every cell from `results/longitudinal/*-seed*.json` per-seed opportunity records (e.g. none 0.304±0.151→"0.30±0.15", mem0-inject 0.660±0.183→"0.66±0.18", mem0-directive 0.379±0.146→"0.38±0.15", mem0-inject-directive 0.549±0.144→"0.55±0.14") | **reproduces** |
| 2 | Cost ledger (Tab. cost) incl. v3 206k vs v1 244k = 16% | 206k±16k, 244k±21k, letta 279k±35k | exact per-seed means/stds from `usage.prompt` fields; 1−206/244 = 15.6% ✓ | **reproduces** |
| 3 | 593/593 mem0 write events are ADDs; 281/281 in directive configs | §7.2 + footnote | recounted from `.work/longitudinal-audit-mem0{,-inject,-directive}-seed*/history.db`: mem0+mem0-inject {ADD: 593, nothing else}; directive {ADD: 281, nothing else} | **reproduces exactly** |
| 4 | deploy-order directive selected 1/10, tmp-artifacts 0/10 | §7.5, abstract | `scripts/paper/audit_inject_directive.py` rerun: family counts and the selection audit match `audit/inject-directive-results.md` verbatim (directive-form numbers; the any-form keyword contamination is correctly *not* the number the paper uses) | **reproduces** |
| 5 | Fact table (Tab. facts) | 90±10 / 86±5 / 76±11 / … | `scripts/paper/recompute_fact_table.py` rerun: identical output including per-seed hit vectors | **reproduces** |
| 6 | Search intensity: letta 0.73, v1 2.2, mem0 1.27 per fact-use session | §7.4 | recomputed from facteval records: 0.73 / 2.20 / 1.27 exactly; none-family 11–12 fruitless searches confirmed (range across seeds 7.7–22.7, mean 12.6 — paper's "11–12" is a slight under-statement of the spread but within its sentence's intent) | **reproduces** |
| 7 | tmp-artifacts per-family violations in mem0-inject-directive 9/10, style-tool 1/16 | audit basis of §7.5 | exact per-family recount from raw JSONs | **reproduces** |

One inconsistency spotted inside the evidence chain (not the paper):
`audit/inject-directive-results.md`'s per-seed table for mem0-inject-directive lists
compliance 0.625/0.714/0.333/0.500/0.571 in seed order 7/11/23/42/99, which matches
the raw JSONs exactly — but the *opportunity counts* in that same doc row are
consistent only when read in sorted-file order. The aggregate (0.55±0.14) is correct
in both. No paper text is affected; noted here so the audit file is not later
misread. Minor documentation-level wrinkle, not a finding against the paper.

## Findings

### F1 — polish regression: "matched or exceeded retrieval even for known-unknowns" collides with the dichotomy's necessity claim — **major (L4→L3 boundary), persona G/D**

Pre-polish text (r5): "Injection beats retrieval even for known-unknowns when the
injection set is small — the dichotomy marks retrieval as *necessary* for facts, but
not superior." The polish pass downgraded the first half to "in this testbed,
injection matched or exceeded retrieval even for known-unknowns when the injection
set is small — though the advantage concentrates in procedural items and the seed
distributions overlap, so we read it as directional rather than settled" — and kept
the necessity sentence verbatim, now severed into its own sentence.

Two independent problems, both *created by the polish*:

1. **Unfalsifiability by construction.** "Matched or exceeded" is true under every
   possible outcome of the experiment: if injection wins it "exceeds", if it ties or
   loses within noise it "matched". The phrase carries literally zero evidential
   content beyond "we ran the experiment". The evidence underneath is real (v3 90%
   injects facts into L1; letta 86% at 0.73 searches/session, fewest of all systems)
   but neither number supports "matched or exceeded" as a comparative claim about
   injection *versus retrieval as pathways* — v1, the purest retrieval-for-facts
   configuration, scores *lower* (76%) than the injectors, so what the data actually
   show is the narrower, stronger, falsifiable claim: operational-detail injection
   beats retrieval for procedural/high-frequency items. The polish degraded a sharp
   claim into a tautological one. This is exactly the failure mode the downgrade was
   supposed to avoid — over-cautious wording that stops meaning anything.
2. **The retained necessity sentence no longer parses.** "The dichotomy marks
   retrieval as *necessary* for facts" is now contradicted by the sentence before
   it: PresenceMem-v3's L1 admission (the paper's own recommended architecture!) injects
   the high-frequency facts outright, and letta reaches 86% while barely retrieving.
   If injection "matches or exceeds" retrieval for facts, retrieval is not necessary
   — it is at most necessary for the long tail. The pre-polish juxtaposition was
   already tense; the split sentences turned a tension into an outright
   self-contradiction readable in one paragraph.

This is a polish-introduced defect at the language/defense boundary: the underlying
evidence is fine, but the written defense now contains a claim pair a reviewer can
quote against itself. Repair is cheap and local (rewrite both sentences as the one
falsifiable claim the data support — injection superior *for procedural/high-frequency
items*, retrieval carrying the long tail — or delete "matched or exceeded" entirely).
Severity **major, not fatal**: the mis-wording does not propagate into abstract,
contributions, or any load-bearing number; the factorization conclusions are
untouched. But it is the single new attack surface this round, and it sits in a
section a careful reviewer will read closely.

### F2 — polish regression: incomplete terminology unification — **minor (L4), persona D**

"minimal" → "PresenceMem" unification is incomplete. §7.5 body still reads "under
guaranteed presence (minimal's static prefix, letta's self-edited mixed-form core
block)" and "the dominant axis separating minimal/letta from mem0-inject" — the only
two surviving occurrences of the retired system name, in the same subsection, in the
paper's analytical climax. A reader meeting the system for the first time in §7 has
no way to know "minimal" is PresenceMem. Trivial fix, but it is precisely the class of
defect the polish pass was for, and it survived it.

### F3 — undisclosed language mixing in the write path — **minor (L1/L3), persona S/D**

Newly visible this round because the polish pulled attention to §7.5's quotes:
the released stores and injection logs are *Chinese-language* (mem0-directive stores:
`禁止用 isort…必须用 ruff`; injected mem0 lines: Chinese narrative), while Appendix B
says only that the consolidation prompt was "originally authored in Chinese" for
PresenceMem. The paper never states that the mem0-family experiments' extracted memories
are in Chinese — a fact visible in the artifacts and material to mechanism
interpretation: extraction form, directive detection, and embedding-similarity
selection all operate over Chinese text under an English template query
("project rules constraints requirements style formatting deploy procedures").
The selection failure the paper attributes to query wording and store churn is
*additionally* consistent with a cross-lingual embedding mismatch inflating the
selection bottleneck — the fixed English query retrieving from a Chinese store. The
paper does not need this confound to be false for its argument (the ceiling rows are
same-language), but a hostile reader can use it to argue the 1/10 and 0/10 selection
rates overstate the pathology of retrieval-mediated selection per se. One sentence
of disclosure (language of stores, language of injection query) plus one sentence of
scoping would close it. Minor because the direction of the confound *favors* the
paper's mechanism claim rather than undermining it — but disclosure is owed.

### F4 — cost-section rhetoric outruns its own correction — **minor (L4), persona G**

§6.5 correctly withdraws the write-path multiplier and labels the 3.2× ratio
"descriptive arithmetic, not an efficiency estimate" — then closes with the
unqualified aphorism "Memory is not a cost item but the conversion of wasted search
into completed work." Read at corner strength this sentence *is* an efficiency
claim, the very thing the paragraph twice disclaims. It is the last sentence of the
section, i.e., a corner position. Cheap fix: delete or scope it. Minor because the
quantitative framing is already correct; this is residue, not substance.

### F5 — residual structural items (not findings against this round; tracked residue)

- Corner-vs-body gap on the ceiling claims is *reduced* versus r4 but structurally
  present: abstract and contributions state "matches a human-maintained oracle at
  the observed ceiling" with the 9% upper bound disclosed in both — this is now
  calibrated corner strength, not a gap. No finding.
- Binding evidence remains thin (primed-control hit n=1; stratification confounded
  and correctly refused; letta/form-mixed). The paper's binding language is
  consistently conditional — verified in this read. Accepted residual, disclosed.
- Authorship threat, single model family, cold-start horizons, relaxation evidence
  n=5: all L0/L1, all named in limitations with their required future experiments.
  No layer-2–4 costume relapse detected this round.

## Convergence state

**revision-converged, confirmed after polish.** Layer histogram of this round's
findings: L0: 0, L1: 1 minor (F3, shared with L3), L2: 0, L3: 1 major (F1, at the
L4 boundary), L4: 2 minor (F2, F4). Fatal: 0. The single major is a polish-introduced
language-layer defect with a local repair; nothing in this round touches research
design, evidence sufficiency, or the narrative chain. Per the pipeline doctrine,
polish-level repair of F1/F2/F4 plus the F3 disclosure sentence is legal without
re-opening the defense gate; if F1 is repaired by deletion/rewrite as suggested, no
re-verification beyond reading the diff is needed. Score estimate: unchanged,
~7.0–7.5, with the residual deductions unchanged in kind (single model family,
authorship, statistical power) and now joined by one self-inflicted but repairable
language defect.

## Anti-inflation / anti-shallowness statement (required by the round brief)

This round found one major and three minors. The shallowness defense is the
verification trail: seven load-bearing quantitative claims were independently
recomputed end-to-end from raw artifacts (not the paper's own aggregations) and all
reproduced, including three spot-checks chosen adversarially (the ADD-only write
audit, the selection counts, and the search-intensity asymmetry) — these are the
numbers a fabricating or careless paper would most likely get wrong, and they are
exact. The hostile read covered the full polished text plus the polish diff as a
diff. The fewness of findings is therefore evidence about the paper, not about the
review. Conversely, four candidate findings were *rejected* as inflation before
writing: (a) "oracle 46% vs none 40% is nearly overlapping" — already scoped in the
caption; (b) "pooled 31/31 vs per-seed rates is micro/macro confusion" — §6.3
discloses both units explicitly; (c) "0.30±0.15 vs pooled 11/36=0.306" — mean of
per-seed rates vs pooled micro-rate, both legitimate, paper uses the declared
convention consistently; (d) "mem0-inject 0.66 aggregates family-confounded" —
that confound is the paper's own §7.5 analysis. Rejecting these is the reviewer's
evidence that the finding count is demand-driven, not quota-driven.

## Meta-report on doctrine v0.3.0 (requested by the round brief)

*What constrained the finding count, absent the v0.2 counter-measures checklist?*
Honestly: three things, only one of them doctrinal. (1) The convergence doctrine
itself — the explicit statement that hostility descends into layer 0–1 and that
score trajectories are non-monotone by design. This did real work: it licensed me
to *not* re-prosecute the authorship threat and the thin binding evidence as new
majors, because the doctrine frames them as the irreducible research residue rather
than as fresh defense failures. That is a genuine behavioral effect of the positive
framing. (2) The verification trail requirement — "severity tags are ungrounded"
without it. Having recomputed seven claims and watched them all reproduce, the
evidentiary basis for suspicion evaporated; you cannot write a hostile finding about
numbers you personally verified. This is the strongest anti-inflation mechanism in
the skill and it is *positive* (produce verification) rather than negative (don't
inflate). (3) Non-doctrinal: the round brief's explicit warning that a large finding
count would itself be evidence of inflation. That is the pipeline doing the work,
not the skill.

*Did "judge publishability, not produce findings" change the review, or is it
findings-wrapped-in-positive-language?* Mostly the former, with one honest
qualification. The publishability frame changed *where I spent effort*: the majority
of verification effort went into confirming strength (the recomputation table, the
audit of what is done well) rather than into prospecting for defects, and the
anti-inflation statement exists because the doctrine demands the negative space be
argued for, not just absent. A v0.2-style review would not have documented the four
rejected candidate findings; documenting rejection is the positive frame's actual
output. The qualification: at the moment of reading, the cognitive motion is still
hostile — you read looking for the cheapest rejection argument, because that is what
"judge at corner strength" operationally means. The v0.3 positive framing does not
change the *search*; it changes the *disposition* of what the search surfaces —
rejected candidates must be argued away explicitly instead of either inflated or
silently dropped, and verified strengths must be written down with the same rigor
as findings. My honest assessment: the doctrine works as designed for exactly this
gate at exactly this convergence stage (late-round, high-quality draft). It is
untested by this round — and this is the important caveat for v0.4 — on an
early-round draft dense with real defects, where "produce findings" and "judge
publishability" may be operationally indistinguishable. The risk v0.4 should watch
is not re-inflation but *over-leniency drift*: a reviewer who internalizes "few
findings expected" as a target rather than a prediction. The verification trail is
the only load-bearing defense against that, and it should survive any future
simplification of the skill.
