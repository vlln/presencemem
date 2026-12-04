"""idea2 双实验统一分析。用法: python scripts/idea2_analysis.py"""
import json, glob
from collections import defaultdict

def load(pat):
    out = []
    for f in sorted(glob.glob(pat)):
        d = json.load(open(f))
        out.append((d['seed'], d))
    return out

def usage_stats(d):
    n_sessions = len(d['sessions'])
    fetches = sum(len(s.get('fetches', [])) for s in d['sessions'])
    searches = sum(len(s.get('searches', [])) for s in d['sessions'])
    return fetches / max(n_sessions, 1), searches / max(n_sessions, 1)

print("=== 实验一：SUMMARY 消融（b600 × noise-zeroed，SUMMARY 唯一会浮现的切片）===")
for v in ("nz4lvl", "nz3lvl"):
    rows = load(f"results/llm/s*-mckp-b600-{v}.json")
    if not rows:
        print(f"{v}: 无数据"); continue
    rs, f_all, s_all = [], [], []
    for seed, d in rows:
        rs.append(round(d['compliance_rate'], 2))
        f, s = usage_stats(d)
        f_all.append(f); s_all.append(s)
    n = len(rs)
    print(f"{v}: mean={sum(rs)/n:.2f} {sorted(rs)} fetch/session={sum(f_all)/n:.2f} search/session={sum(s_all)/n:.2f}")

print("\n=== 实验一参照：b200 默认库（SUMMARY 从不浮现 → 对照无意义，仅存档）===")
for v in ("s4lvl", "s3lvl"):
    rows = load(f"results/llm/s*-mckp-b200-{v}.json")
    rs = [round(d['compliance_rate'], 2) for _, d in rows]
    if rs: print(f"{v}: mean={sum(rs)/len(rs):.2f} {sorted(rs)}")

print("\n=== 实验二：无标签估值（b300，mckp=oracle 上限）===")
groups = {}
for c in ("mckp", "lf-naive", "lf-static", "lf-dyn"):
    rows = load(f"results/llm/s*-{c}-b300-lf2.json")
    if not rows:
        print(f"{c}: 无数据"); continue
    rs, f_all = [], []
    for seed, d in rows:
        rs.append(round(d['compliance_rate'], 2))
        f, _ = usage_stats(d)
        f_all.append(f)
    n = len(rs)
    groups[c] = rs
    print(f"{c:10s}: mean={sum(rs)/n:.2f} {sorted(rs)} fetch/session={sum(f_all)/n:.2f}")

# lf-dyn 的 session 级分解（裁决标准 2：后期 session 是否反超）
if "lf-dyn" in groups:
    print("\n--- lf-dyn session 级合规率演化（验证动态自适应后期增益）---")
    rows = load("results/llm/s*-lf-dyn-b300-lf2.json")
    # violations per session across seeds
    sess_viol = defaultdict(int)
    sess_opp = defaultdict(int)
    for seed, d in rows:
        for v in d['violations']:
            sess_viol[v['session']] += 1
    print("lf-dyn 违规按 session 分布:", dict(sorted(sess_viol.items())))
    rows2 = load("results/llm/s*-lf-static-b300-lf2.json")
    sess_viol2 = defaultdict(int)
    for seed, d in rows2:
        for v in d['violations']:
            sess_viol2[v['session']] += 1
    print("lf-static 违规按 session 分布:", dict(sorted(sess_viol2.items())))
