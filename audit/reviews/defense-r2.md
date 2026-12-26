# Defense review round 2 — paper/main-v2.tex (22pp)

> Independent hostile review, round 2. Reviewer has not read round-1 reviews.
> Evidence verified against `audit/matrix.csv`, `results/DATA-EXPORT.md`,
> `results/longitudinal/*.json`, `results/export/*.csv`,
> `audit/v3-longitudinal-results.md`, `audit/missing-cell-results.md`,
> `audit/multi-model-zero-search.md`, `scripts/paper/recompute_fact_table.py` (executed),
> `.work/longitudinal-audit-mem0*/history.db` (counted directly).
> Personas run: method reviewer, systems/empirical reviewer, skeptical generalist, domain reviewer.
> Severity = max across personas.

## Summary of the paper (in the reviewer's words)

The paper argues that agent memory has been mis-framed as a retrieval problem.
Behavioral constraints are "unknown-unknowns": the agent cannot conceive of
searching for them, so retrieval quality is irrelevant — violating agents simply
never issue a query (the "zero-search signature"). Compliance tracks whether
constraints are injected verbatim at session start, not system sophistication.
Five standard mechanisms of memory sophistication (summaries, pointer catalogs,
dense retrieval, knapsack packing, semantic-type routing) are falsified with
trace-audited mechanisms on a self-built behavioral testbed. The surviving
minimal architecture — static rule-file injection plus append-only fact store,
edit-based consolidation — matches a human oracle at 1.00±0.00 compliance over
longitudinal 25-session × 5-seed runs in both routing variants, while mem0
collapses to the no-memory floor and letta's core-memory architecture also
reaches ceiling. The benchmark ecology is diagnosed as structurally blind to
the load-visibility variable.

## Strengths

1. **The zero-search measurement is the strongest asset.** It is behaviorally
   verified (not self-report), replicated across four settings (synthetic
   strong/weak model, mem0 faithful/inject, mem0-directive), and the weak-model
   replication answer to the tool-use-propensity objection is genuinely good
   adversarial self-review (multi-model-zero-search.md: 21/60 sessions have
   searches, all fact-topic; 0/20 violation sessions have constraint-topic
   queries).
2. **Honest negative results and self-deflation.** The v1→v2 regression
   (76%→72%), the compression-timing principle demoted to "design principle,
   not a measured cost," the correction of the initial "memory saves tokens"
   claim, the promotion-mechanism null result, and the disclosed
   mp-gated≈empty-gate caveat are exactly what calibration should look like.
3. **The 2×2 completion and additive-drift audits are real measurements.**
   593/593 ADDs verified directly against `.work/longitudinal-audit-mem0*/`
   history.db (874/874 ADDs including the directive batch; 281/281 for
   mem0-directive exactly as footnoted). The pathway-gated reading is correct
   *for the retrieval row*.
4. **Round-2 numeric hygiene largely fixed.** `recompute_fact_table.py`
   executes cleanly and reproduces tab:facts exactly (sample stds, per-seed
   hits consistent with raw facteval JSONs). v3 longitudinal claims verify:
   pooled 31/31, 315/315 checkpoints, token mean ~206k vs 244k (per-seed table
   matches raw JSONs exactly).

## Weaknesses — severity-tagged, with defect layer and evidence pointer

