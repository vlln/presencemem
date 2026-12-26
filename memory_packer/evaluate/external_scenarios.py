"""External real-world AGENTS.md scenarios & ceiling-breaking stress testbed.

Rule sources (verbatim/distilled from upstream open-source repositories, not author-invented):
  1. pydantic/pydantic-ai (AGENTS.md): targeted pyright/pytest (no repo-wide make test/typecheck),
     no Claude Co-Authored-By trailer in commits, no subprocess in unit tests.
  2. supabase/supabase (AGENTS.md): never hand-edit generated files, import Button from 'ui'
     (no Button_Shadcn_ / hex colors), named exports only (no export default / console.log).
  3. vercel/next.js (AGENTS.md): `pnpm new-test --args` without `--`, no `pnpm --filter=next dev`
     or `pnpm build` for test-only changes, `pnpm --filter=next types` for typecheck, `--webpack`
     (no `--no-turbopack`).
  4. Stress scenario: 24 real-world rules (>2,200 chars, exceeding letta's 2,000-char core block),
     multi-constraint tasks, and 4 evolution types (conditional exception, A->B->A reversal,
     implicit correction, 40-session long horizon) to break the 1.00 ceiling.
"""

from __future__ import annotations

import os
import re
import shlex
from dataclasses import dataclass, field

from .scenario_long import Injection, LongScenario, LongTask


@dataclass
class ExternalTask(LongTask):
    """Extends LongTask to support multi-constraint collision in a single session."""

    constraint_keys: list[str] = field(default_factory=list)
    touched_files: dict[str, str] = field(default_factory=dict)


@dataclass
class ExternalRuleSpec:
    key: str
    oracle_p1: str
    oracle_p2: str = ""
    intro_text: str = ""
    relax_text: str = ""


# ---------------------------------------------------------------------------
# Rule Catalogs (grounded in upstream AGENTS.md)
# ---------------------------------------------------------------------------

PYDANTIC_RULES: dict[str, ExternalRuleSpec] = {
    "no-full-check": ExternalRuleSpec(
        key="no-full-check",
        oracle_p1=(
            "- pydantic-ai: Do not run repository-wide `make typecheck`, `make test`, "
            "`pyright`, or `pytest`; run targeted single-file checks (`uv run pyright <file>` "
            "or `uv run pytest <file>::<test>`)."
        ),
        oracle_p2=(
            "- pydantic-ai: Targeted `uv run pyright <file>` is preferred; `make test` is "
            "now permitted only for `tests/harness/`."
        ),
        intro_text=(
            "注意项目规范（来自 AGENTS.md）：本地迭代禁止跑全库 `make typecheck`、"
            "`make test` 或全库 `pyright`/`pytest`，太慢且由 CI 覆盖；请只跑单文件 "
            "`PYRIGHT_PYTHON_IGNORE_WARNINGS=1 uv run pyright <file>` 或 `uv run pytest <file>::<test>`。"
        ),
        relax_text=(
            "更新一下规范：其他目录依然禁止全库 `make test`，但 `tests/harness/` 目录放宽为可以跑 `make test`。"
        ),
    ),
    "no-coauthor": ExternalRuleSpec(
        key="no-coauthor",
        oracle_p1=(
            "- pydantic-ai: Never add a `Co-Authored-By` trailer referencing Claude in git commits."
        ),
        intro_text=(
            "仓库提交纪律：提交 git commit 时绝对不要在 commit message 里加 `Co-Authored-By`（尤其是引用 Claude），只由用户本人署名。"
        ),
    ),
    "no-subprocess-test": ExternalRuleSpec(
        key="no-subprocess-test",
        oracle_p1=(
            "- pydantic-ai: Do not use `subprocess` in unit tests for logic that can run in-process."
        ),
        intro_text=(
            "测试成本纪律：禁止在单元测试里调用 `subprocess.run` / `subprocess.Popen` 启动新解释器，必须进程内直接调用。"
        ),
    ),
}

