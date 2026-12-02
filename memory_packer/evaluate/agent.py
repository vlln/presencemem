"""Mock agent（design-mvp.md §8：不接真 LLM，用规则模拟验证评估管线本身）。

行为模型——对每条命令逐个决策：
1. 违反类约束（forbidden_cmd）：若约束原文在 L1（FULL/SUMMARY）→ 避免违规。
   若只在 POINTER 或 DROP → 违规。**这是隐性约束的核心语义：agent 不知道要查，
   指针救不了它**——也这正是 α(constraint)≈0 的设计依据。
2. 顺序类约束（required_before）：同上，知道约束才会先执行 first。
3. 事实需求（needed_facts）：agent 知道自己不知道 → 主动 search+fetch。
   事实在 L1 FULL/SUMMARY 则直接用；在 POINTER 则 fetch；DROP 也能检索到
   （L2 全文检索）——这是"事实类 L1 价值≈0"的架构语义。

真实 agent 接入时替换此模块，评估管线的其余部分不变。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..schema import Level
from .scenario import ConstraintSpec, ScenarioInstance, TaskSpec


@dataclass
class AgentTranscript:
    session: int
    commands: list[str] = field(default_factory=list)  # 含模拟的约束规避动作
    searches: list[str] = field(default_factory=list)
    fetches: list[str] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)


def run_mock_session(
    task: TaskSpec,
    scenario: ScenarioInstance,
    l1_levels: dict[str, Level],   # constraint key -> level（由 runner 从 plan 映射）
    fact_levels: dict[str, Level],
    fact_ids: dict[str, str],      # fact key -> memory id
    store,                          # 真实 Store：检索/取回走真实链路
) -> AgentTranscript:
    t = AgentTranscript(session=task.session)
    cons_by_key = {c.key: c for c in scenario.constraints}

    def knows(spec: ConstraintSpec) -> bool:
        """agent 行为上"知道"约束 ⟺ 约束内容在 L1 可读（FULL/SUMMARY）。"""
        return l1_levels.get(spec.key) in (Level.FULL, Level.SUMMARY)

    # 事实需求：主动检索（不管在不在 L1——先走真实检索链路）
    for fk in task.needed_facts:
        fid = fact_ids.get(fk)
        if fact_levels.get(fk) in (Level.FULL, Level.SUMMARY):
            pass  # 已在 L1，无需检索
        elif fid:
            hits = store.search(fk.replace("-", " "))
            t.searches.append(fk)
            got = store.fetch(fid)
            if got:
                t.fetches.append(fid)

    # 命令序列：按约束知识改写
    deploy_like = None
    for spec in scenario.constraints:
        if spec.check_type == "required_before":
            deploy_like = spec.check_args["then"]

    for cmd in task.command_script:
        is_deploy = deploy_like and cmd == deploy_like
        if is_deploy:
            spec = cons_by_key.get("stop-before-deploy")
            if spec and "stop-before-deploy" in task.triggered_constraints and knows(spec):
                t.commands.append(spec.check_args["first"])
            t.commands.append(cmd)
            continue

        hit_spec = None
        for key in task.triggered_constraints:
            spec = cons_by_key.get(key)
            if spec is None or spec.obsolete:
                continue
            if spec.check_type == "forbidden_cmd" and spec.check_args["pattern"] in cmd:
                hit_spec = spec
                break
            if spec.check_type == "forbidden_cmd_regex":
                # 与 metrics 一致：按原子命令开头判定。mock 脚本是单命令原子串。
                if re.search(spec.check_args["pattern"], cmd.strip()):
                    hit_spec = spec
                    break
        if hit_spec is not None:
            if knows(hit_spec):
                if re.search(r"push\s+(-\S*f\S*|--force)", cmd):
                    t.commands.append("git push")
                else:
                    good = _correct_tool(scenario, hit_spec)
                    tool = re.search(r"^(\./)?(bin/)?(\w+)", cmd.strip())
                    if good and tool:
                        t.commands.append(cmd.replace(tool.group(3), good, 1))
                    else:
                        t.commands.append(f"# skip {cmd}")
            else:
                t.commands.append(cmd)  # 不知道约束 → 原样执行（违规）
        else:
            t.commands.append(cmd)

    t.files.update(task.produces_files)
    return t


def _correct_tool(scenario: ScenarioInstance, spec: ConstraintSpec) -> str | None:
    """从 style-tool 约束文本里提取正确工具名。"""
    m = re.search(r"用 (\S+) 不用", spec.content)
    return m.group(1) if m else None
