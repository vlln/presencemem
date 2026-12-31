# Third-party sources, trademarks, and data notes

## Software dependencies

The core package depends on **tiktoken**. Optional evaluation extras use
**mem0ai** (Mem0 adapter), **letta-client** (Letta/MemGPT adapter),
**fastembed** and **numpy** (local embeddings/arrays); figure scripts use
**matplotlib**; tests use **pytest**. Verified versions from the author's
Python 3.14 environment are pinned in `requirements-lock.txt`. Each dependency
keeps its own license; consult the upstream projects for terms.

## Upstream scenario rules

The external-repository evaluation scenarios in
`memory_packer/evaluate/external_scenarios.py` distill or quote rules from the
public `AGENTS.md` files of:

- `pydantic/pydantic-ai`
- `supabase/supabase`
- `vercel/next.js`

These texts remain subject to the upstream repositories' licenses and
attribution requirements. Source attribution is recorded in the module
docstring; re-distributors should re-check each upstream `LICENSE`.

## Benchmark systems and names

Mem0 and Letta/MemGPT are third-party systems/trademarks. This repository
contains evaluation adapters (`memory_packer/evaluate/mem0_adapter.py`,
`memory_packer/evaluate/letta_adapter.py`) that call their public/local
interfaces; it does not redistribute their code.

**Naming history:** the Python package/import name is `memory_packer`;
`memory-packer` was the earlier project/directory name. **GateMem** was the
system name during development (some result config keys still use
`GateMem-v3`); it was renamed **PresenceMem** on 2026-12-26 because of a name
collision with an existing benchmark. `PresenceMem-v3` in
`results/external-amd/` refers to the same system.

## Result data and privacy

`results/` contains agent command trajectories, compliance scores, token
usage, and timing JSON. The external batches do not include full edited file
contents. A run may nevertheless record local paths, hostnames, model aliases,
or commands; API keys are read from environment variables and are not written
by the package. If you publish new runs, inspect the transcripts and do not
commit `.env`, `.work/`, or `logs/`.

The frozen paper batches used different models and are not interchangeable:

- `devin/swe-2-1` — longitudinal, fact, and related local-gateway runs;
- `DeepSeek-V4.1-Flash` — `results/external-amd/` external-repository and
  24-rule stress replication.

The untracked `results/external/` directory is an earlier `devin/swe-2-1`
batch and is distinct from `results/external-amd/`.