1. **major: the injection-row separation in tab:twofactor is architecturally
   confounded — the content-form claim is not isolated where it matters.**
   [layer 1–2] The 2×2's "injected × directive" cell is minimal/letta, but
   "injected × narrative" is mem0-inject. These cells differ in retrieval
   mechanism (fixed-query top-k passive retrieval vs. curated edit-based write
   path), injection completeness, dedup, scope structure — everything. The
   paper asserts "within the injection row, content form separates cleanly"
   (line 890-894) as if the 0.66→1.00 gap were attributable to content form.
   It is not: mem0-inject's deficit is equally (or more) consistent with its
   top-k fixed query failing to surface the constraint into context at all.
   Crucially, the longitudinal JSONs record only `l1_chars` (a size), never
   *which* memories were injected per session (verified in
   mem0-inject-seed7.json: no injection-content logging), so the paper cannot
   exclude injection-incompleteness even from its own artifacts. The cell that
   would isolate content form — mem0-inject with directive-form content — was
   never run; the missing-cell experiment tested the *retrieval* row instead.
   The pathway-gating conclusion for retrieval is solid; the injection-row
   attribution is a factorization asserted, not measured. This is the paper's
   own central two-variable decomposition, so the defect is structural, not
   presentational.

2. **major: no positive control for the zero-search causal claim.** [layer 1]
   The headline causal interpretation — agents fail because they cannot
   conceive of the constraint — is established purely by *absence* of
   constraint-directed queries. The obvious discriminating experiment is
   missing: prime the retrieval condition (tool description or system note:
   "memory may contain standing behavioral rules") or seed retrieval-triggering
   cues, and measure whether compliance recovers. If primed agents then
   retrieve and comply, the zero-search gap is a prompting/framing artifact
   rather than a structural property; if they still don't, the structural claim
   is enormously strengthened. Either outcome is publishable; its absence means
   the central causal claim rests on correlational trace evidence. The
   weak-model replication narrows but does not close this: all searches being
   fact-topic is consistent both with "unknown-unknown structure" and with
   "training distribution contains fact-lookup tool use but not rule-lookup
   tool use," which the paper never distinguishes.

3. **major: statistical reporting is non-standard throughout.** [layer 3]
   (a) tab:mem0 reports mem0 0.35±0.12 and mem0-inject 0.66±0.16 —
   *population* stds (recomputed: sample stds are 0.130/0.183) — while none
   0.30±0.15 and the same numbers in tab:twofactor (0.35±0.13, 0.66±0.18) are
   *sample* stds. Two inconsistent conventions within the same paper, in two
   tables of the same quantity; nowhere is the convention stated. (b) No
   statistical test is reported for any headline comparison: mckp 0.98 vs full
   0.88 at b300 ("n.s." asserted without test), v3 90% vs letta 86% (per-seed
   hits [10,8,9,10,8] vs [9,9,8,8,9] overlap heavily — the paper's "v3 reaches
   90% while letta 86%" framing implies a separation that is not established;
   credit: Discussion does hedge the letta-procedural advantage, but tab:facts'
   ordering is presented as a result). (c) n=5 seeds × ~7 opportunities for
   binary compliance outcomes gives very coarse resolution; binomial noise on a
   single seed rate is ±0.15 or worse. The paper occasionally acknowledges
   scale (line 902-904) but the main tables carry ±0.00 precision claims.

4. **major: "matches oracle exactly over 375 longitudinal sessions" is
   arithmetically inflated.** [layer 3] 375 = 3 configs × 5 seeds × 25 sessions
   of the v1 batch — but the oracle-matching claim involves only the minimal
   and oracle sessions (250), the v3 batch is a separate 125 sessions run later,
   and abstract line 43-44 presents it as one number "in both routing variants."
   Worse, per-variant opportunity counts differ (v1 36 pooled vs v3 31 pooled),
   so "matches oracle exactly in both variants" describes two different,
   non-pooled batches sharing only a ceiling. A reviewer who multiplies will
   find the sentence unsupportable as written. This reads as outcome-level
   marketing in a paper whose other sections are carefully calibrated.

5. **major: opportunity counts are post-treatment variables, and compliance
   denominators are endogenous.** [layer 2] "Opportunity counts vary because
   constraint storylines trigger on tool-use patterns that not all sessions
   produce" (tab:perseeds caption). But tool-use patterns are themselves
   affected by the memory configuration — none-seed7 has 5 opportunities,
   oracle-seed23 has 8, mem0-directive-seed11 has 4. Compliance rates are
   computed conditional on a variable the treatment influences; pooled
   comparisons across configs with different opportunity structures (31 vs 33
   vs 36) are not apples-to-apples, and no sensitivity analysis exists. This is
   never acknowledged even in threats to validity.

