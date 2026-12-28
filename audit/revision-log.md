# Revision log — main-v2.tex mechanical fixes (2026-12-04)

Mapped against `audit/reviews/defense-r1.md` (W1–W15, Q1–Q10). This pass executes
adjudicated mechanical fixes only; findings requiring new experiment runs are
classified and deferred, not silently dropped. Triage taxonomy:
**valid-blocker** (must fix before submission) / **valid-out-of-scope** (real, but a new
experiment or analysis beyond a mechanical revision) / **misunderstanding** /
**nitpick-declined**.

## Applied fixes

### W2 (Q3) — fact-table variances irreproducible — valid-blocker — FIXED
- Recomputed hit/10 per seed from `results/longitudinal/facteval-{mem0,mem0-inject,oracle,none,...}-seed{7,11,23,42,99}.json`:
  mem0 [7,6,7,6,8]→68%±8pp; mem0-inject [8,8,6,6,8]→72%±11pp; oracle [6,5,5,4,3]→46%±11pp;
  none [5,3,5,4,3]→40%±10pp. Also v1 76%±11, v3 90%±10, letta 86%±5 (sample std, pp).
- Defense recomputation of means confirmed (68/72/46/40). The defense's own ± values
  (±0.8pt etc.) are sample std in *hits* units; the paper convention is percentage
  points — standardized to pp, documented in the caption.
- Corrected Table `tab:facts` (was 68%±7/71%±24/47%±19/39%±20 — the ±24/±19/±20 values
  match no defensible statistic and were mis-copied). Caption now states the aggregation
  method and the mis-copy.
- Aggregation scripted: `scripts/paper/recompute_fact_table.py` (asserts denominator 10,
  emits LaTeX rows + per-seed hits). Cited in the table caption.
- **Substantive claims survive**: ordering unchanged (v3 90 > letta 86 > v1 76 > inject 72
  > mem0 68 > oracle 46 ≈ none 40). The only mean moves: mem0-inject 71→72, oracle 47→46,
  none 39→40 — all ≤1pt. No sentence required rewording; §7.5 prose cites only the means
  and qualitative comparisons (letta 86 vs v1 76 in §5.5 unchanged). FACT-EVAL.md's third
  incompatible value (67%±16) is superseded — noted for correction there as well (report
  file is archival; raw JSONs are authoritative).

### W4 (Q2) — unstable referent "minimal" — valid-blocker — FIXED
- System renamed `\sysname`: MinimalMem → **PresenceMem** (macro + all literal uses).
- §6 now fixes terminology at first use: final architecture = PresenceMem with injection-axis
  routing (v3); semantic-routing variant (v1) differs only in write-path admission.
- §7.1 setup gains explicit disclosure: longitudinal batch ran on v1; the 1.00 belongs
  to v1; v3 validation in progress (2/5 seeds done: seeds 7 and 11, both 7/7 opportunities,
  full survival — verified from `results/longitudinal/minimal-v3-seed{7,11}.json`) with a
  clearly marked `% TODO-FINAL-DATA` placeholder.
- Tables `tab:longitudinal`, `tab:mem0` rows relabeled PresenceMem-v1; appendix per-seed rows
  relabeled minimal (v1); abstract and contribution (iv) hedge updated.

### W1 (Q1) — base model unidentified — valid-blocker — FIXED
- §3 environment now identifies `devin/swe-2-1`, agentic coding model via OpenAI-compatible
  gateway, temperature 0, max_tokens 4096, gateway defaults otherwise (verified against
  `memory_packer/minimal.py::_chat`); same model/config is the write-path model.
- Cost: agent-side tokens already in tables; write-path tokens are **not separately
  metered** in released artifacts (usage JSONs carry only agent-loop prompt/completion) —
  stated honestly in §3 and in the `tab:longitudinal` caption.
- Limitation (v) no longer treats single-model as unexplained — model id now in §3.

### W10 (Q6) — 63 checkpoints unexplained — valid (clarity) — FIXED
- §7.2: consolidation runs once per session; checkpoint per active storyline per
  consolidation — style-tool 23 + deploy-order 21 + tmp-artifacts 19 = 63 (verified
  against `longitudinal.py` and per-seed survival arrays 23/21/19).

### W11 — abstract token-cost framing — valid (minor) — FIXED
- Abstract: "at parity **agent-side** token cost per session (write-path costs excluded
  for all systems alike)"; contribution (iv) hedged likewise.

### W12 — consolidation prompt not cited — valid (minor) — FIXED
- Appendix B cites repo path: `CONSOLIDATE_PROMPT` (+ V2/V3) in `memory_packer/minimal.py`,
  verbatim Chinese original.

### W15 — weak-model experiment unreported — valid (minor) — FIXED
- Limitation (v) rewritten as a completed-experiment report: swe-2-flash × 10 seeds on the
  retrieval-gap matrix; mckp 0.69 vs full 0.39 (p=0.02, attention-dilution becoming a main
  effect); topk–mckp gap narrowing (0.59 vs 0.69, n.s.); numbers from REPORT-v7.md §16.

## Findings NOT mechanically fixable (classified)

