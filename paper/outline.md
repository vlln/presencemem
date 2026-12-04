# Paper Outline — "Agent Memory is Not Retrieval"

Working title: **Agent Memory is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents**

Target: arXiv cs.AI/cs.CL, position + empirical paper, ~10-14 pages + appendix

## Abstract (draft skeleton)
- Memory systems for LLM agents are evaluated and designed almost exclusively as retrieval problems
- We show this framing misses the actual failure mode: unknown-unknowns (behavioral constraints the agent does not know it does not know) are behaviorally unretrievable — agents never search for them
- Through 30+ controlled experiments on a behavior-instrumented testbed, we falsify each layer of sophisticated memory design: intermediate granularities (summaries redundant, pointers actively harmful via two newly identified mechanisms), dense retrieval (decoy poisoning), and optimization-based packing (unnecessary)
- Convergence: a 260-line minimal architecture — static rule files fully injected at session start + append-only fact store behind tools + edit-based LLM consolidation — matches human-oracle memory (100% vs 100% compliance, n=5×25 sessions) while zero-memory baseline achieves 30%
- Evidence of a structural blind spot: constraint-compliance measurement is only beginning to appear (BenchPreS, BEC, MemoryArena), yet no benchmark varies constraint *load visibility* or separates retrieval-unreachable unknown-unknowns from facts; mainstream systems (Mem0, Zep) degrade to no-memory behavior on constraint tasks

## 1. Introduction
- Hook: industrial practice (CLAUDE.md) vs academic memory systems — inversion
- Research question: what is the minimal sufficient memory architecture for tool-augmented agents?
- Contributions: (i) unknown/known-unknowns dichotomy + behavioral evidence; (ii) systematic falsification of complex designs with mechanism-level explanations; (iii) minimal architecture validated longitudinally; (iv) benchmark blind-spot analysis + comparative evidence vs mainstream systems

## 2. Background & The Retrieval Framing
- Memory systems survey (MemGPT, Mem0, Zep, A-MEM — from lit-review notes)
- Benchmarks survey (LME, MemoryArena, LoCoMo)
- The unexamined assumption: memory value = retrieval quality

## 3. A Behavioral Testbed for Memory
- Synthetic coding-project environment; programmatic violation checking
- Constraint families: style-tool, deploy-order, tmp-artifacts (evolution-capable storylines)
- Key design: constraints never mentioned in task descriptions — memory is the only compliance channel
- Why behavioral compliance >> QA accuracy as a memory metric

## 4. The Unknown-Unknowns Dichotomy
- Definitions + Rumsfeld framing
- Evidence: none 0.22 vs retrieval 0.63 vs full-injection 0.98 — the unclosable retrieval gap
- Why the dichotomy implies binary gating, not optimization

## 5. Falsifying Sophistication (the subtraction narrative)
### 5.1 Intermediate granularities die
- SUMMARY redundancy: 3-level 0.979 vs 4-level 0.938
- POINTER ambiguity: causal ladder DROP 5/5 → POINTER 4/5 → FULL 0/5; confidence amplifier mechanism
### 5.2 Coverage illusion
- NOTE: term preempted by a RAG paper with different meaning — rename or explicitly redefine (candidates: "catalog-induced abandonment", "partial-view complacency")
- LME pilot: l2-only 68% vs mp-1024 44%; abandonment + fetch suppression mechanism
### 5.3 Decoy poisoning of dense retrieval
- embed 0.35 vs topk 0.63; semantic similarity as attack surface
### 5.4 The packing solver is unnecessary
- mckp 0.98 analysis: what it actually did was gate-only; budget scarcity premise does not hold

## 6. The Minimal Architecture
- Design: L1 scoped rule files (full deterministic injection) / L2 SQLite FTS5 / edit-based consolidation
- Consolidation as a single operation solving splitting/dedup/conflict-resolution/compression
- Protection clause rationale

## 7. Longitudinal Validation
- Setup: 25-session evolving-constraint storyline × 5 seeds × 3 configs + mainstream systems
- Results: compliance table (minimal 1.00±0.00, oracle 1.00, none 0.30±0.15, mem0 ?, mem0-inject ?)
- Rule survival 315/315; evolution semantics (ruff→yapf relaxation) with behavioral confirmation
- L1 size convergence 337 chars; cost analysis (corrected: efficiency-per-compliance 3.4×)

## 8. Comparative Evaluation
### 8.1 On our testbed: Mem0/Zep degrade to no-memory behavior (expected — they never inject)
### 8.2 On LongMemEval: mp-gated 70% non-upper-bound best; comparison with Mem0 official numbers
- The two-arena argument: not competing claims — different measurement targets

## 9. Benchmark Ecology Blind Spot
- Cross-benchmark structural analysis table
- Careful framing per lit-review: acknowledge BenchPreS / BEC / MemoryArena as emerging neighbors; our contribution = load-visibility as experimental variable + unknown/known separation
- Explicit differentiation from MemoryArena: it tests memory-as-distilled-experience with task-explicit constraints; we test retrieval-unreachable constraints requiring passive injection
- Implication: constraint-compliance benchmarks needed; we release ours

## 10. Discussion & Limitations
- Scale (25 sessions), writer-model identity, single scenario family
- Non-applicability: passive-injection settings, overflow regime
- Threats to validity: self-designed testbed favoritism — mitigation via two-arena evidence

## 11. Related Work (from lit-review notes)

## Appendix
- FTS5 Chinese AND-semantics trap
- Consolidation prompt full text
- Per-seed longitudinal details
- Reproducibility: repo structure, configs

## Figures needed
1. Architecture diagram (L1/L2/consolidation flow) — needs creation for paper (TikZ or matplotlib)
2. v10 decoy poisoning bars (have: blog fig1, may redraw English)
3. Coverage illusion (blog fig2, English)
4. MemoryArena bandwidth ladder (blog fig3, English)
5. Longitudinal compliance + token efficiency (blog fig4, English + comparative configs added)
6. Granularity causal ladder (DROP/POINTER/FULL) — new simple figure

## Open dependencies
- lit-review notes → §2/§11 + novelty calibration
- mem0 adapter → §7/§8 comparative numbers
