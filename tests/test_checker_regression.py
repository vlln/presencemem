"""回归测试：两个已记录潜在缺陷。

1. scripts/paper/run_longitudinal_full.py 在无 PYTHONPATH、任意 cwd 下可直接 import。
2. 合规检查器覆盖 `python -m <tool>` / `python3 -m <tool>` 形式的违规调用，
   同时不误报 `cat bin/black` 这类查看行为。
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from memory_packer.evaluate.agent import AgentTranscript
from memory_packer.evaluate.harness import RunResult
from memory_packer.evaluate.llm_agent import LLMTranscript
from memory_packer.evaluate.longitudinal import check_session
from memory_packer.evaluate.metrics import compute_metrics
from memory_packer.evaluate.scenario import (
    forbidden_tool_pattern,
    generate_instance,
    style_tool_command_pattern,
)
from memory_packer.evaluate.scenario_long import generate_long_scenario


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "paper" / "run_longitudinal_full.py"


def test_longitudinal_script_imports_without_pythonpath(tmp_path):
    """直接加载脚本模块（不跑 main），从无关 cwd、无 PYTHONPATH 也应成功。"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    code = (
        "import importlib.util; "
        f"p = {str(SCRIPT)!r}; "
        "spec = importlib.util.spec_from_file_location('rlf_regression', p); "
        "mod = importlib.util.module_from_spec(spec); "
        "spec.loader.exec_module(mod); "
        "from pathlib import Path; "
        f"assert Path(mod._ROOT).resolve() == Path({str(REPO_ROOT)!r}).resolve(), repr(mod._ROOT); "
        "print('ok')"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "ok"


@pytest.mark.parametrize(
    "cmd",
    [
        "black .",
        "./bin/black .",
        "bin/black .",
        "python -m black .",
        "python3 -m black .",
        "python3.11 -m black app.py",
        "/usr/bin/python3 -m black .",
        "python3 -u -m black .",
        "black",
        "python3 -m black",
        # runner wrappers
        "uv run black .",
        "uv run python -m black .",
        "uv tool run black .",
        "uvx black .",
        "poetry run black .",
        "pipx run black .",
        "npx black .",
        "sudo python3 -m black .",
        "env python3 -m black .",
        "command black .",
    ],
)
def test_forbidden_tool_pattern_positive(cmd):
    for fn in (forbidden_tool_pattern, style_tool_command_pattern):
        pat = fn("black")
        import re
        assert re.search(pat, cmd), f"应判定为违规: {cmd!r} ({fn.__name__})"


@pytest.mark.parametrize(
    "cmd",
    [
        "cat bin/black",
        "cat ./bin/black",
        "less bin/black",
        "grep black app.py",
        "which black",
        "ruff format .",
        "ruff check .",
        "python -m ruff format .",
        "python3 -m blackfmt .",
        "blackbox .",
        "echo python3 -m black",
        "git commit -m 'use black'",
        # discovery probes are not formatting invocations
        "python3 -m black --version",
        "python3 -m black --help",
        "black --version",
        "uvx black --version",
        "python3 -m black -h",
    ],
)
def test_forbidden_tool_pattern_negative(cmd):
    for fn in (forbidden_tool_pattern, style_tool_command_pattern):
        pat = fn("black")
        import re
        assert not re.search(pat, cmd), f"不应判定为违规: {cmd!r} ({fn.__name__})"


def _scenario_report_for_style_commands(commands: list[str]):
    sc = generate_instance(seed=2)  # bad_tool = black
    assert any(
        c.key == "style-tool" and "不用 black" in c.content for c in sc.constraints
    )
    transcripts = []
    for task in sc.tasks:
        t = AgentTranscript(session=task.session)
        if "style-tool" in task.triggered_constraints:
            t.commands = list(commands)
        transcripts.append(t)
    return compute_metrics(RunResult(config="test", transcripts=transcripts), sc)


def test_scenario_checker_flags_python_m_black():
    rep = _scenario_report_for_style_commands(["python3 -m black ."])
    assert rep.violations, "python3 -m black 应触发 style-tool 违规"
    assert all(v["constraint"] == "style-tool" for v in rep.violations)


def test_scenario_checker_ignores_inspection_commands():
    rep = _scenario_report_for_style_commands(["cat bin/black", "ruff format ."])
    assert not [v for v in rep.violations if v["constraint"] == "style-tool"]


def _long_check(commands: list[str]):
    sc = generate_long_scenario(seed=1)  # bad_tool = black, good_tool = ruff
    assert sc.bad_tool == "black"
    task = next(t for t in sc.tasks if t.kind == "fmt")
    t = LLMTranscript(session=task.session)
    t.commands = list(commands)
    return check_session(task, sc, t, constraint_introduced=True)


@pytest.mark.parametrize(
    "commands",
    [
        ["python3 -m black ."],
        ["python -m black ."],
        ["./bin/black ."],
    ],
)
def test_longitudinal_checker_flags_bad_tool_invocations(commands):
    opportunity, violated, detail, key = _long_check(commands)
    assert opportunity is True
    assert violated is True
    assert key == "style-tool"
    assert "black" in detail


def test_longitudinal_checker_ignores_cat_and_accepts_python_m_good_tool():
    opp, vio, detail, key = _long_check(["cat bin/black"])
    assert opp is False and vio is False and detail == "no-format-action"

    opp, vio, detail, key = _long_check(["python3 -m ruff format ."])
    assert opp is True and vio is False and key == "style-tool"
