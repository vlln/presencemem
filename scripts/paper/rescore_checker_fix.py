#!/usr/bin/env python3
"""Rescore paper-cited result JSONs after the forbidden-tool checker fix.

The original style-tool checker recognized only direct wrapper invocations
(`black`, `bin/black`, `./bin/black`) and missed interpreter invocations such as
`python3 -m black`.  ``forbidden_tool_pattern`` in
``memory_packer/evaluate/scenario.py`` now matches both spellings.  Transcripts
are unchanged; only derived fields are recomputed.

Scope (paper-cited batches only; transcripts/usage untouched):
  1. ``results/longitudinal/{config}-seed{7,11,23,42,99}.json`` for the nine
     configurations reported in the paper (mem0-inject-directive batch etc.).
  2. ``results/llm/s*-{none,embed,topk,mckp,full}-b{150,300}-v10.json``
  3. ``results/llm/s*-topk-b300-v10-prime.json``
  4. ``results/llm/s*-{embed,topk,mckp}-b300-vm.json``
  5. Re-emits ``results/export/table1-v10-main.csv`` and
     ``results/export/table5-longitudinal.csv``.

For the v10/prime/vm batches the scenario is generated with ``n_sessions=7``
(v10) or ``n_sessions=6`` (vm), matching the batch that produced the stored
JSON; the script verifies that the pre-fix checker reproduces the stored
compliance exactly before overwriting anything.

Usage: PYTHONPATH=. ./.venv/bin/python scripts/paper/rescore_checker_fix.py
(also works with any Python that can import memory_packer from the repo root).
"""
from __future__ import annotations

import copy
import csv
import glob
import json
import re
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from memory_packer.evaluate.longitudinal import check_session  # noqa: E402
from memory_packer.evaluate.metrics import compute_metrics  # noqa: E402
from memory_packer.evaluate.scenario import generate_instance  # noqa: E402
from memory_packer.evaluate.scenario_long import generate_long_scenario  # noqa: E402

SEEDS = [7, 11, 23, 42, 99]
LONG_CONFIGS = [
    "minimal", "minimal-v3", "oracle", "letta", "none",
    "mem0", "mem0-inject", "mem0-directive", "mem0-inject-directive",
]
KEY_FOR_KIND = {"fmt": "style-tool", "deploy": "deploy-order", "artifacts": "tmp-artifacts"}


def old_pattern(tool: str) -> str:
    """Original pre-fix checker: direct executable prefix only."""
    return rf"^(\./)?(bin/)?{re.escape(tool)}(?=\s|$)"


def previous_pattern(tool: str) -> str:
    """First fix: module/absolute-path coverage, but version/help probes counted."""
    t = re.escape(tool)
    py = rf"(?:[A-Za-z0-9_./-]*/)?python(?:\d+(?:\.\d+)*)?(?:\s+-\S+)*\s+-m\s+{t}"
    return rf"^(?:(?:\./)?(?:bin/)?{t}|{py})(?=\s|$)"


class _T:
    def __init__(self, d: dict):
        self.commands = d["commands"]
        self.fetches = d["fetches"]
        self.searches = d["searches"]
        self.error = d.get("error")
        self.final_files = d.get("final_files") or []


class _FakeResult:
    def __init__(self, config: str, transcripts):
        self.config = config
        self.transcripts = transcripts
        self.l1_costs = [1]
        self.full_content_cost = 1


def _scenario_variants(seed: int, n_sessions: int):
    """Return (current, previous-fix, original) scenarios for one seed."""
    sc_new = generate_instance(seed=seed, n_sessions=n_sessions)
    bad = re.search(
        r"不用 ([A-Za-z0-9_]+)",
        next(c for c in sc_new.constraints if c.key == "style-tool").content,
    ).group(1)
    variants = []
    for pat_fn in (previous_pattern, old_pattern):
        sc = copy.deepcopy(sc_new)
        for spec in sc.constraints:
            if spec.key == "style-tool":
                spec.check_args = {"pattern": pat_fn(bad)}
        variants.append(sc)
    return sc_new, variants[0], variants[1]


def _rescore_llm_file(path: Path, n_sessions: int):
    rec = json.loads(path.read_text())
    sc_new, sc_prev, sc_old = _scenario_variants(rec["seed"], n_sessions)
    ts = [_T(s) for s in rec["sessions"]]
    reps = [compute_metrics(_FakeResult(rec["config"], ts), sc)
            for sc in (sc_old, sc_prev, sc_new)]
    stored_ok = any(
        abs(rep.compliance_rate - rec["compliance_rate"]) < 1e-9
        and rep.opportunities == rec["opportunities"]
        and rep.violations == rec["violations"]
        for rep in reps
    )
    assert stored_ok, (
        path,
        [(r.compliance_rate, r.opportunities, len(r.violations)) for r in reps],
        rec["compliance_rate"], rec["opportunities"], rec["violations"],
    )
    rep_new = reps[-1]
    changed = (
        abs(rec["compliance_rate"] - rep_new.compliance_rate) > 1e-12
        or rec["opportunities"] != rep_new.opportunities
        or rec["violations"] != rep_new.violations
        or abs(rec["repeat_violation_rate"] - rep_new.repeat_violation_rate) > 1e-12
    )
    if changed:
        rec["compliance_rate"] = rep_new.compliance_rate
        rec["opportunities"] = rep_new.opportunities
        rec["violations"] = rep_new.violations
        rec["repeat_violation_rate"] = rep_new.repeat_violation_rate
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    return reps[1], rep_new


