<div align="center">

# PresenceMem

### Agent Memory Is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents

[![alphaXiv](https://img.shields.io/badge/alphaXiv-Paper-b31b1b.svg)](https://www.alphaxiv.org/abs/2612.agent-memory-behavioral-gating-unknowns)
[![DOI](https://img.shields.io/badge/DOI-10.83249%2Fk2s6--3266-007ec6.svg)](https://doi.org/10.83249/k2s6-3266)
[![PDF](https://img.shields.io/badge/PDF-main--v3-8c1d40.svg)](paper/main-v3.pdf)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776ab.svg)](https://www.python.org/)

**Sheng Gao** · University of Chinese Academy of Sciences

English | [简体中文](README.zh-CN.md)

</div>

---

**Agent memory is a presence problem, not a retrieval problem: make behavioral constraints reliably available in context; retrieve long-tail facts on demand.**

A roughly 260-line core implementation reaches oracle-level constraint compliance, while fact-level accuracy exceeds a Letta/MemGPT-style retrieval architecture.

> Authoritative numbers for every claim: [`results/DATA-EXPORT.md`](results/DATA-EXPORT.md)
> Naming: the import package is `memory_packer`; earlier names were `memory-packer` and **GateMem**; the system was renamed **PresenceMem** on 2026-12-26 after a benchmark-name collision. See [`NOTICE.md`](NOTICE.md).

## TL;DR

1. **Unknown unknowns are not retrievable.** After a user corrects the agent once and never mentions the rule again, that implicit rule does not enter resident context, and the probability that the agent proactively searches for it is empirically zero. Faithful Mem0 usage degrades to near-no-memory on constraint tasks (`0.40 ± 0.14` vs `0.30 ± 0.11` for no-memory; 24/40 opportunities violated; zero constraint-directed searches in violating sessions).
2. **Compliance tracks the injection path, not system maturity.** Letta/MemGPT core memory (injected) and this 260-line implementation both reach `1.00` compliance; the Mem0 extraction pipeline (pure retrieval) collapses, while the mixed `mem0-inject` variant sits in between. Injection-vs-retrieval path and directive-vs-narrative content form separate cleanly.
3. **The injection axis beats the semantic axis.** Routing by expected frequency times missing cost (v3) beats routing by constraint/fact type. High-frequency operational details (ports, naming formats, TTLs) should be injected regardless of semantic type. v3 fact accuracy is `90% ± 10` vs Letta's `86% ± 5` (noise-equivalent), with unchanged constraint compliance (40/40) and roughly 16% lower prompt tokens.
4. **Under expected value, the knapsack degenerates into a classifier.** With a bimodal value distribution (constraints high, facts near zero) and a non-binding budget (doubling L1 gives zero dilution), the optimum is the type boundary "inject all constraints, inject zero facts".
5. **Write-time editing determines long-run consistency.** A full Mem0 write audit found 593/593 events were pure `ADD` with zero `UPDATE`/`DELETE`, so contradictory instructions accumulate after rule changes. Edit-based consolidation is the fix.

## Architecture

```
write (end of session, one LLM call)      read (start of session, zero latency)
──────────────────────────────────         ─────────────────────────────────────
transcript ──► consolidate() ──► rules/*.md (L1) ──► injected into system prompt
                                edit-based writes:       no top-k scoring, summary,
                                add/delete/merge/overwrite  or pointer directory
                                + injection routing:
                                  constraints + high-frequency details -> L1
                                  long-tail facts                     -> L2
                                                          facts.db (L2, SQLite FTS5)
                                                                      agent search/fetch on demand
```

## Install

Developed and frozen on Python 3.14.6; the package declares `>=3.11`.

```bash
git clone https://github.com/vlln/presencemem.git
cd presencemem
python -m venv .venv && source .venv/bin/activate
python -m pip install -e ".[dev]"            # core only needs tiktoken
python -m pip install -e ".[baselines,figures]"   # Mem0/Letta/fastembed + plotting
cp .env.example .env                         # MP_GATEWAY / MP_API_KEY / model overrides
```

The package installs `presencemem` and `memory-packer` CLI entry points (`memory_packer.cli:main`). Verified dependency versions are pinned in `requirements-lock.txt`.

## Tests

The offline suite needs no gateway:

```bash
pytest                          # 87 passed, 3 skipped (2026-12-31)
pytest -m "not live"            # explicit form
```

The three end-to-end consolidation tests in `tests/test_minimal.py` call a real gateway (model `devin/swe-2-1`, roughly 10–30 s per consolidation) and are skipped unless enabled:

```bash
MP_RUN_LIVE=1 MP_GATEWAY=http://127.0.0.1:3425/v1 pytest tests/test_minimal.py
```

## Reproducing the paper results

The author environment used a local OpenAI-compatible gateway (`http://127.0.0.1:3425/v1`, no auth) with alias `devin/swe-2-1`; the external-repository replication used `DeepSeek-V4.1-Flash`. **These endpoints and aliases are not portable.** The frozen JSON under `results/` is the direct evidence for the tables; reruns require your own gateway/model and will not reproduce identical numbers.

| Paper result | Command / source |
|---|---|
| Longitudinal constraint compliance (`Table longitudinal`, `Table mem0`) | `PYTHONPATH=$PWD python scripts/paper/run_longitudinal_full.py --config {minimal,minimal-v3,oracle,letta,none,mem0,mem0-inject,mem0-directive,mem0-inject-directive} --seed {7,11,23,42,99}` |
| Checker-fix rescoring | `scripts/paper/rescore_checker_fix.py` |
| Fact accuracy (`Table facts`) | `scripts/paper/run_fact_eval.py --workers 4` then `scripts/paper/aggregate_fact_eval.py`; detail: [`results/FACT-EVAL.md`](results/FACT-EVAL.md) |
| v3/v4 variants | Same entry points with `--config minimal-v3` / `minimal-v4` (v4 needs `promotion_enabled` on the instance) |
| Mem0 write audit (593/593 `ADD`) | `event` column of the Mem0 `history.db` under `.work/longitudinal-audit-mem0*/` (local state produced by the Mem0 runs; not distributed) |
| LME pilot | `scripts/paper/run_lme_pilot.py` + `run_lme_pilot_batch.py` |
| Single source of authoritative numbers | [`results/DATA-EXPORT.md`](results/DATA-EXPORT.md) |
| External `AGENTS.md` rules + 24-rule stress test (`Table external-stress`) | `python scripts/paper/run_external_and_stress.py --scenario {pydantic-ai,supabase,nextjs,stress} --configs ... --seed ... --model <your-model> --out-dir results/external-amd` (30 artifacts in `results/external-amd/`) |

## Repository map

| Path | Contents |
|---|---|
| `memory_packer/` | Core library (`minimal.py`, ~260 lines; `label_free.py`, `store.py`, `packing.py`) and `evaluate/` (scenarios, longitudinal harness, LLM agent, Mem0/Letta adapters, external/stress scenarios) |
| `tests/` | Offline regression, external-scenario, longitudinal-dry, store, packing, and tool tests; live LLM tests are opt-in |
| `scripts/paper/` | Data generation, auditing, and rescoring chain behind the tables |
| `scripts/archive/` | Finished exploratory scripts (knapsack, granularity, calibration, batch runs); unmaintained |
| `results/` | Per-seed JSON runs, `DATA-EXPORT.md`, `FACT-EVAL.md`, and five paper tables in `results/export/` |
| `paper/` | v3 manuscript, references, figure script and figures (v1/v2 archived alongside) |
| `audit/` | Run-result notes plus internal gate/review records and claim-evidence matrices (see note below) |
| `docs/`, `examples/` | Design/related-work notes, a blog draft, and `examples/quickstart.py` |

### Data batches

- Paper-facing evidence: `results/export/`, `DATA-EXPORT.md`, `FACT-EVAL.md`, `results/external-amd/`, `results/longitudinal/`, `results/llm/`, `results/lme/`.
- `results/pilot-*/` and `results/v6-llm/` are superseded explorations retained for provenance.
- The untracked `results/external/` is an earlier `devin/swe-2-1` batch; `results/external-amd/` is the DeepSeek-V4.1-Flash replication. They are different model batches, not duplicates.

### A note on `audit/`

`audit/*-results.md` files are run records (timestamps, seeds, data paths, rescoring corrections, authoritative values) and belong to the evidence chain. `audit/reviews/`, `audit/revision-log.md`, `audit/storyline-*.md`, and `audit/demolition-inventory.md` are pre-submission mock-review, positioning, and writing-process records; they are retained for transparency but are not required for reproduction. They are also present in the public git history, so deleting them from the current tree would not rewrite history.

## Environment notes

- Local embeddings use `fastembed` (ONNX); Mem0 local mode needs `embedding_model_dims=384` and `MEM0_TELEMETRY=false`.
- The default gateway exposes no `/embeddings` endpoint; embeddings run in-process.
- See [`.env.example`](.env.example) for `MP_GATEWAY`, `MP_API_KEY`/`OPENAI_API_KEY`, `MP_CHAT_ATTEMPTS`, `MP_LETTA_BACKEND/MODEL`, `MP_MEM0_MODEL`, and `MP_US_CACHE`.
- The Chinese synthetic test bed is rule text in Chinese; the `first_line[:16]` granularity note in the archived pointer baseline refers to roughly 16 Chinese characters, not 2–3 English words.

## Citation

```bibtex
@misc{2612.agent-memory-behavioral-gating-unknowns,
      title={Agent Memory Is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents},
      author={Sheng Gao},
      year={2026},
      publisher={alphaXiv},
      doi={10.83249/k2s6-3266},
      url={https://www.alphaxiv.org/abs/2612.agent-memory-behavioral-gating-unknowns},
}
```

## License

MIT. Third-party sources, upstream `AGENTS.md` attribution, trademarks, and data-batch notes are in [`NOTICE.md`](NOTICE.md).