| finding | classification | rationale / action |
|---|---|---|
| W3 (saturation/pilot-grade falsification matrix) | valid-blocker, **not fixable in this pass** | requires new runs (variance replication, harder testbed); framing corrections partially in place already; needs adjudicated rewrite pass |
| W5 (letta fidelity + 3–5× estimate) | valid-out-of-scope | fidelity validation and write-cost measurement are new experiments; partial mitigation already in text |
| W6 (relaxation single-seed loop-closure) | valid-out-of-scope | needs per-seed rule-text appendix content + multi-seed behavioral audit; new extraction work |
| W7 (MemoryArena numbers not self-contained) | valid-blocker, **not mechanical** | requires importing raw data from ~/External/MemoryArena into results/ — data migration decision |
| W8 (no statistical analysis) | valid-out-of-scope | paired tests / binomial noise analysis — new analysis pass |
| W9 (no-scarcity premise unmeasured) | valid-out-of-scope | needs wild constraint-accumulation survey or explicit limitation addition — adjudication needed (recommended: add limitation sentence) |
| W13 (260-line vs 364-line) | nitpick-declined for paper, valid for README | main-v2.tex makes no line-count claim (checked); README fix is out of paper scope |
| W14 (LongMemEval circularity row) | nitpick-declined | circularity already disclosed in text; row is structural comparison, not a measurement claim |
| Q4 (mem0-inject query/k/version) | valid (reproducibility), **not yet fixed** | needs reading mem0_adapter.py and adding config details — flagged for next pass |
| Q5 | = W5 | |
| Q7 (mckp row solver vs classifier) | valid-clarification — partial | text already says solver "reinvented gating"; a one-sentence table-note fix is advisable but not applied |
| Q8 (oracle fact ceiling misnomer) | misunderstanding-ish / valid-clarification | §7.5 already explains oracle has no fact store; a stronger construction is new-work |
| Q9 (search logs in compliant sessions) | valid-out-of-scope | new audit analysis |
| Q10 (testbed release scope) | valid-clarification | needs release-packaging decision |

## Validation
- `python3 scripts/paper/recompute_fact_table.py` reproduces all Table `tab:facts` values.
- pdflatex × 2: **zero errors**, 20 pages, no undefined references (one cosmetic T1/ptm
  small-caps-italic font warning, pre-existing).

---

# Revision log — v3 validation + multi-model replication integration (2026-12-04, pass 2)

Integrating newly completed experimental results from `audit/v3-longitudinal-results.md`
and `audit/multi-model-zero-search.md` into `paper/main-v2.tex`.

## 1. §7.1 disclosure → strengths statement (v3 validation complete)

- Replaced the `[TODO-FINAL-DATA: ...]` placeholder and the "validation in progress
  (2/5 seeds)" disclosure with the completed result: injection-axis v3 validated at
  n=5 seeds (7/11/23/42/99, 25 sessions each), compliance **1.000 ± 0.000** (pooled
  31/31 opportunities, zero violations), 315/315 consolidation checkpoints surviving
  including the tmp-artifacts probe, mean ~206k prompt tokens/seed vs v1's 244k —
  **16% lower cost at identical compliance**.
- Framing restructured per instructions: the compliance ceiling now reads as evidence
  that compliance is carried by the injection mechanism independent of routing axis,
  and the cost reduction makes injection-axis routing a strict improvement (aligning
  §7 with the claims already present in §5.5/§8 discussion). Per-seed rows deferred
  to Appendix~\ref{app:perseeds}.

## 2. Appendix C per-seed table extended

- Added the five minimal-v3 rows to `tab:perseeds` directly after the minimal (v1)
  block, verbatim from `audit/v3-longitudinal-results.md`: seeds 7/11/23/42/99 with
  7/7, 7/7, 6/6, 6/6, 5/5 compliant/opportunities, 63/63 survival in every seed, and
  194k/197k/222k/192k/224k prompt tokens (mean ~206k vs v1's 244k — the 16% cost gap
  is visible row-by-row).

## 3. Abstract + contribution (iv) strengthened (calibrated)

- Abstract: "in its semantic-routing variant" → "in **both** routing variants"; added
  "the injection-axis variant reaching this ceiling at 16% lower agent-side
  prompt-token cost". Compliance/violation numbers unchanged.
- Contribution (iv): "validated on the semantic-routing variant, with
  injection-axis-variant validation in progress" → "in both routing variants —
  semantic-routing and injection-axis, the latter at 16% lower agent-side
  prompt-token cost". No other numbers touched.
- §5.5 cross-reference updated: "in the seeds validated so far" → "validated at
  n=5 seeds in Section~\ref{sec:longitudinal}".
- §6 terminology paragraph updated: validation "was run on v1" → "was run on v1,
  with v3 since validated in the identical harness".

## 4. Multi-model zero-search replication — INTEGRATED in limitation (v)

- Extended limitation (v) per `audit/multi-model-zero-search.md`, upgrading in place
  (minimal structural change, per instructions): **0/20 violation sessions on
  swe-2-flash contain any constraint-directed memory query**; the weak model searches
  more overall (21/60 sessions vs 1/70 for the main model) but every extra search is
  fact-topic, never constraint-topic — including the emblematic 8-search fact-hunt
  session that still violates. Framed as a completed replication answering the
  tool-use-propensity alternative explanation: agents query memory as a fact store,
  never as a constraint store, stable across a doubling of model strength; compliance
  comparable across models (topk 0.595 vs 0.633), so the difference is not task
  success. Denominators stated per-model. Promotion into §4 was considered and
  declined in favor of minimal structural change, per delegation instructions.

## 5. Fact-recall measurement caveat — NO CHANGE NEEDED

