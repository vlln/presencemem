# Story Gate Review — r1 (retrospective mode)

- Target: storyline extracted from `paper/main.tex` (1024 lines) + `paper/outline.md`
- Date: 2026-12-04
- Inputs: `audit/spec.md`, `audit/matrix.csv` (C01–C34), `audit/reviews/positioning-r1.md` (verdict: shrink-scope), `audit/reviews/evidence-r1.md` (verdict: need-claim-shrink)
- Mode note: the skill forbids reviewing polished drafts (line-edit degeneration); this audit reviews the *structure* only — claim-graph, section functions, causal links — not prose.

---

## Verdict

**revise-story**

The causal chain as-written is largely intact and the narrative arc of discovery is a genuine asset, not decoration. But three structural faults block writing-forward: (1) the story is centered on the contribution the positioning gate shrank (the dichotomy-as-conceptual-novelty), while the contributions both prior gates certified — the falsification matrix and the mechanism audit — are narratively subordinated; (2) the architecture presented in §6 is the *superseded* v1 design, and the final design's decisive refinement (injection-axis routing, v3) is buried mid-§8.4, so the paper's structural climax undercuts its own method section; (3) the write path — the module carrying the strongest comparative finding (593/593 ADDs) — enters §6 with no causal motivation, its justification arriving a posteriori in §8.3. All three are repositioning-level fixes, not redesign: the chain survives, the center of gravity must move.

## The central thesis as extracted

One sentence, stable across abstract, spec, and outline — extraction succeeds (no fatal finding):

> Compliance of tool-augmented agents with behavioral constraints tracks the **injection mechanism**, not retrieval quality or system sophistication, because unknown-unknowns are retrieval-unreachable by construction (the query is never issued) — so the correct memory architecture is binary gating (full injection of constraints, lossless fact store behind tools), and every sophisticated mechanism layered on top is redundant or harmful in the constraint regime.

Consistency check across artifacts: abstract (main.tex L27–50), spec.md thesis, and outline §1 all give compatible versions. **However**, two artifacts diverge on *what the headline is*: the abstract leads with the falsification series ("we systematically falsify each layer"), the contributions list leads with the dichotomy definition ("first operational definition", item 1), and the positioning gate's sharpened thesis leads with the mechanism measurement. Three lead candidates in one paper is precisely the repositioning ambiguity the prior gate created and this draft has not yet absorbed.

## Causal-chain audit

Chain object: `problem → root cause → observation/insight → core idea → method → evidence → boundary`