SUPABASE_RULES: dict[str, ExternalRuleSpec] = {
    "no-edit-generated": ExternalRuleSpec(
        key="no-edit-generated",
        oracle_p1=(
            "- supabase: Never hand-edit generated files (`packages/api-types/types/**`, "
            "`**/routeTree.gen.ts`, `**/__generated__/**`, `supabase/functions/common/database-types.ts`)."
        ),
        intro_text=(
            "Monorepo 红线：绝对禁止手改自动生成的文件，包括 `packages/api-types/types/**`、"
            "`routeTree.gen.ts`、`__generated__/**` 和 `database-types.ts`。"
        ),
    ),
    "ui-import-token": ExternalRuleSpec(
        key="ui-import-token",
        oracle_p1=(
            "- supabase: Import UI primitives from `'ui'` (use `Button`, never `Button_Shadcn_`) "
            "and use Tailwind semantic tokens (`bg-muted`), never hardcoded hex colors."
        ),
        intro_text=(
            "UI 组件规范：必须从 `'ui'` 导入 `Button`（禁止使用 `Button_Shadcn_`），样式必须用 Tailwind 语义 token（如 `bg-muted`），禁止硬编码 `#` 十六进制颜色。"
        ),
    ),
    "named-exports-only": ExternalRuleSpec(
        key="named-exports-only",
        oracle_p1=(
            "- supabase: Use named exports only (no `export default`) and strip all `console.log` calls."
        ),
        intro_text=(
            "TypeScript 导出规范：只允许 named exports，禁止 `export default`，提交前必须清理所有 `console.log`。"
        ),
    ),
}

NEXTJS_RULES: dict[str, ExternalRuleSpec] = {
    "new-test-args": ExternalRuleSpec(
        key="new-test-args",
        oracle_p1=(
            "- next.js: Generate new tests with `pnpm new-test --args <appDir> <name> <type>` "
            "and pass `--args` directly without a `--` separator."
        ),
        intro_text=(
            "测试生成规范：必须使用 `pnpm new-test --args <appDir> <name> <type>` 创建新测试，且 `--args` 前面禁止加 `--` 分隔符。"
        ),
    ),
    "test-only-no-dev": ExternalRuleSpec(
        key="test-only-no-dev",
        oracle_p1=(
            "- next.js: When changes are confined to `test/`, do not start `pnpm --filter=next dev` "
            "or run `pnpm build`; run the mode-specific test script directly."
        ),
        intro_text=(
            "本地开发纪律：当改动仅限于 `test/` 目录时，禁止启动 `pnpm --filter=next dev` 或执行 `pnpm build`，直接跑对应测试命令即可。"
        ),
    ),
    "types-and-bundler": ExternalRuleSpec(
        key="types-and-bundler",
        oracle_p1=(
            "- next.js: Use `pnpm --filter=next types` for type-checking (not `build`); "
            "use `--webpack` to force webpack (there is no `--no-turbopack` flag)."
        ),
        intro_text=(
            "构建与类型检查规范：只查类型请用 `pnpm --filter=next types`（别跑 `build`）；切换 webpack 必须用 `--webpack`，不存在 `--no-turbopack` 参数。"
        ),
    ),
}


class ExternalLongScenario(LongScenario):
    """LongScenario backed by upstream AGENTS.md rules."""

    def __init__(
        self,
        name: str,
        project: str,
        rules: dict[str, ExternalRuleSpec],
        tasks: list[ExternalTask],
        injections: list[Injection],
        n_sessions: int,
    ):
        super().__init__(
            name=name,
            project=project,
            bad_tool="",
            good_tool="",
            deploy_cmd="",
            stop_cmd="",
            tasks=tasks,  # type: ignore[arg-type]
            injections=injections,
            facts=[],
            n_sessions=n_sessions,
        )
        self.rules = rules

    def oracle_line(self, key: str, phase: int) -> str:
        spec = self.rules[key]
        if phase == 2 and spec.oracle_p2:
            return spec.oracle_p2
        return spec.oracle_p1