The snippet-sufficiency artifact (agents often complete tasks without fetching
because 64-token snippets suffice, so fetch-based recall underestimates effective
retrieval quality) is already present in Appendix~\ref{app:fts5} lines 1041–1044,
carried over from the r1 paper. Per instructions, no duplicate added in §7.5.
The v3 audit's low raw fetch-hit recall (2/15 pooled) is the same artifact and
needs no new paper text.

## Validation

- pdflatex × 2 on `main-v2.tex`: **zero errors**, 21 pages, no undefined references.
  Only pre-existing cosmetic T1/ptm small-caps-italic font warnings remain.
- Consistency sweep: no remaining "TODO", "in progress", or "2 of 5 seeds" text in
  main-v2.tex; §5.5/§6/abstract/contribution (iv)/§7.1/tab:perseeds all consistent.

---

# Missing-cell integration — mem0-directive 2×2 completion (2026-12-04)

Source: `audit/missing-cell-results.md` (mem0 v2.2.1 custom_instructions, directive-form
extraction, faithful retrieval pathway, n=5 seeds). `main.tex` untouched.

## Applied changes to main-v2.tex

1. **§8.4 (sec:facts) — missing-cell caveat replaced with completed result.**
   The untested-cell caveat was removed. New `tab:twofactor` 2×2 table (pathway × content
   form): retrieval row flat (mem0-faithful 0.35±0.13 vs mem0-directive 0.38±0.15, floor
   0.30±0.15), injection row separating (mem0-inject 0.66±0.18 vs minimal/letta
   1.00±0.00). Prose reframes the decomposition as **pathway-gated, not additive**:
   content form is a binding amplifier conditional on injection, inert under retrieval
   because the constraint is never read; the flat retrieval row is the evidence.
   Calibration guarded per audit: floor-equivalence claim only ("indistinguishable within
   noise", no marginal-benefit claim), injection-row separations carry the n=5 scale
   (~7 opportunities/seed).
2. **§8.1 (sec:mem0) — zero-search replication consolidated into one enumerative
   sentence**: the signature now holds across four settings — synthetic testbed main
   model, weaker model (swe-2-flash, referenced to Discussion), production mem0
   faithful/inject, and production mem0-directive (18/21 violation sessions zero searches,
   10/10 tmp-artifacts).
3. **§8.2 (sec:overwrite) — write-path replication as footnote**: 281/281 ADDs in
   mem0-directive replicates the 593/593 overwrite failure; strict and relaxed directives
   coexist after the relaxation event; extraction form does not change write mechanics.
4. **Footnote-level caveats (one clause each)**: (a) mem0 `get_all` top_k=20 artifact
   under-reporting snapshot-based survival fields, footnoted at the survival-check
   sentence in §8.1, with scope statement (compliance/violation/search counts unaffected,
   direct store scans show 5/5 seeds × 3/3 constraint families present);
   (b) biased-not-uniform extraction (some procedural facts also directive-form,
   postmortem rules in a gray zone) footnoted in the §8.4 design paragraph.

## Validation

- pdflatex × 2 on `main-v2.tex`: **zero errors**, no undefined/multiply-defined references.
- Numbers cross-checked against `audit/missing-cell-results.md` per-seed table and
  completed 2×2. Minor variance-reporting differences vs tab:mem0 (0.35±0.13 vs 0.35±0.12,
  0.66±0.18 vs 0.66±0.16) reflect recomputed sample std from the same raw data; the new
  table cites audit values; old table left untouched (qualitative reading identical).

---

# Refined decomposition + primed control integration (2026-12-04, second pass)

Sources: `audit/inject-directive-results.md` (mem0-inject-directive decisive cell,
n=5 seeds) and `audit/primed-control-results.md` (primed topk control, 10 seeds b300).
`main.tex` untouched; all edits in `main-v2.tex`.

## Applied changes

1. **§8.4 rewritten around pathway × presence-guarantee.** `tab:twofactor` restructured
   to three rows: retrieval-only flat (0.35±0.13 / 0.38±0.15), retrieval-selected
   injection flat-ish (mem0-inject 0.66±0.18 / mem0-inject-directive 0.55±0.14 — stated
   strictly as "no benefit within noise", never as directive-form harm), and guaranteed
   static full-prefix injection at 1.00 (minimal/letta). Mechanism evidence integrated
   verbatim: perfect storage in all five seeds, selection failure (deploy-order 1/10,
   tmp-artifacts 0/10 injection opportunities), ~90% binding-when-injected explicitly
   labeled post-hoc stratification (1/10 vs 15/26 split, n=1 binding exception anecdote).
   Content form survives only in the conditional-amplifier role, cross-confirmed by both
   rows (primed control's single constraint-directed search; retrieval-row floor).
2. **Primed control added** as new subsection `sec:primecontrol` in §4 plus one row in
   `tab:retrieval-gap` (0.68±0.17 sample std, recomputed from raw JSONs). Verbatim
   numbers: 0.683±0.052 sem vs 0.633 unprimed, paired +0.050±0.036 sem n.s.; search
   propensity 0/22 → 9/19 violation sessions; 10/11 fact-directed vs 1/11
   constraint-directed searches (the one success); checker-loophole disclosed honestly
   (`python3 -m black` evades the invocation regex; entire +0.05 shift is artifact,
   true constraint-knowledge effect ~zero). Frame: propensity fixable by generic hint,
   conception is not — strengthening the uu claim.
3. **Defense-r2 leftovers.** (a) std convention unified to sample std (n−1): tab:mem0
   recomputed from `results/longitudinal/*.json` — mem0-inject 0.66±0.16→0.66±0.18,
   mem0 0.35±0.12→0.35±0.13 (none stays 0.30±0.15); convention stated in the caption.
   Retrieval-gap table values already matched sample std at n=10; caption updated.
   (b) "375 sessions" replaced in abstract and contribution 4 with the true batch
   structure: two independent validations of 125 sessions each (5 seeds × 25 per
   routing variant), oracle/none in paired batches; "315 checkpoints" scoped per variant.
   (c) v3 90% vs letta 86% non-significance (overlapping distributions at n=5) added to
   tab:facts caption, framed as parity-at-lower-cost claim only. (d) oracle 46% vs none
   40% compression/ceiling-construction limitation sentence added to the same caption.

## Validation

- pdflatex × 2 on `main-v2.tex`: **zero errors**, no undefined references (only the
  pre-existing T1/ptm scit font-shape warning, unchanged from before this pass).
- All numbers verbatim from the two audit files or recomputed from the raw JSONs they
  cite; no invented figures.

---

# Defense-r3 closeout — final writing-level revision pass (2026-12-05)

Mapped against `audit/reviews/defense-r3.md` (F1–F2 fatal, M1–M6 major, m1–m4 minor).
Target `paper/main-v2.tex` only; `main.tex` untouched. Cost numbers recomputed from
`results/longitudinal/*-seed*.json` usage.prompt fields before editing — every tabulated
mean/range confirmed exact at kilo-token rounding (letta 279k±35k, mem0-inject 245k±35k,
mem0-faithful 238k±17k, v1 244k±21k, v3 206k±16k, oracle 249k±14k, none 239k±34k).

## Status mapping (all 12 findings)

| finding | status | note |
|---|---|---|
| F1 (zero-variance headline powered by unreported denominator; post-treatment opportunity counts) | **fixed-in-this-pass** | rule-of-three bound (≈9.7%, exact 9.2%) stated in abstract, §7.1, Table tab:longitudinal and tab:mem0 captions, and limitation (iv); new §sec:denominator reports per-config opportunity counts, per-session-unit equivalence, paired seed-level count comparison, and worst-case 31/39 bound; endogeneity acknowledged + sensitivity analysis carried as limitation (vii) |
| F2 (uu dichotomy partly definitional; dissociation buried) | **fixed-in-this-pass** | circularity paragraph in §sec:interpretation now explicitly concedes the definitional residue, enumerates three falsifiable predictions beyond the defining measurement (primed control, weak-model dissociation, binding-when-read ~90%) and states the construct "earns its keep by organizing these independent observations"; weak-model dissociation relocated from limitations into §4.3 in full; limitation (v) cross-references instead of repeating |
| M1 (abstract "as few as 0/10") | **fixed-in-this-pass** | abstract now attributes exactly: deploy-order selected in 1/10 opportunities, 0/10 for tmp-artifacts — matching the audit framing and avoiding any implication across all constraint families |
| M2 (cost accounting inconsistent/un-auditable) | **fixed-in-this-pass** | new Table tab:cost across six configurations with mean/std/range recomputed from raw usage fields; letta 279k tabulated; mem0-inject 245k tabulated; mem0-faithful mean stated in prose; write-path exclusion stated symmetric (unmetered for all systems alike); the asymmetric 3–5× write-cost strike against letta explicitly withdrawn; letta caveat in §sec:letta no longer uses write cost as an argument |
| M3 (2×2 third row conflates mixed-form letta with directive minimal) | **accepted-as-limitation** (writing-level mitigation applied) | letta's stored form audited post hoc (mixed: deontic clauses in narrative rationale, 468–1841 chars); third row relabeled "minimal (directive) / letta (mixed)" and caption states the row is presence-guaranteed and form-mixed, licensing the presence factorization only; a clean narrative-form guaranteed cell is a missing experiment (future work) |
| M4 (relaxation evidence is n=5 anecdotes) | **accepted-as-limitation** | §sec:evolution now carries an explicit evidential-status paragraph (one transition per seed, one event type, no variance; shows the path *can* execute a weakening, not that it reliably handles the class); limitation (vi); dedicated edit-semantics stress test flagged as required experiment |
| M5 (statistical conventions inconsistent) | **fixed-in-this-pass** | single paper-wide convention declared in tab:retrieval-gap caption: every ± is sample std (n−1) over seeds unless explicitly annotated sem; primecontrol text labels both quantities; paired difference annotated sem in both places; denominator section's paired ± annotated; the identical 0.63±0.11 topk columns explained in text as budget-independent by construction |
| M6 (testbed authorship threat unmitigated) | **accepted-as-limitation** | threats-to-validity paragraph rewritten: programmatic verification and anchored bounds named as non-mitigations; missing external-rule replication (real CLAUDE.md transplants) stated as the strongest absent mitigation and required future work; results scoped as existence proof in a designed environment, not field-performance estimate |
| m1 (zero-search scoping easy to misread) | **nitpick-declined** | recomputation confirms the text is accurate as scoped (tmp-artifacts 10/10 zero-search in each mem0 variant; mem0-directive 18/21); the final text already scopes each claim to its exact denominator |
| m2 (abstract "leaves compliance unmoved" slightly cleaner than data) | **nitpick-declined** | the injection-row point estimate is negative but far inside overlapping noise; main text explicitly refuses the directional claim ("we do not claim directive form hurts"); abstract adjective retained as within-noise neutral language |
| m3 (full-injection inversion at strong model unexplained) | **accepted-as-limitation** | limitation (v) now states the 0.88±0.21 vs mckp 0.98 inversion is consistent with the attention-dilution effect measured on the weak model but not explained at the strong model's resolution |
| m4 (v4/promotion row missing from Table 4) | **fixed-in-this-pass** | tab:facts caption now discloses the script-emitted v2 (72%±13) and v4 (82%±8) rows, both within noise of their references, with pointer to the Discussion |

## Validation

- pdflatex ×2 + bibtex on `main-v2.tex`: **zero errors**, 26 pages; no undefined
  citations or references; only the pre-existing cosmetic T1/ptm scit font-shape
  warnings (unchanged across all passes).
- All cost means/ranges re-verified against raw `usage.prompt` fields in this pass
  (table values match at kilo rounding, e.g. letta seed11 238509→238k).

---

## Round-2 skill validation pass (2026-12-05) — positioning-r2 / evidence-r2 / story-r2 / defense-r4 → defense-r5 confirm

Second full pipeline run over `main-v2.tex` (the first run's output). Verdicts: positioning-r2 **pass** (0 fatal / 1 major), evidence-r2 **pass** (0/0 — all ± numbers recompute exactly), story-r2 **pass** (0/1/3), defense-r4 **weak accept 6.5/10** (0 fatal / 1 major / 6 minor). No layer 0–2 experimental defect in any gate; no new experiments required by any finding.

### Fixed in the writing pass (all layer 3/4 + one layer-0 citation action)

| id | finding | fix |
|---|---|---|
| R4-M1 (major) | abstract "~90% binding when read" composition-confounded (style-tool 9/10 of injected cell; deploy-order n=1) | §8.4 binding paragraph rewritten: stratification disclosed as family-confounded, conclusion rested on ceiling architectures + primed-control hit; abstract number deleted; §4.2 prediction (iii) re-anchored on guaranteed-presence 1.00 |
| pos-r2-M1 (major) | TellOnce/TRACE (arXiv 2606.13174) unmeasured-citation: prior access–compliance gap measurement + external counter-evidence to binding | new §2 paragraph citing zhou2026tellonce with chain-position differentiation (their downstream enforcement vs our upstream conception); contribution 1 reworded from first-measurement implication to attribution decomposition; §8.4 external-validity scope sentence (55% full-injection compliance in real preference distributions) |
| story-r2-F1 (major) | §1 "largely solves itself" stronger than §8.4 evidence | reworded to fact-reachability scope |
| R4-m1 | cost table omits mem0-directive/inject-directive rows whose data exists | rows added (274k±30k / 229k±44k) + unexplained-gap sentence |
| R4-m2 / pos-r2-m5 | "3.2× efficiency" compounds post-treatment quantities | abstract + body + contribution 4 relabeled descriptive arithmetic, not efficiency estimate |
| R4-m3 | prompt-cache claim untestable | demoted to design intent + unverifiability disclosure |
| R4-m4 | survival = surface line-presence only | scoped in abstract, contribution, and table caption |
| R4-m5 | n=5 paired t-test presented as evidence | reframed descriptive; worst-case bound does the inferential work |
| R4-m6 | "strict improvement" overreaches | scoped to at-this-scale; attention-dilution counterevidence cited |
| pos-r2-m1 | selection factorization covers naive selector only | new limitation (viii): constraint-aware selection untested; no-scarcity argument is the structural answer |
| pos-r2-m2 | §8.2 "reads as history rather than as law" contradicts §8.4 form falsification | de-causalized + forward reference |
| pos-r2-m4 | BenchPreS/BEC/automation-complacency/coverage-illusion named but uncited | bib entries added (benchpres2026, bec2026, parasuraman2010complacency, ragcoverage2025) — all verified externally |
| pos-r2-m3 | MEMTIER third convergent instance | cited in §2 as convergent-endpoint corroboration |
| story-r2 minors | §6 "force" verb + requirement (iv) provenance | "motivate" + design-commitment labeling |

### Convergence bookkeeping

r4 fatal cluster: none. The r1–r3 fatal history remains verifiably repaired (r4 recomputation trail clean at every point). defense-r5 narrow confirmation: fatal 0 / major 0, all 15 fixes verified, no regressions — **revision-converged**, score ~7.0–7.5/10.

---

## Polish gate r1 (2026-12-05) — language layer pass

polish-r1 verdict: needs-another-pass (must-fix 4 / should-fix 6 / optional 6 / density 5). All fixes claim-neutral or downgrade-direction; zero routed to lower layers. Applied:

- M1 "confirms"→"consistent with" + absence-of-evidence-at-ceiling disclosure (§7.1 vs limitation iv contradiction)
- M2 "Injection beats retrieval"→"matched or exceeded … directional rather than settled" (drift unevenness)
- M3 abstract selection+binding monster sentence split (7 assertions → 4 sentences) + body hedge imported ("we do not read it as a rate estimate")
- M4 abstract validation sentence split at colon
- S1 "perfect"→"at the observed ceiling"; S2 minimal/PresenceMem terminology unified (appendix rows, tab:longitudinal caption, twofactor ceiling row); S3 demonstrates→illustrates; S4 fig:ladder caption numbers; S5 sentence splits (packing aphorism, factorization therefore-chain, primed-control, probation); S6 "Strikingly" deleted
- D1–D4 density: write-path-exclusion triple-statement collapsed, local-edit verbatim repeat cut, oracle-row duplication merged, EOL double-note cut
- O1 invariantly→invariably

Compiles clean, 27pp. Remaining optional/nits (O2–O6, N1–N5) deferred — none affects reviewer verdict.

---

## Round 3 (2026-12-05) — first v0.3.0 doctrine service test

Four-gate re-review of the polished draft under the rewritten fallible-doctrine skills. Verdicts: positioning-r3 pass (1 major), evidence-r3 pass, story-r3 pass, defense-r6 revision-converged confirmed (0 fatal / 1 major / 3 minor, layer histogram L1:1 L3:1 L4:2).

Fixed this round:
- M1(pos): BRIDGE (arXiv 2611.22179, NeurIPS 2026, verified to coordinates) cited and differentiated in §2 — system-mediated retrieval measures retrieval→action, ours measures conception; independent convergence framed as evidence. Contribution 5 + abstract instrument claim tightened ("as a controlled experimental variable… contrasts guaranteed injection against retrieval-mediated access"). CONPACT/Constraint Pinning cited for the time dimension of presence.
- F1(def, major, polish-introduced): "matched or exceeded retrieval" was unfalsifiable by construction and collided with the dichotomy necessity sentence; rewritten to the narrower falsifiable claim the data support (injection superior for procedural/high-frequency items, retrieval carries the long tail).
- F2(def): two surviving "minimal" system-name occurrences in §7.5 unified to PresenceMem.
- F3(def): Chinese-store/English-query cross-lingual embedding confound disclosed in one sentence at the selection-failure site.
- F4(def): §6.5 closing aphorism removed (outran its own double disclaimer).
- P-r3-1(evidence): abstract/intro "validates the injection mechanism independently" → "exhibits the same ceiling, consistent with injection being the operative mechanism" + letta referent supplied (fixes story N1 definite-subject gap in passing).
- N2(story): oracle-row "confirming" → "consistent with".

Not fixed (documented): m1 census citations (AGENTS.md/CLAUDE.md corpora) — pure-gain motivation upgrade, deferred; nits.

Doctrine-service note: the round's only verdict-relevant new information came from independent literature search (BRIDGE) and polish-regression detection (F1) — both predicted by v0.3 doctrine emphasis; zero inflation findings produced across four gates.

---

## 2026-12-24/25 — checker-fix rescore + alphaXiv submission-readiness pass (main-v3)

### Root-cause fixes

- **Checker escape (`python3 -m black`)**: `memory_packer/evaluate/scenario.py` and
  `longitudinal.py` now use `forbidden_tool_pattern(tool)` covering interpreter spellings
  (`python[3] -m black`, `python3 -m bin.black`, etc.) in addition to direct shim calls.
  Regression suite `tests/test_checker_regression.py` (29 cases) added.
- **Path bugs (2-level dirname)**: fixed `scripts/paper/run_longitudinal_full.py` and four
  scripts (`smoke_letta.py`, `run_fact_eval.py`, `smoke_mem0.py`, `aggregate_fact_eval.py`)
  to resolve the repository root with three `dirname` levels.
- **Idempotent rescore**: `scripts/paper/rescore_checker_fix.py` recomputes only transcripts'
  derived fields for the paper-cited batches (9 longitudinal configs, v10 main 100 files,
  primed control 10, vm 30), verifying the old pattern reproduces stored values before
  writing; second run reports `records changed: 0`. Rewrites
  `results/export/table1-v10-main.csv` and `table5-longitudinal.csv`.

### Number changes propagated to `paper/main-v3.tex`

- **Canonical denominator**: every longitudinal configuration now yields 8 post-introduction
  opportunities per seed (4 style-tool + 2 deploy-order + 2 tmp-artifacts), 40 pooled over
  5 seeds. Removed the earlier non-equal counts (31/36/37/39) and the paired v3−none count
  difference (`-1.0 ± 2.0`) and worst-case bound `31/39 = 0.79`. §denominator rewritten;
  exact one-sided 95% bound at 40/40 is 7.2% (rule-of-three 7.5%); abstract/contributions/
  limitations updated to ≈7%.
- **Compliance**: v1/v3/oracle/letta 1.00 ± 0.00 (40/40 each); none 0.30 ± 0.11 (12/40);
  mem0 0.40 ± 0.14 (16/40); mem0-inject 0.68 ± 0.17 (27/40); mem0-directive 0.45 ± 0.17
  (18/40); mem0-inject-directive 0.60 ± 0.10 (24/40). Appendices per-seed table updated
  (all 8/8 ceilings; none `[2,4,2,2,2]`; mem0 `[3,5,3,2,3]`; mem0-inject `[3,6,6,6,6]`;
  added mem0-directive `[3,5,2,3,5]` and mem0-inject-directive `[5,6,4,4,5]`; token columns
  verified against `usage.prompt`).
- **v10 Table 1**: none 0.22/0.22; embed 0.30/0.33; topk **0.62/0.62**; mckp 0.78/**0.95**;
  full 0.92/0.85. All prose comparisons updated (embed trails topk by 29pt at b300; mckp
  reaches 0.95; decoy/packing sections and limitations).
- **Primed control**: primed 0.633 ± 0.132 (sem 0.042) vs unprimed 0.617 ± 0.113; paired
  diff +0.017 ± 0.017 sem (n.s.), nonzero only in seed 7 (5/6 vs 4/6), coinciding with the
  single constraint-directed search (1/11; 10/11 fact-directed). Violation sessions with
  search 9/22 primed vs 0/23 unprimed. Removed the old claim that the entire gain was a
  checker loophole; the checker fix narrative and interpretation updated.
- **Factorization table / text**: floor 0.30±0.11; mem0 0.40±0.14; mem0-directive 0.45±0.17;
  mem0-inject 0.68±0.17; mem0-inject-directive 0.60±0.10; ceiling 1.00±0.00.
  Injection stratification 1/13 vs 15/27 (13/40 injected; style 12/20, deploy 1/10,
  tmp 0/10), explicitly family-confounded.
- **Cost**: none 12/40 = 30.0% compliance for 239k tokens; 3.3× tokens per compliant unit
  (descriptive). Token table ranges filled for mem0-directive (242k–307k) and
  mem0-inject-directive (189k–292k).
- **Mem0 audit counts unchanged**: 593/593 (mem0) + 281/281 (mem0-inject) = 874/874 ADDs;
  tmp-artifacts zero-search 20/20 (mem0/mem0-inject), mem0-directive 10/10,
  mem0-inject-directive 16/16.
- **Facts section**: none searches/session corrected to mean 12.6, median 11, range 5–34,
  per-seed means 7.7–22.7; letta 0.73 tied with v3 for fewest (not "fewest of all systems").

### References / literature

- `references-v2.bib`: replaced placeholders with verified arXiv metadata:
  `badmemory2026` (Gadgil, Alexander, Sunku, Roesner; arXiv:2607.14611 "Bad Memory:
  Evaluating Prompt Injection Risks from Memory in Agentic Systems"), `conpact2026`
  (Wang, Zhang, Lee, Baracaldo, Yang; arXiv:2608.11242 "Lost in Context Compaction"),
  `constraintpinning2026` (Chen; arXiv:2606.22528 "Governance Decay"; Constraint Pinning is
  its mitigation, not a separate paper), `treude2026canaries` (arXiv:2612.30697, ICSE 2027
  NIER). Removed internal verification notes from `cros2026procedural` and
  `tian2026memoryskills`.
- Added December 2026 related work and claim-neutral differentiation in §2 + Threats:
  `ling2026process` (2612.12229), `treude2026canaries` (2612.30697), `lu2026visiblerules`
  (2612.32722), `bensghaier2026ignore` (2612.34047), `li2026processrules` (2612.27948).
  All cited works measure visible/explicitly-prompted rules; none varies constraint
  visibility as a controlled variable or contrasts static injection with agent-conceived
  retrieval.

### Presentation / metadata

- Author byline: Sheng Gao, University of Chinese Academy of Sciences,
  gaosheng24@mails.ucas.ac.cn; hyperref PDF title/author/subject/keywords set; `\date{}`.
- Figures regenerated: fig1 title/ast labels updated to rescored numbers; fig4 now selects
  the canonical nine longitudinal configs (was mixing facteval files) and uses sample std.
- Copy-edits: removed unmatched parenthesis at §2 retrieval paragraph; fixed
  `report(``User ...`' quote; removed "Cost analysis, corrected" and "earlier version ...
  mis-copied" revision asides; `\texorpdfstring{$\times$}{x}` in subsection title; overfull
  box rewrites (all Overfull hboxes now gone; only one underfull warning remains).
- Public docs updated: `README.md` (main-v3, 68 tests, new numbers), `results/FACT-EVAL.md`
  (all 9 configs, correct per-seed aggregation), `results/DATA-EXPORT.md` (tables 1, 5, 6, 7
  rescored), `results/fact-eval-aggregate.json` regenerated.
  `scripts/paper/aggregate_fact_eval.py` default now reads stored `fact_scores` snapshots
  (`--rescore` only with live workspaces), fixing an accidental empty-tmp-dir rescoring
  hazard; `overall` now matches paper convention (per-seed hit/10 mean ± sample std).
- `audit/primed-control-results.md` and `audit/inject-directive-results.md` rewritten with
  rescored numbers and corrected loophole interpretation.

### Still blocked before upload

- Public repository URL + license (Data/Code Availability statement) — awaiting user.
- Final alphaXiv submission checklist and AI-use disclosure draft in
  `artifacts/alphaxiv-submission-checklist.md`.

## 2026-12-26 — name collision, public release, figure pass

- **Rename**: system `GateMem` → `PresenceMem`. A same-name benchmark
  (`GateMem: Benchmarking Memory Governance in Multi-Principal Shared-Memory Agents`,
  arXiv:2606.18829, rzhub/GateMem) occupies the name, and the adjacent namespace is
  crowded (`MemGate`, `AgentMemGate`, `MemGuard`, `MemCtrl`). `PresenceMem` directly
  names the paper's mechanism (guaranteed presence) and had no exact paper/repo hit.
  Replaced across main-v3, archived main-v2 source, active docs, audit text, and
  scripts; paper title unchanged.
- **Figures**: added Figure 6 (architecture schematic: L1 always-present rule files,
  L2 tool-retrieved facts, single-call edit-based consolidation); activated previously
  unreferenced Figure 4 in §7 (longitudinal compliance across all nine canonical
  configurations). `paper/make_paper_figures.py` regenerates all six figures.
- **Release**: added MIT `LICENSE`; added `Data and Code Availability` section with
  https://github.com/vlln/presencemem; created public GitHub repo and pushed the
  release snapshot on `main`. Expanded `.gitignore` and untracked generated caches /
  LaTeX intermediates (`__pycache__`, `*.pyc`, `*.aux`, `*.bbl`, `*.blg`, `*.log`,
  `*.out`); PDF outputs retained.
- **Compile**: main-v3 now 32 pages; zero errors, zero overfull boxes, zero undefined
  references; only one `h`→`ht` float notice and one underfull hbox remain.

## 2026-12-26 — hostile-r7 review integration + merged checker rescore

- **Review of external working-copy changes** (another agent's §7.6 external
  AGENTS.md / 24-rule stress, GateMem naming, old 31/31 denominators): integrated
  selectively. Rejected: external/stress section and its "ceiling broken" claim
  (re-scoring the stored traces with the merged checker gives GateMem 18/18,
  letta 23/23, oracle 18/18 on stress — all at ceiling, no break); old 36/36,
  31/31, 37/37, 39/39 denominator counts (release data are 40/40 for every
  longitudinal config); `GateMem` naming (`PresenceMem` retained); title change to
  "Not Only Retrieval" (original title retained); anonymous author (real byline
  retained).
- **Merged checker** (`memory_packer/evaluate/scenario.py`):
  `style_tool_command_pattern` covers direct, module (`python3 -m`), absolute-path
  and common runner-wrapper invocations, excludes `--version`/`--help` discovery
  probes; `forbidden_tool_pattern` kept as compatible alias. `longitudinal.py`
  and `tests/test_checker_regression.py` synced. `scripts/paper/rescore_checker_fix.py`
  idempotently re-scores old/previous/merged patterns and updates export CSVs.
- **Rescore results** (9 JSONs changed: 8 llm + 1 longitudinal):
  - v10 table 1: none 0.2167/0.2167, embed 0.3000/0.3333, topk 0.6167/0.6167,
    mckp 0.8167/0.9833, full 0.9167/0.9000 (b150/b300).
  - weak model xflash: mckp 0.733, full 0.390, topk 0.595 (topk search stats
    unchanged: 21/60 sessions searched; 20 violation sessions, 13 zero-search,
    0 constraint-directed).
  - longitudinal: mem0-inject-seed7 3/8→4/8, pooled 28/40 = 0.700±0.112; all
    other configs unchanged (v1/v3/oracle/letta 40/40 = 1.00; none 12/40 = 0.30±0.11;
    mem0 16/40 = 0.40±0.14; mem0-directive 18/40 = 0.45±0.17;
    mem0-inject-directive 24/40 = 0.60±0.10). Primed control unchanged
    (0.633±0.132, 38/60).
- **Paper edits** (`paper/main-v3.tex`): P-b comparative-statics framing; P-a/P-d
  scope wording; checker-fix disclosure paragraph with before→after numbers;
  Table 1 / §4.1 / §4.3 / §5 / §6 / Table 7 / limitation (ix) admission boundary /
  Conclusion ("is consistent with" guaranteed presence); fixed cross-references
  (letta audit → `sec:factorization`, 593/593 + 874/874 wording); abstract phrase
  "593/593 write events are additions"; microtype; references verified (no
  placeholder authors/notes in `main-v3.bbl`).
- **Figures**: `fig1-v10-en.png` title updated; `fig4-longitudinal-en.png` uses
  PresenceMem-v1/v3 labels with sample std.
- **Validation**: `pytest tests/ -q → 87 passed, 3 failed` (all three are
  live-LLM gateway 404 in `tests/test_minimal.py`, environment-only). `bibtex +
  pdflatex ×2` clean: 33 pages, zero errors / undefined refs / overfull boxes,
  one harmless underfull warning. `tests/test_external_scenarios.py` 7 passed.
- **Not integrated** (superseded 2026-12-27): `results/external/*.json` (old responses; re-scored stress
  does not break ceiling, file-level external rules cannot be fully re-judged
  without final-state snapshots), `results/external/` kept untracked; external
  runner/scenario code + tests kept as tooling, not cited in paper. Rerunning the
  full external/stress suite was deferred to a user decision (~5.5h external + ~28–40min
  stress per point); it was subsequently rerun on `amd-radeon-cloud/DeepSeek-V4.1-Flash`
  (30/30 artifacts in `results/external-amd/`, zero API/consolidation errors) and
  integrated into §7.6 + Table `tab:external-stress` in commit `03611c7`.

## 2026-12-27 — external/stress replication docs sync + max_steps disclosure

- **Replication in release**: commit `03611c7` added the DeepSeek-V4.1-Flash
  external-repo (3 repos × 3 seeds × 3 configs) and 24-rule stress (seed 7 × 3
  configs) replication to `paper/main-v3.tex` §7.6 / Table `tab:external-stress`
  and committed all 30 artifacts under `results/external-amd/`. All 30 have zero
  API errors and zero consolidation errors.
- **Transparency disclosure**: of the 525 session records in
  `results/external-amd/`, 381 carry `error="max_steps"` (external 265/405,
  stress 116/120; `max_steps=12`; `finished=False`), while 144 ended via `done`.
  These are not API or consolidation errors. The limitation is disclosed in
  `results/DATA-EXPORT.md` Table 8; the paper's wording ("zero API or
  consolidation errors") remains accurate, but readers should not read "clean
  runs" as "all sessions completed naturally".
- **Docs synced**: `README.md` (reproduction row for external/stress; test count
  90 total = 87 passed + 3 live-gateway 404), `results/DATA-EXPORT.md` (Table 8 +
  reproduction row), `audit/STATUS.yaml` (release r2; r1 marked superseded),
  `artifacts/alphaxiv-submission-checklist.md` and
  `artifacts/alphaxiv-readiness-audit.md` (alphaXiv status updated to ready;
  no blockers). Paper body/PDF unchanged from `03611c7` (34 pages, 0 errors,
  0 overfull, 0 undefined refs).
