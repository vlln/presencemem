# Story Gate Review — r2 (execution audit of storyline-v2)

- Target: `paper/main-v2.tex` (1488 lines, final draft)
- Date: 2026-12-05
- Inputs: `audit/storyline-v2.md` (D1–D11, the binding design), `audit/reviews/story-r1.md` (9 required changes), `audit/spec.md` non-claims, `audit/revision-log.md`
- Mode note: this is an execution-and-regression audit, not a fresh story design review: (a) did main-v2 execute storyline-v2 faithfully, decision by decision; (b) does the *executed* narrative still form one causal chain; (c) did the multi-pass defense revisions (revision-log) introduce story-level regressions.

---

## Verdict

**pass**

The causal chain `problem → root cause → insight → core idea → falsification → method → evidence → mechanism audit → boundary` is intact end-to-end, the center of gravity sits exactly where storyline-v2 placed it (the measurement, then the falsification matrix), all eleven design decisions are executed, the kill list is fully honored, and no non-claim is smuggled into the corners. Three defects remain — one corner-vs-body mismatch and two subtraction-arc seams — but all are local text repairs within the existing structure, not repositioning. Under this gate's severity taxonomy they are major/minor *findings*, none of which individually or jointly requires restructuring; the r1 verdict vocabulary applies to the pre-writing design, and the executed structure is the one storyline-v2 specified. If the project policy is that any major finding blocks a `pass`, the alternative verdict is `revise-story` scoped to the three repairs in §6 below — each is a one-to-three-sentence fix.

## The central thesis as extracted

One sentence, now stable across abstract, contributions, and section structure — the r1 three-lead-candidates ambiguity is resolved:

> Compliance of tool-augmented agents with behavioral constraints tracks the injection mechanism — specifically guaranteed presence at session start — not retrieval quality or system sophistication, because unknown-unknowns are retrieval-unreachable by construction (the query is never issued); every sophisticated mechanism layered on top fails with a named causal mechanism.

Notably, the thesis itself has been *refined by the defense rounds* in a story-coherent way: "injection" decomposed into pathway × presence-guarantee after the mem0-inject-directive cell falsified content form as an independent factor (abstract L42–45; tab:twofactor). This is the content-form falsification rewrite storyline-v2 anticipated — the narrative absorbed it without structural damage, and the abstract states the refined version rather than the superseded one. No corner leads with a stale thesis.

## D1–D11 execution audit

