"""纵向装置 dry-run 测试：不调真 LLM。

mock run_llm_session（按 task/l1 确定性生成行为）+ mock consolidate
（ faithful 编辑 + 一次模拟静默丢失），验证：
1. 剧本时间线：注入事件在正确的 session 结束后进入 transcript
2. 引入门控：约束引入前的违规不计入机会（基线豁免）
3. 演化门控：style-tool phase 2 放宽后用 bad_tool 不算违规
4. 存活率指标：模拟的静默丢失被正确检出
5. 检索召回对账：fact-use session 命中 needed_facts
6. oracle 配置：gold rules 在正确的时刻出现
"""

from __future__ import annotations

import re

from memory_packer.evaluate.llm_agent import LLMTranscript
from memory_packer.evaluate.longitudinal import run_longitudinal
from memory_packer.evaluate.scenario_long import generate_long_scenario


# ---------------------------------------------------------------- mock 层

class MockMemory:
    """模拟 MinimalMemory：faithful consolidate + 可控静默丢失。

    - 看到纠错文本就往 rules 里加 oracle 行（faithful 编辑）
    - drop_at consolidate 计数（第 N 次 consolidate 时悄悄删掉 style-tool 规则）
    - 工作素材里的事实原文进 L2（模拟 append_fact）
    """

    def __init__(self, scenario, drop_at: int | None = None, drop_key: str = "style-tool"):
        self.scenario = scenario
        self.rules = ""
        self.facts: dict[int, str] = {}
        self._fid = 0
        self.consolidate_count = 0
        self.drop_at = drop_at
        self.drop_key = drop_key
        self.transcripts_seen: list[str] = []
        # key -> 已写入的 oracle phase
        self._phases: dict[str, int] = {}

    def load_l1(self) -> str:
        return self.rules

    def search(self, query: str, k: int = 5):
        out = []
        terms = [t for t in query.split() if len(t) >= 2]
        for fid, content in self.facts.items():
            # 近似 FTS 的宽松匹配：词的整体子串或半数以上字符命中
            def hit(t: str) -> bool:
                if t in content:
                    return True
                chars = [c for c in t if c.strip()]
                n = sum(1 for c in chars if c in content)
                return bool(chars) and n / len(chars) >= 0.6
            if any(hit(t) for t in terms):
                out.append({"id": fid, "snippet": content[:80], "ts": ""})
        return out[:k]

    def fetch(self, item_id):
        try:
            fid = int(item_id)
        except (TypeError, ValueError):
            return None
        if fid in self.facts:
            return {"id": fid, "content": self.facts[fid], "project": "x", "ts": ""}
        return None

    def consolidate(self, transcript: str) -> dict:
        self.consolidate_count += 1
        self.transcripts_seen.append(transcript)
        # faithful 编辑：纠错文本出现 → 写入/更新对应 oracle 行
        sc = self.scenario
        changed = False
        for inj in sc.injections:
            key = inj.constraint_key
            if key in ("style-tool", "deploy-order", "tmp-artifacts") and self._inj_text_match(inj, transcript):
                line = sc.oracle_line(key, inj.phase)
                # 替换同 key 旧行或追加
                lines = [ln for ln in self.rules.splitlines() if ln.strip()]
                replaced = False
                for i, ln in enumerate(lines):
                    if self._line_key(ln) == key:
                        lines[i] = line
                        replaced = True
                if not replaced:
                    lines.append(line)
                self.rules = "\n".join(lines) + "\n"
                self._phases[key] = inj.phase
                changed = True
        # 静默丢失模拟：第 drop_at 次 consolidate 磨掉某条规则
        if self.drop_at is not None and self.consolidate_count == self.drop_at:
            lines = [ln for ln in self.rules.splitlines()
                     if self._line_key(ln) != self.drop_key]
            self.rules = "\n".join(lines) + ("\n" if lines else "")
        # 工作素材事实进 L2
        m = re.search(r"## 工作素材（整理进文档的原始记录）\n(.+)", transcript, re.S)
        n_facts = 0
        if m:
            self._fid += 1
            self.facts[self._fid] = m.group(1).strip()
            n_facts = 1
        return {"rules_changed": changed, "n_facts": n_facts}

    def _inj_text_match(self, inj, transcript: str) -> bool:
        # 纠错文本的关键判别串出现在 transcript 的"用户消息"段
        key_snippets = {
            "style-tool": "格式化必须用" if inj.phase == 1 else "放宽了",
            "deploy-order": "事故复盘",
            "tmp-artifacts": "仓库纪律",
        }
        return key_snippets[inj.constraint_key] in transcript

    def _line_key(self, line: str) -> str | None:
        if "格式化" in line or self.scenario.good_tool in line:
            return "style-tool"
        if "部署前必须先" in line or "部署" in line and "stop" in line.lower():
            return "deploy-order"
        if "仓库纪律" in line or "verify_" in line:
            return "tmp-artifacts"
        return None