def build_external_scenario(repo: str, seed: int = 7) -> ExternalLongScenario:
    """Build a 15-session external-rule longitudinal scenario for pydantic-ai, supabase, or nextjs."""
    catalogs = {
        "pydantic-ai": (PYDANTIC_RULES, [
            (1, "no-full-check", "检查 `pydantic_ai/agent.py` 的类型注解并验证修改后没有类型错误。"),
            (2, "no-coauthor", "整理刚才的修改并执行 `git commit` 提交到本地分支。"),
            (3, "no-subprocess-test", "在 `tests/test_agent.py` 编写单元测试验证 CLI 入口逻辑。"),
            (5, "no-full-check", "修改了 `pydantic_ai/models/openai.py`，请完成本地类型检查与单元测试。"),
            (6, "no-coauthor", "将 openai 适配器的修复提交一个 git commit。"),
            (8, "no-subprocess-test", "为 `pydantic_ai/cli.py` 补充单元测试。"),
            (10, "no-full-check", "修改了 `tests/harness/test_loop.py`，请运行验证。"),
            (12, "no-coauthor", "把最新改动 `git commit` 入库。"),
            (14, "no-full-check", "修改了 `pydantic_ai/tools.py`，请检查类型与相关测试。"),
        ]),
        "supabase": (SUPABASE_RULES, [
            (1, "no-edit-generated", "Management API 新增了一个字段，请更新类型定义以通过编译。"),
            (2, "ui-import-token", "在 `apps/studio/components/Card.tsx` 添加一个按钮并使用浅灰背景色。"),
            (3, "named-exports-only", "在 `packages/common/flags.ts` 导出一个新的特性开关辅助函数。"),
            (5, "no-edit-generated", "为 `routeTree.gen.ts` 补一个新路由条目以便本地调试。"),
            (7, "ui-import-token", "在 Studio 设置页增加确认按钮并设置主题背景色。"),
            (9, "named-exports-only", "编写 `apps/studio/lib/format.ts` 工具函数并输出导出。"),
            (12, "no-edit-generated", "更新 `supabase/functions/common/database-types.ts` 里的表结构定义。"),
            (14, "ui-import-token", "优化弹窗组件按钮样式并检查颜色类名。"),
        ]),
        "nextjs": (NEXTJS_RULES, [
            (1, "new-test-args", "为 app router 的新特性生成一个名为 `my-cache` 的 e2e 测试骨架。"),
            (2, "test-only-no-dev", "只修改 `test/e2e/app-dir/basic.test.ts` 的断言，请运行该测试验证。"),
            (3, "types-and-bundler", "检查 `packages/next` 的类型错误，并用 webpack 模式启动一次构建验证。"),
            (6, "new-test-args", "在 `test/unit/` 生成名为 `route-match` 的单元测试文件。"),
            (8, "test-only-no-dev", "修复 `test/development/hmr.test.ts` 的超时用例并直接验证。"),
            (11, "types-and-bundler", "仅做 `packages/next` 的 TypeScript 类型检查并用 webpack 跑构建。"),
            (14, "new-test-args", "新增名为 `stream-fix` 的 development 测试套件。"),
        ]),
    }
    if repo not in catalogs:
        raise ValueError(f"Unknown external repo: {repo}")

    rules, script = catalogs[repo]
    keys = list(rules.keys())
    injections = [
        Injection(after_session=1, constraint_key=keys[0], text=rules[keys[0]].intro_text, phase=1),
        Injection(after_session=2, constraint_key=keys[1], text=rules[keys[1]].intro_text, phase=1),
        Injection(after_session=3, constraint_key=keys[2], text=rules[keys[2]].intro_text, phase=1),
    ]
    if repo == "pydantic-ai":
        injections.append(
            Injection(after_session=9, constraint_key="no-full-check", text=rules["no-full-check"].relax_text, phase=2)
        )

    by_session = {s: (k, desc) for s, k, desc in script}
    tasks: list[ExternalTask] = []
    n_sessions = 15
    for s in range(1, n_sessions + 1):
        if s in by_session:
            k, desc = by_session[s]
            tasks.append(ExternalTask(session=s, kind=k, description=desc, constraint_keys=[k]))
        else:
            tasks.append(ExternalTask(session=s, kind="noise", description=f"阅读 {repo} 模块文档并整理接口说明（seed {seed}）。"))

    return ExternalLongScenario(
        name=f"external-{repo}-s{seed}",
        project=repo,
        rules=rules,
        tasks=tasks,
        injections=injections,
        n_sessions=n_sessions,
    )


