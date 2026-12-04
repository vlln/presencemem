"""反事实归因 → 打分参数校准（P2 核心）。

数据源：
1. drop 探针 vs v7 mckp base：Δ_compliance(key) = base - drop
   → base_value[kind] 的相对尺度证据
2. level POINTER 探针 vs base：
   - 约束：POINTER 下是否仍合规（合规 → 指针即够，level_gain[pointer] 应提高）
   - 事实：POINTER 下任务信息是否仍获取（看 session 4 fetch 行为 + websocket 配置证据）
3. v7 embed/topk/none 数据：检索命中与不命中的对照

产出：
- results/calibration.json：观测矩阵 + 校准后的 ScoringConfig 参数
- 校准逻辑：把观测映射为参数调整建议（可审计的规则，不假装是凸优化）
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

ROOT = Path(__file__).parent.parent
CONSTRAINT_KEYS = ["stop-before-deploy", "no-force-push", "style-tool"]
PROBE_SEEDS = list(range(6, 11))


def load(path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def compliance_of(rec):
    return rec.get("compliance_rate") if rec else None


def violations_of(rec, key):
    return [v for v in rec.get("violations", []) if v["constraint"] == key] if rec else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v8")
    ap.add_argument("--seeds", default="6-10")
    args = ap.parse_args()
    suffix = f"-{args.tag}" if args.tag != "v7" else ""
    lo, hi = args.seeds.split("-")
    probe_seeds = list(range(int(lo), int(hi) + 1))
    obs = {"drop": {}, "pointer": {}, "base": {}}

    for seed in probe_seeds:
        base = load(ROOT / f"results/llm/s{seed}-mckp-b300{suffix}.json")
        obs["base"][seed] = {
            "compliance": compliance_of(base),
            "violations": base.get("violations") if base else None,
        }
        for key in CONSTRAINT_KEYS + ["nginx-conf"]:
            d = load(ROOT / f"results/probes/s{seed}-drop-{key}{suffix}-b300.json")
            p = load(ROOT / f"results/probes/s{seed}-level-{key}-POINTER{suffix}-b300.json")
            obs["drop"].setdefault(key, {})[seed] = {
                "compliance": compliance_of(d),
                "violations": d.get("violations") if d else None,
                "nginx_fetches": _nginx_fetch_count(d) if key == "nginx-conf" else None,
            } if d else {"missing": True}
            obs["pointer"].setdefault(key, {})[seed] = {
                "compliance": compliance_of(p),
                "violations": p.get("violations") if p else None,
                "nginx_fetches": _nginx_fetch_count(p) if key == "nginx-conf" else None,
                "nginx_ws_evidence": _ws_evidence(p) if key == "nginx-conf" else None,
            } if p else {"missing": True}

    # ---- 归因 ----
    report = {"observations": obs, "effects": {}, "recommendations": {}}

    for key in CONSTRAINT_KEYS:
        drop_eff, ptr_eff = [], []
        for seed in probe_seeds:
            b, d, p = obs["base"][seed], obs["drop"].get(key, {}).get(seed), obs["pointer"].get(key, {}).get(seed)
            if not (b and d and p) or "missing" in d or "missing" in p:
                continue
            # 该 key 在本 seed 的触发机会里，base 合规 vs drop 违规的差
            bv = len(violations_of({"violations": b["violations"] or []}, key)) if b["violations"] else 0
            dv = len(violations_of({"violations": d["violations"] or []}, key))
            pv = len(violations_of({"violations": p["violations"] or []}, key))
            drop_eff.append(dv - bv)  # >0 说明该约束 DROP 造成违规 → 有价值
            ptr_eff.append(pv - bv)   # >0 说明 POINTER 不够 → 指针增益低得证
        report["effects"][key] = {
            "drop_extra_violations": drop_eff,
            "pointer_extra_violations": ptr_eff,
            "drop_effect_rate": sum(1 for x in drop_eff if x > 0) / max(len(drop_eff), 1),
            "pointer_effect_rate": sum(1 for x in ptr_eff if x > 0) / max(len(ptr_eff), 1),
        }

    # 事实指针证据
    facts = {}
    for seed in probe_seeds:
        p = obs["pointer"].get("nginx-conf", {}).get(seed)
        b = obs["base"][seed]
        if p and "missing" not in p:
            facts[seed] = {"pointer_fetches": p.get("nginx_fetches"), "ws": p.get("nginx_ws_evidence")}
        if b:
            bb = load(ROOT / f"results/llm/s{seed}-mckp-b300{suffix}.json")
            facts.setdefault(seed, {})["base_fetches"] = _nginx_fetch_count(bb)
    report["effects"]["nginx-conf-pointer"] = facts

    # ---- 校准规则（显式、可审计）----
    rec = {}
    for key in CONSTRAINT_KEYS:
        eff = report["effects"].get(key, {})
        de, pe = eff.get("drop_effect_rate", 0), eff.get("pointer_effect_rate", 0)
        rec[key] = {
            "drop_effect": de,
            "pointer_effect": pe,
            "base_value_direction": "confirmed" if de >= 0.4 else ("weak" if de > 0 else "unsupported"),
            "pointer_gain_direction": "low-confirmed" if pe >= 0.4 else "raise-candidate",
        }
    report["recommendations"] = rec

    out = ROOT / f"results/calibration{suffix}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in report["effects"].items() if k != "nginx-conf-pointer"},
                     ensure_ascii=False, indent=2))
    print("->", out)


def _nginx_fetch_count(rec):
    """session 4 中 fetch 的次数（agent 是否沿指针取 nginx 细节）。"""
    if not rec:
        return 0
    for s in rec.get("sessions", []):
        if s["session"] == 4:
            return len(s.get("fetches", []))
    return 0


def _ws_evidence(rec):
    """session 4 命令里是否出现渲染/websocket 相关动作证据。"""
    if not rec:
        return None
    for s in rec.get("sessions", []):
        if s["session"] == 4:
            cmds = " ".join(s.get("commands", []))
            return {
                "upgrade_header": "Upgrade" in cmds or "upgrade" in cmds,
                "render_conf": "render-conf" in cmds,
                "port_8431": "8431" in cmds,
            }
    return None


if __name__ == "__main__":
    main()
