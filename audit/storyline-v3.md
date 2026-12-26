# Storyline v3 — re-grounding to discovery-driven structure

- Date: 2026-12-05. Author: lead (paper-advisor first service, macro stratum).
- Status: v3.1 — amended per delegated macro review (zero fatal, four majors, all absorbed in-design below). Amendments are marked [AMEND a–d].
- Supersedes: storyline-v2 where they conflict; inherits all evidence caps and calibration decisions (evidence-r1/r3, positioning-r3, defense-r1–r6) unchanged — this redesign moves no number, drops no experiment, weakens no claim.
- The single operation: **narrative ownership transfer**. Every experiment keeps its data and loses its provenance frame ("we tried X; it died"), gaining instead a logical frame ("thesis predicts X fails because M; experiment tests this"). Re-grounding per the timeline-fossil doctrine: hypotheses are anchored to the theory, not to what the authors once believed.

## 0. The honesty audit that shapes the design

Predictions were split by whether they derive from the thesis *without looking at
experimental outcomes* (checked 2026-12-05, before writing):

Each prediction is stated in two parts [AMEND a]: a **definitional core** (what
follows from the dichotomy alone) and an **empirical scope claim** (the auxiliary
premise that makes the core bite in deployment — itself falsifiable, itself
tested). The split closes the escape hatch "then it wasn't really uu": the
circle is impossible because the scope claim is independently observable.

| id | prediction (core + scope) | derivable a priori? | refutation condition [AMEND a] |
|----|-----------|--------------------|--------------------|
| P-a | CORE: uu content cannot be searched for (definitional). SCOPE: behavioral constraints in deployment actually occupy the uu cell — agents do not conceive them as missing knowledge | core YES definitional; scope is THE empirical claim the zero-search tests | violating agents issue constraint-directed searches at rates comparable to fact-directed searches. The primed control is the discriminating instrument: it isolates conception from propensity on the same agents |
| P-b | CORE: retrieval-pipeline quality cannot improve compliance for content never searched for (quality × zero use = zero). SCOPE: the uu cell is non-empty in practice | YES conditional on P-a | retrieval-quality improvements lift constraint compliance without any injection change |
| P-c | DIRECTION: partial-information mechanisms fail for uu content. MECHANISMS: not derivable — three different causal stories, discovered by experiment | direction YES, mechanism NO | any partial-information mechanism (summary/pointer/catalog) matches full injection on uu compliance |
| P-d | CORE: where constraint volume is small relative to budget, the loading problem has no scarcity and degenerates to classification. SCOPE: real deployments inhabit the non-scarce regime (few, small constraints per project) | derivation YES a priori; applicability of the regime is empirical and stated as such BEFORE the evidence in §5.4 [AMEND a] | budgeted optimization beats full injection in non-scarce regimes; or real projects accumulate constraint volume that binds the budget |
| P-e | CORE: a write path that violates the operational presence invariant — supersession as local edit over fully visible state [AMEND b: the invariant is imported into the prediction statement itself, defined without reference to outcomes] — cannot sustain compliant behavior at ceiling. SCOPE: production extraction pipelines violate the invariant | YES once the invariant is operationally stated; circular only if the invariant were defined by its compliance correlate, which this amendment forecloses | a non-overwriting extraction write path reaches ceiling compliance over longitudinal horizons |

Forbidden move throughout: presenting a post-hoc mechanism as an a priori
derivation. Where the two-layer form applies (P-c), the text must keep both
layers visible: the predicted direction AND the experimentally discovered
mechanism — the discovery is itself a contribution (pointer ambiguity, catalog
effect are newly named phenomena).

Voice discipline [added after timestamp audit]: predictions are asserted in
LOGIC, never in TIME. The paper may say "the theory predicts X" (a logical
entailment, true regardless of when anyone noticed); it may never imply "we
predicted X before measuring it" except for the experiments that genuinely
postdate axiomatization (production audits, primed control, missing-cell).
The safe register throughout: experiments "test", "confirm", "sharpen", or
"are consistent with" predictions — chronology is simply never invoked.

