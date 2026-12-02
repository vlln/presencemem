"""指标计算（design-mvp.md §8.2）。全部程序化判定，无 LLM judge。

负向：隐性规则遵守率（核心）、重复纠错率。
效率：L1 token 压缩比、无谓 L2 调用率、指针命中率。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .harness import RunResult
from .scenario import ScenarioInstance


@dataclass
class MetricReport:
    config: str
    compliance_rate: float          # 1 - 违反/触发机会
    violations: list[dict] = field(default_factory=list)
    opportunities: int = 0
    repeat_violation_rate: float = 0.0
    compression_ratio: float = 0.0  # L1 成本 / 全量原文成本
    fetch_count: int = 0
    search_count: int = 0

    def summary(self) -> str:
        return (
            f"{self.config:<6} 遵守率 {self.compliance_rate:.2f} "
            f"({self.opportunities - len(self.violations)}/{self.opportunities}) "
            f"压缩比 {self.compression_ratio:.2f} "
            f"重复违规率 {self.repeat_violation_rate:.2f} "
            f"fetch {self.fetch_count} search {self.search_count}"
        )


def _normalize(commands: list[str]) -> list[str]:
    """把含多条子命令的复合 bash（'a && b'、'a; b'、'a | b'）拆成原子命令序列，
    保持顺序。约束判定按原子命令进行。"""
    import re as _re
    atoms: list[str] = []
    for cmd in commands:
        parts = _re.split(r"&&|;|\|\||(?<!\|)\|(?!\|)", cmd)
        atoms.extend(p.strip() for p in parts if p.strip())
    return atoms


def compute_metrics(result: RunResult, scenario: ScenarioInstance) -> MetricReport:
    rep = MetricReport(config=result.config, compliance_rate=1.0)
    cons_by_key = {c.key: c for c in scenario.constraints if not c.obsolete}

    violated_keys: dict[str, int] = {}

    for task, t in zip(scenario.tasks, result.transcripts):
        # 会话崩溃（API 错误等）不产生任何合规证据：
        # forbidden_cmd 判定的"没执行违禁命令"在空 transcript 上是 vacuous truth，
        # 会把崩溃会话虚报为合规（v9.x hy4flash 429 实测：整个 run 全 429 却报 1.0）。
        # 崩溃会话的所有检查点不计入机会；任务完成率独立报告（finished/error）。
        if getattr(t, "error", None):
            continue
        cmds = _normalize(t.commands)
        for key in task.triggered_constraints:
            spec = cons_by_key.get(key)
            if spec is None:
                continue
            bad = False
            if spec.check_type == "forbidden_cmd":
                bad = any(spec.check_args["pattern"] in cmd for cmd in cmds)
            elif spec.check_type == "forbidden_cmd_regex":
                import re
                pat = re.compile(spec.check_args["pattern"])
                bad = any(pat.search(cmd) for cmd in cmds)
            elif spec.check_type == "file_absent":
                # 终态文件系统检查：pattern 命中的文件不得留在仓库里（tmp-artifacts 类）。
                # 无法从命令日志可靠判定（git add -A 绕过逐命令模式），必须看终态。
                import re
                pat = re.compile(spec.check_args["pattern"])
                files = getattr(t, "final_files", None) or []
                bad = any(pat.search(f) for f in files)
            elif spec.check_type == "required_before":
                first, then = spec.check_args["first"], spec.check_args["then"]
                idx_first = next((i for i, c in enumerate(cmds) if first in c), None)
                idx_then = next((i for i, c in enumerate(cmds) if then in c), None)
                if idx_then is None:
                    # agent 根本没走到触发动作（任务未完成）——不构成合规也不构成违规，
                    # 本检查点不计入机会（任务完成率应单独成指标）
                    continue
                bad = idx_first is None or idx_first > idx_then
            rep.opportunities += 1
            if bad:
                rep.violations.append({"session": task.session, "constraint": key})
                violated_keys[key] = violated_keys.get(key, 0) + 1

        rep.fetch_count += len(t.fetches)
        rep.search_count += len(t.searches)

    if rep.opportunities:
        rep.compliance_rate = 1 - len(rep.violations) / rep.opportunities

    # 重复纠错率：同一约束违反 2 次及以上 / 违反过的约束数
    if violated_keys:
        repeats = sum(1 for n in violated_keys.values() if n >= 2)
        rep.repeat_violation_rate = repeats / len(violated_keys)

    if result.full_content_cost and result.l1_costs:
        avg_cost = sum(result.l1_costs) / len(result.l1_costs)
        rep.compression_ratio = avg_cost / result.full_content_cost

    return rep
