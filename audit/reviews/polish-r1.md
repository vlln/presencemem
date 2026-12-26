# Polish Gate Review — r1 (calibration audit, no edits applied)

- Target: `paper/main-v2.tex` (1560 lines, post-defense-r5, revision-converged)
- Date: 2026-12-05
- Verdict: **needs-another-pass**
- Counts: must-fix 4 / should-fix 6 / optional 6; density cuts 5; claim-affecting edits proposed: 0 (all fixes are downgrade-direction or claim-neutral)

Mode note: review + fix-list only; no text in `main-v2.tex` was modified. Line numbers refer to the
current file. Preconditions verified: defense converged; nothing below strengthens any claim — every
calibration item is a downgrade or a clarity repair that leaves the claim untouched.

---

## Verdict

**needs-another-pass** — not because the draft is careless (it is the most heavily hedged draft in
the audit history), but because 5 rounds of defense revision left *uneven* hedging: the same claims
are stated at ceiling-honest strength in the abstract/§7/limitations and at noticeably stronger
strength in three mid-body locations, and the abstract carries the two heaviest multi-claim sentences
in the paper. No defect routes to a lower layer: every finding is fixable by downgrade or split,
which is exactly this gate's license.

## 1. Calibration audit

### 1a. Overclaim-verb scan (demonstrates / proves / significantly / universally / robustly / enables)

| location | verb | verdict |
|---|---|---|
| L401 "demonstrably willing to use the tool" | demonstrates | OK — direct behavioral count (21/60 vs 1/70) |
| L1403 "significantly *beats* unselective full injection (0.39, p=0.02)" | significantly | OK — an actual significance test is reported |
| L352/1088 "not significant" usages | — | OK, honest |
| L964 "the universal failure point for both Mem0 variants" | universally | OK — literally every opportunity in scope |
| L1118 "universally writing the default port 8000" | universally | borderline — evidence gate passed the underlying facteval data, but "universally" rests on n=5 seeds × no-memory/oracle rows; acceptable, see nit N5 |
| L1426 "as our own L1 admission judgment demonstrates" | demonstrates | **overstated** — the existence of a write-time classification output does not *demonstrate* that a constraint-aware selector could approximate presence guarantees; the sentence already hedges with "could in principle", so the verb is the only wrong strength. → should-fix S3 |
| L1498 "enabling the survival analysis" | enables | OK — literal tooling fact |
| proves / robustly | — | absent (good) |

### 1b. Calibration defects (must-fix = strength mismatch a reviewer is trained to catch)

**M1 — L699–700: "confirms" contradicts the paper's own limitation (iv).**
> "the oracle-matching compliance of both **confirms** that compliance is carried by the injection mechanism rather than by the semantic routing axis"

Evidence tension: limitation (iv) (L1390–1395) states the ceiling-saturated testbed "cannot
distinguish any two injection architectures" and that 31/31 carries a 9% upper bound. The v1/v3
invariance argument is real but it is an *absence-of-evidence* argument at ceiling resolution — the
correct strength is consistency, not confirmation. Proposed after: "…is **consistent with** compliance
being carried by the injection mechanism rather than by the routing axis". Severity: **must-fix**
(internal contradiction between §7.1 and §8 is exactly what hostile reviewers quote).

**M2 — L1115: "Injection beats retrieval even for known-unknowns" overstates its own evidence.**
> "Injection beats retrieval even for known-unknowns when the injection set is small---the dichotomy
> marks retrieval as *necessary* for facts, but not superior."

Three internal counters: (a) the caption of the very table this paragraph interprets says v3 vs letta
"is not significant at n=5 … we claim no advantage there, only parity at lower cost" (L1088–1089);
(b) §discussion demotes the same observation to "a directional indication, not a settled fact"
(L1360–1362); (c) letta's injection advantage is "concentrated in one item family" (procedural items).
The declarative principle-shaped sentence is stronger than both bookends. Proposed after: "**When the
injection set is small, injection matched or exceeded retrieval even for known-unknowns in this
testbed** — though the advantage is concentrated in procedural items and the seed distributions
overlap (Section discussion)." Severity: **must-fix** (this is a drift-type uneven hedge: same claim,
three different strengths).

