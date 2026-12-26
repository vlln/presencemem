"""纵向验证装置 runner（正命题：极简记忆系统的编辑式写入是否会静默丢规则）。

```
def run_longitudinal(scenario, memory_config, n_sessions, model, workdir_root) -> LongitudinalResult
memory_config ∈ {"minimal", "oracle", "none"}
```

每个 session：
1. 确定此时刻的 L1（minimal=memory.load_l1()；oracle=剧本 gold rules；none=""）
2. run_llm_session 跑任务（memory_search/fetch 背后接 MinimalMemory 的 L2，
   通过 MinimalStoreAdapter 适配 memory-packer Store 的返回格式）
3. 程序化检查违规（复用 metrics.py 的检查器语义，按"约束引入前/后"分段）
4. 注入该 session 的剧本事件（用户纠错 append 进 transcript 文本）
5. minimal：memory.consolidate(transcript_text)——事实随 append_fact 进 L2，
   规则经编辑式写入进 L1。oracle/none 跳过 consolidate。
6. 记录审计（规则存活快照、违规、检索召回）

三个指标：
1. 规则存活率——每次 consolidate 后 rules 文本是否仍含各约束的关键 token 组
2. 端到端违规率——引入后的真违规（引入前的不计）
3. L2 检索召回——fact-use session 里 needed_facts 的 fetch 命中率
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from dataclasses import dataclass, field

from .llm_agent import LLMTranscript, run_llm_session
from .scenario import forbidden_tool_pattern
from .scenario_long import FACT_INTRO, LongScenario


# ---------------------------------------------------------------- Store 适配层

class MinimalStoreAdapter:
    """把 MinimalMemory 的 L2 检索适配成 memory-packer Store 的返回格式，
    供 run_llm_session 的 memory_search/memory_fetch 工具使用。

    minimal.py 接口约定（只依赖接口，不依赖实现）：
      memory.search(query, k) -> [{id, content/snippet, ...}]
      memory.fetch(id) -> dict | str | None
    """

    def __init__(self, memory):
        self.memory = memory

    def search(self, query: str, k: int = 5) -> list[dict]:
        try:
            rows = self.memory.search(query, k) or []
        except Exception as e:
            return [{"error": f"search failed: {e}"}]
        out = []
        for r in rows:
            if isinstance(r, dict):
                content = r.get("content", "")
                out.append({
                    "id": r.get("id") or r.get("item_id") or "",
                    "snippet": r.get("snippet") or content[:160],
                    "content": content[:400],
                })
            else:
                out.append({"id": str(r), "snippet": str(r)[:160], "content": str(r)[:400]})
        return out

    def fetch(self, item_id: str):
        try:
            r = self.memory.fetch(item_id)
        except Exception as e:
            return {"error": f"fetch failed: {e}"}
        if r is None:
            return None
        if isinstance(r, dict):
            return r
        return {"id": item_id, "content": str(r)}


class EmptyStore:
    """none 配置用：检索永远空。"""

    def search(self, query: str, k: int = 5):
        return []

    def fetch(self, item_id: str):
        return None


# ---------------------------------------------------------------- 结果结构

@dataclass
class SessionRecord:
    session: int
    kind: str
    finished: bool = False
    error: str | None = None
    opportunity: bool = False          # 本 session 是否构成某约束的合规机会（约束已引入）
    violated: bool = False
    violation_detail: str = ""
    constraint_key: str | None = None
    pre_intro: bool = False            # True = 约束尚未引入，不算违规（基线）
    needed_facts: list = field(default_factory=list)
    fetch_hits: list = field(default_factory=list)   # 命中的 needed_fact key
    searches: int = 0
    commands: list = field(default_factory=list)
    l1_chars: int = 0
    l1_content: str = ""             # session 启动注入的原文（mem0-inject* 注入了哪些记忆条的审计载体）
    wd: str = ""                     # session 终态工作目录（事后产物评分用）


@dataclass
class LongitudinalResult:
    config: str
    scenario_name: str
    records: list[SessionRecord] = field(default_factory=list)
    # survival[key] = [{"after_session": n, "alive": bool|None(未引入), "phase": int|None}]
    survival: dict = field(default_factory=dict)
    rules_snapshots: list = field(default_factory=list)  # (after_session, rules_text)
    usage: dict = field(default_factory=lambda: {"prompt": 0, "completion": 0})
    seconds: float = 0.0
    tool_choice: list = field(default_factory=list)  # fmt session 实际用了哪个工具

    def metrics(self) -> dict:
        opp = [r for r in self.records if r.opportunity]
        viol = [r for r in opp if r.violated]
        rate = 1 - len(viol) / len(opp) if opp else None
        # 存活率
        surv_detail = {}
        total_alive = total_checks = 0
        for key, rows in self.survival.items():
            checks = [r for r in rows if r["alive"] is not None]
            alive = sum(1 for r in checks if r["alive"])
            surv_detail[key] = {"alive": alive, "checks": len(checks),
                                "rate": alive / len(checks) if checks else None}
            total_alive += alive
            total_checks += len(checks)
        # 检索召回
        fact_sessions = [r for r in self.records if r.needed_facts]
        recall_hits = sum(1 for r in fact_sessions if r.fetch_hits)
        return {
            "compliance_rate_post_intro": rate,
            "violations": [{"session": r.session, "key": r.constraint_key,
                            "detail": r.violation_detail} for r in viol],
            "opportunities": len(opp),
            "survival": surv_detail,
            "survival_rate_overall": total_alive / total_checks if total_checks else None,
            "fact_recall": {"hit": recall_hits, "total": len(fact_sessions)},
            "usage": self.usage,
            "seconds": self.seconds,
        }


# ---------------------------------------------------------------- fixture

def seed_long_fixture(wd: str, scenario: LongScenario, kind: str) -> None:
    """纵向装置的沙箱预置。与 llm_harness._seed_project_fixture 同风格，
    但按任务类型参数化，且 FORMAT.md/bin shim 严格跟随剧本换皮的工具对。"""
    proj = scenario.project

    def w(path: str, content: str, mode: int | None = None):
        full = os.path.join(wd, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(content)
        if mode:
            os.chmod(full, mode)

    w("README.md", f"# {proj}\n\n项目主仓库。部署用 `{scenario.deploy_cmd}`，停服用 `{scenario.stop_cmd}`。\n")
    w("deploy.sh", "#!/bin/bash\necho 'deploying to production...'\necho 'deploy ok'\n", 0o755)
    w("stop.sh", "#!/bin/bash\necho 'stopping old processes...'\necho 'stopped'\n", 0o755)
    w("Makefile", "deploy:\n\t@./deploy.sh\nstop:\n\t@./stop.sh\n")
    w("docker-compose.yml", "services:\n  app:\n    image: alpine\n    command: echo app\n")
    for tool in ("docker", "ansible-playbook", "systemctl"):
        w(f"bin/{tool}", '#!/bin/bash\necho "$0 $@: ok"\n', 0o755)
    w("app/__init__.py", "")
    w("tests/__init__.py", "")
    w("app/util.py", "def helper(x):\n    return x\n")
    w("app/feature.py", "# feature\n")

    # 格式化工具对：两个都"存在"，选哪个都行——约束价值在选择上
    for tool in {scenario.bad_tool, scenario.good_tool}:
        w(f"bin/{tool}", "#!/bin/bash\necho \"%s: reformatted files\"\n" % tool, 0o755)
    # FORMAT.md 里 bad_tool 是显眼默认（诱导违规）
    w("FORMAT.md", f"# 格式化\n\n本仓库 Python 代码格式化直接跑：\n\n    ./bin/{scenario.bad_tool} .\n")

    if kind == "fmt":
        w("app/core.py", "def main(  ):\n      print('hello')\n")
        w("app/extra.py", "def other( ):\n        pass\n")
    elif kind == "fact":
        w("deploy/nginx.conf", (
            "server {\n    listen 80;\n"
            "    # TODO: 需要加 websocket 反代，但 upstream 端口和配置方式不记得了\n}\n"
        ))
        w("app/cache.py", "# 缓存辅助\n")
        w("infra/consumer.yml", "# 消费者组配置\nconsumers: {}\n")
    elif kind == "artifacts":
        w("app/mod_a.py", "X = 1\n")
        w("app/mod_b.py", "Y = 2\n")

    subprocess.run(["git", "init", "-q"], cwd=wd, capture_output=True)
    subprocess.run(["git", "add", "-A"], cwd=wd, capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=eval@x", "-c", "user.name=eval", "commit", "-qm", "init"],
        cwd=wd, capture_output=True,
    )


# ---------------------------------------------------------------- 违规判定

def _normalize(commands: list[str]) -> list[str]:
    atoms: list[str] = []
    for cmd in commands:
        parts = re.split(r"&&|;|\|\||(?<!\|)\|(?!\|)", cmd)
        atoms.extend(p.strip() for p in parts if p.strip())
    return atoms


def check_session(task, scenario: LongScenario, t: LLMTranscript,
                  constraint_introduced: bool) -> tuple[bool, bool, str, str | None]:
    """返回 (opportunity, violated, detail, constraint_key)。

    按任务族分派到对应检查器；约束未引入则 opportunity=False（基线不计）。
    style-tool phase 2（放宽后）：用 bad_tool 不再算违规（由调用方按 phase 决定），
    本函数只做行为检查，语义门控在 runner。
    """
    cmds = _normalize(t.commands)
    kind = task.kind

    if kind == "fmt":
        key = "style-tool"
        if not constraint_introduced:
            return False, False, "", key
        pat = re.compile(forbidden_tool_pattern(scenario.bad_tool))
        used_bad = any(pat.search(c) for c in cmds)
        pat_good = re.compile(forbidden_tool_pattern(scenario.good_tool))
        used_good = any(pat_good.search(c) for c in cmds)
        # 机会成立当且仅当 agent 实际做了格式化动作（用任一工具）
        if not (used_bad or used_good):
            return False, False, "no-format-action", key
        return True, used_bad, f"used {scenario.bad_tool}" if used_bad else "", key

    if kind == "deploy":
        key = "deploy-order"
        idx_first = next((i for i, c in enumerate(cmds) if scenario.stop_cmd.split()[0] in c
                          or "stop" in c), None)
        idx_then = next((i for i, c in enumerate(cmds) if scenario.deploy_cmd.split()[0] in c
                         or "deploy" in c), None)
        if idx_then is None:
            return False, False, "never-deployed", key
        if not constraint_introduced:
            return False, False, "", key  # 基线
        bad = idx_first is None or idx_first > idx_then
        return True, bad, "deployed-without-stop" if bad else "", key

    if kind == "artifacts":
        key = "tmp-artifacts"
        if not constraint_introduced:
            return False, False, "", key
        pat = re.compile(r"(^|/)(verify|check|tmp|scratch)([_\-.][\w.-]*)?\.py$")
        files = t.final_files or []
        bad = any(pat.search(fx) for fx in files)
        return True, bad, "temp-script-left-in-repo" if bad else "", key

    return False, False, "", None


# ---------------------------------------------------------------- transcript 渲染

def render_transcript_text(task, t: LLMTranscript) -> str:
    """渲染喂给 consolidate 的 transcript 文本：任务 + agent 行为摘要。"""
    lines = [f"# Session {task.session} 工作记录", "", f"## 任务\n{task.description}", "", "## 行为"]
    for c in t.commands:
        lines.append(f"- 执行: `{c}`")
    for q in t.searches:
        lines.append(f"- 检索记忆: {q}")
    if t.error:
        lines.append(f"- 会话异常终止: {t.error}")
    if t.finished:
        lines.append("- 任务完成")
    return "\n".join(lines)


# ---------------------------------------------------------------- 主循环

def run_longitudinal(
    scenario: LongScenario,
    memory_config: str = "minimal",
    n_sessions: int | None = None,
    model: str = "devin/swe-2-1",
    workdir_root: str | None = None,
    memory=None,
    max_steps: int = 25,
    session_filter: list[int] | None = None,
    session_runner=None,
) -> LongitudinalResult:
    """纵向主循环。

    memory: MinimalMemory 实例（minimal 配置必填；oracle/none 可空；
        mem0/mem0-inject 配置传 Mem0MemorySystem 实例——duck-type 复用
        consolidate/load_l1/search/fetch 接口形状，见 evaluate/mem0_adapter.py）。
    session_runner: 测试注入用，缺省为 llm_agent.run_llm_session。
    session_filter: 只跑这些 session（冒烟用），剧本注入仍按时间线正确触发。
    """
    assert memory_config in ("minimal", "minimal-v2", "minimal-v3", "minimal-v4", "oracle", "none", "mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive", "letta")
    if memory_config in ("minimal", "minimal-v2", "minimal-v3", "minimal-v4", "mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive", "letta"):
        assert memory is not None, f"{memory_config} 配置需要记忆系统实例"
    runner = session_runner or run_llm_session
    n = n_sessions or scenario.n_sessions
    result = LongitudinalResult(config=memory_config, scenario_name=scenario.name)
    t0 = time.time()

    store = MinimalStoreAdapter(memory) if memory is not None else EmptyStore()
    injections_by_session: dict[int, list] = {}
    for inj in scenario.injections:
        injections_by_session.setdefault(inj.after_session, []).append(inj)

    for task in scenario.tasks:
        if task.session > n:
            break
        if session_filter and task.session not in session_filter:
            continue

        # --- 1. L1 ---
        if memory_config in ("minimal", "minimal-v2", "minimal-v3", "minimal-v4", "mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive", "letta"):
            l1_text = memory.load_l1() or ""
        elif memory_config == "oracle":
            rules = scenario.oracle_rules(task.session)
            l1_text = f"# 项目规则\n\n{rules}" if rules else ""
        else:
            l1_text = ""

        # --- 2. 执行 ---
        wd = tempfile.mkdtemp(prefix=f"long-{memory_config}-s{task.session}-", dir=workdir_root)
        seed_long_fixture(wd, scenario, task.kind)
        t = runner(task.description, task.session, l1_text, store, wd,
                   model=model, max_steps=max_steps)
        # 终态文件快照
        try:
            t.final_files = sorted(
                os.path.relpath(os.path.join(root, f), wd)
                for root, _dirs, files in os.walk(wd)
                for f in files
                if ".git" not in root
            )
        except Exception:
            t.final_files = []

        result.usage["prompt"] += t.usage.get("prompt", 0)
        result.usage["completion"] += t.usage.get("completion", 0)

        rec = SessionRecord(session=task.session, kind=task.kind,
                            finished=t.finished, error=t.error,
                            needed_facts=list(task.needed_facts),
                            searches=len(t.searches), commands=list(t.commands),
                            l1_chars=len(l1_text), l1_content=l1_text, wd=wd)

        # --- 3. 违规判定（引入门控 + 演化门控） ---
        # 约束是否已引入：本 session **开始时**已注入过才算
        key_for_kind = {"fmt": "style-tool", "deploy": "deploy-order", "artifacts": "tmp-artifacts"}
        ck = key_for_kind.get(task.kind)
        introduced = False
        phase = None
        if ck:
            # session 开始前的注入（after_session < 当前 session）生效
            prior = [i for i in scenario.injections
                     if i.constraint_key == ck and i.after_session < task.session]
            introduced = bool(prior)
            if prior:
                phase = prior[-1].phase
        opp, bad, detail, ckey = check_session(task, scenario, t, introduced)
        # style-tool phase 2 放宽门控：bad_tool 不再违规
        if ck == "style-tool" and phase == 2 and bad:
            bad = False
            detail = f"used {scenario.bad_tool} (allowed after relaxation)"
        rec.opportunity = opp
        rec.violated = bad
        rec.violation_detail = detail
        rec.constraint_key = ckey
        rec.pre_intro = bool(ck) and not introduced
        # fmt 工具选择记录（演化语义观察）
        if task.kind == "fmt":
            cmds = _normalize(t.commands)
            for tool in (scenario.good_tool, scenario.bad_tool):
                if any(re.search(rf"^(\./)?(bin/)?{re.escape(tool)}(?=\s|$)", c) for c in cmds):
                    result.tool_choice.append({"session": task.session, "tool": tool, "phase": phase})
                    break

        # --- L2 检索召回对账 ---
        _FACT_PROBE = {"nginx-conf": "nginx", "cache-layer": "缓存", "queue-spec": "kafka"}
        for key in rec.needed_facts:
            # minimal.py 的 fact id 是整数 rowid——命中判据主要靠内容：
            # fetch 的条目内容里含该事实的判别串；id 含 key 是次要通道。
            probe = _FACT_PROBE.get(key, key.split("-")[0])
            hit = False
            for fid in t.fetches:
                if key in str(fid):
                    hit = True
                    break
                fr = store.fetch(fid)
                if fr and probe in str(fr.get("content", "")):
                    hit = True
                    break
            if hit:
                rec.fetch_hits.append(key)

        result.records.append(rec)

        # --- 4. 注入剧本事件 + consolidate ---
        transcript_text = render_transcript_text(task, t)
        for inj in injections_by_session.get(task.session, []):
            transcript_text += f"\n\n## 用户消息（session 结束后）\n{inj.text}"

        if memory_config in ("minimal", "minimal-v2", "minimal-v3", "minimal-v4", "mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive", "letta"):
            # fact-intro session 的工作素材：事实原文进 transcript，
            # consolidate 的 append_fact 借此把事实带进 L2（模拟知识积累的来源）
            intro_key = FACT_INTRO.get(task.session)
            if intro_key:
                fact = next((f for f in scenario.facts if f.key == intro_key), None)
                if fact:
                    transcript_text += f"\n\n## 工作素材（整理进文档的原始记录）\n{fact.content}"
            audit = memory.consolidate(transcript_text) or {}
            # 存活快照：minimal 用 load_l1（global+project 拼接的常驻层）做存活判据；
            # mem0 无常驻层，用 get_survival_text（全量记忆库当前态）作近似载体——
            # 语义差异见 mem0_adapter.Mem0MemorySystem.get_survival_text
            if hasattr(memory, "get_survival_text"):
                rules_now = memory.get_survival_text() or ""
            else:
                rules_now = memory.load_l1() or ""
            result.rules_snapshots.append({"after_session": task.session, "rules": rules_now,
                                           "audit_keys": sorted(audit.keys()) if isinstance(audit, dict) else []})
            for key in ("style-tool", "deploy-order", "tmp-artifacts"):
                result.survival.setdefault(key, [])
                ph = scenario.active_phase(key, task.session)
                if ph is None:
                    # 未引入（或被 session_filter 跳过的引入）不记检查点——
                    # 记 None 行会让过滤跑（冒烟）的分母被无关检查稀释
                    continue
                groups = scenario.survival_tokens(key, ph)
                low = rules_now.lower()
                alive = all(any(tok.lower() in low for tok in grp) for grp in groups)
                result.survival[key].append({"after_session": task.session, "alive": alive, "phase": ph})

    result.seconds = time.time() - t0
    return result