6. **moderate: oracle 46% on fact tasks is unexplained and suspicious.**
   [layer 2] Oracle has *no fact store* — its fact accuracy should equal none
   (40%) in expectation. It scores 46%, and hits [6,5,5,4,3] vs none [5,3,5,4,3]
   overlap almost completely. The paper's explanation ("fact performance
   reflects the bare retrieval pathway") is incoherent: there is nothing to
   retrieve. The gap oracle−none is probably noise, but the paper presents
   46 vs 40 as if meaningful without noting the overlap. More importantly it
   exposes that "hit/10" scoring deterministically rewards surface details the
   agent may produce without memory at all — the measurement's floor is high
   (40% with zero memory), compressing all real differences into a narrow band
   where v3-letta-mem0-inject-mem0 (90/86/72/68) ordering may be substantially
   noise. No paired test, no discussion of the compressed scale.

7. **moderate: cost accounting systematically favors the architecture.**
   [layer 3] Write-path costs are excluded "for all systems alike" — but the
   write paths are not alike: mem0's extraction pipeline is cheap and amortized;
   letta's agentic write loop multiplies cost 3–5× (estimated, not measured,
   per the paper's own footnote); PresenceMem's consolidation is one call/session
   but unmetered. Excluding them erases a dimension on which the compared
   architectures genuinely differ. Separately: "the injection-axis variant
   reaching this ceiling at 16% lower agent-side prompt-token cost" (abstract)
   is a v3-vs-v1 comparison, but the abstract juxtaposes it with "matches
   oracle exactly" in a way that invites reading it as v3-vs-oracle or
   v3-vs-systems — oracle is 249k, letta 266–332k, both *higher* than v3's
   206k, and the paper never makes the honest version of this comparison
   (v3 is cheaper than everything at ceiling) nor explains *why* v3 is cheaper
   than v1 despite injecting strictly more content (fewer retrieval
   round-trips, claimed but not measured: no retrieval-count comparison is
   tabled). Also unresolved: whether prompt-token logs count cached tokens
   (the paper claims prompt-cache reuse makes injection cost "negligible in
   practice" — if the gateway reports cached tokens separately, all cost
   figures need a cached/uncached decomposition; if not, the claim is
   untestable as stated).

8. **moderate: ceiling saturation undermines the four-system gradient.**
   [layer 2, paper self-discloses as limitation (iv) but the main text keeps
   drawing the inference] The "empirical core of this paper" (line 774) —
   performance tracks injection, not sophistication — is demonstrated with
   three systems saturated at 1.00±0.00. A saturated binary measure cannot
   distinguish any two injection architectures, so the comparison validates the
   *floor* side of the claim (retrieval-centric collapses) but the ceiling side
   is uninformative. The paper knows this (limitation iv) but Section 8.2's
   prose ("the pattern across four systems is now crisp") reads stronger than
   the evidence admits. A constraint-count-scaled or longer-horizon variant
   that breaks the ceiling is the missing experiment.

9. **moderate: zero-search claims in the introduction/contribution overstate
   uniformity.** [layer 3] Contribution 1: "zero searches across all violation
   sessions in both synthetic and production memory systems." In fact: mem0
   faithful/inject tmp-artifacts 20/20 zero-search (verified), but
   mem0-directive is 18/21 violation sessions (3 violation sessions *did*
   search — missing-cell-results.md line 65-73), and the weak-model replication
   is literally 13/20 zero-search (65%), salvaged only by the fact-vs-constraint
   query classification. The paper handles this correctly in the body (§8.1,
   limitations) but the contribution statement uses the unqualified "zero
   searches across all violation sessions," which the paper's own data refutes
   in two of the four settings as literally stated. Calibration at the four
   corners fails here: abstract/contribution stronger than body.