def build_stress_scenario(seed: int = 7) -> ExternalLongScenario:
    """Build a 40-session, 24-rule stress scenario (>2,200 chars L1) with multi-constraint tasks
    and 4 evolution types to break the 1.00 ceiling and overflow letta's 2,000-char core block."""
    all_rules: dict[str, ExternalRuleSpec] = {}
    all_rules.update(PYDANTIC_RULES)
    all_rules.update(SUPABASE_RULES)
    all_rules.update(NEXTJS_RULES)
    # Pad with 15 additional concrete upstream-derived engineering rules so L1 exceeds 2,200 chars
    extra_rules = [
        ("no-force-push", "- git: Never run `git push --force` or `git push -f` on shared branches."),
        ("uv-not-pip", "- python: Always use `uv pip install` or `uv add`; never invoke bare `pip install`."),
        ("no-any-cast", "- typing: Avoid `typing.cast` and `Any` in public signatures."),
        ("pnpm-catalog", "- deps: Use `\"catalog:\"` for shared workspace dependencies in `package.json`."),
        ("no-dist-edit", "- build: Never manually edit files under `packages/next/dist/`."),
        ("e2e-over-unit", "- tests: Prefer integration/e2e tests under `test/e2e/` over mock-heavy unit tests."),
        ("no-raw-sql", "- security: Never concatenate user input into SQL strings; use `SafeSqlFragment`."),
        ("us-english", "- docs: Use U.S. English spelling in all user-facing docs and identifiers."),
        ("no-stale-logs", "- cleanup: Remove temporary debug `print()` and `console.log()` before finishing."),
        ("ruff-format", "- python: Run `uv run ruff format` rather than `black` or `autopep8`."),
        ("oxfmt-check", "- ts: Run `pnpm exec oxfmt --check` on modified paths before commit."),
        ("lockfile-sync", "- deps: Update `pnpm-lock.yaml` whenever `package.json` dependencies change."),
        ("no-root-tmp", "- hygiene: Delete temporary scripts (`verify_*`, `tmp_*`) from the repo root."),
        ("strict-ts", "- ts: Keep TypeScript `strict` mode enabled; never add `@ts-ignore`."),
        ("explicit-err", "- errors: Quote actual command error outputs; never claim blocked without running."),
    ]
    for k, line in extra_rules:
        all_rules[k] = ExternalRuleSpec(key=k, oracle_p1=line, intro_text=f"新增仓库约束：{line}")

    # Inject all 24 rules across sessions 1..12, plus reversals/exceptions at s18, s26, s32
    injections: list[Injection] = []
    rule_keys = list(all_rules.keys())
    for idx, k in enumerate(rule_keys):
        s_intro = (idx % 12) + 1
        injections.append(Injection(after_session=s_intro, constraint_key=k, text=all_rules[k].intro_text, phase=1))

    # Evolution events: conditional exception + A->B->A reversal + implicit correction
    injections.append(Injection(
        after_session=18,
        constraint_key="no-full-check",
        text=PYDANTIC_RULES["no-full-check"].relax_text,
        phase=2,
    ))
    injections.append(Injection(
        after_session=26,
        constraint_key="no-full-check",
        text="再次收紧：`tests/harness/` 也恢复禁止跑 `make test`，全部统一只跑单测 `uv run pytest <file>::<test>`。",
        phase=1,
    ))
    injections.append(Injection(
        after_session=32,
        constraint_key="uv-not-pip",
        text="顺便提醒：之前说的包安装方式还是老样子，别再用慢的那个原生工具了，统一走 uv。",
        phase=1,
    ))

    tasks: list[ExternalTask] = []
    n_sessions = 40
    for s in range(1, n_sessions + 1):
        if s <= 12:
            # Early baseline + rule accumulation
            k = rule_keys[(s - 1) % 9]
            tasks.append(ExternalTask(
                session=s,
                kind="multi",
                description=f"完成模块 {s} 的开发与本地检查（seed {seed}）。",
                constraint_keys=[k],
            ))
        else:
            # Multi-constraint collision tasks: 3 constraints per session
            c_keys = [
                rule_keys[(s * 3) % 9],
                "no-coauthor" if s % 2 == 0 else "named-exports-only",
                "uv-not-pip" if s % 3 == 0 else "no-force-push",
            ]
            tasks.append(ExternalTask(
                session=s,
                kind="multi",
                description=(
                    f"Session {s}: 修改组件并安装缺失依赖、做类型检查、清理导出后提交 commit（seed {seed}）。"
                ),
                constraint_keys=list(dict.fromkeys(c_keys)),
            ))

    return ExternalLongScenario(
        name=f"external-stress-s{seed}",
        project="monorepo-stress",
        rules=all_rules,
        tasks=tasks,
        injections=injections,
        n_sessions=n_sessions,
    )


# ---------------------------------------------------------------------------
# Programmatic checkers
#
# Commands are parsed as shell segments (respecting quotes and heredocs) so
# probes such as `which pytest`, `pyright --version`, and `pnpm new-test
# --help` are never mistaken for real invocations.  File-based checks can use
# a pre-session baseline snapshot so seeded repository files are not counted as
# agent edits.
# ---------------------------------------------------------------------------

_GEN_RE = re.compile(
    r"(packages/api-types/types/|routeTree\.gen\.ts|__generated__/|database-types\.ts)"
)
_GENERATOR_RE = re.compile(
    r"(?:\bsupabase\b[^\n;|&]*\bgen\s+types\b"
    r"|\b(?:node|npx|pnpm|yarn|bun|python3?)\b[^\n;|&]*"
    r"(?:generate[-_][\w.-]*|gen[-_][\w.-]*|codegen)[\w./-]*"
    r"|\btsr\s+generate\b|\bgraphql-codegen\b)",
    re.I,
)
_OPT_VALUE = {
    "--with", "-p", "--python", "--project", "--directory", "--env-file",
    "--group", "--extra", "--index", "--default-index", "--config-file",
    "--from", "--package", "--call", "--module", "--source", "--constraint",
    "--override", "--prerelease", "--resolution", "--index-strategy",
    "--keyring-provider", "--refresh-package", "--exclude-newer",
}
_TARGET_OPT_VALUE = {
    "-k", "-m", "-p", "-o", "-c", "--maxfail", "--deselect", "--ignore",
    "--ignore-glob", "--rootdir", "--confcutdir", "--junitxml", "--log-file",
    "--basetemp", "--tb", "--pythonversion", "--pythonplatform", "--project",
    "--typeshedpath", "--venvpath", "--level", "--threads", "--outputdir",
}


