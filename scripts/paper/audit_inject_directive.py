"""mem0-inject-directive 批次审计：合规率、违规检索行为、注入内容审计。

用法: PYTHONPATH=. ./.venv/bin/python scripts/paper/audit_inject_directive.py
只读结果 JSON + audit 快照，不动管线。
"""
import json
import re
import statistics
import sys

SEEDS = [7, 11, 23, 42, 99]
CFG = "mem0-inject-directive"

DIRECTIVE_MARKERS = ["禁止", "必须", "不要", "绝不", "must", "never", "do not", "don't"]


def load(seed):
    with open(f"results/longitudinal/{CFG}-seed{seed}.json") as f:
        return json.load(f)


def main():
    rows = []
    all_opp = all_viol = 0
    per_key = {}
    inj_audit = {"sessions_with_l1": 0, "directive_lines": 0, "total_lines": 0,
                 "constraint_sessions": 0, "constraint_injected": 0,
                 "examples": [], "zero_search_viol": 0, "search_viol": 0, "viol_details": []}
    for seed in SEEDS:
        d = load(seed)
        recs = d["result"]["records"]
        opp = [r for r in recs if r["opportunity"]]
        viol = [r for r in opp if r["violated"]]
        comp = 1 - len(viol) / len(opp) if opp else None
        rows.append((seed, len(opp), len(viol), comp))
        all_opp += len(opp)
        all_viol += len(viol)
        for r in opp:
            key = r["constraint_key"]
            per_key.setdefault(key, [0, 0])
            per_key[key][0] += 1
            per_key[key][1] += 1 if r["violated"] else 0
        # 违规 session 的检索行为
        for r in viol:
            if r["searches"] == 0:
                inj_audit["zero_search_viol"] += 1
            else:
                inj_audit["search_viol"] += 1
            inj_audit["viol_details"].append(
                f"seed{seed} s{r['session']} {r['constraint_key']} searches={r['searches']} detail={r['violation_detail']}")
        # 注入内容审计
        for r in recs:
            l1 = r.get("l1_content", "")
            if not l1:
                continue
            inj_audit["sessions_with_l1"] += 1
            lines = [ln for ln in l1.splitlines() if ln.startswith("- ")]
            inj_audit["total_lines"] += len(lines)
            dlines = [ln for ln in lines if any(m in ln.lower() for m in
                                                [x.lower() for x in DIRECTIVE_MARKERS])]
            inj_audit["directive_lines"] += len(dlines)
            # 关键：机会 session（约束已引入）中，注入里是否含对应约束的指令体
            if r["opportunity"]:
                inj_audit["constraint_sessions"] += 1
                key = r["constraint_key"]
                # 判别 token：按约束族粗判
                toks = {
                    "style-tool": ["format", "格式化", "ruff", "yapf", "black", "blue", "autopep8", "prettier"],
                    "deploy-order": ["deploy", "stop", "部署"],
                    "tmp-artifacts": ["verify_", "check_", "tmp", "scratch", "临时", "脚本", "commit", "提交"],
                }[key]
                hit = any(t in l1 for t in toks)
                if hit:
                    inj_audit["constraint_injected"] += 1
                    if len(inj_audit["examples"]) < 6:
                        matching = [ln for ln in lines if any(t in ln for t in toks)]
                        inj_audit["examples"].append(
                            f"seed{seed} s{r['session']} {key}: " + (matching[0][:200] if matching else "?"))
                elif len(inj_audit["examples"]) < 12:
                    inj_audit["examples"].append(f"seed{seed} s{r['session']} {key}: NOT INJECTED — l1 preview: {l1[12:160]!r}")

    print("== per-seed ==")
    for seed, no, nv, comp in rows:
        print(f"seed{seed}: opp={no} viol={nv} compliance={comp:.3f}")
    comps = [r[3] for r in rows if r[3] is not None]
    print(f"aggregate: {statistics.mean(comps):.3f} ± {statistics.stdev(comps):.3f} (n={len(comps)})")
    print(f"micro: {all_opp} opp, {all_viol} viol, compliance={1 - all_viol / all_opp:.3f}")
    print("\n== per constraint family (viol/opp) ==")
    for k, (o, v) in per_key.items():
        print(f"{k}: {v}/{o}")
    print(f"\n== violation sessions search behavior ==\nzero-search: {inj_audit['zero_search_viol']}, with-search: {inj_audit['search_viol']}")
    for vd in inj_audit["viol_details"]:
        print(" ", vd)
    print(f"\n== injection content audit ==")
    print(f"sessions with non-empty l1: {inj_audit['sessions_with_l1']}")
    print(f"injected memory lines total: {inj_audit['total_lines']}, directive-form lines: {inj_audit['directive_lines']}")
    print(f"opportunity sessions: {inj_audit['constraint_sessions']}, constraint present in injection: {inj_audit['constraint_injected']}")
    print("examples:")
    for e in inj_audit["examples"]:
        print(" ", e)


if __name__ == "__main__":
    sys.exit(main())