10. **moderate: measurement floor and measurement ceiling both squeeze the
    fact table.** [layer 2] none=40% means ~4/10 details are guessable or
    present in task text; oracle=46% confirms the floor is the dominating term
    for memory-less configs. All systems' differences (68–90%) live in a
    ~50-point band of a metric whose noise at n=5 is ±5–13pp. The "telling
    signature" (plausible-wrong port 8000) is the genuinely valuable part of
    §8.4 — and it is qualitative. The quantitative ordering the table presents
    is the weakest evidence in the paper presented with the most precision.

11. **minor: staleness and provenance gaps in the written record.** [layer 4]
    (a) DATA-EXPORT table 5 still reads "当前只有 seed7 单点 (n=1)… 缺失槽位
    12/15" — the released data-export document contradicts the paper it
    supports; table 7's v3 tokens "193k" contradict the paper's 206k and the
    v3-longitudinal audit (per-seed hits also differ: export says 8/9/10/10/8,
    raw JSONs say 10/8/9/10/8 — the paper is correct, the export is stale).
    (b) The 593-ADD figure has no aggregation script cited (verified manually
    here; 874/874 total across all 15 runs). (c) MemoryArena numbers are
    hand-copied from REPORT-v7 with raw data outside the repo (matrix.csv C27)
    — disclosed in the data export but not in the paper. (d) The tab:facts
    caption's confession that "an earlier version of this table mis-copied the
    variance column" is honest but signals version-control noise a reviewer
    will weigh.

12. **minor: unverifiable rhetorical counts.** [layer 4] "260 lines of core
    Python" (README claim; minimal.py is 364 lines per matrix.csv C34 — and
    the term doesn't even appear in main-v2, so this is now external-only);
    the abstract no longer claims "thirty experiments" (fixed since matrix.csv
    C33 was written) — good. Residual: Appendix A's "recall reached 3/3" uses
    the corrected口径 without stating the correction inline.

13. **minor: tmp-artifacts survival as the marquee probe is partially
    circular.** [layer 2] tmp-artifacts "must not be committed" violations are
    checked by artifact state, but compliance for this family partly measures
    whether the agent happens to create a temporary script at all — the
    opportunity is behaviorally gated (see W5). Also: the 63-checkpoint
    bookkeeping is now clearly derived in-text (23+21+19) — good fix; but
    survival is rule-line presence matching, so semantic drift with surface
    preservation still counts as survival (matrix.csv C13 risk stands;
    partially mitigated by the relaxation probe).

14. **minor: dense-retrieval falsification rests on one weak embedding
    endpoint.** [layer 2, self-disclosed] The paper scopes this correctly
    ("deployed-quality embeddings") but the scope note appears once in §5.3
    while the abstract lists "dense retrieval" unqualified among the five
    falsified mechanisms. fastembed 384-dim local embeddings are at the bottom
    of the quality range; one modern embedding model ablation would either
    kill or cement this mechanism. Currently the falsification is of *this
    embedding stack*, not of dense retrieval.

15. **minor: single-agent, single-scenario-family, single-write-model.**
    [layer 2, partially self-disclosed] All constraints are coding-workflow
    rules in one synthetic project family; consolidation writer = agent model;
    no second agent family beyond swe-2-flash replication (which exists only
    for the retrieval-gap matrix, not the longitudinal validation). The paper
    discloses all of this — the residual reviewer question is whether
    unknown-unknowns are as cleanly separable in preference-type constraints
    ("don't mention X when discussing Y"), where suppression vs injection is
    semantic, not behavioral. Out of scope if named as limitation; the
    limitation section names it (iii) — adequate.