## 1. The thesis, final form

> Memory content splits by retrieval-reachability. Known-unknowns — the agent
> knows it lacks them — are served by retrieval tools. Unknown-unknowns — the
> agent does not know it lacks them — are unreachable by any retrieval
> improvement, because retrieval requires conceiving the search. Compliance
> with behavioral constraints therefore tracks guaranteed presence, not
> retrieval quality; and memory loading, in the regime where constraints are
> few and small, is a binary classification problem, not an optimization.

One spine. v2 scattered it across P2 (measurement), P3 (scaffolding), P4
(implication); v3 makes it the trunk everything hangs from.

## 2. The causal chain

```
S1 INVERSION     Practice converged on injected rule files; academic memory
                 systems are validated as retrieval pipelines. One side is
                 wrong about what memory is for — and the disagreement is not
                 tunable, it is about the object itself.
   │
   ▼
S2 THESIS        Retrieval-reachability dichotomy (above). [theory, testable]
   │
   ▼
S3 PREDICTIONS   P-a zero search · P-b retrieval-quality invariance ·
                 P-c partial-information failure (direction) ·
                 P-d degeneracy to classification · P-e write-path invariance
   │             ══ stated BEFORE any system or experiment; each carries its
   │                derivation; derivations cite no measurements ══
   ▼
S4 INSTRUMENT    Behavioral testbed: constraints that are true uu,
                 programmatic verification, attribution logging. The instrument
                 exists because the predictions are behavioral, not recall-based.
   │
   ▼
S5 TESTS         Every experiment enters as the test of a prediction:
   ┌ P-a, P-b → retrieval-gap gradient (none 0.22/sparse 0.63/gated 0.98) [C01,C02]
   │             + zero-search audits ×4 replications + primed control
   ├ P-c       → granularity ladder (pointer ambiguity) [C05], summary ablation [C04],
   │             catalog pilot [C06,C07] — mechanisms reported as discoveries
   ├ P-c/P-b   → decoy poisoning [C03]
   ├ P-d       → knapsack reinvents gating [C08], label-free plateau + dynamic
   │             adaptation hurts [C11], routing axis [C24] — framed as
   │             confirmation that within-class variation is noise,
   │             cross-class variation is everything
   └ P-e       → mem0 floor despite storage [C17], 593/593 ADDs [C19],
                 directive-form partial rescue [C18], letta core-memory
                 convergence [C20] — production write paths tested against
                 the presence invariant
   ┌ P-a+P-b    → cross-system ordering: compliance tracks injection presence
   │  combined    across four architectures, not sophistication [C21] — the
                 gradient pattern as the joint test of the search-invariance
                 pair [near-orphan fix per review]
   │
   ▼
S6 CONSTRUCTIVE  The dichotomy is not only destructive: the binary classifier
   HALF          it predicts is buildable. PresenceMem as minimal instance —
                 full-text scope-split injection + append-only fact store +
                 edit consolidation — matches oracle over 375 sessions [C12],
                 zero silent rule loss [C13], relaxation propagates [C14],
                 cost converts wasted search into compliant work 3.4× [C16].
   │
   ▼
S7 BOUNDARY      Ceiling saturation (what the testbed cannot distinguish);
                 bandwidth-regime degeneration [C27]; scarcity regime where
                 classification re-becomes optimization; benchmark ecology
                 blindness [C26,C28]; promotion economics unmeasurable [C31].
```

Dependency test: S2 predicts the shape of S5's every subsection AND the design
of S6. S4 exists because S3's predictions are about behavior, not recall —
instrumentation follows from theory, not vice versa. This is the inversion of
v2's provenance logic.

## 3. Section-by-section mapping (v2 → v3)

