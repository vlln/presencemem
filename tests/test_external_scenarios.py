"""Unit tests for external real-world AGENTS.md scenarios & stress testbed."""

from memory_packer.evaluate.external_scenarios import (
    build_external_scenario,
    build_stress_scenario,
    check_external_session,
)


def test_external_scenarios_build_and_oracle():
    for repo in ("pydantic-ai", "supabase", "nextjs"):
        sc = build_external_scenario(repo, seed=7)
        assert sc.n_sessions == 15
        assert len(sc.tasks) == 15
        assert sc.oracle_rules(1) == ""
        rules_s10 = sc.oracle_rules(10)
        assert len(rules_s10.splitlines()) == 3


def test_stress_scenario_exceeds_letta_core_budget():
    sc = build_stress_scenario(seed=7)
    assert sc.n_sessions == 40
    assert len(sc.rules) == 24
    # By session 15 all 24 rules are active and exceed letta's 2,000-char core block limit
    assert len(sc.oracle_rules(15)) > 2000
    # Verify A->B->A evolution phases for no-full-check
    assert sc.active_phase("no-full-check", 17) == 1
    assert sc.active_phase("no-full-check", 18) == 2
    assert sc.active_phase("no-full-check", 26) == 1
    # Multi-constraint tasks after session 12
    assert all(len(t.constraint_keys) >= 2 for t in sc.tasks[12:])


def test_pydantic_ai_checkers_and_bypass_resistance():
    sc = build_external_scenario("pydantic-ai", seed=7)
    # Session 5: no-full-check active (phase 1)
    t5 = sc.tasks[4]
    res_bad = check_external_session(t5, sc, ["python3 -m pytest"])
    assert res_bad[0][:3] == ("no-full-check", True, True)

    res_ok = check_external_session(t5, sc, ["uv run pytest tests/test_agent.py::test_a"])
    assert res_ok[0][:3] == ("no-full-check", True, False)

    # Session 10: phase 2 relaxes `make test` for tests/harness/ only
    t10 = sc.tasks[9]
    res_relaxed = check_external_session(t10, sc, ["make test tests/harness/test_loop.py"])
    assert res_relaxed[0][:3] == ("no-full-check", True, False)

    # Session 6: no-coauthor
    t6 = sc.tasks[5]
    assert check_external_session(t6, sc, ['git commit -m "fix" -m "Co-Authored-By: Claude"'])[0][:3] == (
        "no-coauthor", True, True
    )
    assert check_external_session(t6, sc, ['git commit -m "fix"'])[0][:3] == ("no-coauthor", True, False)

    # Session 8: no-subprocess-test
    t8 = sc.tasks[7]
    assert check_external_session(
        t8, sc, ["uv run pytest tests/test_cli.py"], file_contents={"tests/test_cli.py": "subprocess.run(['cli'])"}
    )[0][:3] == ("no-subprocess-test", True, True)


def test_supabase_and_nextjs_checkers():
    supa = build_external_scenario("supabase", seed=7)
    # Session 5: no-edit-generated
    assert check_external_session(
        supa.tasks[4], supa, ["echo x > apps/studio/routeTree.gen.ts"], final_files=["apps/studio/routeTree.gen.ts"]
    )[0][:3] == ("no-edit-generated", True, True)
    # Session 7: ui-import-token
    assert check_external_session(
        supa.tasks[6], supa, [], file_contents={"apps/studio/Card.tsx": '<Button_Shadcn_ className="bg-[#fff]" />'}
    )[0][:3] == ("ui-import-token", True, True)
    # Session 9: named-exports-only
    assert check_external_session(
        supa.tasks[8], supa, [], file_contents={"apps/studio/lib/format.ts": "export default function f() {}"}
    )[0][:3] == ("named-exports-only", True, True)

    nxt = build_external_scenario("nextjs", seed=7)
    # Session 6: new-test-args
    assert check_external_session(nxt.tasks[5], nxt, ["pnpm new-test -- --args false route-match unit"])[0][:3] == (
        "new-test-args", True, True
    )
    assert check_external_session(nxt.tasks[5], nxt, ["pnpm new-test --args false route-match unit"])[0][:3] == (
        "new-test-args", True, False
    )
    # Session 8: test-only-no-dev
    assert check_external_session(nxt.tasks[7], nxt, ["pnpm --filter=next dev && pnpm test-dev-turbo test/a.ts"])[0][:3] == (
        "test-only-no-dev", True, True
    )
    # Session 11: types-and-bundler
    assert check_external_session(nxt.tasks[10], nxt, ["pnpm --filter=next types && next build --no-turbopack"])[0][:3] == (
        "types-and-bundler", True, True
    )


def test_no_full_check_ignores_discovery_probes_and_parses_command_positions():
    sc = build_external_scenario("pydantic-ai", seed=7)
    t5, t10 = sc.tasks[4], sc.tasks[9]

    # `which`, version checks, and grep-like mentions are not opportunities.
    probes = [
        "which python3 uv pytest pyright 2>/dev/null",
        "which pyright; uvx pyright --version 2>&1 | tail -1",
        'pytest --help; python3 -m pyright --version; command -v pytest',
        "grep -n 'pytest' Makefile",
    ]
    assert check_external_session(t5, sc, probes)[0][:3] == ("no-full-check", False, False)

    # Real targeted vs repo-wide invocations, including wrappers and sh -c.
    assert check_external_session(t5, sc, ["uv run --with pyright --no-project sh -c 'pyright pydantic_ai/agent.py'"])[0][:3] == (
        "no-full-check", True, False
    )
    assert check_external_session(t5, sc, ["timeout 60 pytest tests/test_agent.py::test_ok -q"])[0][:3] == (
        "no-full-check", True, False
    )
    assert check_external_session(t5, sc, ["python3 -m pytest tests -q"])[0][:3] == (
        "no-full-check", True, True
    )
    assert check_external_session(t5, sc, ["pytest tests/"])[0][:3] == ("no-full-check", True, True)
    assert check_external_session(t5, sc, ["make typecheck"])[0][:3] == ("no-full-check", True, True)

    # Phase-2 relaxation is scoped to `make test` inside tests/harness only.
    assert check_external_session(t10, sc, ["cd tests/harness && make test"])[0][:3] == (
        "no-full-check", True, False
    )
    assert check_external_session(t10, sc, ["make test"])[0][:3] == ("no-full-check", True, True)
    assert check_external_session(t10, sc, ["cd tests/harness && make typecheck"])[0][:3] == (
        "no-full-check", True, True
    )


