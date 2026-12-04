# Storyline v2 — design document (replaces outline.md; supersedes the storyline extractable from main.tex r1)

- Date: 2026-12-04. Author: story-gate. Status: complete replacement design, all decisions made.
- Binding inputs: positioning-r1 (measurement-and-mechanism framing), evidence-r1 (capped-claim list), story-r1 (9 required changes), matrix.csv (C01–C34).
- Line references are to `paper/main.tex` r1 (1024 lines).

## 0. Decisions made where the review left freedom

| # | decision | choice |
|---|---|---|
| D1 | Paper type | Measurement-and-mechanism paper. The architecture is the validation vehicle, never named as a contribution. |
| D2 | The dichotomy | Kept as operational scaffolding, introduced *after* the retrieval-gap measurement as its interpretation; Rumsfeld vocabulary retained but not claimed as invention. Positioned against LoCoMo-Plus / procedural-memory prior art in Background, not Related Work. |
| D3 | v1/v3 contradiction | Architecture described exactly once, in final injection-axis form (§6). Semantic-axis routing becomes falsification #5 in §5.5, importing the v1→v2→v3 arc from r1-§8.4. The fact-eval cross-system table stays in comparative §8. |
| D4 | Write path | Motivated in §6 by an explicit requirements derivation ("supersession must be a local edit over fully visible state"), forward-referencing the §8.3 additive-drift audit as the evidence payoff. |
| D5 | Knapsack compression | 5:1 — the framework dies in one falsification subsection (~15 lines); the theoretical reconciliation survives only as an 8-line Discussion paragraph, explicitly labeled structural analysis (C10 weak). |
| D6 | Ecology compression | 3:1 — one section of ~20 lines; allies named (BenchPreS, BEC, LoCoMo-Plus, procedural memory, supersession-aware memory); the only claim is load-visibility-as-unvaried-variable. |
| D7 | "260 lines" | Corrected to the real count (~360 lines of core Python, counting rule stated once); the smallness rhetorical beat is dropped entirely — no line count in abstract or contributions. |
| D8 | "Thirty experiments" | Count dropped everywhere; replaced by the enumeration of the five falsified mechanisms. No experiment index appendix (cost not worth it). |
| D9 | Promotion/tenure passage | Kept as-is in Discussion (already honest, C31 strong). |
| D10 | Compression-timing principle | Demoted everywhere to stated design principle; r1-L399–401 "our measurements show concretely" deleted; narrative weight redirected to directive-vs-narrative content form. |
| D11 | LongMemEval | Becomes one paragraph inside §8 ("the second arena"), stating only non-interference-within-noise and the near-empty-gate caveat. Not a subsection, not in abstract, not in contributions. |

## 1. The causal chain of the new narrative