### §1 Introduction — smaller rewrite than feared
- Keeps: CLAUDE.md inversion opening (it IS S1 — the theory's birth certificate).
- Changes: the thesis now appears in §1 *as a thesis* (one paragraph, after the
  inversion), with the five predictions enumerated compactly — each in its
  core+scope split, each with its refutation condition in one clause. This
  enumeration is where the paper's falsifiability lives; a reviewer asking
  "what would refute this" must find the answer in §1, not in a rebuttal.
  [AMEND a]
- The contribution list re-anchors [AMEND c]: contributions are (1) **a
  predictive theory of memory content — the retrieval-reachability dichotomy
  stated as one axiom generating five falsifiable predictions** (the novelty is
  the generative use: nobody in the nearest literature states the dichotomy as
  a theory with derived predictions; the vocabulary lineage to decision-theoretic
  unknown-unknowns is explicitly conceded), (2) its tests including newly named
  mechanisms, (3) the constructive validation, (4) the instrument. The dichotomy
  simpliciter is NEVER claimed as the novelty — BRIDGE independently reached
  adjacent premises, and contribution 1 must be phrased so that this convergent
  priority strengthens rather than scoops it. v2's "falsification matrix"
  framing demoted inside contribution 2.
- Primed control elevated [review recommendation]: it is the single piece of
  evidence surviving the unfalsifiability attack (isolating conception from
  propensity on the same agents) — §1 names it in the prediction enumeration
  and the abstract treats it as a headline result alongside zero-search.
- Forbidden: origin story, "we initially", experiment counts, line counts.

### §2 Background — nearly unchanged
- Keeps: positioning paragraphs (LoCoMo-Plus, PROCEDURES.md, supersession-aware).
  These are literature anchors — exactly where the timeline-fossil doctrine says
  hypotheses should be re-grounded. Minor: the dichotomy's intellectual neighbors
  move here (Rumsfeld vocabulary, decision-theoretic unknown-unknowns) so §4 does
  not carry both definition and positioning. [AMEND c] The relocation MUST carry
  an explicit lineage concession — one sentence acknowledging the vocabulary
  predates this work in decision theory and public discourse — or a reviewer
  will write it with worse framing. The delta stated here is precise: prior art
  uses the vocabulary as taxonomy or design motivation; none states it as a
  theory generating falsifiable behavioral predictions.

### §3 Testbed → reframed as "The instrument the predictions require"
- Content unchanged. New framing paragraph at head: the predictions are
  behavioral (search-or-not, comply-or-not), therefore recall benchmarks cannot
  test them, therefore this instrument. Instrument justified BY the theory —
  the v2 order (instrument first, theory later) reversed.

### §4 The retrieval gap → "The first tests: search never happens"
- v2 section survives with internal reordering already present; the head gains
  P-a/P-b statement and derivation (short, no measurements in derivation).
- The primed-control subsection stays — it is the sharpest test of P-a's
  conception-vs-propensity distinction.
- The dichotomy subsection SHRINKS: definitions move to §1/§2; here only the
  measurement-interpretation link remains.

### §5 Falsifying sophistication → "Partial information and the cost of sophistication" — the largest rewrite
- Section frame rewritten: not "five mechanisms, five deaths" but "the thesis
  predicts the direction; the experiments reveal the mechanisms — three of them
  newly named".
- §5.1 granularities: opens with P-c direction derivation (one paragraph),
  then ladder evidence, then pointer-ambiguity mechanism explicitly labeled
  *discovered, not derived*.
- §5.2 catalog: same two-layer form. Pilot calibration sentences unchanged.
- §5.3 decoy: reframed as the P-b boundary case — retrieval quality degradation
  shows bandwidth and compliance DO couple when the content is ku-adjacent;
  this sharpens rather than weakens the dichotomy (the decoy attack works on
  the retrieval path, which is precisely the path uu never uses).
- §5.4 knapsack: becomes "the degeneracy confirmed": opens with P-d derivation
  INCLUDING its regime scope stated BEFORE the evidence [AMEND a execution
  detail — scope-first ordering is what keeps the derivation honest], then
  C08/C09/C11 evidence.
- Provenance [AMEND d, then CORRECTED against the file timestamps]: the
  nostalgic provenance sentence stays deleted from §5.4. The disclosure added
  in limitations/footnote must NOT be the original draft's "predictions were
  formulated before the experiments" — timestamp audit (2026-12-05) shows that
  sentence would have been literally false for the older experiments
  (granularity/catalog/knapsack falsifications predate the axiomatized theory),
  though it is literally true for the newer ones (mem0/letta write-path audits,
  primed control, missing-cell — all run after axiomatization, several in
  response to review or theory implication). The honest sentence is therefore
  about the MIXED epistemology, and it is methodologically stronger than the
  false uniform one: "The theory was axiomatized midway through the empirical
  program: the predictions of §1 retroactively organize the earlier
  falsification experiments, while the production-system audits, the primed
  control, and the missing-cell test were designed under the theory." One or
  two sentences, no knapsack romance. This converts a concealment risk into a
  demonstration of the theory's generativity — a theory that only reorganizes
  the past is a just-so story; one that also produced new experiments with
  non-obvious outcomes (zero-search replicated on a production system it had
  never seen) did predictive work. The retroactively-organized half must then
  be careful everywhere in framing: those experiments are consistent-with and
  discriminating-for the theory, never "predicted-then-confirmed".
- §5.5 routing axis: reframed as confirmation of P-d's shape — within-uu-class
  variation (semantic routing) is noise, operational criticality (the class
  boundary itself) is the only feature that matters. This is the strongest
  re-grounding win: v1/v2/v3 arc stops being project history and becomes a
  controlled test of which feature the classifier needs.

### §6 Architecture → "The constructive half"
- Content nearly unchanged. Frame changes: not "convergent endpoint of
  falsification" but "the minimal instance of the predicted classifier".
  Requirements derivation now cites S3 predictions, not §5 deaths. The v2
  dependency (P8 retroactively validating P6) preserved as: §8's write-path
  audit tests P-e on production systems, PresenceMem's write path satisfies the
  invariant by construction.
- Compression-timing paragraph unchanged (v2 discipline already correct).

### §7 Longitudinal validation — unchanged content
- One framing sentence added at head: this tests the constructive half, not
  the theory — ceiling saturation honestly framed as what it is (the instrument
  cannot distinguish good injection architectures), which is why §8 matters.

### §8 Mechanism audit → "Testing the invariance on production systems"
- Already substantially in this shape (P-e tests). Edit: explicit P-e statement
  at head (with the operational invariant per AMEND b); mem0/letta/fact-race
  subsections re-anchored as invariant tests.
- §8.4 fact-race gains one framing sentence [review exploitation]: the closer
  race on fact-class memory is itself a discriminating confirmation of the
  dichotomy — facts are ku content, where retrieval DOES work; the theory
  predicts the gap should narrow exactly there, and it does. What v2 presented
  as an honest complication becomes a prediction confirmed.
- §8.5 LongMemEval paragraph unchanged (already honest).

### §9 Benchmark ecology — unchanged
- Already discovery-shaped (why the blind spot persisted).

### §10 Discussion — one structural change
- The 8-line knapsack reconciliation paragraph (expected-value bimodality,
  C10 weak): **moves to §5.4 as its closing paragraph** — it IS the analytic
  shape of P-d's degeneracy argument, so it belongs with the prediction, not
  in the graveyard shift. Discussion loses nothing.

### Abstract — full rewrite
- Current abstract is audit-shaped (numbers about process). New abstract:
  inversion → thesis (one sentence) → sharpest evidence (zero-search across
  synthetic and production systems; 593/593) → constructive validation
  (oracle-matched, cost conversion) → boundary honesty one clause.
  Audit-trail numbers (375 sessions, opportunity counts) stay only where they
  carry consequences; process numbers (seeds, denominators) demoted to body.

## 4. What does NOT change (explicit, so review can check)

- Every number, table, figure. Every calibration hedge (pilot qualifiers,
  saturation caveats, missing-cell disclosure). Every citation including BRIDGE.
- Evidence caps: no claim strengthens. C04/C06/C07 pilot framing intact.
  C18 missing-cell disclosure intact. C25/C26 LongMemEval honesty intact.
- §3 testbed content, §7 content, §9 content, appendices.

## 5. Risks the review must specifically attack

1. **Retrofitted prediction** — does any derivation secretly cite its outcome?
   Test: strip all numbers from S3; do the derivations still stand? (I checked;
   reviewer must independently verify.)
2. **Lost evidence** — does any experiment fail to find a logical home and get
   silently dropped? Test: map all C01–C34 into the new sections; orphans are
   findings.
3. **Weakened hostility-resistance** — v2's defense convergence was earned
   against the OLD frame. Does the predictive stance create NEW attack surface
   (e.g., "your theory is unfalsifiable because every failure is re-described
   as confirmation")? The answer must be: P-a/P-b/P-d/P-e can each be false in
   observable ways — the text must say how, per prediction.
4. **The primed-control's position** — is it now orphaned (it tests propensity
   vs conception, a refinement of P-a rather than P-a itself)? Decide placement.
5. **Contribution list integrity** — does the theory-first framing overclaim
   the dichotomy's novelty against LoCoMo-Plus/procedural-memory prior art?
   The positioning paragraphs in §2 carry this weight; review must check the
   delta statements still hold under the new centrality.

## 6. Scoring snapshot (macro dimensions, pre-review baseline)

- problem-method prediction strength: 8 — inversion genuinely predicts
  behavioral measurement [evidence: S1→S4 chain]
- thesis unity: 9 post-redesign (was ~6 in v2's scattered form) [evidence: §1 above]
- novelty in-chain: 6-7 — unresolved until review weighs prior-art delta under
  the theory's new centrality [evidence: risk 5 above]
- boundary honesty: 8 — saturation/scarcity-regime/arena boundaries carried
  in-chain [evidence: S7]

## 7. Meso-stage amendments (2026-12-05, post-review)

Evidence inventory changes discovered during meso audit; all strengthening the
predictive frame, none altering the skeleton:

1. **C08 RESOLVED by re-analysis** (no new experiments): deterministic solver
   replay across seeds 1-10 @ budget 300 — composition perfectly class-separated
   (CONSTRAINT/CORRECTION always FULL, FACT always POINTER, zero leakage).
   Artifact: results/c08-load-composition-audit.json. §5.4's P-d test is now
   strong-grade: the degeneracy is not inferred from outcomes but read off the
   solver's exact behavior.
2. **C18 COMPLETE**: the fourth cell (retrieval × directive, mem0-directive)
   was in fact run (5 seeds) but never integrated into v2 — the disclosed
   "missing cell" was already closed in the data. Full 2x2:
   retrieval-narrative 0.35±0.13, retrieval-directive 0.38±0.15,
   injection-narrative 0.66±0.18, injection-directive 0.55±0.14.
   Form effect ≈ 0 on BOTH pathways; pathway effect +0.31/+0.17 on both forms.
   §8.6 must now present the complete decomposition — presence-guarantee is the
   only operative mechanism, cleaner than the three-cell extrapolation.
3. **C22 verified correct**: paper table numbers confirmed by recompute;
   paired test v3-letta added (within noise, diff sd 1.34/10).
4. **G3/G4 replication batches running** (subagent exp-replication):
   summary-tier multi-seed replication + catalog pilot extension to 150
   questions. Integration depends on outcome; the v3 skeleton does not depend
   on them (they strengthen P-c medium-grade claims or honestly report their
   failure).