| # | decision | executed? | evidence |
|---|---|---|---|
| D1 | measurement-and-mechanism paper; architecture never named as contribution | **yes** | contributions 1–3 are measurement/falsification/audit; contribution 4 is "Validated convergence … presented as the convergent endpoint, not an invention" (L109–111); architecture carries no invention language anywhere |
| D2 | dichotomy after the measurement, as interpretation; Rumsfeld not claimed | **yes** | §4 ordering is measurement (sec:retrievalgap) → primed control → "The interpretation this measurement forces" (sec:interpretation, L338) → implication (L407); "we adopt the Rumsfeld vocabulary for it without claiming the coinage" (L341–342); positioned against LoCoMo-Plus/procedural memory in Background §2 (L152–181), no standalone Related Work |
| D3 | architecture once, final form; semantic routing as falsification #5 | **yes** | §6 describes v3-final with explicit terminology fix (L573–580); §5.5 (sec:routing) carries the v1→v2→v3 arc as the closing falsification; convergence sentence L556–558. One residual seam: finding F4 below |
| D4 | write path motivated by requirement derivation, payoff forward-referenced | **yes, with a seam** | §6 opens with the four-requirement derivation including "(iv) supersession must be a local edit over fully visible state — we state this as a requirement now; the additive-drift audit of Section sec:overwrite is its evidence payoff" (L569–572); §8.2 is ordered before letta and pays it off (L928–949). Seam: the section-opening verb — see F3 |
| D5 | knapsack compressed 5:1; reconciliation as labeled structural analysis | **yes** | §5.4 is a single ~12-line paragraph, framework never formalized, provenance sentence at §5 opening (L426–427); Discussion reconciliation paragraph explicitly labeled "structural analysis, not a measurement … argued, not estimated" (L1263–1265); C08 softened to "post-hoc inspection of what it actually loaded" (L525) — the permitted fallback form since no load-composition audit was tabled |
| D6 | ecology compressed 3:1; allies named | **yes** | §9 is one section built on the structural table; allies named with per-ally differentiation: MemoryArena (task construction quoted per positioning-r1), BenchPreS, BEC, LoCoMo-Plus, Beyond-Recall-adjacent framing (L1207–1215); only claim is load visibility never varied; 3/2545 carries its circularity clause inline (L1220–1221) |
| D7 | "260 lines" killed | **yes** | zero occurrences of any line count in main-v2.tex |
| D8 | "thirty experiments" killed; replaced by five-mechanism enumeration | **yes** | zero occurrences; abstract and contribution 2 enumerate the five falsified mechanisms instead (L34–36, L99–103) |
| D9 | promotion/tenure passage kept | **yes** | Discussion L1300–1317, intact, including the benchmark-priority conclusion |
| D10 | compression-timing demoted to stated design principle | **yes** | §6 paragraph explicitly: "this is a design principle, not a measured cost" + forward-reference to its partial falsification (L613–615); §8.4 honest negative present (L1053–1059); no "our measurements show concretely" residue anywhere |
| D11 | LongMemEval one paragraph, non-interference only | **yes** | §8.5 is exactly one paragraph: non-interference within noise, gate exercised 1/50, orthogonal-instruments framing (L1169–1176); absent from abstract-as-competitive-beat (the abstract's only LongMemEval-adjacent content is the catalog-effect pilot, which belongs to §5.2) |

Kill-list sweep (grep-verified): no "260 lines", no "thirty experiments", no "competitive on LongMemEval", no standalone Related Work section, no "first operational definition", no unqualified "essentially none". Non-claim sweep against spec.md: QA-benchmark superiority not claimed anywhere; passive-injection regime and overflow explicitly fenced in Discussion (L1253–1261); compression-timing never argued as measured; noise dilution self-hedged (L922–923); letta procedural advantage self-hedged (L1296–1298). **No non-claim is smuggled.**

## Corner-vs-body consistency audit

The fatal-pattern test — corners stating the strong version, body confessing the weak one — comes back **negative** for the central claims, with one exception:

- Abstract "never issue the query at all" / body: consistent — the zero-search signature is denominator-scoped in every instance (synthetic, weak model, mem0 faithful/inject, mem0-directive), and the abstract's selection numbers (1/10 deploy-order, 0/10 tmp-artifacts) match the §8.4 mechanism audit verbatim.
- Abstract "matches a human-maintained oracle at the observed ceiling … 95% upper bound ≈9%": the ceiling-saturation caveat travels *inside the abstract itself*; body adds §sec:denominator. Corner and body are the same strength — the correct pattern.
- Abstract "single-round and pilot-grade evidence flagged as such": corners now carry the calibration inline. Correct pattern.
- **Exception — finding F1** (below): the intro's "largely solves itself".

## Causal-chain audit of the executed narrative

- **problem → root cause: ok.** The inversion is the question (§1), and the retrieval-gap measurement answers its behavioral half before any system design appears. r1's retrofitted-knapsack seam is gone: the origin story is now a single provenance sentence.
- **root cause → insight: ok, strengthened.** The primed control (propensity fixable, conception not) and the weak-model dissociation *promoted into* §4 give the insight three independent legs; the circularity objection is met inside the mechanism section, not buried. This is the strongest version of the link the material supports.
- **insight → core idea: ok.** Retrieval-unreachability predicts full injection, no catalogs, no summaries — and §6's requirements (i)–(iii) carry explicit section citations back to the falsifications that force them. Prediction, not decoration.
- **core idea → method: repaired, with one seam.** The write path now enters with a stated requirement and a forward-referenced payoff (r1's major gap closed). The seam: §6 opens "Sections 4–5 force four requirements" but requirement (iv) has no antecedent in §4–5 — nothing in the falsification series stress-tests write paths. The internal labeling is honest ("we state this as a requirement now"), so the reader is not deceived; only the opening verb overclaims the derivation's completeness. F3.
- **method → evidence: ok.** Longitudinal validation tests the vehicle; §8 opens with the injection-ordering *prediction* and tests it on production systems — the comparative section is hypothesis-driven rather than a benchmark report. §sec:denominator (units, post-treatment opportunity counts, worst-case bound) is new since storyline-v2 and strengthens this link materially.
- **evidence → boundary: ok.** Passive-injection degeneration, overflow, ceiling saturation, authorship threat — all present, none overreaching. The conclusion (§7.7 final line, "mechanism selection, not capability scaling") matches its design specification exactly and does not exceed the evidence.
- **subtraction-arc integrity: holds.** The arc never slides into "our system is better": v3-vs-letta fact accuracy is explicitly non-claimed ("we claim no advantage there, only parity at lower cost", tab:facts caption); the 3.2× figure is efficiency against the no-memory floor, not superiority over a competitor; the architecture is "convergent endpoint" in every mention. Two seams where additive framing presses in: F2, F4.

## Module-to-story mapping

| component | justified by | gap? |
|---|---|---|
| L1 full-text verbatim injection | §4 retrieval gap + §5.1 pointer ambiguity | no |
| No catalog in L1 | §5.2 catalog effect (pilot-labeled) | no — evidence calibration now matches narrative weight |
| No summary tier | §5.1 (single-round calibration stated inline) | no |
| L2 append-only fact store | §4 prediction + compression-timing *as principle* | no — the r1 "argued as measured" defect is gone |
| Edit-based consolidation | §6 requirement (iv) → §8.2 payoff | seam F3 (requirement unmotivated *within* §4–5, though the forward-loop itself is honest) |
| Protection clause | one-sentence silent-loss motivation | no |
| Injection-axis routing | §5.5 falsification arc | seam F4 (v1 falsified in §5.5 yet headline-validated in §7) |
| Scope-split (global/per-project) files | nothing explicit | trivial engineering detail; below threshold |

No unjustified module and no ornamental module — r1's structural defects are closed.

## Novelty-in-narrative assessment

Nearest-neighbor substitution test, re-run: could this story be told unchanged about letta? **No** — the center is the zero-search measurement, the five-mechanism falsification matrix, and the 593/593 write-path audit, none of which letta has; letta functions as the paper's convergent-validation *evidence*. About PROCEDURES.md? **No** — the paper explicitly cedes invention to it (L164–166) and centers validation plus mechanism. About LoCoMo-Plus? **No** — provenance separation (external standing rules vs conversational cues) and the load-visibility variable are stated precisely (L156–160). The novelty is carried by the narrative, not asserted in a related-work aside. r1's central defect is resolved.

Narrative weight vs contribution weight: the two hardest-won, least contestable contributions (measurement, falsification matrix) lead the contributions list and occupy the structural center (§4–5); the architecture — the easiest-to-build component — is deliberately underweighted as a validated endpoint. The inversion story-r1 demanded is executed. Weight alignment: correct.

## Findings

### F1 — major — corner/intro — intro overstates the fact-side evidence

§1 L86–87: "Memory systems built around retrieval optimize for the half of the problem that largely solves itself." The paper's own fact-race evidence (§8.4) shows retrieval-centric systems reaching only 68–72% detail accuracy versus 86–90% for injection architectures, with the plausible-wrong-output failure signature (default port 8000 written after 11–12 fruitless searches) presented as a first-class danger. "Largely solves itself" is stronger than the body's own fact-side story — facts are retrievable-*in-principle* but practically lossy, which is precisely why letta's core-placement violation of the dichotomy pays off. This is a corner-vs-body mismatch of exactly the species this gate is charged to catch, mitigated only by occurring in the intro rather than the abstract. **Defect layer: narrative/calibration.** Repair: scope the phrase to retrieval-*reachability* ("the half for which retrieval is at least possible"), one-clause fix.

### F2 — minor — narrative-arc — "strict improvement" is additive-frame language inside a subtraction arc

§7.1 L667–669: "the cost reduction shows the injection-axis refinement is a strict improvement rather than a trade-off." Literally supported (16% fewer tokens at identical 1.00 compliance) and intra-system (v3 vs v1), so not an overclaim — but it is the one place the paper's voice shifts from "what the evidence forced us to remove" to "our refinement wins." Given that the subtraction arc is the paper's differentiating asset, the framing is slightly off-register, not wrong. **Defect layer: prose/register.** Repair optional: reframe as "the same measurement discipline applied to the routing axis" or leave as-is; does not block.

### F3 — minor — causal-chain seam — "force four requirements" overclaims the derivation

§6 L564: "Sections 4–5 force four requirements." Requirements (i)–(iii) are genuinely forced and carry citations; requirement (iv) (supersession as local edit over visible state) is a design stipulation with zero antecedent in §4–5 — the falsification series never tested a write path. The honest internal labeling ("we state this as a requirement now; the audit is its evidence payoff") rescues the logic but contradicts the opening verb. A careful reader performing exactly this gate's dependency test will notice. **Defect layer: narrative.** Repair: "Sections 4–5 force three of the four requirements; the fourth is a stipulation we impose and test in §8.2" — one sentence.

### F4 — minor — structural irony — v1 is falsified in §5.5 and headline-validated in §7

The semantic-routing variant dies in §5.5 as the fifth falsified mechanism ("the natural design, and it lost"), then reappears in §7 as the configuration whose 1.00±0.00 longitudinal result is the paper's validation centerpiece, and again in §8 as the ceiling row of the mainstream comparison. The paper does internally resolve this — compliance is carried by injection (shared by both variants), while the routing axis governs fact accuracy and cost — and §7.1 states exactly that resolution. But the resolution requires the reader to assemble it across three sections; the falsification section's closing convergence sentence (L556–558) does not warn that the "dead" variant is about to star in the validation. **Defect layer: narrative/ordering.** Repair: one forward-looking clause in §5.5 ("compliance, we will show, is unaffected — the axis governs cost and fact fidelity, not constraint compliance"), which is in fact the paper's own thesis stated precisely.

## Positive findings (material, credit where earned)

1. **The primed-control integration is exemplary subtraction-arc behavior**: the checker loophole *weakens* what the paper's own compliance number can mean and the paper says so in the mechanism section itself (L333–336) — evidence-discipline visible in the narrative rather than in a limitations footnote. This is the anti-smooth-world pattern done right.
2. **§sec:denominator is new since the design document and strengthens the method→evidence link beyond what storyline-v2 required**: units-of-analysis equivalence, post-treatment endogeneity named as such, worst-case bound computed and correctly framed as "not a model of the missing opportunities."
3. **The content-form falsification rewrite is fully absorbed without narrative scarring**: tab:twofactor's third-row mixed-form confession, the flat-injection-row "no benefit within noise" discipline, and the refined pathway × presence factorization all propagate consistently into the abstract, contributions, §8.1, and the binding-amplifier conclusion. The thesis upgraded; the corners upgraded with it. This is exactly the corner-body synchrony the fatal-pattern test looks for.
4. **The circularity objection is met inside the mechanism section** with three enumerated falsifiable predictions (primed control, weak-model dissociation, binding-when-read) — the construct-defense is structural, not rhetorical.
5. **r1 regression check — all 9 required changes absorbed** (storyline-v2 §4 table verified line-by-line against main-v2), and the four defense/revision passes in revision-log.md introduced **no story-level regressions**: the v3-validation integration, the missing-cell completion, the refined decomposition, and the defense-r3 closeout all landed inside the v2 structure without reordering, re-centering, or re-inflating any killed beat.

## Materiality judgment

None of F1–F4 changes what a reader believes after finishing the paper, misallocates the paper's center, or exposes a kill sentence a reviewer could write. F1 is the only one a hostile reviewer could quote against the paper ("your own fact table contradicts your intro") and is therefore major; it is still a one-clause repair. F3/F4 are seams a careful reader self-heals; F2 is register. The structural work storyline-v2 specified — re-centering, de-self-contradiction, write-path motivation, kill list, calibration — is done, and done in a way the subsequent evidence-driven revisions did not erode.

## Required changes before submission (optional but recommended; none structural)

1. F1: scope "largely solves itself" in §1 to retrieval-reachability. **(recommended — the only reviewer-quotable defect)**
2. F3: correct the §6 opening verb to distinguish forced requirements from the stipulated one.
3. F4: add the one forward-looking clause in §5.5 noting compliance is axis-invariant.
4. F2: optional register fix in §7.1.

---

## Friction notes for the skill author (appended per delegation contract)

1. **The verdict taxonomy has no slot for "executed design audit of a finished draft."** `accept-story`/`revise-story`/`redesign` presume a pre-writing artifact; for a post-execution audit the natural verdicts are pass/fail-on-execution plus regression detection. I mapped: executed-and-chain-intact → `pass`, noting the residual-major fallback explicitly. The skill should define the r2-mode verdict set.
2. **"Corner vs body" is the highest-value test in execution mode and the skill never names it.** The fatal pattern in mature drafts is not chain breakage but strength asymmetry between corners and body; an explicit corner-extraction protocol (abstract/intro/contributions/conclusion vs section text) would operationalize it.
3. **Forward-stipulation loops** ("we state X as a requirement now; section Y pays it off") are a legitimate structural device the module-mapping rubric doesn't recognize — the module is justified by *future* evidence, which is fine if labeled, but the rubric only asks "justified by which beat," inviting false gap findings.
4. **Regression auditing across revision passes is its own task type.** storyline-v2 was executed, but four subsequent evidence-driven passes (documented in revision-log) each could have re-broken the story; the skill gives no guidance on checking design-vs-execution-vs-drift as three distinct objects. The drift check (did defense rounds re-inflate killed beats?) mattered here and came back clean.
5. **Subtraction-arc integrity is a measurable property**: grep for comparative-superiority framings applied to own system vs competitors, check each is either absent or explicitly non-claimed. Worth adding to the anti-patterns list as the positive counterpart of "smooth-world narrative."