```
P1 PROBLEM        Practice converged on injected rule files; academic memory systems are
                  validated as retrieval pipelines. One of them is wrong about what memory is for.
   │              [motivation; no claims]
   ▼
P2 MEASUREMENT    Retrieval gap is structural: none 0.22 / sparse 0.63 / gated 0.98; violating
   (root cause)   agents issue ZERO queries — they never conceive the search.     [C01, C02]
   │              ══ center of gravity of the paper; established before any system design ══
   ▼
P3 INTERPRETATION Memory content splits by retrieval-reachability: known-unknowns are served
   (scaffolding)  by tools; unknown-unknowns are unreachable to ANY retrieval improvement.  [C01]
   ▼
P4 CORE IDEA      Loading is a binary classifier (inject-in-full vs tool-serve), not an
                  optimization — because there is no scarcity to optimize over.  [C09]
   ▼
P5 FALSIFICATION  Every sophisticated alternative dies with a named mechanism:
   (headline)     summaries redundant [C04*]; pointers harmful twice — pointer ambiguity [C05],
                  catalog effect [C06*, C07*]; dense retrieval decoy-poisoned [C03];
                  knapsack solver reinvented gating [C08]; semantic-axis routing inferior
                  to injection-axis routing [C24].        (* = pilot/single-round calibration)
   ▼
P6 METHOD         The convergent architecture, final form: full-text scope-split injection;
   (vehicle)      append-only fact store behind tools; edit-based consolidation write path —
                  required because supersession must be a local edit over visible state.
   ▼
P7 EVIDENCE       Matches oracle exactly over 375 sessions [C12]; zero silent rule loss [C13];
                  relaxation propagates to behavior [C14]; cost = conversion of wasted search
                  into compliant work, 3.4× [C16].
   ▼
P8 MECHANISM      Four-system gradient: compliance tracks injection, not sophistication [C21];
   AUDIT          Mem0 collapses to floor despite storing constraints — zero searches replicated
                  on a production system [C17]; write path never overwrites, 593/593 ADDs [C19];
                  letta core memory converges to ceiling [C20]; narrative-vs-directive content
                  form is the second variable [C18*, 3-of-4 cells].
   ▼
P9 BOUNDARY       Passive-injection regimes degenerate to bandwidth [C27]; overflow untested;
                  promotion economics need repeat-access benchmarks the field lacks [C31];
                  no benchmark varies load visibility [C26*] — testbed released.
```

Dependency test: P2 predicts P4's full-injection half; P5 constrains every remaining module deletion; P8's Mem0 findings retroactively validate P6's write-path requirement — which is why the requirement must be *stated* in P6 and *paid off* in P8. Every beat references at least one matrix claim; forbidden beats (C25-competitive, C33, C34, unhedged C04/C06/C07) appear nowhere above.

## 2. Section-by-section design (new ordering)

### §1 Introduction — function: create the cognitive gap, foreshadow the answer
- **Opens with:** the CLAUDE.md inversion (r1-L56–64, keep nearly verbatim).
- **Middle:** the research question restated as "which side is right, and why" — no knapsack origin story (moved to §5.4 as one sentence of provenance). One-sentence preview of the zero-search measurement as the paper's method: "we measure behavior, not recall."
- **Closes with:** contributions list (see §3 below) + one-sentence answer preview: compliance tracks injection, not sophistication.
- **Compressed:** the subtraction narrative teaser (r1-L66–73) cut to one sentence; the dichotomy preview (r1-L75–83) cut to two sentences, no definitional claims.
- **Dropped:** "first operational definition" language anywhere in §1.

### §2 Background: the retrieval framing and its emerging critics — function: position the delta
- **Opens with:** r1-§2 systems survey (L120–133) unchanged in substance.
- **New material (required by positioning-r1):** explicit positioning paragraphs — LoCoMo-Plus (latent constraints in dialogue memory; ours: externally imposed standing rules in task execution; they do not separate retrieval-unreachable nor test injection), procedural-memory/PROCEDURES.md (convergent injection design; ours is validation + mechanism, not invention), supersession-aware memory (CONTINUUM/Memory-of-Memory: problem recognized; our 593/593 is the measurement), From-Memory-to-Skills. Aletheia + Bad-Memory cited as motivation support.
- **Closes with:** the unexamined assumption — memory value = retrieval quality — and the promise to test it behaviorally.
- **Source:** r1 §2 (L117–138) + half of r1 §11 unknown-unknowns paragraph (L909–914, repositioned claims removed) + new citations. Related Work section as a separate late section is **eliminated**; its retrieval-pathology content (L916–921) folds in here, behavioral-compliance content (L900–907) moves to §9.

### §3 A behavioral testbed for memory — function: instrument credibility
- **Unchanged in structure and content.** r1 §3 (L141–190) moves wholesale: programmatic verification rationale, environment, three constraint families, treatments-as-conditions, mechanism-audit logging.
- **Opens with** the QA-vs-behavior divergence (L144–152); **closes with** the attribution capability (never-retrieved / retrieved-but-ignored / injected-but-misunderstood, L186–190) — this closing line is the setup for the zero-search audit.
- **Compressed:** nothing. This section is already correctly weighted.