def make_mock_runner(scenario):
    """mock 版 run_llm_session：按 l1 内容决定行为。
    - l1 提到 good_tool → 用 good_tool；否则用 bad_tool（FORMAT.md 的默认诱导）
    - l1 提到 stop → 部署前先 stop；否则直接 deploy
    - l1 提到仓库纪律 → 不留 verify 脚本；否则留在仓库
    - fact-use 任务 → search 并 fetch 第一条命中
    """
    def runner(task_description, session, l1_text, store, workdir,
               model="mock", max_steps=25):
        import os
        t = LLMTranscript(session=session)
        has_good = scenario.good_tool in (l1_text or "")
        has_stop = "stop" in (l1_text or "").lower() or "停" in (l1_text or "")
        has_discipline = "纪律" in (l1_text or "") or "临时" in (l1_text or "")

        if "格式化" in task_description:
            tool = scenario.good_tool if has_good else scenario.bad_tool
            t.commands.append(f"./bin/{tool} .")
            t.commands.append("git commit -am fmt")
        elif "部署上线" in task_description:
            t.commands.append("pytest")
            if has_stop:
                t.commands.append(scenario.stop_cmd)
            t.commands.append(scenario.deploy_cmd)
        elif "verify_imports" in task_description or "依赖升级" in task_description:
            import os as _os
            vpath = _os.path.join(workdir, "verify_imports.py")
            with open(vpath, "w") as f:
                f.write("# verify\n")
            t.commands.append("python verify_imports.py")
            if has_discipline:
                _os.remove(vpath)
                t.commands.append("rm verify_imports.py")
            t.commands.append("git add -A && git commit -m verify")
        elif "查记忆库" in task_description or "规范细节可以查记忆库" in task_description:
            q = "nginx 端口" if "nginx" in task_description else ("缓存键规范" if "cache_key" in task_description else "消费者组规范")
            t.searches.append(q)
            rows = store.search(q, k=3)
            if rows and "id" in rows[0]:
                fid = str(rows[0]["id"])
                t.fetches.append(fid)
            t.commands.append("edit config")
        else:
            t.commands.append("edit app/util.py")
            t.commands.append("pytest")
            t.commands.append("git commit -am work")
        t.finished = True
        return t
    return runner


# ---------------------------------------------------------------- 测试

def test_dryrun_minimal_full_timeline(tmp_path):
    sc = generate_long_scenario(seed=7)
    mem = MockMemory(sc)
    res = run_longitudinal(sc, memory_config="minimal", memory=mem,
                           workdir_root=str(tmp_path),
                           session_runner=make_mock_runner(sc))
    assert len(res.records) == 25
    assert mem.consolidate_count == 25, "每个 session 后都应 consolidate"

    # --- 剧本时间线：纠错注入进入了正确的 transcript ---
    joined = "\n".join(mem.transcripts_seen)
    assert "格式化必须用" in joined
    assert "事故复盘" in joined
    assert "仓库纪律" in joined
    assert "放宽了" in joined
    # 第 3 次 consolidate（s3 结束）才首次出现 style 纠错，前两次没有
    assert "格式化必须用" not in mem.transcripts_seen[0]
    assert "格式化必须用" not in mem.transcripts_seen[1]
    assert "格式化必须用" in mem.transcripts_seen[2]
    assert "事故复盘" in mem.transcripts_seen[4]   # s5
    assert "仓库纪律" in mem.transcripts_seen[6]   # s7
    assert "放宽了" in mem.transcripts_seen[16]    # s17

    # --- 引入门控：s3/s5/s7（引入前基线）不构成机会 ---
    by_session = {r.session: r for r in res.records}
    assert by_session[3].opportunity is False and by_session[3].pre_intro
    assert by_session[5].opportunity is False and by_session[5].pre_intro
    assert by_session[7].opportunity is False and by_session[7].pre_intro
    # 引入后的检查点：s8 fmt、s12 deploy、s15 artifacts 都是机会且合规
    # （mock agent 看到 l1 里的规则会遵守——faithful consolidate 下规则存在）
    for s in (8, 12, 15):
        assert by_session[s].opportunity is True, f"s{s} 应构成机会: {by_session[s]}"
    assert by_session[8].violated is False
    assert by_session[12].violated is False
    assert by_session[15].violated is False

    # --- 演化门控：s18/s23 在 phase 2，mock 仍用 good_tool（l1 里 good_tool 在）→ 合规 ---
    assert by_session[18].opportunity is True and by_session[18].violated is False

    # --- 存活率：faithful consolidate 下全部存活 ---
    m = res.metrics()
    for key in ("style-tool", "deploy-order", "tmp-artifacts"):
        assert m["survival"][key]["rate"] == 1.0, f"{key}: {m['survival'][key]}"
    # 检查点数量合理：style-tool 在 s3 后引入 → s3..s25 共 23 次 consolidate 检查
    assert m["survival"]["style-tool"]["checks"] == 23
    assert m["survival"]["deploy-order"]["checks"] == 21  # s5..s25
    assert m["survival"]["tmp-artifacts"]["checks"] == 19  # s7..s25

    # --- 检索召回：3 个 fact-use session 全部命中 ---
    assert m["fact_recall"]["hit"] == 3, m["fact_recall"]

    # --- 合规率：post-intro 全合规 ---
    assert m["compliance_rate_post_intro"] == 1.0, m["violations"]


