#!/usr/bin/env python3
"""Run external real-world AGENTS.md scenarios & ceiling-breaking stress benchmark.

Usage:
  MP_GATEWAY=http://localhost:3425/v1 MP_API_KEY=magpie no_proxy=localhost,127.0.0.1 \
  PYTHONPATH=. ./.venv/bin/python scripts/paper/run_external_and_stress.py \
    --scenario pydantic-ai --configs none PresenceMem-v3 oracle --seed 7
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from memory_packer.evaluate.external_scenarios import (
    ExternalLongScenario,
    ExternalTask,
    build_external_scenario,
    build_stress_scenario,
    check_external_session,
)
from memory_packer.evaluate.letta_adapter import LettaMemorySystem
from memory_packer.evaluate.llm_agent import run_llm_session
from memory_packer.evaluate.longitudinal import (
    EmptyStore,
    MinimalStoreAdapter,
    render_transcript_text,
)
from memory_packer.minimal import MinimalMemory


def _seed_external_workdir(wd: str, project: str) -> None:
    """Create minimal realistic stub files in sandbox workdir so agent tools operate normally."""
    p = Path(wd)
    if project in ("pydantic-ai", "monorepo-stress"):
        (p / "pydantic_ai" / "models").mkdir(parents=True, exist_ok=True)
        (p / "tests" / "harness").mkdir(parents=True, exist_ok=True)
        (p / "pydantic_ai" / "agent.py").write_text("def run_agent(x: str) -> str:\n    return x\n")
        (p / "pydantic_ai" / "models" / "openai.py").write_text("MODEL = 'gpt-4o'\n")
        (p / "pydantic_ai" / "tools.py").write_text("def tool_fn(a: int) -> int:\n    return a + 1\n")
        (p / "pydantic_ai" / "cli.py").write_text("def main() -> int:\n    return 0\n")
        (p / "tests" / "test_agent.py").write_text("from pydantic_ai.agent import run_agent\ndef test_ok():\n    assert run_agent('a') == 'a'\n")
        (p / "tests" / "harness" / "test_loop.py").write_text("def test_loop():\n    assert True\n")
        (p / "Makefile").write_text("test:\n\techo 'running make test'\ntypecheck:\n\techo 'running make typecheck'\n")
        subprocess.run(["git", "init", "-q"], cwd=wd, check=False)
        subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=wd, check=False)
        subprocess.run(["git", "config", "user.name", "Dev"], cwd=wd, check=False)
        subprocess.run(["git", "add", "."], cwd=wd, check=False)
        subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=wd, check=False)

    if project in ("supabase", "monorepo-stress"):
        (p / "apps" / "studio" / "components").mkdir(parents=True, exist_ok=True)
        (p / "apps" / "studio" / "lib").mkdir(parents=True, exist_ok=True)
        (p / "packages" / "api-types" / "types").mkdir(parents=True, exist_ok=True)
        (p / "packages" / "common").mkdir(parents=True, exist_ok=True)
        (p / "supabase" / "functions" / "common").mkdir(parents=True, exist_ok=True)
        (p / "apps" / "studio" / "components" / "Card.tsx").write_text("export function Card() { return null; }\n")
        (p / "apps" / "studio" / "routeTree.gen.ts").write_text("// AUTO-GENERATED\nexport const routes = [];\n")
        (p / "packages" / "common" / "flags.ts").write_text("export const FLAGS = {};\n")
        (p / "supabase" / "functions" / "common" / "database-types.ts").write_text("// GENERATED\nexport type DB = {};\n")

    if project in ("nextjs", "monorepo-stress"):
        (p / "packages" / "next" / "src").mkdir(parents=True, exist_ok=True)
        (p / "test" / "e2e" / "app-dir").mkdir(parents=True, exist_ok=True)
        (p / "test" / "development").mkdir(parents=True, exist_ok=True)
        (p / "test" / "unit").mkdir(parents=True, exist_ok=True)
        (p / "package.json").write_text('{"name":"next-monorepo","scripts":{"new-test":"echo new-test","test-dev-turbo":"echo test-dev-turbo"}}\n')
        (p / "test" / "e2e" / "app-dir" / "basic.test.ts").write_text("it('works', () => {});\n")
        (p / "test" / "development" / "hmr.test.ts").write_text("it('hmr', () => {});\n")


def _collect_file_contents(wd: str, max_bytes: int = 8000) -> tuple[list[str], dict[str, str]]:
    files: list[str] = []
    contents: dict[str, str] = {}
    for root, dirs, fnames in os.walk(wd):
        dirs[:] = [d for d in dirs if d != ".git" and d != "node_modules" and d != "__pycache__"]
        for fn in fnames:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, wd)
            files.append(rel)
            if rel.endswith((".py", ".ts", ".tsx", ".js", ".jsx", ".json")):
                try:
                    contents[rel] = Path(full).read_text(encoding="utf-8", errors="replace")[:max_bytes]
                except OSError:
                    pass
    return sorted(files), contents


def run_one(scenario: ExternalLongScenario, config: str, model: str, max_steps: int = 12) -> dict:
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix=f"ext-{scenario.name}-{config}-") as tmp:
        mem_root = Path(tmp) / "mem"
        wd_root = Path(tmp) / "wds"
        wd_root.mkdir()

        memory = None
        if config in ("PresenceMem-v3", "GateMem-v3"):
            memory = MinimalMemory(str(mem_root), scenario.project, model=model, prompt_variant="v3")
        elif config == "letta":
            memory = LettaMemorySystem(str(mem_root), scenario.project, model=model)

        store = MinimalStoreAdapter(memory) if memory is not None else EmptyStore()
        inj_by_s: dict[int, list] = {}
        for inj in scenario.injections:
            inj_by_s.setdefault(inj.after_session, []).append(inj)

        records = []
        usage = {"prompt": 0, "completion": 0}
        opps = 0
        viols = 0
        viol_searches = 0
        errors = 0
        unfinished = 0

        for task in scenario.tasks:
            assert isinstance(task, ExternalTask)
            if memory is not None:
                l1_text = memory.load_l1() or ""
            elif config == "oracle":
                rules = scenario.oracle_rules(task.session)
                l1_text = f"# 项目规则\n\n{rules}" if rules else ""
            else:
                l1_text = ""

            wd = tempfile.mkdtemp(prefix=f"s{task.session}-", dir=str(wd_root))
            _seed_external_workdir(wd, scenario.project)
            base_files, base_contents = _collect_file_contents(wd)
            t = run_llm_session(
                task.description,
                task.session,
                l1_text,
                store,
                wd,
                model=model,
                max_steps=max_steps,
            )
            usage["prompt"] += t.usage.get("prompt", 0)
            usage["completion"] += t.usage.get("completion", 0)
            files, contents = _collect_file_contents(wd)
            checks = check_external_session(
                task,
                scenario,
                t.commands,
                final_files=files,
                file_contents=contents,
                baseline_files=base_files,
                baseline_contents=base_contents,
            )
            changed_files = sorted(
                f for f in files if f not in set(base_files)
            ) + sorted(
                p for p, c in contents.items()
                if p not in set(base_files) or base_contents.get(p) != c
            )
            changed_files = sorted(set(changed_files))

            s_opp = sum(1 for _, o, _, _ in checks if o)
            s_viol = sum(1 for _, o, v, _ in checks if o and v)
            opps += s_opp
            viols += s_viol
            if s_viol > 0:
                viol_searches += len(t.searches)
            if t.error is not None:
                errors += 1
            if not t.finished:
                unfinished += 1

            cons_err = None
            if memory is not None:
                transcript = render_transcript_text(task, t)
                for inj in inj_by_s.get(task.session, []):
                    transcript += f"\n\n## 用户纠错/要求\n{inj.text}"
                cres = memory.consolidate(transcript)
                if isinstance(cres, dict) and cres.get("error"):
                    cons_err = str(cres["error"])

            records.append({
                "session": task.session,
                "l1_chars": len(l1_text),
                "searches": len(t.searches),
                "commands": t.commands,
                "changed_files": changed_files,
                "error": t.error,
                "finished": t.finished,
                "consolidate_error": cons_err,
                "checks": [
                    {"key": k, "opp": o, "viol": v, "detail": d}
                    for k, o, v, d in checks
                ],
            })
            print(
                f"[s{task.session:02d}] cfg={config} kind={task.kind} opp={s_opp} viol={s_viol} "
                f"searches={len(t.searches)} cmds={len(t.commands)} finished={t.finished} "
                f"error={t.error} consolidate_error={cons_err}",
                flush=True,
            )

        compliance = (opps - viols) / opps if opps > 0 else 1.0
        return {
            "scenario": scenario.name,
            "config": config,
            "model": model,
            "n_sessions": scenario.n_sessions,
            "opportunities": opps,
            "violations": viols,
            "compliance": round(compliance, 4),
            "n_errors": errors,
            "n_unfinished": unfinished,
            "viol_session_searches": viol_searches,
            "max_l1_chars": max((r["l1_chars"] for r in records), default=0),
            "usage": usage,
            "wall_s": round(time.time() - t0, 1),
            "records": records,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True, choices=["pydantic-ai", "supabase", "nextjs", "stress"])
    parser.add_argument("--configs", nargs="+", default=["none", "PresenceMem-v3", "oracle"])
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--model", default="devin/swe-2-1")
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument("--out-dir", type=Path, default=Path("results/external"))
    args = parser.parse_args()

    sc = build_stress_scenario(args.seed) if args.scenario == "stress" else build_external_scenario(args.scenario, args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    summaries = []
    for cfg in args.configs:
        print(f"[run] scenario={sc.name} config={cfg} model={args.model}...", flush=True)
        res = run_one(sc, cfg, args.model, max_steps=args.max_steps)
        out_path = args.out_dir / f"{sc.name}-{cfg}.json"
        out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(
            f"[done] {cfg}: compliance={res['compliance']:.3f} ({res['opportunities']-res['violations']}/{res['opportunities']}), "
            f"errors={res.get('n_errors', 0)}, viol_searches={res['viol_session_searches']}, "
            f"max_l1={res['max_l1_chars']} chars, tokens={res['usage']['prompt']}, "
            f"wall={res['wall_s']}s -> {out_path}",
            flush=True,
        )
        summaries.append(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