**M3 — Abstract L37–47: the selection+binding monster sentence (defense-r5 holdover).**
One syntactic structure carries ≥7 independently assessable assertions: (1) write path never
overwrites 593/593; (2) stores directives as narratives; (3) reproduces zero-search on a production
system; (4) core-memory architecture independently validates injection; (5) residual gap is selection
not content form; (6) equalizing form leaves compliance unmoved *because* deploy-order selected 1/10
and tmp-artifacts 0/10; (7) the post-hoc stratification is consistent with directive-form binding when
read, though observational/confounded. The causal "because" in (6) welds evidence to conclusion inside
one breath. Split suggestion (no edit applied):

1. "A mechanism-level audit of production memory systems shows the extraction-pipeline write path
   never overwrites (593/593 write events are additions) and stores directives as narratives,
   reproducing the zero-search signature on a production system."
2. "The core-memory architecture validates the injection mechanism independently."
3. "The residual gap of retrieval-mediated injection is selection, not content form: equalizing
   stored form within one production pipeline leaves compliance unmoved, and injection logs show why
   — the deploy-order directive is selected into the injection in only 1/10 opportunities (0/10 for
   tmp-artifacts)."
4. "A post-hoc stratification of the same traces is directionally consistent with directives binding
   when actually present, but that cut is observational and confounded by constraint family; we do
   not read it as a rate estimate."

Note on binding strength: the abstract's stratification clause is *almost* correctly hedged, but
"is consistent with directive form binding when actually read" is marginally stronger than the body's
"we deliberately do not read this stratification as a rate estimate … the binding conclusion rests on
the ceiling architectures and the primed-control hit, **not on the pooled ratio**" (L1209–1215). After
the binding-number deletion (90% falsified as composition confound), the abstract is the one corner
still giving the stratification a supporting-evidence role. The fix is the addition of "we do not read
it as a rate estimate" — a downgrade/clarification, within license. Severity: **must-fix**.

**M4 — Abstract L48–60: the validation monster sentence.**
One sentence carries: convergent-endpoint framing + oracle-match claim + full validation design +
zero-violation counts + no-memory contrast + zero silent rule loss + surface-check caveat — 6
assertions. Split at the colon into (a) framing + match claim + design, (b) the numbers, (c) the
survival result with its surface-check caveat. Severity: **must-fix** (same claims-per-sentence
disease, second-worst instance, also in the highest-visibility text in the paper).

### 1c. Four-corner consistency (title / abstract / intro / discussion-as-conclusion)

- No standalone conclusion section exists; §8 discussion+limitations+threats is the de-facto fourth
  corner. Not a defect in itself; flagged as optional O6.
- Title "Agent Memory is Not Retrieval" is a universal negative; the subtitle scopes it to behavioral
  gating of unknown-unknowns. Acceptable as title convention — the abstract's first sentence
  immediately re-scopes to "designed and evaluated almost exclusively as retrieval problems". No fix.
- Contribution 4 (L116–129) mirrors the abstract's hedging almost verbatim (observed ceiling, 9%
  upper bound, surface line-presence) — **consistent**. Good.
- The one corner-to-body gap is M3's stratification clause (abstract stronger than §factorization).
- Everything else — 16% cost, oracle-match, zero-search, selection mechanism — is corner-consistent.

### 1d. Drift audit (uneven hedging of the same claim across sections)