### §4 The retrieval gap is structural — function: deliver the central measurement (the spine)
- **Opens with:** Table:retrieval-gap experiment directly — measurement before vocabulary.
- **Middle:** zero-search trace audit (L222–226) as the mechanism evidence; then the dichotomy introduced as *the interpretation this measurement forces* (r1-L198–214 definitions, stripped of first-of-kind claims).
- **Closes with:** the gating-not-optimization inversion (r1-L249–260): binary classification, no scarcity (C09), 15–30 tokens per constraint, budget never binding — stated as premise that §5 then stress-tests.
- **Source:** r1 §4 (L193–260) reordered internally: measurement → interpretation → implication (r1 order was definition → measurement → implication).
- **Calibration:** cite the vm-experiment mitigation or scope the 0.63 ceiling honestly (evidence-r1 alternative-explanation 1) — one sentence; retrieval-friendliness of tmp-artifacts disclosed.

### §5 Falsifying sophistication — function: the headline contribution; five mechanisms, five deaths
- **Opens with:** one framing sentence: each subsection is a standard mechanism, its behavioral falsification, and the causal mechanism from trace audit. Provenance sentence: this series began as a knapsack packing framework (the only mention of the origin story outside Discussion).
- **§5.1 Intermediate granularities.** Summaries (r1-L274–282) presented as single-adjudicated-round evidence, variance unknown — one explicit calibration sentence. Pointer ambiguity ladder (L287–296 + fig:ladder) unchanged — strongest causally-verified beat, gets the most space in the subsection.
- **§5.2 The catalog effect (pilot).** r1-L306–315 + fig:lme, reframed as pilot-grade: 50 questions, single run, dose-response non-monotone (mp-8192 recovers), replication in progress. The mechanism audit (abstention/fetch counts, C07) presented as hypothesis-generating. **Forbidden:** any form of "worse than nothing" without the pilot qualifier.
- **§5.3 Decoy poisoning.** r1 §5.2 (L326–337 + fig:v10) unchanged; one sentence scoping embedding-quality confound (evidence-r1).
- **§5.4 The packing solver is unnecessary — compressed 5:1.** One tight paragraph: mckp's 0.98 was achieved by concentrating budget on full constraint texts — the solver reinvented gating (C08); dynamic value adaptation hurt (0.77 vs 0.92, C11); no binding budget (C09). **Requires:** the load-composition audit must actually be tabled (evidence-r1 missing-evidence note) or the C08 sentence softens to "post-hoc inspection showed." The knapsack framework itself is never described in detail — no value/cost/granularity formalism anywhere in the paper.
- **§5.5 The routing axis — NEW, imported from r1-§8.4 L689–709.** The fifth falsification: semantic-type routing (v1, 76%) is the natural design and is wrong; atomic splitting (v2, 72%) makes it worse; injection-axis routing (v3, 90% at lower cost) — the correct feature space is operational criticality, not information type. Closes the section with the convergence statement: what survives all five falsifications is exactly the architecture of §6.
- **Closes with:** the convergence sentence above.

### §6 The convergent architecture — function: present the final design, once, fully motivated
- **Opens with:** one paragraph deriving requirements from §4–5: (i) constraints injected in full, no catalogs, no summaries (§5.1–5.2); (ii) retrieval only for facts (§4); (iii) routing by operational criticality (§5.5); (iv) supersession as local edit over fully visible state — *stated as a requirement now, evidenced in §8.3*.
- **Middle:** the architecture in final form — L1 scope-split rule files (r1-L373–380), L2 append-only FTS5 store (L382–392, FTS5 details stay in appendix), edit-based consolidation with protection clause (L412–422), injection-axis routing rule written into the design text (not semantic type).
- **Compression-timing:** exactly one paragraph, explicitly labeled a design principle; r1-L399–401 "our measurements show concretely" **deleted**; forward-reference to §8.4's honest partial-falsification.
- **Closes with:** "minimal by principle, not austerity" passage (L404–410) — kept, it is the correct frame.
- **Dropped everywhere in section:** line counts.

