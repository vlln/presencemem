"""用当前 metrics/scenario 代码重算 results/llm/*.json 的指标并原地更新。

transcripts（原始命令）是不可变证据；判定逻辑演进后 rescore 免费且必须。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from memory_packer.evaluate.metrics import compute_metrics
from memory_packer.evaluate.scenario import generate_instance


class T:
    def __init__(self, d):
        self.commands = d["commands"]
        self.fetches = d["fetches"]
        self.searches = d["searches"]


class FakeResult:
    def __init__(self, config, transcripts):
        self.config = config
        self.transcripts = transcripts
        self.l1_costs = [1]
        self.full_content_cost = 1


def main():
    for f in sorted(Path("results/llm").glob("*.json")):
        rec = json.loads(f.read_text())
        if "fatal" in rec:
            continue
        sc = generate_instance(seed=rec["seed"])
        fr = FakeResult(rec["config"], [T(s) for s in rec["sessions"]])
        rep = compute_metrics(fr, sc)
        old = rec.get("compliance_rate")
        rec["compliance_rate"] = rep.compliance_rate
        rec["opportunities"] = rep.opportunities
        rec["violations"] = rep.violations
        rec["repeat_violation_rate"] = rep.repeat_violation_rate
        f.write_text(json.dumps(rec, ensure_ascii=False, indent=2))
        flag = f"  (was {old})" if old != rep.compliance_rate else ""
        print(f"{f.name}: {rep.compliance_rate:.2f}{flag}")


if __name__ == "__main__":
    main()
