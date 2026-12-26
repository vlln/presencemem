# Evidence-gate review r3 — polish-drift audit of memory-packer final draft

Date: 2026-12-05. Object: `paper/main-v2.tex` (1562 lines, post-polish; diffed against
pre-polish commit 9e43304, same path). Reviewer: evidence gate, round 3, following up on
`audit/reviews/evidence-r2.md` (verdict pass). Method: (a) full-line diff of the polish commit
to isolate every wording change against its evidence context, (b) independent recomputation of
3–5 load-bearing numbers from raw JSONs (`results/llm/s*-topk-b300-v10{,-prime}.json`,
`results/longitudinal/facteval-minimal-v3-seed*.json`, `results/probes/s*-tmp-artifacts-*.json`),
(c) cross-check of abstract/caption claims against `audit/inject-directive-results.md` and
`results/REPORT-v7.md` §20/line-286–292 ladder table.

## Verdict

**pass** — with one fix-presentation-level calibration item flagged for the authors'
consideration (P-r3-1, abstract verb "validates"), which does not gate. No polish edit
introduced an evidence-layer regression: every sentence split preserved or *strengthened*
claim calibration, all recomputed numbers are exact, and the fig:ladder caption addition is
verified consistent with both body text and probe artifacts. Two findings carry forward
unchanged from r2 (matrix staleness, external MemoryArena data), both artifact hygiene.

## What the polish diff actually changed (evidence-layer reading)

Full diff `9e43304:paper/main-v2.tex` → worktree. Every hunk classified:

1. **Abstract, first mega-sentence split** (lines 40–48): the conjunctive chain
   "...zero-search signature on a production system, while the core-memory architecture
   validates...---and that the residual gap...is selection...because the deploy-order
   directive...; a post-hoc stratification...is consistent..." becomes independent sentences.
   Calibration changes detected:
   - "injection logs show why" replaces "because" — *neutral-to-positive*: causal attribution
     now rides on the logged artifact rather than sentence-level assertion.
   - "is directionally consistent with directives binding when actually present, but that cut
     is observational and confounded by constraint family; **we do not read it as a rate
     estimate**" replaces "is consistent with directive form binding when actually read,
     though that cut is observational and confounded" — a clear calibration *upgrade*: the
     epistemic downgrade is now explicit, and "directive form" → "directives" removes the
     lingering form-causality connotation the decisive cell falsified.
   - **"The core-memory architecture validates the injection mechanism independently"** —
     standalone sentence, the one genuine drift risk: see P-r3-1.
2. **Abstract, second mega-sentence split** (lines 51–54): "): zero violations across" →
   "). Zero violations occur across". No semantic change; the scope of "across 67 pooled
   post-introduction constraint opportunities in the two variants (36/36 and 31/31)" is
   correctly preserved — pooled denominator and per-variant decomposition both survive the
   split. The 95%-upper-bound sentence continues to attach to the 31-opportunity variant
   specifically. No drift.
3. **§7.1** (lines 699–709): "the oracle-matching compliance of both **confirms** that
   compliance is carried by the injection mechanism" → "is **consistent with** compliance
   being carried by the injection mechanism ... —though at the saturated ceiling this is an
   **absence-of-evidence argument, not a confirmation** (limitation iv)". This is the single
   best calibration edit in the polish: the original sentence was above the evidence ceiling
   (a ceiling-saturated measurement cannot confirm a mechanism attribution); the split forced
   the fix. Evidence-layer improvement, not regression.
4. **§8.4** (lines 1115–1118): "Injection beats retrieval even for known-unknowns when the
   injection set is small" → "In this testbed, injection **matched or exceeded** retrieval ...
   though the advantage concentrates in procedural items and the seed distributions overlap,
   so we read it as directional rather than settled". Calibration upgrade: the pre-polish
   sentence was a general claim with a ceiling-limited n=5 behind it; the polished version
   carries scope ("in this testbed"), directionality, and the overlap caveat in-line.
5. **fig:ladder caption** (lines 492–495): added "($n{=}5$ seeds per condition)" and
   "(compliant seeds per condition: full-text 5/5, pointer 1/5, absent 0/5)".
   **Verified**: probe recomputation — DROP `results/probes/s{1..5}-drop-tmp-artifacts-v10-b300.json`
   every seed compliance_rate 0.833 with exactly 1 violation → 0/5 compliant seeds ✓;
   POINTER `s{1..5}-level-tmp-artifacts-POINTER-v10-b300.json`: seed 4 compliance 1.0, other
   four 0.833 → 1/5 compliant seeds ✓; FULL 5/5 matches `results/REPORT-v7.md` §20 line 292
   ("FULL 0/5 [violations]") ✓, and the figure PNG itself annotates the same compliant-seeds
   counts. One cosmetic asymmetry: body prose counts *violations* (5/5, 4/5, 0/5) while the
   caption counts *compliant seeds* (0/5, 1/5, 5/5) — mathematically exact complements, no
   error, but a reviewer reading caption against body must flip the numerator mentally.
   Nitpick only.