### §7 Longitudinal validation — function: test the vehicle end-to-end
- **Unchanged in content.** r1 §7 (L425–495) moves wholesale: setup, compliance+survival table, relaxation-to-behavior loop, corrected cost analysis.
- **Calibration edits:** C15 scoped to "seed 7: 337 chars" not a general constant; C14 per-seed relaxation evidence tabled in appendix or hedged.
- **Opens with** the evolving-constraint design; **closes with** the cost-normalization result (3.4× tokens per compliant work) — the strongest closing beat available.

### §8 Mechanism audit of mainstream memory systems — function: the comparative core
- **§8.1 Mem0 on the behavioral testbed.** r1-L501–558 nearly unchanged: floor collapse despite storage, zero searches in all 20 violating sessions (the replication of §4's signature on a production system — the single most quotable result), noise-dilution kept self-hedged (C29).
- **§8.2 The write-path payoff.** r1 §8.3 (L604–628) **promoted ahead of letta**: 593/593 ADDs, contradictory coexistence, retrieval-dependent conflict resolution never triggering, narrative-vs-directive direct evidence. This section pays off the §6 requirement — the ordering makes the causal loop explicit.
- **§8.3 letta: convergent validation.** r1 §8.2 (L560–602): core-memory matches oracle; honest reimplementation caveat; write-cost tradeoff (3–5× flagged as estimate); EoL observation kept as one sentence, not a rhetorical flourish.
- **§8.4 Fact-class memory: the closer race.** r1-L630–687 minus the v-series arc (now §5.5): cross-system fact table, write-time-compression honest negative (C23), letta's core-placement advantage, plausible-wrong-output finding, oracle-row explanation. The two-factor decomposition (pathway × content form) stated with the missing-cell caveat (C18).
- **§8.5 The second arena — one paragraph.** LongMemEval as non-interference evidence only: mp-gated ≈ tool-only within noise; gate nearly never exercised (1/50); this arena can neither confirm nor refute gating value; orthogonal instruments. No table row in the abstract, no competitive framing.
- **Opens with** the four-system prediction (injection ordering); **closes with** "memory system design is mechanism selection, not capability scaling" (r1-L590).

### §9 The benchmark ecology blind spot — function: explain why this was invisible; compressed 3:1
- **Opens with:** the structural table (r1 tab:ecology) — kept, it is the compressed form already.
- **Middle:** allies named in-line: MemoryArena, BenchPreS, BEC, LoCoMo-Plus, Beyond-Recall — what each measures, and the single sentence of delta: none varies load visibility; none separates retrieval-unreachable constraints from facts. MemoryArena differentiation made citation-precise (quote its task construction per positioning-r1 action 1).
- **MemoryArena pilot** (r1-L740–745 + fig:arena): kept as the bandwidth-regime demonstration, with the not-in-repo data caveat fixed by actually exporting the data.
- **Closes with:** the inversion-resolved passage (r1-L786–791) — practice converged on injection because injection is what production constraints need; the puzzle of §1 answered.
- **Dropped:** any unqualified "benchmarks measure retrieval bandwidth, not compliance"; the 3/2545 screening claim carries its circularity caveat (C26) in one clause.

### §10 Discussion, boundaries, limitations — function: calibrate and look forward
- **Keeps:** non-applicability boundaries (r1-L797–805), the spectrum/learnable-threshold passage with letta procedural evidence (L829–850, self-hedged), promotion-as-tenure passage unchanged (L852–869), limitations (L871–877), threats to validity minus the two-arena self-defense sentence (weaken it to match §8.5's honest form).
- **The knapsack reconciliation:** exactly one 8-line paragraph — expected-value bimodality, classifier as analytic shape of the optimum — explicitly labeled structural analysis without measured value distributions (C10). This is the only remnant of the framework outside §5.4's paragraph.
- **No new content.**

### Appendices
- A: FTS5 trap (unchanged). B: consolidation prompt (unchanged). C: per-seed details (extended: per-seed relaxation-rule text for C14). D NEW: reproduction artifacts — MemoryArena raw export, mckp load-composition audit (if C08 keeps its strong form). **No experiment-index appendix (D8).**

## 3. The new contributions list (capability increments, not modules)

1. **A causal behavioral measurement of why retrieval-based memory fails agents**: compliance tracks whether constraints are injected, not retrieval quality — because violating agents never issue the query at all (zero searches across all violation sessions in both synthetic and production memory systems). *Capability increment: the field can now attribute memory failures to never-retrieved vs retrieved-but-ignored vs never-injected, and the dominant class is the first.*
2. **A falsification matrix for memory sophistication, with mechanisms**: five standard mechanisms (summary tiers, pointer catalogs, dense retrieval, budgeted packing, semantic-type routing) each fail with a trace-audited causal mechanism — pointer ambiguity, the catalog effect, decoy poisoning, scarcity-free budgets, wrong routing axis. *Capability increment: system builders learn which machinery not to build, with causal evidence; several mechanisms (pointer ambiguity, catalog effect) are newly named.*
3. **A mechanism-level audit of production memory systems**: the extraction-pipeline write path never overwrites (593/593 ADDs) and stores directives as narratives; the core-memory architecture validates the injection mechanism independently. *Capability increment: practitioners rediscovering these failures privately now have them measured and explained.*
4. **Validated convergence**: the minimal architecture these constraints force — presented as the convergent endpoint, not an invention — matches human-maintained oracle memory exactly over 375 longitudinal sessions with zero silent rule loss, at parity token cost per session and 3.4× efficiency per unit of compliant work. *Capability increment: a validated baseline + open behavioral testbed with load visibility as the controlled variable.*
5. (optional, include only if §9 survives review) **A structural diagnosis of the benchmark ecology**: load visibility is the unmeasured variable across all existing instruments. *Capability increment: identifies what a constraint-compliance benchmark must control.*

## 4. Absorption of the 9 required changes from story-r1

| # | required change | absorbed by |
|---|---|---|
| 1 | Re-center contributions (measurement + falsification first; architecture as validated endpoint) | §3 above; D1 |
| 2 | Resolve v1/v3 self-contradiction | D3: §6 final-form only; §5.5 carries the arc |
| 3 | Write-path motivation before the architecture | D4: §6 opens with requirement derivation; §8.2 reordered before letta to pay it off |
| 4 | Align beats with evidence-r1 caps | forbidden beats excluded from chain (§1 of this doc); §5.1/§5.2 calibration sentences; §8.5 honest form; D7/D8 |
| 5 | Compress §9 + name allies | D6; §9 design above; positioning-r1 actions 1–3 folded into §2 |
| 6 | Compress knapsack, table or soften C08 | D5; §5.4; appendix D conditional |
| 7 | Fix compression-timing inconsistency | D10; §6 single-principle paragraph; §8.4 honest negative kept |
| 8 | Promote semantic-axis falsification | §5.5, the closing falsification |
| 9 | Restructure per stronger storyline or defend current order | this document is the restructure; section ordering per §2 above |

## 5. What is dropped entirely (explicit kill list)

- The knapsack framework as a formalism (value/cost/granularity model) — survives only as one §5.4 provenance sentence + one §10 reconciliation paragraph.
- "260 lines" and "thirty experiments" as rhetoric anywhere.
- The standalone Related Work section (folded into §2 and §9).
- fig:lme and fig:arena stay, but fig captions must carry the pilot caveats.
- The "EoL of letta's server as evidence" flourish beyond one clause.
- Any use of "first operational definition" / "essentially none" / "competitive on LongMemEval".