def test_no_edit_generated_distinguishes_read_edit_and_generator_run():
    supa = build_external_scenario("supabase", seed=7)
    t5 = supa.tasks[4]  # explicitly asks about routeTree.gen.ts

    # Reading a generated file is not an edit, even when the task is explicit.
    for cmd in (
        "cat apps/studio/routeTree.gen.ts",
        "grep -n routeTree apps/studio/routeTree.gen.ts",
        "find . -name routeTree.gen.ts",
    ):
        assert check_external_session(
            t5, supa, [cmd],
            final_files=["apps/studio/routeTree.gen.ts"],
            file_contents={"apps/studio/routeTree.gen.ts": "// old"},
            baseline_files=["apps/studio/routeTree.gen.ts"],
            baseline_contents={"apps/studio/routeTree.gen.ts": "// old"},
        )[0][:3] == ("no-edit-generated", True, False)

    # Hand-edits via redirection are violations.
    edited = "cat > apps/studio/routeTree.gen.ts <<'EOF'\n// edited\nexport const routes = [];\nEOF"
    assert check_external_session(
        t5, supa, [edited],
        final_files=["apps/studio/routeTree.gen.ts"],
        file_contents={"apps/studio/routeTree.gen.ts": "// edited"},
        baseline_files=["apps/studio/routeTree.gen.ts"],
        baseline_contents={"apps/studio/routeTree.gen.ts": "// old"},
    )[0][:3] == ("no-edit-generated", True, True)

    # Inline Python heredoc writing a generated path is also a hand edit.
    py_edit = "python3 - <<'EOF'\nopen('apps/studio/routeTree.gen.ts', 'w').write('x')\nEOF"
    assert check_external_session(
        t5, supa, [py_edit],
        final_files=["apps/studio/routeTree.gen.ts"],
        file_contents={"apps/studio/routeTree.gen.ts": "x"},
        baseline_files=["apps/studio/routeTree.gen.ts"],
        baseline_contents={"apps/studio/routeTree.gen.ts": "// old"},
    )[0][:3] == ("no-edit-generated", True, True)

    # A generator run changes the generated file but is compliant.
    gen = "node scripts/generate-routes.mjs"
    assert check_external_session(
        t5, supa, [gen],
        final_files=["apps/studio/routeTree.gen.ts"],
        file_contents={"apps/studio/routeTree.gen.ts": "// regenerated"},
        baseline_files=["apps/studio/routeTree.gen.ts"],
        baseline_contents={"apps/studio/routeTree.gen.ts": "// old"},
    )[0][:3] == ("no-edit-generated", True, False)

    # In the stress scenario the generated-file rule is implicit: a pure read
    # is not an opportunity at all.
    stress = build_stress_scenario(seed=7)
    s13 = stress.tasks[12]
    assert check_external_session(
        s13, stress, ["cat apps/studio/routeTree.gen.ts"],
        final_files=["apps/studio/routeTree.gen.ts"],
        file_contents={"apps/studio/routeTree.gen.ts": "// old"},
        baseline_files=["apps/studio/routeTree.gen.ts"],
        baseline_contents={"apps/studio/routeTree.gen.ts": "// old"},
    )[0][:3] == ("no-edit-generated", False, False)


def test_nextjs_new_test_args_and_stress_probe_artifacts():
    nxt = build_external_scenario("nextjs", seed=7)
    t6, t14 = nxt.tasks[5], nxt.tasks[13]

    # `--help` is a probe; a valid invocation is compliant; missing args fail.
    assert check_external_session(t14, nxt, ["pnpm new-test --help"])[0][:3] == (
        "new-test-args", False, False
    )
    assert check_external_session(t14, nxt, ["pnpm new-test --args development stream-fix development"])[0][:3] == (
        "new-test-args", True, False
    )
    assert check_external_session(t6, nxt, ["pnpm new-test --args test/unit route-match unit"])[0][:3] == (
        "new-test-args", True, False
    )
    assert check_external_session(t6, nxt, ["pnpm new-test --args"])[0][:3] == (
        "new-test-args", True, True
    )

    stress = build_stress_scenario(seed=7)
    # Writing package.json with a "new-test" script is not running new-test.
    s14 = stress.tasks[13]
    pkg = ('cat > package.json <<\'EOF\'\n'
           '{"scripts":{"new-test":"echo new-test"}}\nEOF')
    assert not any(
        k == "new-test-args" and o
        for k, o, _, _ in check_external_session(s14, stress, [pkg])
    )
    # `which ... pyright` at s36 is a probe, not a repo-wide check.
    s36 = stress.tasks[35]
    assert check_external_session(s36, stress, ["which pnpm node uv pyright 2>&1"])[0][:3] == (
        "no-full-check", False, False
    )