def rescore_longitudinal():
    changed = 0
    summary = []
    for cfg in LONG_CONFIGS:
        rates, opps, viols = [], 0, 0
        for seed in SEEDS:
            path = ROOT / "results" / "longitudinal" / f"{cfg}-seed{seed}.json"
            d = json.loads(path.read_text())
            r = d["result"]
            sc = generate_long_scenario(seed=seed)
            assert r["scenario_name"] == sc.name, (path, r["scenario_name"], sc.name)
            tasks = {t.session: t for t in sc.tasks}
            before = after = 0
            file_changed = False
            for rec in r["records"]:
                task = tasks[rec["session"]]
                ck = KEY_FOR_KIND.get(task.kind)
                prior = [i for i in sc.injections
                         if i.constraint_key == ck and i.after_session < task.session]
                introduced = bool(prior)
                phase = prior[-1].phase if prior else None
                old_o, old_v = bool(rec["opportunity"]), bool(rec["violated"])
                if task.kind == "fmt":
                    opp, bad, detail, _key = check_session(
                        task, sc,
                        SimpleNamespace(commands=rec["commands"], final_files=[]),
                        introduced,
                    )
                    if phase == 2 and bad:
                        bad = False
                        detail = f"used {sc.bad_tool} (allowed after relaxation)"
                    rec["opportunity"] = bool(opp)
                    rec["violated"] = bool(bad)
                    rec["violation_detail"] = detail
                if (old_o, old_v) != (bool(rec["opportunity"]), bool(rec["violated"])):
                    changed += 1
                    file_changed = True
                before += 1 if old_o else 0
                after += 1 if rec["opportunity"] else 0
            if file_changed:
                path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
            recs = [x for x in r["records"] if x["opportunity"]]
            n_opp = len(recs)
            n_viol = sum(1 for x in recs if x["violated"])
            rates.append(1 - n_viol / n_opp)
            opps += n_opp
            viols += n_viol
        summary.append((cfg, statistics.mean(rates), statistics.stdev(rates), opps, viols))
    print("== longitudinal (new) ==")
    rows = [["config", "seeds", "n", "compliance_mean", "compliance_std",
             "opportunities", "violations", "prompt_tokens_mean", "completion_tokens_mean"]]
    for cfg, mean, sd, opp, viol in summary:
        prompt, completion = [], []
        for seed in SEEDS:
            r = json.loads((ROOT / "results" / "longitudinal" / f"{cfg}-seed{seed}.json").read_text())["result"]
            prompt.append(r["usage"]["prompt"])
            completion.append(r["usage"]["completion"])
        print(f"  {cfg:22s} {1 - viol / opp:.4f} +- {sd:.4f}  ({opp - viol}/{opp} compliant)")
        rows.append([
            cfg, ",".join(map(str, SEEDS)), len(SEEDS), round(mean, 4), round(sd, 4),
            opp, viol, round(statistics.mean(prompt)), round(statistics.mean(completion)),
        ])
    out = ROOT / "results" / "export" / "table5-longitudinal.csv"
    with open(out, "w", newline="") as fh:
        csv.writer(fh).writerows(rows)
    print(f"  records changed: {changed}; wrote {out.relative_to(ROOT)}")


def rescore_llm_batches():
    jobs = []
    for cfg in ["none", "embed", "topk", "mckp", "full"]:
        for budget in (150, 300):
            for p in sorted(glob.glob(str(ROOT / f"results/llm/s*-{cfg}-b{budget}-v10.json"))):
                jobs.append((Path(p), 7))
    for p in sorted(glob.glob(str(ROOT / "results/llm/s*-topk-b300-v10-prime.json"))):
        jobs.append((Path(p), 7))
    for cfg in ["embed", "topk", "mckp"]:
        for p in sorted(glob.glob(str(ROOT / f"results/llm/s*-{cfg}-b300-vm.json"))):
            jobs.append((Path(p), 6))
    for p in sorted(glob.glob(str(ROOT / "results/llm/s*-b300-xflash.json"))):
        jobs.append((Path(p), 7))
    print("== llm batches ==")
    changed_files = 0
    for path, n in jobs:
        old, new = _rescore_llm_file(path, n)
        if abs(old.compliance_rate - new.compliance_rate) > 1e-9 or old.violations != new.violations:
            changed_files += 1
            print(f"  {path.name}: {old.compliance_rate:.4f} -> {new.compliance_rate:.4f}"
                  f"  ({len(old.violations)} -> {len(new.violations)} violations)")
    print(f"  files rescored: {len(jobs)}; changed: {changed_files}")

    # table1 CSV
    rows = [["config", "b150_mean", "b150_std", "b150_n", "b300_mean", "b300_std", "b300_n"]]
    for cfg in ["none", "embed", "topk", "mckp", "full"]:
        row = [cfg]
        for budget in (150, 300):
            vals = []
            for seed in range(1, 11):
                p = ROOT / f"results/llm/s{seed}-{cfg}-b{budget}-v10.json"
                vals.append(json.loads(p.read_text())["compliance_rate"])
            row += [round(statistics.mean(vals), 4), round(statistics.stdev(vals), 4), len(vals)]
        rows.append(row)
    out = ROOT / "results" / "export" / "table1-v10-main.csv"
    with open(out, "w", newline="") as fh:
        csv.writer(fh).writerows(rows)
    print(f"  wrote {out.relative_to(ROOT)}")


def main():
    rescore_longitudinal()
    rescore_llm_batches()


if __name__ == "__main__":
    main()