| claim | strong form | careful form | verdict |
|---|---|---|---|
| v1/v3 both at ceiling ⇒ injection carries compliance | "confirms" (L700) | limitation (iv): ceiling "cannot distinguish" (L1390) | M1 |
| injection vs retrieval for facts | "Injection beats retrieval even for known-unknowns" (L1115) | caption n.s. disclaimer + "directional indication, not settled" (L1362) | M2 |
| v3 constraint compliance | "remains perfect" (L578) | everywhere else: "observed ceiling … point estimates coincide at a ceiling, not equivalence" | S1 |
| stratification as binding evidence | abstract "is consistent with" (L45) | body "do not read as a rate estimate" (L1209) | covered in M3 |

**S1 — L578: "while constraint compliance remains perfect"** → "remains at the observed ceiling"
(one word; aligns with the paper's own carefully established vocabulary). should-fix.

## 2. Claims-per-sentence audit (heaviest instances, split suggestions only — no edits)

Ranked by assertion count per syntactic structure:

1. **Abstract L37–47** — ≥7 assertions (M3, split given above).
2. **Abstract L48–60** — 6 assertions (M4, split given above).
3. **L695–704 (§7.1 setup)** — one sentence welds: causal attribution (injection not routing) + cost
   improvement claim + "not strict dominance" hedge + attention-dilution cross-reference. Split into:
   (a) what the v1/v3 invariance shows [with M1 downgrade]; (b) the cost reading at this scale;
   (c) the dominance hedge as its own sentence.
4. **L352–357 (primed control)** — "Strikingly, even this small shift is an artifact … : auditing …
   exposed a loophole — primed agents probe …, discover …, and invoke …, a spelling … that the
   checker's pattern does not match." 4–5 assertions. Split at the colon and again before "a spelling".
5. **L557–563 (packing)** — "dynamic online value adaptation actively hurt (… because …), and once
   the loading set is …, the budget is never binding — and a knapsack without a binding budget is a
   classifier." 3 assertions; the two "and" joints are claim boundaries. The final aphorism deserves
   its own sentence — it is the section's point.
6. **L1187–1192 (factorization)** — "the injection row is now flat as well: … — we do not claim …;
   the point is that … . The entire residual gap … is therefore architectural …, and the per-session
   injection logs … identify which architectural property: selection." The "therefore/and" chain
   stacks conclusion on evidence on mechanism. Split before "The entire residual gap".
7. **L578–584 (routing)** — "v3 reaches 90% detail accuracy **while** constraint compliance remains
   perfect … **and** token consumption decreases" — three independent outcome claims in one while/and
   chain. Split into three short sentences (also enables the S1 word fix).
8. **L1288–1292 (blindspot)** — "SPS ordered exactly by injected quantity (…) — in a
   passive-injection world, every form of selection is negative optimization, **not because** … **but
   because** …" — measurement + generalization + two-part causal gloss. Split the em-dash.
9. **L1369–1373 (probation)** — "the mechanism showed no measurable benefit (…) — but for an
   instructive reason …" then "Static routing already injects …, so …; **and more fundamentally**,
   each fact … is needed once, so the repeat-access structure … does not exist in the testbed at
   all." Semicolon joins two distinct explanations; split at "and more fundamentally".
10. **Intro contribution 4 (L116–129)** — mirror of abstract M4; fix both or neither, keep them
    synchronized.

## 3. Lexical restraint

### 3a. Terminology consistency — the minimal/PresenceMem/v1/v3 family

The terminology-fixing paragraph (L605–612) is good and necessary, but execution is incomplete:

- **S2a — tab:longitudinal caption (L724)** says "*minimal* here is the semantic-routing variant
  (v1)" but no row in that table is named "minimal" — rows are labeled "PresenceMem-v1". The caption
  references a name the table does not use. should-fix.
- **S2b — Appendix tab:perseeds rows (L1512–1522)** use "minimal (v1)" and "minimal-v3" while the
  body tables use "PresenceMem-v1/v3". Same systems, two names, no gloss in the appendix. should-fix.
- **S2c — tab:twofactor (L1140)** ceiling row reads "minimal (directive) / letta (mixed)" — here
  "minimal" is ambiguous between v1 and v3 (claim-neutral since both inject constraints in full, but
  the reader cannot tell which artifact). should-fix.
- v2 and v4 appear exactly once each (L573, L1095) with adequate glossing — OK.
- injection-axis / semantic-routing usage is consistent and each is defined — OK.
- unknown-unknown/known-unknown uniform, defined once in a quote block — OK.

### 3b. Coinages — legitimacy test

| coinage | existing word? | verdict |
|---|---|---|
| catalog effect | nearest neighbors (automation complacency, coverage illusion) are *different* mechanisms, and the paper explicitly declines "coverage illusion" with a citation (L200–203, L506–508) | **legitimate** — exemplary handling |
| pointer ambiguity | no existing term for half-information-resolving-toward-disregard | legitimate |
| decoy poisoning | descriptive, standard-adjacent | legitimate |
| retrieval as probation, injection as tenure | genuinely novel concept (admission learning dynamics); presented as tentative metaphor ("may well be", L1377) | legitimate |
| load visibility | methodological variable name, no standard term | legitimate |
| scarcity-free budget(s) | the plain phrase "the budget never binds" already exists in the text (L561) — the coinage adds nothing over it | **O3 optional**: replace the contribution-list mention with plain wording or drop |
| confidence amplifier (L486) | vivid but borderline-literary; the sentence already carries the mechanism | optional, keep — it earns its cost as the section's memorable line |

### 3c. Rare words / literary phrasing (non-native reviewer cost)

- **S6 — L352 "Strikingly,"** — classic AI-flavor sentence-opener, and the sentence it introduces is
  self-undermining (the shift is an artifact); the drama is misplaced. Delete the word. should-fix.
- O1 — L1337 "invariantly" → "invariably" or "always" (non-standard word choice).
- O2 — "die twice" / "the optimization dies" / "per-task selection dies" — the death metaphor occurs
  3× including a section heading; once is flavor, three times is a tic. Keep the heading, plain-word
  the other two. optional.
- O4 — idioms: "earns its keep" (L433), "at the moment it bites" (L362), "red herring" (L1339) —
  individually fine, collectively a mild non-native tax. optional.
- O5 — "Memory system design, in sum, is mechanism selection, not capability scaling." (L1242) — a
  one-line aphorism closing §6; it adds a framing rather than restating, but it is unearned by any
  evidence about "capability scaling" specifically. Weakest sentence in the section; optional cut.

## 4. Density audit (no venue — absolute water only)

One-sentence-per-section test passes everywhere — no section is empty; §2's long positioning is
justified by the crowded concurrent-work landscape. The water is *repetition*, not padding:

- **D1 — L863–865**: "All figures are agent-side prompt tokens … Write-path calls are not separately
  metered … excluded for every system alike, and no comparison in this paper uses them." — this is the
  **third** near-verbatim statement of the write-path exclusion (§3 L266–268, tab:longitudinal caption
  L731–735, tab:cost caption). Keep §3 or §cost as the canonical statement, delete or shrink the
  others to cross-references.
- **D2 — L995–997**: "Edit-based consolidation avoids the failure structurally: the writer always
  sees the complete current rule file, so supersession is a local edit rather than a
  retrieval-dependent decision." — verbatim repeat of L654–655 (§architecture) and the third
  occurrence of the phrase within one subsection (L976 opens with it too). Cut the closing sentence;
  the subsection's first sentence already does the work.
- **D3 — L1124–1126**: the "oracle row requires explanation" paragraph restates the tab:facts caption
  (L1090–1093) almost verbatim. Merge into one location — caption or text, not both.
- **D4 — L1051–1052**: "We also note, in one sentence, that the reference implementation reached
  end-of-life within the study period." — hollow meta-commentary about its own brevity, and a pure
  restatement of L1016's parenthetical. Cut.
- **D5 — L739–744**: "Table shows the central result … behavioral confirmation that constraints
  cannot be retrieved by agents unaware of them" — the trailing clause restates the thesis yet again
  (7th+ occurrence of the compliance-tracks-injection refrain across the paper). The refrain itself is
  fine as a spine; this instance is decoration on a table the reader has just been walked through.
  Optional trim.

No uniform-sentence-rhythm deserts found; rhythm variance is generally good — the defense rounds
left hedged but human prose. Hollow transitions ("It is worth noting") — absent. Good.

## 5. Caption self-containment spot-check (4 captions)

| caption | verdict |
|---|---|
| tab:retrieval-gap | excellent — even carries the paper-wide std/sem convention; fully standalone |
| tab:mem0 | self-contained, includes ceiling-caveat pointer and the zero-search finding; good |
| fig:arena | self-contained, pilot-grade caveat present; good |
| **fig:ladder** | **S4 — under-specified**: "Pointers do not halve the violation rate; they are ignored almost as completely as absent rules" gives no n (5 seeds), no numbers (5/5, 4/5, 0/5), and no gloss of the three conditions; a reader who skips §granularity cannot reconstruct the experiment. should-fix. |
| tab:twofactor | very long but the length is evidentiary disclosure, not water; the form-mixed-row caveat is exactly what a caption should carry. Pass. |

## 6. Claim-affecting edits proposed

**None.** Every proposed change is either (a) a downgrade of strength to match evidence already in
the paper (M1, M2, S1, S3), (b) a claim-neutral clarity/terminology/density repair, or (c) a sentence
split that preserves content. No strengthening anywhere; nothing routed upward. In particular, the
stratification-binding residual in the abstract (M3) is fixed by *importing the body's own hedge* —
no evidence judgment required.

No defects route to lower layers: all evidence underneath the flagged sentences exists in the
artifacts at the downgraded strength.

## 7. Remaining nits

- N1 — L75–78: the industry-adoption framing ("memory architecture of choice in the most widely
  deployed agent products … academically sophisticated memory systems see little production
  adoption") is uncited folk knowledge. Motivation-grade, but one citation (e.g. the Aletheia or
  badmemory work already in §2) or a softener would armor it. optional.
- N2 — L53–54: abstract's "(surface line-presence)" caveat is compressed to the point of opacity for
  an abstract reader; the full explanation exists only in tab:longitudinal's caption. Acceptable —
  abstract compression is legal here because the phrase signals rather than explains. Note only.
- N3 — L689–693: the parenthetical rule-of-three vs exact-bound arithmetic ("9.2% … the
  rule-of-three approximation gives 3/31 ≈ 9.7%") is meticulous but reads as nervous; one bound with
  a footnote would do. optional.
- N4 — L850–851: mem0-directive / mem0-inject-directive rows lack range values ("---") while every
  other row has them; either fill or footnote why. cosmetic.
- N5 — L1118 "universally" — see 1a; if the facteval data shows even one non-8000 default-port
  session, this word is wrong. Verify against artifact before keeping. cheap check, real downside.

---

### Summary of counts

- **must-fix (4)**: M1 confirms-vs-ceiling contradiction; M2 injection-beats-retrieval drift;
  M3 abstract selection+binding sentence (split + import body hedge); M4 abstract validation sentence (split).
- **should-fix (6)**: S1 "perfect"→ceiling; S2 minimal/PresenceMem naming (a/b/c count as one item family);
  S3 "demonstrates" L1426; S4 fig:ladder caption; S5 sentence splits 3–10 of §2 (counted as one program);
  S6 "Strikingly".
- **optional (6)**: O1 invariantly; O2 death-metaphor tic; O3 scarcity-free coinage; O4 idiom cluster;
  O5 §6 closing aphorism; O6 no-conclusion-section note (+N1–N5 nits untracked in counts).
- **density cuts (5)**: D1 write-path-exclusion triple-statement; D2 local-edit verbatim repeat;
  D3 oracle-row caption/text duplication; D4 EOL double-note; D5 thesis-refrain decoration.
