# Evidence-gate review r1 — memory-packer paper draft

Date: 2026-12-04. Object: `paper/main.tex` (1024 lines, compiles). Evidence base audited:
`results/DATA-EXPORT.md`, `results/REPORT-v7.md`, `results/FACT-EVAL.md`,
`results/export/*.csv`, `results/longitudinal/*.json`, `results/fact-eval-aggregate.json`,
`memory_packer/minimal.py`, `AGENTS.md` (dead-end register).
Claim–evidence matrix: `audit/matrix.csv` (34 rows, C01–C34).

## Verdict

**need-claim-shrink** — with a small number of required experiments in one piece of the
matrix (boundary cases). The primary claim (unknown-unknowns require injection; compliance
tracks the injection mechanism) has direct, strong, behaviorally verified evidence
(C01/C02/C12/C17/C19/C20). The evidence ceiling is genuinely high for the core story.
But several secondary claims are written above their evidence: the catalog effect (C06/C07,
single 50-question pilot, no variance), the mp-gated "competitive on LongMemEval" framing
(C25, near-empty gate caveat dropped), the theoretical bimodality reconciliation (C10,
asserted as analytic but unquantified), and presentational claims (C33 "thirty
experiments", C34 "260 lines"). None of these is load-bearing for the primary claim, which
is why this is claim-shrink rather than need-experiments — except where noted below.

## Coverage table (five-piece matrix)

| piece | status | evidence |
|---|---|---|
| Main results | **present, strong** | table1 v10 10 seeds × 5 configs × 2 budgets (`results/export/table1-v10-main.csv`); longitudinal n=5 × 3 configs (`results/export/table5-longitudinal.csv`); mainstream comparison n=5 × 6 configs (`results/DATA-EXPORT.md` table6) |
| Ablations | **present, strong** | granularity ladder (`REPORT-v7` §20 probes/, §23 summary ablation); lf3 label-free ablation (`table2-lf3-ablation.csv`); v1/v2/v3/v4 routing variants (`results/longitudinal/facteval-minimal-v*`); injection-axis vs semantic-axis is a genuine component-necessity arc |
| Mechanism analysis | **present, unusually strong** | zero-search audits (`REPORT-v7` §8, §21); mem0 write-history audit 593/593 ADD (`.work/longitudinal-audit-mem0*/history.db`); offline retrieval hit-rate matrix (§3); per-question catalog audit (§27); FACT-EVAL store audit separating write-fidelity from retrieval-chain failure (§2) |
| Efficiency / cost | **present, medium** | token-per-compliant-work normalization (`table5-longitudinal.csv`, honest correction in §33-supplement); LME mem_tok/llm_tok (`table3-lme-pilot.csv`). Gap: letta write-path cost 3–5× is an *estimate* (main.tex line 598) never measured; v3 193k token figure (line 701) has no cited aggregate source |
| Boundary & failure cases | **weak** | Present: b150 overflow zero-sum (`REPORT-v7` §21–22), MemoryArena no-tools boundary (table4), v4 promotion null result, honest limitations section. Missing/weak: (a) overflow regime acknowledged but entirely unvalidated — scope routing "unimplemented" (line 803); (b) writer-model identity untested (self-flagged line 874); (c) catalog effect boundary — mp-8192 recovers to 62%, so the effect's dose-response is uncharacterized; (d) no failure case of MinimalMem itself reported anywhere — 100% compliance everywhere means the system's own breaking point is unmeasured |

Coverage judgment: this is *not* quantity masquerading as coverage — the main claim has
direct evidence and the falsification series is real mechanism work. The weak piece is
boundary cases, specifically the absence of any condition under which MinimalMem fails.

## Claims lacking direct evidence

- **C10** (bimodal value distribution ⇒ classifier is the analytic optimum): analytical,
  no measured value distributions; the paper presents it as a reconciliation but a hostile
  reader will note the two modes are assumed, not estimated (main.tex lines 807–827).
- **C15** (L1 converges to 337-char plateau): single-seed observation generalized to "in
  375 sessions we never approached overflow" (line 805); per-seed trajectories never
  tabled (`REPORT-v7` §33 reports seed7 only).
- **C25** (mp-gated 70% "competitive" on LongMemEval): direct evidence exists but the
  paper drops the decisive caveat that only 1/50 questions passed any content through the
  gate — `REPORT-v7` §29 states explicitly the experiment cannot demonstrate gating value.
- **C33** ("more than thirty controlled experiments"): no experiment index exists; the
  count is rhetorical.
- **C34** (260 lines): `memory_packer/minimal.py` is 364 lines; the 260 figure is
  undefended in-repo.
- **C08** (mckp "reinvented binary gating"): the load-composition audit on which this
  memorable claim rests is never tabled — no per-item-class numbers on what mckp actually
  loaded.

## Missing experiments

- required: **catalog-effect replication with variance** — 200+ questions or multiple seeds
  on the l2-only vs mp-1024 contrast, plus the dose-response across catalog sizes already
  hinted at (mp-512 54% > mp-1024 44% < mp-8192 62% non-monotone) — unblocks C06/C07,
  excludes <binomial noise in a 50-question single run; at ±13pt binomial noise the 24pt
  gap is real but the *mechanism attribution* is not>.
- required: **one MinimalMem failure case** — stress consolidation over more rules/sessions
  (e.g., 15–20 constraints, 50+ sessions) or adversarially contradictory corrections, until
  compliance or survival breaks — unblocks C13/C15, excludes <the architecture has no
  measured boundary; every reported number is ceiling-saturated, so the paper currently
  cannot say where minimalism ends>.
- required: **directive-vs-narrative content-form ablation** — mem0-inject with
  directive-rewritten injected memories vs narrative originals — unblocks C18, excludes
  <the two-factor decomposition (pathway × content form) is currently asserted from 3 of
  4 cells; the missing cell decides whether content form or injection completeness carries
  the mem0-inject residual gap>.
- optional: embedding-quality control for the decoy claim (C03) — one modern embedding
  endpoint, since the gateway lacks /embeddings and the current embed baseline is an
  uncontrolled implementation variable; the offline hit-rate matrix partially substitutes.
- optional: measured letta write-path token cost instead of the 3–5× estimate (line 598).
- optional: per-seed relaxation-rule text table backing "in all seeds" (C14) — likely
  already in the audit JSONs, pure tabulation work.

## Alternative explanations not yet excluded

1. **Testbed favoritism through lexical overlap.** tmp-artifacts is retrieval-*friendly*
   (task text shares "commit/repo" keywords — `REPORT-v7` §19 says so explicitly), which
   inflates retrieval baselines; symmetrically, no scenario makes retrieval look *better*
   than injection for constraints. The vm experiment (§4) is the mitigation and it
   partially holds (mckp 1.00 vs topk 0.78 under vocabulary mismatch), but the paper does
   not cite vm numbers in the retrieval-gap narrative — the headline 0.63 ceiling comes
   from the friendlier configuration. Direction of bias: favors the paper's thesis.
2. **Ceiling saturation hides architecture differences.** minimal = oracle = letta =
   1.00 ± 0.00 (C12/C20/C21): the testbed cannot distinguish any two injection
   architectures, so "matches the oracle exactly" is partly a measurement ceiling, not
   evidence of equivalence. Acknowledged nowhere as a measurement limitation.
3. **Single base model everywhere.** All agents share devin/swe-2-1; zero-search behavior
   (the entire unknown-unknowns signature) may be model-behavior-specific. `REPORT-v7` §16
   ran a weak-model amplification experiment (swe-2-flash) but the paper never cites it —
   the cross-model robustness evidence exists in materials and is unused.
4. **mem0 configuration realism.** faithful-mem0's floor collapse could partly reflect
   local fastembed quality + mem0 v2.2 prompt specifics rather than the architecture
   (FEASIBILITY-mem0.md documents API adaptation friction); the zero-search evidence is
   immune to this critique, but the 0.35 rate is not.
5. **Catalog effect confounded with catalog size.** mp-8192 (largest catalog) recovers to
   62% — if the effect were purely "catalog suppresses retrieval", bigger catalogs should
   hurt more; the non-monotonicity (54/44/54/46/62 across 512–8192) admits a
   noise-or-bandwidth alternative the per-question audit does not exclude at n=50.
6. **Survival-check triviality.** 315/315 rule survival (C13) counts line presence; a
   semantically drifted but present rule survives the check. The relaxation test (C14)
   probes exactly one semantic transition per seed.

## Claims exceeding their evidence ceiling

| claim | ceiling | shrunk form |
|---|---|---|
| C25 "our gated variant remains competitive" on LongMemEval (abstract + §8.5) | evidence shows only non-interference: gate near-empty (1/50), mp-gated ≈ l2-only behavior twin, +2pt within noise (`REPORT-v7` §29) | "on LongMemEval our gated form matches tool-only retrieval within noise; the benchmark exercises the gate almost never, so this arena can neither confirm nor refute gating value" |
| C15 "in 375 sessions we never approached overflow (L1 converged to ~337 characters)" | one seed's plateau; v3's own L1 grew to 1.2k chars (line 702) | "in the longitudinal scenario L1 stabilized at a few hundred characters (seed 7: 337); overflow behavior is untested" |
| C33 "more than thirty controlled experiments" | no enumerated count exists | provide an experiment index appendix, or drop the count |
| C34 "260 lines of core Python" | file is 364 lines; definition of core undefended | "~260 lines of core logic" with the counting rule stated, or correct the number |
| C06/C07 catalog effect as a demonstrated mechanism | single 50-question pilot, no variance, non-monotone dose-response | present as pilot evidence with the replication caveat explicit in the paper, not only in the internal report |
| C18 factorization into pathway × content-form "two independent variables" | 3 of 4 cells measured | "consistent with a two-factor decomposition; the directive-form injection cell remains untested" |

Positive note on calibration: the draft is already unusually honest in places — C29
explicitly hedged, compression-timing demoted to principle after its own falsification
(FACT-EVAL §2, main.tex lines 666–672), cost narrative self-corrected (§7.3). One
inconsistency remains: §6 line 399–401 still says "our measurements show this cost
concretely" about write-time compression, which the fact experiment *refuted* for factual
details — the sentence should scope itself to directive-form loss, not detail loss.