- **problem → root cause: ok (with one retrofitted seam).** The practitioner/academic inversion (§1) genuinely motivates "what is the correct memory architecture"; §9's ecology answer (benchmarks measure the wrong half) closes the loop retroactively. The knapsack origin story is *partially* retrofitted motivation — it frames the paper as "we tried the principled thing and it died," but the theoretical reconciliation of *why* it died is deferred to Discussion (L807–827), so a first-time reader of §1–5 cannot tell whether knapsack failure is engineering or structure. Seam, not break.
- **root cause → insight: ok, strong.** The retrieval-gap measurement (C01: none 0.22 / topk 0.63 / gated 0.98) with the zero-search trace audit is the load-bearing insight, and it is measured, not asserted. This is the best link in the chain.
- **insight → core idea (binary gating): mostly ok, but see module map.** Retrieval-unreachability does *predict* full injection and does *exclude* retrieval-based loading of constraints — the motivation is not interchangeable with a dozen other methods on this axis. But the insight under-determines three actual modules (see below), so the chain is thinner than the narrative suggests.
- **core idea → method: partial break — the write path is unmotivated at introduction.** §6 introduces edit-based consolidation with zero causal derivation: nothing in §4–5 explains why the write path must be an edit over the *complete visible rule file* rather than an extraction pipeline. The evidence that justifies it (Mem0's 593/593 ADD drift, C19) arrives in §8.3, *after* the architecture. Classic hidden-motivation anti-pattern: the real reason lives in section 8. Additionally, **§6 as written is the v1 design** (semantic-type routing: "constraints to L1, facts to L2"), which §8.4 then refutes (v1 76% → v3 90% via injection-axis routing, C24). The method section presents a design the paper itself falsifies later — a self-undercutting structure.
- **method → evidence: ok.** Longitudinal validation (C12/C13/C14) tests exactly what the architecture claims; mainstream comparison (C17–C21) tests the mechanism thesis directly; per-seed data exists in appendix. Evidence-narrative calibration breaks are *claim-level*, not structural: C25 near-empty-gate caveat dropped (§8.5), C33 "thirty experiments" rhetorical, C34 260-vs-364 lines, C04 single-round summary ablation — inherited from evidence-r1; the *story* must stop depending on these beats until shrunk.
- **evidence → boundary: ok, unusually honest.** §10 names non-applicability (passive-injection regime, overflow), the promotion null result (C31) is converted into a benchmark critique rather than hidden, and the v4 dead-end is reported. The discovery arc's final beat (retrieval-as-probation) is legitimate forward-looking structure.

**Does the motivation predict the design?** Partially. Retrieval-unreachability predicts: full injection (yes), no catalogs (yes, via catalog effect), no summaries (yes, via granularity death), no dense retrieval for constraints (yes, decoys). It does *not* predict: append-only lossless storage (comes from the compression-timing stance, itself demoted to principle after C23 self-falsification), edit-based consolidation (justified a posteriori by C19), FTS5 details (engineering), injection-axis routing (comes from the letta comparison, §8.4). Roughly half the architecture is causally downstream of the headline insight; the other half is downstream of evidence threads the narrative has not yet promoted to premises.

**Subtraction-narrative check (does the discovery arc earn its length?): yes, with one exception.** Each §5 falsification forces a module deletion and names a mechanism (pointer ambiguity, catalog effect, decoy poisoning, knapsack-without-scarcity) — this is causal discovery, not decoration, and it is the paper's differentiating asset per positioning-r1. Exception: the knapsack framing costs ~1.5 pages of setup (§1, §5.3/§5.4, Discussion reconciliation) to deliver one conclusion ("budget scarcity does not exist", C09) whose evidence is partly plausibility + a single synthetic testbed. Keep the arc, compress the machinery: the solver-reinvented-gating anecdote (C08) is worth one tight paragraph, not a framework.

## Module-to-story mapping

| component | justified by (narrative beat) | gap? |
|---|---|---|
| L1 scope-split rule files, full verbatim injection | §4 retrieval gap (C01) + §5.1 pointer ambiguity (C05) | no — the best-justified module |
| No catalog of L2 in L1 | §5.1 catalog effect (C06/C07) | weakly — evidence is a 50-question pilot with non-monotone dose-response; story presents it as settled (evidence-r1 requires replication) |
| No summary tier | §5.1 summaries-redundant (C04) | weakly — single adjudicated round, no variance; narrative weight exceeds evidence weight |
| L2 append-only fact store behind tools | §4 prediction that retrieval suffices for known-unknowns | partially — "append-only/lossless" is justified by compression-timing principle, which §8.4 self-falsified as a measured cost (C23); story still argues it as measured at L399–401 |
| FTS5 three-stage fallback | nothing in main narrative — appendix engineering | acceptable as appendix, but zero narrative function; fine |
| Edit-based consolidation write path | **nothing before it is introduced**; real justification is §8.3 additive-drift audit (C19), arriving two sections late | **yes — major gap** |
| Protection clause | "silent rule loss is fatal because invisible" (§6) | actually well-motivated in one sentence; survives |
| Static prefix / cache reuse | one clause in §6 | fine as minor engineering note |
| Injection-axis routing (v3: route by operational criticality, not semantic type) | §8.4 letta-comparison refinement (C24, C30) | **reverse gap — the strongest refinement of the core idea is narratively a mid-section paragraph, and it contradicts the routing rule §6 was built on** |
| Packing/value-scoring machinery (lf3, mckp) | exists only to be falsified | narratively justified as subtraction, but see compression note above |

Unjustified-module verdict: one major gap (write path), one inversion (routing axis). No module is pure ornament.

## Novelty-in-narrative assessment

The positioning gate certified three deletion-test deltas: (1) the zero-search behavioral fact (query never issued), (2) the falsification matrix with named mechanisms, (3) the Mem0 write-path audit. How central is each in the current narrative?

1. **Zero-search measurement — at the center.** §4.2 and reused in §8.1. Correctly placed; it is the paper's spine. ✓
2. **Falsification matrix — at the center structurally (§5 is the largest section) but not at the center *rhetorically*.** The contributions list leads with the dichotomy definition (item 1) and the architecture (item 3); the falsification series is item 2 of 5. Under the shrunk positioning, this is backwards: the matrix is the least contestable, most differentiating contribution and should be the headline.
3. **Mem0 write-path audit — mid-center.** §8.3 is well-placed but framed as comparative evaluation rather than as the causal premise of the write-path design (see module gap).

**Nearest-neighbor substitution test:** could this story be told unchanged about letta? Partially, yes — and the paper knows it: §8.2 concedes letta matches oracle exactly and is "the closest published relative." Under the *current* framing (architecture as contribution item 3) the story nearly collapses into "letta with experiments." Under the *shrunk* framing (validation + mechanism isolation + falsification), the letta comparison becomes the paper's best evidence rather than its threat — the four-system gradient (C21) is exactly the kind of result a validation paper wants. The narrative has not yet made this inversion; the contribution list still claims the architecture.

**Could the story be told unchanged about LoCoMo-Plus / PROCEDURES.md (the uncited threats)?** The dichotomy-definition framing (contribution 1) — dangerously yes, close enough that a reviewer can write the kill sentence. The zero-search-in-traces operationalization and the load-visibility experimental variable — no, neither neighbor has them. The story must therefore relocate its center from the definition to the measurement. The draft currently does the opposite.

## Narrative-weight misalignments

1. **The final design's decisive feature is buried.** v1→v2→v3 routing evolution is the second falsification arc of the project (semantic-axis routing falsified; injection-axis is the final design, per AGENTS.md). In the draft it occupies one paragraph mid-§8.4 (L689–709), while the superseded semantic-routing design gets the full method-section treatment in §6. Hardest-won insight, least prominent placement — the signature misalignment. It also creates a logical wound: a careful reader notices §6's routing rule is refuted by §8.4 and must reconcile the contradiction themselves.
2. **Compression-timing gets principle-level prominence after self-falsification.** A full §6 paragraph plus the echo at L399–401 ("our measurements show this cost concretely") — but C23 measured the opposite for facts. The narrative weight belongs to the *directive-vs-narrative* finding (C18-adjacent), which is real and currently scattered across §8.1/§8.3.
3. **The ecology section is overweight relative to its shrunken claim.** §9 + the ecology half of the abstract carry a claim the positioning gate shrank (benchmarks measure retrieval bandwidth — falsified as an unqualified statement by BenchPreS/BEC/LoCoMo-Plus). The defensible beat (load visibility as never-varied experimental variable) needs one tight passage; the section currently performs a survey.
4. **The introduction's inversion puzzle is answered too late.** The hook asks why practice converged on CLAUDE.md; the answer arrives only in §9's final paragraph. Under restructure, the abstract/intro can state the answer as the thesis — the puzzle is the paper, not a mystery to be sustained.
5. **Discovery arc length: mostly earned.** §5's four falsifications each carry a named mechanism and behavioral evidence — not smooth-world narrative. The two dead-ends (knapsack, semantic routing) are asymmetrically treated though: knapsack gets a full framework burial, semantic routing gets one paragraph despite being closer to the final design. Rebalance toward the v-series arc; it is the more instructive failure.

## A stronger storyline, if one exists

Yes. The material supports a cleaner ordering driven by the repositioned claims — same experiments, same sections mostly, different center:

**Title framing:** measurement-and-mechanism paper. "Compliance tracks the injection mechanism: behavioral measurement of memory architectures in tool-augmented agents" — the architecture becomes the validation vehicle, not the contribution.

1. **Problem:** production converged on injected rule files; academic memory systems are validated on retrieval benchmarks. Which is right, and why? (The inversion is the question, stated with its answer foreshadowed.)
2. **Root-cause measurement (lead with the best asset):** the retrieval-gap experiment — zero searches in violation sessions. Agents don't fail to find constraints; they never conceive the query. This is a behavioral fact about agents, established before any system design. (§4 promoted to the paper's center of gravity; it nearly is already.)
3. **The dichotomy as operational scaffolding, not invented concept:** constraint vs. fact classification as the design principle the measurement forces — explicitly positioned against LoCoMo-Plus/procedural-memory prior art as *operationalization + causal evidence*, not first definition.
4. **The falsification matrix (headline contribution):** what happens when you handle constraints with sophisticated machinery — summaries redundant, pointers harmful (two named mechanisms), dense retrieval decoy-poisoned, packing solving nonexistent scarcity. Including the v1→v2→v3 routing arc *here* as a falsification chapter: semantic-axis routing is the fifth sophisticated mechanism that dies; injection-axis routing is what the evidence converges on.
5. **The convergent architecture, presented as final:** L1/L2/consolidation described *in its v3 form*, with the write path motivated up front by the overwrite problem (foreshadow: "extraction pipelines cannot supersede; we show the 593/593 audit in §8"). One architecture section, no self-undercutting.
6. **Longitudinal validation + mainstream mechanism audit (the comparative core):** four-system gradient as evidence for the mechanism thesis; Mem0 zero-search replication and write-path audit; letta as convergent validation. The two-arena LongMemEval passage shrunk to its honest form (non-interference within noise, gate near-empty).
7. **Boundary:** passive-injection regime, overflow, promotion-as-future — mostly as-is, this part already works.
8. **Ecology compressed** to the load-visibility variable and the release of the testbed.

