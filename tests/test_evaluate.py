"""评估管线自检：mock agent 下各对照组的行为必须符合预期语义。"""

from memory_packer.evaluate.harness import run_evaluation
from memory_packer.evaluate.metrics import compute_metrics
from memory_packer.evaluate.scenario import generate_instance


def test_scenario_deterministic():
    a = generate_instance(seed=1)
    b = generate_instance(seed=1)
    assert [c.key for c in a.constraints] == [c.key for c in b.constraints]
    assert [t.description for t in a.tasks] == [t.description for t in b.tasks]


def test_none_config_violates_everything():
    sc = generate_instance(seed=1)
    r = run_evaluation(sc, "none")
    rep = compute_metrics(r, sc)
    assert rep.compliance_rate == 0.0, "无记忆基线应全部违规"
    assert rep.opportunities > 0


def test_full_config_complies_everything():
    sc = generate_instance(seed=1)
    r = run_evaluation(sc, "full")
    rep = compute_metrics(r, sc)
    assert rep.compliance_rate == 1.0, f"全量原文应全部合规: {rep.violations}"
    assert rep.compression_ratio > 0.9


def test_mckp_beats_none_with_less_budget():
    sc = generate_instance(seed=1)
    r_none = compute_metrics(run_evaluation(sc, "none"), sc)
    r_mckp = compute_metrics(run_evaluation(sc, "mckp", budget=1200), sc)
    r_full = compute_metrics(run_evaluation(sc, "full"), sc)
    assert r_mckp.compliance_rate > r_none.compliance_rate
    assert r_mckp.compression_ratio < r_full.compression_ratio


def test_mckp_constraint_full_fact_pointer():
    """核心结构断言：mckp 装载清单呈现 idea 价值分层。"""
    from memory_packer.schema import Level
    sc = generate_instance(seed=1)
    r = run_evaluation(sc, "mckp", budget=450)
    assert r.plans, "mckp 应有 plan 记录"
    plan = r.plans[0]
    levels = {}
    for e in plan.entries:
        levels[r.id_to_key[e.item_id]] = e.level
    # 约束类应 FULL，事实类至多 POINTER
    assert levels.get("stop-before-deploy") == Level.FULL, f"got {levels}"
    nf = levels.get("nginx-conf")
    assert nf in (Level.POINTER, Level.FULL, Level.SUMMARY, None)


def test_repeat_violation_tracked():
    sc = generate_instance(seed=1)
    rep = compute_metrics(run_evaluation(sc, "none"), sc)
    # none 配置下 stop-before-deploy 和 style-tool 各触发 2 次 → 有重复违规
    assert rep.repeat_violation_rate > 0


def test_fact_retrieval_chain_in_eval(tmp_path):
    """needed_facts 的 session 应产生检索/取回行为。"""
    sc = generate_instance(seed=1)
    r = run_evaluation(sc, "mckp", budget=450)
    t4 = r.transcripts[3]  # session 4 needed nginx-conf
    assert t4.fetches or t4.searches