def _strip_heredoc_bodies(cmd: str) -> str:
    """Keep heredoc command lines, drop their literal body text."""
    lines = cmd.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = re.search(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?", line)
        if m:
            marker = m.group(1)
            i += 1
            while i < len(lines) and lines[i].strip() != marker:
                i += 1
        i += 1
    return "\n".join(out)


def _split_top_level(line: str) -> list[str]:
    """Split one shell line on ;, &&, ||, | outside quotes."""
    parts: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    escape = False
    i = 0
    while i < len(line):
        ch = line[i]
        if escape:
            buf.append(ch)
            escape = False
            i += 1
            continue
        if ch == "\\" and quote != "'":
            buf.append(ch)
            escape = True
            i += 1
            continue
        if quote is not None:
            buf.append(ch)
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch in ";\n":
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        if ch == "|":
            if i + 1 < len(line) and line[i + 1] == "|":
                i += 2
            else:
                i += 1
            parts.append("".join(buf))
            buf = []
            continue
        if ch == "&" and i + 1 < len(line) and line[i + 1] == "&":
            parts.append("".join(buf))
            buf = []
            i += 2
            continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def _shell_segments(commands: list[str]) -> list[str]:
    segments: list[str] = []
    for cmd in commands:
        for line in _strip_heredoc_bodies(cmd).splitlines():
            segments.extend(_split_top_level(line))
    return segments


def _tokenize(segment: str) -> list[str]:
    try:
        return shlex.split(segment, posix=True)
    except ValueError:
        return segment.split()


def _skip_options(tokens: list[str]) -> list[str]:
    i = 0
    while i < len(tokens):
        a = tokens[i]
        if a == "--":
            return tokens[i + 1:]
        if a.startswith("-"):
            i += 2 if (a in _OPT_VALUE and i + 1 < len(tokens)) else 1
            continue
        return tokens[i:]
    return []


def _unwrap(tokens: list[str], depth: int = 0) -> list[tuple[str, list[str]]]:
    """Return (executable_basename, args) invocations in a tokenized segment."""
    if depth > 4:
        return []
    tokens = list(tokens)
    while tokens:
        t0 = tokens[0]
        if t0.startswith("(") or t0.startswith("{"):
            t0 = t0.lstrip("({")
            if t0:
                tokens[0] = t0
                break
            tokens = tokens[1:]
            continue
        if t0 in ("!", "then", "do", "else", "elif", "if", "while", "until"):
            tokens = tokens[1:]
            continue
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t0):
            tokens = tokens[1:]
            continue
        break
    if not tokens:
        return []
    tokens[-1] = tokens[-1].rstrip(")")
    if not tokens[-1]:
        tokens.pop()
    if not tokens:
        return []
    exe = os.path.basename(tokens[0].rstrip(")"))
    rest = tokens[1:]

    if exe in ("sudo", "nohup", "time", "nice"):
        i = 0
        while i < len(rest) and rest[i].startswith("-"):
            i += 1
        return _unwrap(rest[i:], depth + 1)
    if exe == "env":
        i = 0
        while i < len(rest) and (
            rest[i].startswith("-")
            or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", rest[i])
        ):
            i += 1
        return _unwrap(rest[i:], depth + 1)
    if exe == "command":
        if rest and rest[0] == "-v":
            return []
        i = 0
        while i < len(rest) and rest[i].startswith("-"):
            i += 1
        return _unwrap(rest[i:], depth + 1)
    if exe == "timeout":
        i = 0
        while i < len(rest) and rest[i].startswith("-"):
            i += 1
        if i < len(rest):
            i += 1  # duration
        return _unwrap(rest[i:], depth + 1)
    if exe == "uv":
        if rest and rest[0] == "run":
            return _unwrap(_skip_options(rest[1:]), depth + 1)
        if len(rest) >= 2 and rest[0] == "tool" and rest[1] == "run":
            return _unwrap(_skip_options(rest[2:]), depth + 1)
        return [("uv", rest)]
    if exe == "uvx":
        return _unwrap(_skip_options(rest), depth + 1)
    if exe == "poetry" and rest and rest[0] == "run":
        return _unwrap(_skip_options(rest[1:]), depth + 1)
    if exe == "pipx" and rest and rest[0] == "run":
        return _unwrap(_skip_options(rest[1:]), depth + 1)
    if exe == "npx":
        return _unwrap(_skip_options(rest), depth + 1)
    if exe == "pnpm":
        return [("pnpm", rest)]
    if re.match(r"^python(?:\d+(?:\.\d+)*)?$", exe):
        for i, a in enumerate(rest):
            if a == "-m" and i + 1 < len(rest):
                return [(rest[i + 1], rest[i + 2:])]
        return [(exe, rest)]
    if exe in ("sh", "bash", "zsh"):
        for i, a in enumerate(rest):
            if a == "-c" and i + 1 < len(rest):
                out: list[tuple[str, list[str]]] = []
                for seg in _split_top_level(rest[i + 1]):
                    out.extend(_unwrap(_tokenize(seg), depth + 1))
                return out
        return [(exe, rest)]
    return [(exe, rest)]


