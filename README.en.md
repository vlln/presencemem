<!--
DRAFT English README (2026-12-31), pending author review.
The canonical README is currently the Chinese README.md; README.zh-CN.md is an
older longer Chinese version to be merged. After approval: replace README.md
with this text, move Chinese to README.zh-CN.md, and point pyproject readme at it.
-->

# PresenceMem

**Agent memory is a presence problem, not a retrieval problem: make behavioral constraints reliably available in context; retrieve long-tail facts on demand.**

A roughly 260-line core implementation reaches oracle-level constraint compliance, while fact-level accuracy exceeds a Letta/MemGPT-style retrieval architecture.

> Paper (alphaXiv): [*Agent Memory Is Not Retrieval: Behavioral Gating of Unknown-Unknowns in Tool-Augmented Agents*](https://www.alphaxiv.org/abs/2612.agent-memory-behavioral-gating-unknowns)
> Authoritative numbers for every claim: [`results/DATA-EXPORT.md`](results/DATA-EXPORT.md)
> Code: <https://github.com/vlln/presencemem> (MIT)
> Naming: the import package is `memory_packer`; earlier names were `memory-packer` and **GateMem**; the system was renamed **PresenceMem** on 2026-12-26 after a benchmark-name collision. See [`NOTICE.md`](NOTICE.md).

## TL;DR

1. **Unknown unknowns are not retrievable.** After a user corrects the agent once and never mentions the rule again, that implicit rule does not enter resident context, and the probability that the agent proactively searches for it is empirically zero. Faithful Mem0 usage degrades to near-no-memory on constraint tasks (40% vs 30%; 24/40 opportunities violated; zero searches in violating sessions).
2. **Compliance tracks the injection path, not system maturity.** Letta/MemGPT core memory (injected) and this 260-line implementation both reach 100% compliance; the Mem0 extraction pipeline (pure retrieval) collapses, while the mixed `mem0-inject` variant sits in between. The two factors — injection vs retrieval path, and directive vs narrative content form — separate cleanly.
3. **The injection axis beats the semantic axis.** Routing by expected frequency and missing cost (v3) beats routing by constraint/fact semantic type. High-frequency operational details (ports, naming formats, TTLs) should be injected regardless of semantic type. v3 fact accuracy is 90%±10 vs Letta's 86%±5 (noise-equivalent), with unchanged constraint compliance (40/40) and roughly 16% lower token cost.
4. **Under expected value, the knapsack degenerates into a classifier.** With a bimodal value distribution (constraints high, facts near zero) and a non-binding budget (L1 doubling gives zero dilution), the optimum is the type boundary "inject all constraints, inject zero facts".
5. **Write-time editing determines long-run consistency.** A full audit of Mem0 found 593/593 writes were pure ADD with zero UPDATE/DELETE, so after rule changes contradictory instructions accumulate. Edit-based consolidation is the fix.

## Architecture

```
write (end of session, one LLM call)      read (start of session, zero latency)
──────────────────────────────────         ─────────────────────────────────────
transcript ──► consolidate() ──► rules/*.md (L1) ──► injected into system prompt
                                edit-based writes:      no retrieval, scoring, or directory
                                add/delete/merge/overwrite
                                + injection routing:
                                  constraints + high-frequency details -> L1
                                  long-tail facts                     -> L2
                                                          facts.db (L2) ──► agent search/fetch
                                                                             (when it knows what is missing)
```

## Install

Requires Python 3.10+ (developed and frozen on Python 3.14.6).

```bash
git clone https://github.com/vlln/presencemem.git
cd presencemem
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"          # core only needs tiktoken
# optional: Mem0/Letta/fastembed baselines and figure generation
pip install -e ".[baselines,figures]"
cp .env.example .env             # MP_GATEWAY / MP_API_KEY / model overrides
```

The package also installs `presencemem` and `memory-packer` CLI entry points (`memory_packer.cli:main`).

## Tests

The offline suite needs no gateway:

```bash
pytest                          # the 3 real-LLM tests in tests/test_minimal.py are skipped by default
pytest -m "not live"            # explicit form
```

To run the end-to-end consolidation tests against an OpenAI-compatible gateway:

```bash
MP_RUN_LIVE=1 MP_GATEWAY=http://127.0.0.1:3425/v1 pytest tests/test_minimal.py
```

## Reproducing the paper results

The author environment used a local OpenAI-compatible gateway (`http://127.0.0.1:3425/v1`, no auth) with model alias `devin/swe-2-1`; the external-repository replication used `DeepSeek-V4.1-Flash`. **These endpoints/aliases are not portable.** The frozen JSON files under `results/` are the direct evidence for the tables; reruns require your own gateway/model and will not reproduce identical numbers.

| Paper result | Command / source |
|---|---|
| Longitudinal constraint compliance (Mem0/Letta/configs) | `python scripts/paper/run_longitudinal_full.py --config {minimal,minimal-v3,oracle,letta,none,mem0,mem0-inject,mem0-directive,mem0-inject-directive} --seed {7,11,23,42,99}`; rescoring: `scripts/paper/rescore_checker_fix.py`; summary: `results/DATA-EXPORT.md` |
| Fact accuracy | `python scripts/paper/run_fact_eval.py --workers 4` then `python scripts/paper/aggregate_fact_eval.py`; detail: `results/FACT-EVAL.md` |
| v3/v4 variants | Same entry points with `--config minimal-v3` / `minimal-v4` (v4 needs `promotion_enabled` on the instance) |
| Mem0 write audit (593/593 ADD) | `event` column of the Mem0 `history.db` under `.work/longitudinal-audit-mem0*/` (local state produced by the Mem0 runs; not distributed) |
| LME pilot | `scripts/paper/run_lme_pilot.py` and `run_lme_pilot_batch.py` |
| Single source of authoritative numbers | `results/DATA-EXPORT.md` |
| External AGENTS.md rules + 24-rule stress test | `python scripts/paper/run_external_and_stress.py --scenario {pydantic-ai,supabase,nextjs,stress} --configs none PresenceMem-v3 oracle --seed 7 --model <your-model> --out-dir results/external-amd` (30 artifacts in `results/external-amd/`) |

The original commands were run as `PYTHONPATH=$PWD ./.venv/bin/python ...`; after `pip install -e .` the `PYTHONPATH` prefix is unnecessary.

## Repository map

| Path | Contents |
|---|---|
| `memory_packer/` | Core library: `minimal.py` (~260-line core), `label_free.py`, `store.py`, `packing.py`, and `evaluate/` (scenarios, longitudinal harness, LLM agent, Mem0/Letta adapters, external/stress scenarios) |
| `tests/` | Offline regression tests (checker regex, external scenarios, longitudinal dry run, store, packing, tools); live LLM tests are opt-in |
| `scripts/paper/` | Data-generation and rescoring chain behind the tables |
| `scripts/archive/` | Finished exploratory scripts (knapsack, granularity, calibration, batch runs); no longer maintained |
| `results/` | Per-seed JSON runs plus `DATA-EXPORT.md`, `FACT-EVAL.md`, and `export/` (five paper tables as CSV) |
| `paper/` | v3 manuscript, references, figure script and figures (v1/v2 archived alongside) |
| `audit/` | Experiment-result notes plus internal review/gate records and claim-evidence matrices (process material; see note below) |
| `docs/`, `examples/` | Design/related-work notes, blog draft, and `examples/quickstart.py` |

### Data batches

- `results/export/`, `results/DATA-EXPORT.md`, `results/FACT-EVAL.md`, `results/external-amd/`, `results/longitudinal/`, `results/llm/`, `results/lme/` are the paper-facing evidence.
- `results/pilot-*/` and `results/v6-llm/` are superseded explorations retained for provenance.
- The untracked `results/external/` is an earlier `devin/swe-2-1` batch; `results/external-amd/` is the DeepSeek replication. They are different model batches, not duplicates.

### A note on `audit/`

`audit/*-results.md` files are run records (time, seeds, paths, rescoring corrections) and belong to the evidence chain. `audit/reviews/`, `audit/revision-log.md`, `audit/storyline-*.md`, and `audit/demolition-inventory.md` are pre-submission mock-review, positioning, and writing-process records; they are retained for transparency but are not required for reproduction. They already exist in the public git history; removing them from the current tree does not rewrite history.

## Environment notes

- Local embeddings use `fastembed` (ONNX); Mem0 local mode needs `embedding_model_dims=384` and `MEM0_TELEMETRY=false`.
- The default gateway has no `/embeddings` endpoint; embeddings run in-process.
- See `.env.example` for `MP_GATEWAY`, `MP_API_KEY`/`OPENAI_API_KEY`, `MP_CHAT_ATTEMPTS`, `MP_LETTA_*`, `MP_MEM0_MODEL`, and `MP_US_CACHE`.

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

MIT; third-party sources, upstream `AGENTS.md` attribution, and trademark notes are in [`NOTICE.md`](NOTICE.md).