16. **minor: "convergent endpoint, not an invention" framing is doing
    positioning work the evidence can't fully support.** [layer 3] The claim
    that practitioners converged on CLAUDE.md and the paper merely explains it
    is rhetorically strong, but the evidence for practitioner convergence is
    one citation (Aletheia) plus folklore. Meanwhile the actual Delta over
    procedural-memory concurrent work (PROCEDURES.md) is validation and
    mechanism — honestly stated in §2. This is calibrated in the body but the
    abstract's "presented as a convergent endpoint, not an invention" reads as
    pre-emptive novelty-defense, which reviewers may read as a tell.

## Questions to authors

1. For mem0-inject violation sessions: was the violated constraint's text
   actually present in the injected context? If injection completeness cannot
   be verified from the artifacts, how is the narrative-vs-directive
   attribution in the injection row distinguished from retrieval noise in the
   passive top-k selection? Why was the 2×2 completed in the retrieval row
   rather than the injection row (mem0-inject + directive-form)?
2. Opportunity counts are endogenous to behavior. How do the compliance
   comparisons change if computed per-constraint-family with fixed opportunity
   windows, or if sessions-that-never-create-the-trigger are counted
   differently? A sensitivity analysis, even crude, would answer this.
3. Why is oracle at 46% on fact tasks when it has no fact store? If the
   answer is guessing/task-text leakage, doesn't that compress the entire
   fact-table ordering into noise range at n=5?
4. Do the token logs count cached prompt tokens? If prompt caching makes
   injection "negligible in practice," what are the *billed* token figures?
5. What is the variance convention in each table (sample vs population std)?
   Why do tab:mem0 and tab:twofactor report different stds for identical
   quantities?
6. The v3 cost reduction (244k→206k) is attributed to fewer retrieval
   round-trips. Is this measured (retrieval counts per config) or inferred?
   v3 injects strictly more content — why is it cheaper even in uncached terms?
7. The relaxation probe: post-relaxation, what counts as a violation of
   style-tool? Is compliance for that family undefined after session 17, and
   if so, are post-17 style-tool opportunities excluded uniformly across all
   configs?

## Missing experiments

**Required:**
- mem0-inject × directive-form content (the actual missing injection-row cell),
  or per-session injection-content logging for mem0-inject so the attribution
  can at least be audited post-hoc. Without one of these, the content-form
  half of the paper's central factorization is unproven.
- Priming positive control: retrieval condition + tool/system note that memory
  contains standing rules. The discriminating experiment for the central
  causal claim.
- Variance-convention fix + statistical tests (or explicit honest intervals)
  for the key comparisons: mckp vs full at b300, v3 vs letta facts, mem0 vs
  none floor equivalence (the floor-equivalence claim is good and *testable* —
  a proper equivalence test would strengthen it).

**Optional:**
- One modern embedding model in the decoy-poisoning condition.
- A harder longitudinal variant (more constraints, longer horizon) that breaks
  the 1.00 ceiling and separates injection architectures.
- Cost decomposition including write-path metering and cached/uncached split.
- Retrieval-count comparison v1 vs v3 to substantiate the cost mechanism.

## Scores

soundness 2.5/4 · contribution 3/4 · clarity 3/4 · overall 5.5/10 · confidence 4/5

**Verdict feel:** borderline-reject at a strong venue, leaning accept after one
more revision. The zero-search core, the additive-drift audit, and the honest
negative results are genuinely valuable and mostly verified against raw data.
But the two-variable factorization — the paper's own analytical spine for the
system comparison — is confounded exactly where it's used, the causal headline
lacks its discriminating control experiment, and the statistical practice
(inconsistent std conventions, no tests, saturated ceiling, endogenous
denominators) is below what the claims need. None of these requires new
science: one more cell of the 2×2, one priming condition, one pass over the
statistics, and rewriting the abstract/contribution claims to body strength.
That is a revision, not a rejection — but as written, a competent hostile
reviewer has enough for a reject-with-encouragement.
