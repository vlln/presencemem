# Paper Spec — memory-packer (extracted from paper/main.tex, retrospective)

> Extracted by the positioning-gate audit, 2026-12-04. Numbers verified against results/DATA-EXPORT.md only where the review requires; see positioning-r1.md for evidence citations.

## Research question

Why do deployed coding agents converge on primitive injected rule files (CLAUDE.md-style) while academically sophisticated memory systems see little production adoption — and what is the correct memory architecture once the failure mode is measured behaviorally rather than by retrieval QA?

## One-sentence thesis

Agent memory is not a retrieval problem: behavioral constraints are *unknown-unknowns* that agents never retrieve because they cannot conceive of searching for them, so compliance tracks the **injection mechanism** (full-text injection of constraints at session start + lossless fact store behind tools), not retrieval sophistication — and every sophisticated mechanism layered on top (summaries, pointer catalogs, dense retrieval, knapsack packing) is redundant or harmful in the constraint regime.

## Primary claims

1. **Dichotomy claim (conceptual):** memory content splits into known-unknowns (retrievable, since the agent can formulate the need) and unknown-unknowns (retrieval-unreachable behavioral constraints requiring passive full injection); first *operational* definition in memory systems (main.tex §4, contribution 1).
2. **Falsification claim (negative results):** summaries are redundant (0.979 vs 0.938 without), pointer catalogs are worse than nothing via two new mechanisms (*pointer ambiguity*, *catalog effect*), dense retrieval is decoy-poisoned (0.35 vs 0.63 sparse), knapsack packing solves nonexistent scarcity (§5).
3. **Architecture claim (positive):** 260-line MinimalMem (scope-split rule files injected verbatim + append-only FTS5 fact store behind tools + edit-based LLM consolidation write path) matches a human-maintained oracle exactly: compliance 1.00±0.00 vs 0.30±0.15 none, over 375 sessions / 5 seeds × 25 sessions; zero silent rule loss across 315 consolidation checkpoints (§6–7).
4. **Mechanism claim (comparative):** Mem0 faithful collapses to no-memory floor (0.35 vs 0.30) despite storing the constraints — zero memory searches in all 20 violating tmp-artifacts sessions; 593/593 Mem0 writes are ADDs, never overwriting superseded rules; letta core-memory architecture matches oracle exactly; injection-vs-retrieval and directive-vs-narrative factorize independently (§8).
5. **Benchmark-ecology claim (diagnostic):** existing memory benchmarks measure retrieval bandwidth of known-unknowns (LongMemEval: only 3/2545 items high-undiscoverability) or passive-injection volume (MemoryArena); none varies *load visibility* of constraints (§9).

## Secondary claims

- Compression-timing principle: store losslessly, compress at read time, reversibly; write-time compression is irreversible loss at the moment of least knowledge (§6).
- Fact-class memory is a closer race (minimal-v3 90% vs letta 86% vs mem0 68%); injection-axis routing (v3) beats semantic-type routing (v1 76%) — the loading decision is a classifier over expected value, whose boundary is a learning problem (§8.4, discussion).
- Cost per compliant work: memory converts wasted search into completed work (3.4× tokens-per-compliant-work), not a cost item (§7.3).
- Learned promotion ("retrieval as probation, injection as tenure") showed no benefit in testbed because repeat-access structure is absent from all benchmarks — flagged as future benchmark need (discussion).
- 50-question LongMemEval pilot: gated variant 70% vs tool-only 68% vs full-context 86%; competitive but not superior — two orthogonal arenas (§8.5).

## Non-claims (explicit or implied by evidence limits)

- No claim of superiority on QA-style retrieval benchmarks (LongMemEval/LoCoMo).
- No claim about pure passive-injection agents without retrieval tools (MemoryArena regime: full injection is ceiling).
- No claim on the overflow regime (constraint sets exceeding context budget; routing unimplemented).
- No claim beyond 25-session, single-digit-rule scale; no multi-hundred-session validation.
- No claim for preference-type or context-contingent constraints (all constraints are coding-workflow rules).
- No claim that write-path works with weaker writer models (writer = agent model).
- Compression-timing stands as *design principle*, not measured cost — the fact experiment showed Mem0 did NOT lose factual details in extraction (§8.4, honest correction).
- Noise-dilution mechanism for Mem0 degradation treated as plausible, not causal (violations not monotone).
- Letta's procedural-knowledge advantage presented as directional at n=5, not settled.

## Nearest neighbors (as positioned by draft)

1. **MemGPT/letta** (packer2023memgpt) — closest architectural relative: core memory blocks always in context + archival behind tools. Delta: draft validates the architecture's mechanism behaviorally and adds explicit constraint/fact classification + consolidation write path; letta write path is agentic loop costing 3–5× tokens.
2. **Mem0** (chhikara2025mem0) — extraction-pipeline family. Delta: behavioral evaluation exposing zero-search failure and additive drift, invisible in QA benchmarks.
3. **MemoryArena** (he2026memoryarena) — closest behavioral benchmark. Delta: its constraints are re-stated in task structure or reachable via dependency chains; draft isolates load visibility / retrieval-unreachability as the experimental variable.

## Independently-found neighbors the draft does NOT cite (see review for details)

- **LoCoMo-Plus** (arXiv 2602.10715, ACL 2026) — latent-constraint cognitive memory benchmark under cue–trigger semantic disconnect; the sharpest novelty threat to the dichotomy claim.
- **Procedural Memory for Persistent LLM Agents** (Zenodo, "ava-procedural") — PROCEDURES.md injection architecture, nearly identical convergent design.
- **CONTINUUM / Memory of Memory** — supersession-aware memory; prior art for the overwrite-failure finding (593/593 ADDs).
- **Aletheia** (arXiv 2609.39678) — coding-agent rule files (CLAUDE.md/AGENTS.md) as research object.
- **"From Memory to Skills"** (EMNLP 2026 findings) — memory → executable rules consolidation.