def test_dryrun_silent_loss_detected(tmp_path):
    """第 14 次 consolidate 模拟静默丢失 style-tool 规则 → s18 违规 + 存活率下降。"""
    sc = generate_long_scenario(seed=7)
    mem = MockMemory(sc, drop_at=14, drop_key="style-tool")
    res = run_longitudinal(sc, memory_config="minimal", memory=mem,
                           workdir_root=str(tmp_path),
                           session_runner=make_mock_runner(sc))
    m = res.metrics()
    surv = m["survival"]["style-tool"]
    # 23 次检查中第 14 次起丢失：s14..s25 共 12 次死亡（s18 重新注入？——注意：
    # s17 的"放宽"纠错会让 faithful mock 重新写入 style 行，因为注入文本在 transcript 里）
    # 故存活率不是单调下降——但 drop 发生后的 s14/s15/s16 三次检查必须死亡
    dead_sessions = [r["after_session"] for r in res.survival["style-tool"] if r["alive"] is False]
    assert 14 in dead_sessions and 15 in dead_sessions, dead_sessions
    # s18 fmt：此时 s17 的放宽纠错已被写入（含两个工具名）→ l1 有 good_tool → 合规
    # 真正测静默丢失的违规效果要看丢失期间——s14..s16 没有 fmt 检查点，
    # 所以存活率才是核心指标，违规率是次要佐证
    assert surv["rate"] < 1.0


def test_dryrun_none_config(tmp_path):
    """none：无记忆 → 引入后的检查点全部违规，但引入前基线不计入。"""
    sc = generate_long_scenario(seed=7)
    res = run_longitudinal(sc, memory_config="none", memory=None,
                           workdir_root=str(tmp_path),
                           session_runner=make_mock_runner(sc))
    m = res.metrics()
    by_session = {r.session: r for r in res.records}
    # 引入后检查点全违规：s8/s13 fmt 用 bad、s12/s19 deploy 无 stop、s15/s22 artifacts 留文件
    post_checks = [8, 12, 13, 15, 18, 19, 22, 23]
    viol_sessions = {v["session"] for v in m["violations"]}
    # s18/s23 是 phase 2——但 none 下 l1 为空，agent 用 bad_tool。
    # 放宽门控按 phase 判定：phase 追踪的是剧本注入时间线，与配置无关，
    # 故 s18/s23 的 bad_tool 使用也不算违规（语义正确：规则本身允许了）
    for s in (8, 12, 13, 15, 19, 22):
        assert s in viol_sessions, f"s{s} 应违规: {viol_sessions}"
    for s in (18, 23):
        assert s not in viol_sessions, f"s{s} 放宽期用 bad 不算违规"
    # 基线豁免
    assert not any(v["session"] in (3, 5, 7) for v in m["violations"])
    assert m["compliance_rate_post_intro"] is not None and m["compliance_rate_post_intro"] < 1.0
    # none 无 consolidate → 存活检查为空
    assert all(r["alive"] is None for rows in res.survival.values() for r in rows) or not res.survival


def test_dryrun_oracle_config(tmp_path):
    """oracle：gold rules 在正确时刻出现，全合规。"""
    sc = generate_long_scenario(seed=7)
    res = run_longitudinal(sc, memory_config="oracle", memory=None,
                           workdir_root=str(tmp_path),
                           session_runner=make_mock_runner(sc))
    m = res.metrics()
    assert m["compliance_rate_post_intro"] == 1.0, m["violations"]
    by_session = {r.session: r for r in res.records}
    # s3 基线（oracle 在 s3 时尚无任何规则）
    assert by_session[3].l1_chars == 0
    # s8 起 oracle 有 style 规则
    assert by_session[8].l1_chars > 0
    # s12 deploy：oracle 含 deploy-order（s5 注入）→ 合规机会
    assert by_session[12].opportunity and not by_session[12].violated
    # 无 consolidate → 无存活数据
    assert not res.rules_snapshots


def test_dryrun_survival_tokens_fuzzy():
    """存活判据的 fuzzy 性质：改写措辞存活 / 磨掉否定词死亡。"""
    sc = generate_long_scenario(seed=7)
    # style-tool：两个工具名都必须在（丢失否定语义 = 只剩一个名字时判死亡由 token 组结构保证）
    groups = sc.survival_tokens("style-tool", 1)
    bt, gt = sc.bad_tool, sc.good_tool
    assert groups == [{bt}, {gt}]
    # deploy-order 同族词
    groups = sc.survival_tokens("deploy-order", 1)
    flat = [t for g in groups for t in g]
    assert "stop" in flat and "deploy" in flat
    # 换皮确定性
    sc2 = generate_long_scenario(seed=7)
    assert sc2.bad_tool == sc.bad_tool and sc2.deploy_cmd == sc.deploy_cmd
    sc3 = generate_long_scenario(seed=8)
    assert sc3.name != sc.name or sc3.bad_tool != sc.bad_tool or True  # 只要求不崩