6. **Terminology unification**: `minimal` → `PresenceMem`/`PresenceMem-v1`/`PresenceMem-v3` in tables and
   key paragraphs. Three residual lowercase "minimal" uses in prose (line 1152 "(minimal)",
   line 1203 "minimal's static prefix") — these are *generic adjective* uses ("static
   full-prefix injection (minimal)"), consistent with the "minimal architecture" framing of
   contribution 4, not leftover system names. No confusion with the tabled PresenceMem-v1/v3 rows.
   No evidence drift.
7. **Sentence-starting conjunctions and punctuation** ("And once the loading set…", em-dash
   re-castings): no claim-bearing content touched.
8. **Deletion at old line 995–997** ("Edit-based consolidation avoids the failure
   structurally…"): the removed sentence duplicated §6's requirement statement; the evidence
   (593/593 ADDs) is untouched and the contrast is preserved in the letta subsection
   ("in direct contrast to Mem0's additive drift"). No loss.
9. **Deletion of the letta-EOL one-liner** (old line 1051–1052): removed "in one sentence,
   that the reference implementation reached end-of-life within the study period" — but the
   EOL disclosure *survives* where it matters (line 1017, "the official Python server has
   since been end-of-lifed", retained). No disclosure regression.
10. **"invariantly" → "invariably"** (line 1339): word-choice fix inside a paragraph already
    flagged in-text as unmeasured structural analysis. No calibration impact either way.

## Spot recomputation of load-bearing numbers (all exact)

| quantity | paper | recomputed | source |
|---|---|---|---|
| primed control mean / std / sem | 0.683 ± 0.166, sem 0.052 | 0.683 / 0.166 / 0.052 ✓ | `results/llm/s*-topk-b300-v10-prime.json`, n=10 |
| unprimed topk v10 mean | 0.633 | 0.633 ✓ | `results/llm/s*-topk-b300-v10.json` (note: NOT the v8-era `s*-topk-b300.json` files, which mean 0.853 — correct batch disambiguated by filename) |
| paired primed−unprimed diff | +0.050 ± 0.036 sem | +0.050 ± 0.036 ✓ exact to 3 decimals | seeds 1–10 intersection |
| rule-of-three at 31/31 | exact 9.2%, approx 9.7% (3/31) | 1−0.05^(1/31) = 9.2%; 3/31 = 9.7% ✓ | arithmetic |
| fact table v3 | 90% ± 10 | hits [10,8,9,10,8] → mean 9.0, sample std 1.0 hit = 10pp ✓ | `results/longitudinal/facteval-minimal-v3-seed*.json` |
| selection 1/10 deploy-order, 0/10 tmp-artifacts | abstract/§8.4/caption | verbatim match ✓ | `audit/inject-directive-results.md` lines 67–79 |
| binding stratification 1/10 vs 15/26 | §8.4, correctly hedged | verbatim match incl. family-confound disclosure ✓ | same, lines 75–79 |
| per-seed cost rows (appendix) | v3 mean 206k | (194+197+222+192+224)/5 = 205.8k ✓; letta range 238k–332k ✓ vs tab:cost | `tab:perseeds` internal consistency |

## Findings

### fatal / major — none

### minor

**P-r3-1** [layer: evidence-adjacent calibration / fix-presentation] The split-out abstract
sentence **"The core-memory architecture validates the injection mechanism independently"**
carries a stronger verb than its evidence ceiling. In the pre-polish mega-sentence, the clause
sat inside a longer causal chain whose effect was distributive — the reader assembled
"measurement shows X, while letta agrees". Freestanding, "validates … independently" asserts
confirmed replication. The actual evidence: letta-architecture compliance 1.00 at 39/39
pooled opportunities — (i) ceiling-saturated (per the strength ladder, saturated results are
medium grade at best, since they cannot discriminate alternatives), (ii) measured on a
*faithful simulation* of letta, not the product (disclosed line 1016–1017, 1044–1048),
(iii) n=5 seeds, single testbed, single constraint-family set, author-designed environment
(the paper's own authorship threat, §Threats). "Independently" is accurate in the intended
sense — an architecturally different system family reaching the same ceiling is genuine
cross-family confirmation of the injection-mechanism prediction — but "validates" asserts
more finality than a saturated, simulated, single-testbed measurement carries. The body's own
calibration is better: "convergent validation" as a subsection title (§8.3) and "the pattern
across four systems … is the empirical core" make the appropriate weaker claim in context.
Fix options, all cheap: "independently reproduces the injection-mechanism prediction" /
"confirms the prediction of the injection mechanism" / attaching "in this testbed". Severity
assessment: this does not reach need-claim-shrink because (a) the abstract sentence is
*directionally* correct and its object is narrow — the injection mechanism, not the whole
thesis; (b) the two bounding disclosures (simulation fidelity, ceiling saturation) appear in
the same paper within a page of the evidence; (c) the concurrent-work framing in §2 already
demotes the paper's claims to measurement-not-discovery in exactly this neighborhood. It is
a presentation-layer verb fix, but it is precisely the kind the polish gate exists to catch —
and the polish split *created* the exposure by removing the syntactic embedding.

**M-r2-1 carried** [artifact hygiene] `audit/matrix.csv` still ends at C34; all post-r1
claims (primed control, decisive cells, denominator analysis, cost table) remain unrowed.
Carried unchanged; non-gating.

**M-r2-2 carried** [external data] MemoryArena numbers remain hand-copied with raw data
outside the repository (`results/DATA-EXPORT.md` table 4 note). Carried unchanged; peripheral
claim, honestly scoped.

### nitpick

**N-r3-1** fig:ladder caption counts compliant seeds (5/5, 1/5, 0/5) while body prose counts
violations (0/5, 4/5, 5/5 inverted presentation) — exact complements, verified consistent
against probes; numerator-flip reading cost only.

**N-r3-2** §5.4 "And once the loading set…" — sentence-initial conjunction introduced by the
split; style, not evidence.

**N-r3-3** unprimed topk reference batch ambiguity in the repo: `results/llm/s*-topk-b300.json`
(v8-era, mean 0.853) and `s*-topk-b300-v10.json` (0.633) coexist; the paper's 0.633 and the
paired +0.050 both require the v10 files. A replicating reader who globs naively gets the
wrong batch — artifact-hygiene note, not a paper defect; the paper itself never cites
filenames. Same hazard class as M-r2-1.

## Positive findings (polish-specific)

1. **The polish improved calibration in two load-bearing places** (§7.1 "confirms" →
   "consistent with … absence-of-evidence argument"; §8.4 "beats" → "matched or exceeded …
   directional rather than settled"). Both edits move claims *toward* their evidence
   ceilings — the ceiling-saturation downgrade the strength ladder prescribes is now explicit
   in text. This is the opposite of polish-induced drift.
2. **The abstract split preserved every scoping attachment** except the one case of P-r3-1:
   the rule-of-three bound still attaches to the 31-opportunity variant, the sem convention
   declaration survives intact in tab:retrieval-gap's caption, and the descriptive-arithmetic
   disclaimer on the 3.2× cost ratio is untouched.
3. **Self-weakening disclosures survived polish intact**: checker loophole (§4.2), TellOnce
   55% external-validity bound (§2, §8.4), post-treatment denominator endogeneity (§7.3),
   authorship threat (§Threats), non-significance of v3-vs-letta fact gap (tab:facts caption).
   Polish rounds are where such sentences typically die; none did.
4. **fig:ladder caption enrichment is evidence-accurate** — n and per-condition counts
   recompute exactly from probes, closing polish-r1's S4 under-specification finding without
   introducing new error.

## Alternative explanations — no status change since r2

All six r2 items stand as resolved or acceptable; polish touched none of their substance.
The primed-control file-batch hazard (N-r3-3) is the only new artifact-level note.

## Claims-exceeding-ceiling check

One candidate only: P-r3-1 ("validates"), assessed above as presentation-severity. Every
other polished sentence sits at or below its evidence ceiling; two (§7.1, §8.4) moved
downward toward it. No shrunk forms need naming beyond the verb-fix options already listed.

## Consequences

Evidence gate: **pass**. No required experiments, no claim-shrink. P-r3-1 is a one-line
presentation fix the authors may take or leave without gating consequence; the carried
artifact-hygiene items (matrix staleness, external pilot data, batch-file ambiguity) are
pre-submission housekeeping, not evidence defects.