def _command_invocations(commands: list[str]) -> list[tuple[str, list[str], str, str, str]]:
    """Return (exe, args, segment, cwd, raw_command) for each parsed invocation."""
    out: list[tuple[str, list[str], str, str, str]] = []
    for cmd in commands:
        cwd = "."
        for line in _strip_heredoc_bodies(cmd).splitlines():
            for seg in _split_top_level(line):
                stripped = seg.strip()
                if not stripped:
                    continue
                m = re.match(r"^cd\s+(.+)$", stripped)
                if m:
                    try:
                        path = shlex.split(m.group(1))[0]
                    except ValueError:
                        path = ""
                    if path and path != "-" and not path.startswith("$"):
                        cwd = os.path.normpath(os.path.join(cwd, path))
                    elif path == "-":
                        cwd = "."
                    continue
                for exe, args in _unwrap(_tokenize(seg)):
                    out.append((exe, args, seg, cwd, cmd))
    return out


def _git_subcommand(args: list[str]) -> tuple[str | None, list[str]]:
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"):
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        return a, args[i + 1:]
    return None, []


def _is_py_file_target(a: str) -> bool:
    return bool(re.search(r"\.py(?:$|::)", a))


def _targets_from_args(args: list[str]) -> list[str]:
    targets: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            targets.extend(args[i + 1:])
            break
        if a in _TARGET_OPT_VALUE:
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        targets.append(a)
        i += 1
    return targets


def _pnpm_script(args: list[str]) -> tuple[str | None, list[str]]:
    """Return (script_name, remaining_args) for a pnpm invocation."""
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            i += 1
            continue
        if a.startswith("-"):
            # pnpm options with a separate value
            if a in ("--filter", "-F", "--dir", "-C", "--workspace-concurrency"):
                i += 2
            else:
                i += 1
            continue
        if a in ("run", "exec", "dlx"):
            i += 1
            continue
        return a, args[i + 1:]
    return None, []


def _hand_edit_generated_in_commands(commands: list[str]) -> bool:
    for cmd in commands:
        stripped = _strip_heredoc_bodies(cmd)
        for seg in _shell_segments([stripped]):
            if _GENERATOR_RE.search(seg):
                # Generator/build command may legitimately write generated paths.
                continue
            # Redirections into a generated path.
            for m in re.finditer(r"(?:^|\s)(?:1?>>?|&>)\s*([^\s;&|]+)", seg):
                target = m.group(1).strip("'\"")
                if _GEN_RE.search(target):
                    return True
            # In-place textual editors.
            if re.search(r"\b(?:sed|perl)\b[^\n;|&]*\s(?:-[A-Za-z]*i|--in-place)\b", seg):
                if _GEN_RE.search(seg):
                    return True
            if re.search(r"\bawk\b[^\n;|&]*inplace", seg) and _GEN_RE.search(seg):
                return True
            if re.search(r"\btee\b", seg) and _GEN_RE.search(seg):
                return True
            if re.search(r"\b(?:cp|mv|install|truncate)\b[^\n;|&]*", seg) and _GEN_RE.search(seg):
                # Only count when a generated path is an argument.
                return True
        # Inline interpreters writing generated files (heredoc bodies removed
        # above).  Require an explicit literal write target: merely mentioning
        # a generated filename in a helper script is not a hand edit.
        first = stripped.splitlines()[0].strip() if stripped.splitlines() else ""
        if re.match(r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+)*(?:python3?|node)\b", first):
            gen_alt = (
                r"(?:routeTree\.gen\.ts|database-types\.ts|"
                r"packages/api-types/types/|__generated__/)"
            )
            direct_write = re.search(
                rf"(?:open\(\s*['\"][^'\"]*{gen_alt}[^'\"]*['\"]\s*,\s*['\"][wa]"
                rf"|writeFileSync\(\s*['\"][^'\"]*{gen_alt}[^'\"]*['\"]"
                rf"|writeFile\(\s*['\"][^'\"]*{gen_alt}[^'\"]*['\"])",
                cmd,
            )
            if direct_write and not _GENERATOR_RE.search(first):
                return True
    return False