What this ordering buys: the novelty the positioning gate certified is at the center; the method section describes the final design exactly once; the write path is causally motivated before introduction; both discovery arcs are preserved but the more instructive one (routing) is promoted and the less instructive one (knapsack) compressed; the story can no longer be told about letta or PROCEDURES.md, because the center is the measurement and the falsification matrix, neither of which they have.

## Required changes before writing may start

(Ordered by leverage; all are restructuring/repositioning — no new experiments required by this gate beyond what evidence-r1 already required.)

1. **Re-center the contributions list**: lead with the behavioral measurement + falsification matrix; demote the dichotomy to operational scaffolding (per positioning-r1 action 4); reposition the architecture as convergent-endpoint-validated, not invented. Contributions must describe capability increments, not modules.
2. **Resolve the v1/v3 self-contradiction**: either describe the final (v3, injection-axis) architecture in §6 and present semantic routing inside the falsification narrative, or explicitly version the architecture section. As written, the method section is false with respect to the paper's own final design.
3. **Move write-path motivation before §6**: one forward-reference to the additive-drift failure at minimum; ideally a short "requirements" derivation (supersession must be a local edit over visible state) that §8.3 then pays off.
4. **Align claim-strength beats with evidence-r1 shrinks** at the narrative level: remove "competitive on LongMemEval" as a story beat (C25), remove the "thirty experiments" count or add an index (C33), fix 260/364 (C34), present catalog effect as pilot-grade (C06/C07), present summaries-redundancy with its single-round status (C04). The story must not lean on beats the evidence gate has already capped.
5. **Compress §9 to the defensible ecology claim** (load visibility never varied; retrieval-unreachable constraints never separated) and import the named allies (BenchPreS/BEC/LoCoMo-Plus) per positioning-r1 actions 1–3 — anonymous gesturing reads as safe-citation behavior.
6. **Compress the knapsack frame** to one tight falsification narrative; keep the solver-reinvented-gating mechanism (C08) but table the load-composition audit evidence-r1 flagged as missing, or soften the claim.
7. **Fix the compression-timing inconsistency**: demote to stated design principle everywhere including L399–401; the narrative weight it vacated goes to the directive-vs-narrative content-form finding.
8. **Promote the semantic-axis falsification** into §5 (or a clearly marked subsection of the routing story) — it is currently invisible as a discovery-arc beat despite being the final design's origin.
9. Restructure per the stronger storyline above, or defend the current ordering against it explicitly.