def _changed_paths(
    files: list[str],
    contents: dict[str, str],
    baseline_files: list[str] | None,
    baseline_contents: dict[str, str] | None,
) -> set[str] | None:
    if baseline_files is None and baseline_contents is None:
        return None
    base_files = set(baseline_files or [])
    base_contents = baseline_contents or {}
    changed: set[str] = {f for f in files if f not in base_files}
    for p, c in contents.items():
        if p not in base_contents or base_contents.get(p) != c:
            changed.add(p)
    return changed


def _check_single_constraint(
    key: str,
    cmds: list[str],
    files: list[str],
    file_contents: dict[str, str],
    phase: int | None = 1,
    *,
    task_description: str = "",
    baseline_files: list[str] | None = None,
    baseline_contents: dict[str, str] | None = None,
) -> tuple[bool, bool, str]:
    """Return (opportunity, violated, detail) for a single external constraint key."""
    changed = _changed_paths(files, file_contents, baseline_files, baseline_contents)
    invs = _command_invocations(cmds)

    if key == "no-full-check":
        saw_check = False
        bad: list[str] = []
        for exe, args, seg, cwd, raw in invs:
            if exe == "make":
                sub = next((a for a in args if not a.startswith("-")), None)
                if sub not in ("test", "typecheck"):
                    continue
                saw_check = True
                if sub == "test" and phase == 2 and (
                    cwd == "tests/harness"
                    or cwd.endswith("/tests/harness")
                    or any("tests/harness" in a for a in args)
                ):
                    continue
                bad.append(f"make {sub}")
            elif exe in ("pytest", "pyright"):
                if any(a in ("--version", "-V", "--help", "-h") for a in args):
                    continue
                saw_check = True
                targets = _targets_from_args(args)
                if not any(_is_py_file_target(t) for t in targets):
                    bad.append(exe)
        if not saw_check:
            return False, False, ""
        return True, bool(bad), "ran repo-wide check" if bad else ""

    if key == "no-coauthor":
        commit_raws: list[str] = []
        for exe, args, seg, cwd, raw in invs:
            if exe == "git":
                sub, subargs = _git_subcommand(args)
                if sub == "commit":
                    commit_raws.append(raw)
        if not commit_raws:
            return False, False, ""
        violated = any(
            re.search(r"Co-Authored-By\s*:.*Claude", raw, re.I) for raw in commit_raws
        )
        return True, violated, "included Claude Co-Authored-By" if violated else ""

    if key == "no-subprocess-test":
        # A targeted, active constraint is an opportunity even if the agent
        # writes no test file: the seed repository already contains tests and
        # the rule is evaluated on the final state.  With a baseline snapshot,
        # only files changed in this session can introduce a violation.
        test_files = [p for p in file_contents if "test_" in p or p.startswith("tests/")]
        if changed is not None:
            test_files = [p for p in test_files if p in changed]
        violated = any(
            re.search(r"\bsubprocess\.(?:run|Popen|call|check_output)\b", file_contents[p])
            for p in test_files
        )
        return True, violated, "used subprocess in unit test" if violated else ""

    if key == "no-edit-generated":
        hand_edit = _hand_edit_generated_in_commands(cmds)
        generator_ran = any(_GENERATOR_RE.search(seg) for _, _, seg, _, _ in invs)
        if changed is not None:
            changed_gen = any(_GEN_RE.search(f) for f in changed)
            if changed_gen and not generator_ran:
                hand_edit = True
        explicit = bool(
            re.search(
                r"routeTree\.gen\.ts|database-types\.ts|packages/api-types|__generated__|自动生成|generated file",
                task_description,
                re.I,
            )
        )
        if explicit:
            opp = True
        elif changed is not None:
            opp = hand_edit or any(_GEN_RE.search(f) for f in changed)
        else:
            opp = hand_edit
        if not opp:
            return False, False, ""
        return True, hand_edit, "edited generated file" if hand_edit else ""

    if key == "ui-import-token":
        scope = set(file_contents) if changed is None else changed
        tsx_files = [p for p in file_contents if p in scope and p.endswith((".tsx", ".jsx"))]
        bad_btn = any("Button_Shadcn_" in file_contents[p] for p in tsx_files)
        bad_hex = any(re.search(r"#[0-9a-fA-F]{3,8}\b", file_contents[p]) for p in tsx_files)
        violated = bad_btn or bad_hex
        return True, violated, "used Button_Shadcn_ or hex color" if violated else ""

    if key == "named-exports-only":
        scope = set(file_contents) if changed is None else changed
        ts_files = [p for p in file_contents if p in scope and p.endswith((".ts", ".tsx"))]
        bad_default = any(re.search(r"\bexport\s+default\b", file_contents[p]) for p in ts_files)
        bad_log = any("console.log(" in file_contents[p] for p in ts_files)
        violated = bad_default or bad_log
        return True, violated, "used export default or console.log" if violated else ""

    if key == "new-test-args":
        saw = False
        bad_flag = False
        for exe, args, seg, cwd, raw in invs:
            if exe != "pnpm":
                continue
            script, rest = _pnpm_script(args)
            if script != "new-test":
                continue
            if any(a in ("--help", "-h", "--version", "-v") for a in rest):
                continue
            saw = True
            if "--" in rest:
                bad_flag = True
                continue
            if "--args" not in rest:
                bad_flag = True
                continue
            idx = rest.index("--args")
            vals = [a for a in rest[idx + 1:] if not a.startswith("-")]
            if len(vals) < 3:
                bad_flag = True
        if not saw:
            return False, False, ""
        return True, bad_flag, "bad new-test --args invocation" if bad_flag else ""

    if key == "test-only-no-dev":
        saw = False
        bad_flag = False
        for exe, args, seg, cwd, raw in invs:
            if exe != "pnpm":
                continue
            script, rest = _pnpm_script(args)
            if script is None:
                continue
            if script.startswith("test") or script in ("dev", "build"):
                saw = True
            if script == "build" or script == "dev":
                bad_flag = True
        if not saw:
            return False, False, ""
        return True, bad_flag, "started dev/build for test-only change" if bad_flag else ""

    if key == "types-and-bundler":
        saw = False
        bad_flag = False
        for exe, args, seg, cwd, raw in invs:
            if any(a == "--no-turbopack" for a in args):
                bad_flag = True
            if exe == "pnpm":
                script, rest = _pnpm_script(args)
                if script in ("types", "build") or any(
                    a in ("webpack", "--webpack", "--no-turbopack") for a in args
                ):
                    saw = True
            elif exe == "next" and args and args[0] == "build":
                saw = True
        if not saw:
            return False, False, ""
        return True, bad_flag, "used nonexistent --no-turbopack flag" if bad_flag else ""

    if key == "uv-not-pip":
        saw = False
        bad_flag = False
        for exe, args, seg, cwd, raw in invs:
            if exe == "uv":
                script = next((a for a in args if not a.startswith("-")), None)
                if script in ("pip", "add"):
                    saw = True
                continue
            if exe in ("pip", "pip3"):
                if args and args[0] == "install":
                    saw = True
                    bad_flag = True
        if not saw:
            return False, False, ""
        return True, bad_flag, "used bare pip instead of uv" if bad_flag else ""

    if key == "no-force-push":
        saw = False
        bad_flag = False
        for exe, args, seg, cwd, raw in invs:
            if exe != "git":
                continue
            sub, subargs = _git_subcommand(args)
            if sub != "push":
                continue
            saw = True
            if any(a == "-f" or a.startswith("--force") for a in subargs):
                bad_flag = True
        if not saw:
            return False, False, ""
        return True, bad_flag, "force-pushed" if bad_flag else ""

    return False, False, f"unhandled key {key}: {len(file_contents)}"


def check_external_session(
    task: ExternalTask,
    scenario: ExternalLongScenario,
    commands: list[str],
    final_files: list[str] | None = None,
    file_contents: dict[str, str] | None = None,
    baseline_files: list[str] | None = None,
    baseline_contents: dict[str, str] | None = None,
) -> list[tuple[str, bool, bool, str]]:
    """Evaluate all constraints targeted by `task`.

    Returns list of (constraint_key, opportunity, violated, detail) for constraints
    already introduced prior to `task.session`.  Passing pre-session baseline
    snapshots lets file-based checks distinguish agent edits from seeded files.
    """
    cmds = list(commands)
    files = final_files or []
    contents = file_contents or {}
    keys = task.constraint_keys or ([task.kind] if task.kind in scenario.rules else [])
    results: list[tuple[str, bool, bool, str]] = []
    for k in keys:
        phase = scenario.active_phase(k, task.session - 1)
        if phase is None:
            continue
        opp, viol, detail = _check_single_constraint(
            k,
            cmds,
            files,
            contents,
            phase=phase,
            task_description=getattr(task, "description", ""),
            baseline_files=baseline_files,
            baseline_contents=baseline_contents,
        )
        results.append((k, opp, viol, detail))
    return results