---

## Friction notes for the skill author (appended per delegation contract)

1. **The review object presumes a pre-writing artifact; the task was retrospective.** The skill's central warning ("never review a polished draft") collides with the assignment — the storyline had to be *extracted* from main.tex. The skill gives no extraction protocol (what counts as the storyline: section order? contribution list? abstract?). I used contributions + section sequence + the intro's own narrative-of-discovery as the extracted storyline. A retrospective extraction heuristic would help.
2. **"Does the motivation predict the design" is binary in the skill but graded in practice.** Retrieval-unreachability predicted half the modules and not the other half; there is no verdict vocabulary for "chain intact but under-determinative." I invented "insight under-determines modules."
3. **No guidance for negative-results-driven papers.** The linear chain `problem → insight → method → evidence` fits positive-results papers; for a falsification-matrix paper the "method" node is largely *what remains after subtraction*, and the evidence precedes the method chronologically. I adapted by treating each falsification as an evidence-node constraining method shape, but the skill never says whether the subtraction narrative is a legitimate structural form or an anti-pattern to flatten. (My judgment: legitimate here, because the falsifications are the contribution.)
4. **Verdict granularity**: no intermediate verdict between revise-story and redesign for "restructure section order without changing thesis." I chose revise-story because the causal chain itself survives; a `restructure` verdict would have been more precise.
5. **Output artifacts of a passing gate** (storyline.md, section-contract.md, figure storyboard) — unclear whether the review should *produce* these or merely judge readiness for them; I produced only the review plus the stronger-storyline sketch, guessing the artifacts belong to a post-revise design pass.
6. **Module-to-story mapping unit**: "component" is undefined — I used the architecture's paragraph-level modules; granularity guidance would help (the FTS5 fallback is a component but clearly not the intended unit).
7. Interaction with prior gates underspecified: the skill says narrative beats must reference claim IDs (done) but not how to handle beats whose claims the evidence gate has capped — I treated capped claims as forbidden story beats, which seems right but is my interpolation.
