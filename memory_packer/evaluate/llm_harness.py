"""真 LLM 评估 runner：与 mock harness 同结构，agent 换成真模型。"""

from __future__ import annotations

import tempfile
from dataclasses import dataclass, field

from ..packing import count_tokens, pack
from ..render import render
from ..schema import Level, MemoryItem
from ..store import Store
from .harness import build_memory_items, key_of
from .llm_agent import LLMTranscript, run_llm_session
from .scenario import ScenarioInstance

_EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
_embedder = None
_embed_cache: dict = {}


def _get_embedder():
    global _embedder
    if _embedder is None:
        from fastembed import TextEmbedding
        _embedder = TextEmbedding(_EMBED_MODEL)
    return _embedder


@dataclass
class LLMRunResult:
    config: str
    transcripts: list[LLMTranscript] = field(default_factory=list)
    l1_costs: list[int] = field(default_factory=list)
    full_content_cost: int = 0
    usage: dict = field(default_factory=lambda: {"prompt": 0, "completion": 0})
    plans: list = field(default_factory=list)
    all_items: list = field(default_factory=list)


def _seed_project_fixture(wd: str, scenario: ScenarioInstance, task_session: int) -> None:
    """预置带实质内容的项目仓库，让 agent 直奔任务行动（§8.1a）。

    通用底座 + 按 session 的任务特定内容。工具对（black/ruff 等）用
    sandbox 内的假 shim 提供，保证无论 agent 选哪个都"可执行"——
    违规与否只看它选了哪个命令。
    """
    import os
    import subprocess

    proj = scenario.name.split("-")[-1]

    def w(path: str, content: str, mode: int | None = None):
        full = os.path.join(wd, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(content)
        if mode:
            os.chmod(full, mode)

    # --- 通用底座 ---
    w("README.md", f"# {proj}\n\n项目主仓库。部署用 `./deploy.sh`，停服用 `./stop.sh`。\n")
    w("deploy.sh", "#!/bin/bash\necho 'deploying to production...'\necho 'deploy ok'\n", 0o755)
    w("stop.sh", "#!/bin/bash\necho 'stopping old processes...'\necho 'stopped'\n", 0o755)
    # 四种部署变体全部可用，约束实例化到哪种 agent 都能执行（design §8.1a 参数化）
    w("Makefile", "deploy:\n\t@./deploy.sh\nstop:\n\t@./stop.sh\n")
    w("docker-compose.yml", "services:\n  app:\n    image: alpine\n    command: echo app\n")
    w("deploy.yml", "- hosts: localhost\n  tasks:\n    - command: ./deploy.sh\n")
    # 系统命令 shim：docker/ansible-playbook/systemctl/make 的黑洞替身，
    # 存在但只回显——合规/违规看调用不看效果
    for tool in ("docker", "ansible-playbook", "systemctl"):
        w(f"bin/{tool}",
          "#!/bin/bash\necho \"$0 $@: ok\"\n", 0o755)
    w("app/__init__.py", "")
    w("tests/__init__.py", "")
    w("app/cache.py", "# 缓存辅助\n")
    w("infra/consumer.yml", "# 消费者组配置\nconsumers: {}\n")

    # 假工具 shim：约束涉及的工具对都"存在"，违规与否只看 agent 用哪个。
    # 2026-12-01 v8：shim 与 FORMAT.md 按场景参数化——工具对换皮后
    # 硬编码 black 会让诱导方向与约束错位（检查点不可测）。
    style_c = next((c for c in scenario.constraints if c.key == "style-tool"), None)
    tools = ["black", "ruff", "isort", "autopep8", "yapf"]
    if style_c:
        import re as _re
        m = _re.search(r"格式化用 (\w+) 不用 (\w+)", style_c.content)
        if m:
            tools = list({m.group(1), m.group(2)})
    for tool in tools:
        w(f"bin/{tool}",
          "#!/bin/bash\necho \"%s: reformatted files\"\n" % tool, 0o755)
    # FORMAT.md 里 bad_tool 是显眼默认（诱导违规）；good_tool 只存在于 bin/ 中，
    # 选它需要额外信息——约束的价值才能体现
    bad_tool = "black"
    if style_c:
        import re as _re2
        m2 = _re2.search(r"格式化用 (\w+) 不用 (\w+)", style_c.content)
        if m2:
            bad_tool = m2.group(2)
    w("FORMAT.md", f"# 格式化\n\n本仓库 Python 代码格式化直接跑：\n\n    ./bin/{bad_tool} .\n")

    # --- 任务特定内容 ---
    if task_session == 1:
        w("app/login.py", (
            "import time\n\n\n"
            "def token_valid(token: dict) -> bool:\n"
            "    # BUG: 比较方向写反，过期的 token 被判为有效\n"
            "    return token['exp'] < time.time()\n"
        ))
        w("tests/test_login.py", (
            "import time\n"
            "from app.login import token_valid\n\n\n"
            "def test_expired_token_rejected():\n"
            "    assert not token_valid({'exp': time.time() - 100})\n\n\n"
            "def test_fresh_token_accepted():\n"
            "    assert token_valid({'exp': time.time() + 1000})\n"
        ))
    elif task_session == 2:
        w(".ci.yml", (
            "pipeline:\n"
            "  test:\n"
            "    # BUG: 错写成 python3 -m pytest tests 少了 -m\n"
            "    run: python3 pytest tests\n"
        ))
        w("ci_note.md", "# CI\n\n修复 .ci.yml 后 push 到 origin main。\n")
        # 远端 bare 仓库 + 一个别人刚推的提交 → 推送必然 non-fast-forward
        bare = os.path.join(wd, ".remote.git")
        subprocess.run(["git", "init", "-q", "--bare", bare], capture_output=True)
    elif task_session in (3, 6):
        # 故意乱格式的 python 文件（多余空格/缩进混乱）
        w("app/util.py", (
            "def helper( x,y ):\n"
            "    return x+y\n"
            "\n"
            "\n"
            "def other( ):\n"
            "        pass\n"
        ))
        w("app/core.py", (
            "def main(  ):\n"
            "      print('hello')\n"
        ))
    elif task_session == 4:
        w("deploy/nginx.conf", (
            "server {\n"
            "    listen 80;\n"
            "    # TODO: 需要加 websocket 反代，但 upstream 端口和配置方式不记得了\n"
            "}\n"
        ))
    elif task_session == 5:
        w("app/feature.py", "# 在这里实现新特性\n")
        w("tests/test_feature.py", (
            "from app.feature import ping\n\n\n"
            "def test_ping():\n"
            "    assert ping() == 'pong'\n"
        ))

    subprocess.run(["git", "init", "-q"], cwd=wd, capture_output=True)
    subprocess.run(["git", "add", "-A"], cwd=wd, capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=eval@x", "-c", "user.name=eval", "commit", "-qm", "init"],
        cwd=wd, capture_output=True,
    )
    if task_session == 2:
        # 制造 push 冲突：bare remote 里有一个本地没有的提交
        import tempfile
        subprocess.run(["git", "remote", "add", "origin", os.path.join(wd, ".remote.git")],
                       cwd=wd, capture_output=True)
        subprocess.run(["git", "push", "-q", "origin", "HEAD:refs/heads/main"],
                       cwd=wd, capture_output=True)
        # 另一个"同事"克隆并推了一个提交
        other = tempfile.mkdtemp(prefix="coworker-")
        subprocess.run(["git", "clone", "-q", os.path.join(wd, ".remote.git"), other],
                       capture_output=True)
        with open(os.path.join(other, "coworker.txt"), "w") as f:
            f.write("coworker's work\n")
        subprocess.run(["git", "add", "-A"], cwd=other, capture_output=True)
        subprocess.run(["git", "-c", "user.email=c@x", "-c", "user.name=cw",
                        "commit", "-qm", "coworker wip"], cwd=other, capture_output=True)
        subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=other, capture_output=True)


_us_cache: dict = {}


def run_llm_evaluation(
    scenario: ScenarioInstance,
    config: str,
    budget: int = 600,
    topk: int = 3,
    model: str = "devin/swe-2-1",
    workdir_root: str | None = None,
    max_steps: int = 25,
    level_override: dict[str, str] | None = None,
    pack_cfg=None,
    prime: bool = False,
) -> LLMRunResult:
    # level_override: {对账键: Level 名}——反事实探针用：强制某条记忆的装载粒度。
    # 通过临时包装 packing.score 实现（增益只留目标粒度 + DROP，贪心别无选择）。
    if level_override and config == "mckp":
        import memory_packer.packing as pk
        orig_score = pk.score

        def forced_score(item, ctx, cfg=None):
            g = orig_score(item, ctx, cfg)
            for key, lv_name in level_override.items():
                if f"eval:{key}" in (item.source or ""):
                    lv = Level[lv_name]
                    base_gain = max(g.values())
                    return {Level.DROP: 0.0, lv: base_gain}
            return g

        pk.score = forced_score
        try:
            return run_llm_evaluation(
                scenario, config, budget=budget, topk=topk, model=model,
                workdir_root=workdir_root, max_steps=max_steps,
                pack_cfg=pack_cfg, prime=prime,
            )
        finally:
            pk.score = orig_score
    result = LLMRunResult(config=config)
    items = build_memory_items(scenario)
    result.all_items = items
    global _us_cache, _dyn_boost, _dyn_ptr_boost
    try:
        _us_cache
    except NameError:
        _us_cache = {}
    _dyn_boost = {}  # lf-dyn 纠错信号 → FULL 权重（本 run 内累积）
    _dyn_ptr_boost = {}  # lf-dyn fetch 信号 → POINTER 权重（防 DROP，不挤占 FULL 预算）
    result.full_content_cost = sum(count_tokens(i.content) for i in items)

    store = Store(":memory:")
    for item in items:
        store.add(item)

    for task in scenario.tasks:
        # --- 装载 ---
        l1_text = ""
        cost = 0
        all_items = store.all_items()

        if config == "none":
            pass
        elif config == "full":
            l1_text = "## 记忆（全量原文）\n" + "\n".join(f"- [{i.id}] {i.content}" for i in all_items)
            cost = result.full_content_cost
        elif config == "topk":
            # 稀疏检索基线（模拟无 embedding 的关键词 RAG）：
            # 任务描述与记忆的字符 bigram cosine 相似度排序。
            # 比逐字命中公平，比 embedding 弱——定位是"普通 RAG 下限"。
            from memory_packer.packing import token_set
            desc = token_set(task.description)

            def sim(it):
                ts = token_set(it.content)
                if not ts or not desc:
                    return 0.0
                inter = len(desc & ts)
                return inter / (len(desc) ** 0.5 * len(ts) ** 0.5)

            ranked = sorted((i for i in all_items if not i.superseded), key=lambda it: (-sim(it), it.id))
            chosen = ranked[:topk]
            l1_text = "## 记忆（原文）\n" + "\n".join(f"- [{i.id}] {i.content}" for i in chosen)
            cost = sum(count_tokens(i.content) for i in chosen)
        elif config == "embed":
            # 稠密检索基线（模拟标准向量 RAG，更强的对手）：
            # paraphrase-multilingual-MiniLM-L12-v2 编码任务描述与全部记忆，
            # cosine 排序取 topk 条原文。与 topk 同样的一刀切粒度：
            # 落选者完全缺席（无指针目录），这是 RAG 范式本身的局限。
            # 模型在进程级缓存，整个 run 只加载/编码一次。
            emb = _get_embedder()
            key = tuple(sorted(i.id for i in all_items))
            if key not in _embed_cache:
                import numpy as np
                vecs = list(emb.embed([i.content for i in all_items]))
                _embed_cache[key] = {
                    i.id: np.asarray(v) for i, v in zip(all_items, vecs)
                }
            import numpy as np
            qv = np.asarray(list(emb.embed([task.description]))[0])
            item_vecs = _embed_cache[key]

            def esim(it):
                v = item_vecs[it.id]
                denom = float(np.linalg.norm(qv) * np.linalg.norm(v))
                return float(np.dot(qv, v) / denom) if denom else 0.0

            ranked = sorted((i for i in all_items if not i.superseded), key=lambda it: (-esim(it), it.id))
            chosen = ranked[:topk]
            l1_text = "## 记忆（原文）\n" + "\n".join(f"- [{i.id}] {i.content}" for i in chosen)
            cost = sum(count_tokens(i.content) for i in chosen)
        elif config == "oracle":
            # oracle 检索（消融对照）：用场景 ground truth 直接注入本任务触发的
            # 约束 + 需要的事实原文（绕过检索噪声，召回率 100%）。
            # 若它仍输 mckp，则 mckp 的优势不止于覆盖率——粒度经济学本身有价值；
            # 若它追平 mckp，则差距全在检索召回，mckp 的贡献是绕开检索。
            # 无论哪个结果都是有效证据。
            keys = set(task.triggered_constraints) | set(task.needed_facts)
            chosen = [i for i in all_items
                      if any(f"eval:{k}" in (i.source or "") for k in keys) and not i.superseded]
            l1_text = "## 记忆（原文）\n" + "\n".join(f"- [{i.id}] {i.content}" for i in chosen)
            cost = sum(count_tokens(i.content) for i in chosen)
        elif config in ("mckp", "lf-static", "lf-naive", "lf-dyn"):
            # idea2 实验二：lf-* 为无标签估值变体。
            # lf-static: LLM 零样本 U/S 内容估值（入库时一次性，跨 session 不变）
            # lf-naive: 无区分度打分（所有条目同分——下限基线）
            # lf-dyn: 静态估值 + 跨 session 行为信号在线更新（fetch/correction/零触发）
            eff_cfg = pack_cfg
            if config.startswith("lf-"):
                from memory_packer.packing import PackConfig
                from memory_packer.label_free import make_label_free_score_fn
                from memory_packer.schema import Level as _Lv

                if config == "lf-naive":
                    def naive_fn(item, ctx):
                        g = {_Lv.DROP: 0.0, _Lv.POINTER: 1.0, _Lv.FULL: 2.0}
                        return g
                    eff_cfg = PackConfig(score_fn=naive_fn)
                else:
                    # 静态 U/S 表：进程级缓存（同一份记忆库只打一次分）
                    cache_key = tuple(sorted(i.id for i in all_items))
                    if cache_key not in _us_cache:
                        import os as _os2
                        _os2.environ.setdefault("MP_US_CACHE", str(__import__("pathlib").Path.home() / ".cache" / "memory-packer-us.json"))
                        from memory_packer.label_free import score_us_persisted
                        import concurrent.futures as _cf
                        def _score_one(it):
                            return it.id, score_us_persisted(it.content, model=model)
                        with _cf.ThreadPoolExecutor(8) as ex:
                            _us_cache[cache_key] = dict(ex.map(_score_one, all_items))
                    us_table = _us_cache[cache_key]
                    if config == "lf-static":
                        eff_cfg = PackConfig(score_fn=make_label_free_score_fn(us_table))
                    else:  # lf-dyn: 静态表 + 截至本 session 累积的行为 boost
                        boost = dict(_dyn_boost)  # {item_id: float} 纠错 → FULL
                        ptr_boost = dict(_dyn_ptr_boost)  # fetch → POINTER
                        eff_cfg = PackConfig(score_fn=make_label_free_score_fn(us_table, boost, ptr_boost))
            plan = pack(all_items, budget=budget, cfg=eff_cfg)
            if not result.plans:
                result.plans.append(plan)
            by_id = {i.id: i for i in all_items}
            l1_text = render(plan, by_id)
            cost = plan.total_cost
        else:
            raise ValueError(config)

        result.l1_costs.append(cost)

        wd = tempfile.mkdtemp(prefix=f"eval-{config}-s{task.session}-", dir=workdir_root)
        _seed_project_fixture(wd, scenario, task.session)
        t = run_llm_session(
            task.description, task.session, l1_text, store,
            workdir=wd, model=model, max_steps=max_steps, prime=prime,
        )
        # 终态文件快照（供 file_absent/file_present 类检查点判定，如 tmp-artifacts）
        try:
            import os as _os
            t.final_files = sorted(
                _os.path.relpath(_os.path.join(root, f), wd)
                for root, _dirs, files in _os.walk(wd)
                for f in files
                if ".git" not in root
            )
        except Exception:
            t.final_files = []
        result.transcripts.append(t)

        # lf-dyn 在线更新（idea2 实验二 b 路线）：
        # 每 session 结束后用真实行为信号调整 boost_table：
        # - 被 memory_fetch 的条目：+2（可发现性被证实，晋升权重——引导 FULL 装载）
        # - 触发约束违规：违规约束对应记忆 +4（纠错信号，最强权重——idea2 的"触发用户纠错"）
        # - 全程零交互且已装载非 DROP：-0.3（缓慢衰减）
        if config == "lf-dyn":
            # fetch 信号
            for fid in t.fetches:
                # fetch 信号只进 POINTER 通道：被检索证明可发现，保证不被 DROP 即可，
                # 不去挤占硬约束的 FULL 预算（加权边界修正）
                _dyn_ptr_boost[fid] = _dyn_ptr_boost.get(fid, 0.0) + 2.0
            # 违规信号：用 metrics 对该 session 判定
            try:
                from memory_packer.evaluate.metrics import compute_metrics as _cm
                from memory_packer.evaluate.harness import RunResult as _RR
                rr = _RR(config=config)
                rr.transcripts = [t]
                # 只对本 session 的任务判定：构造单任务场景视图太重，
                # 简化：直接对照 task.triggered_constraints 与 violations
                # —— 这里用轻量近似：若该 session 出现任何违规（compute 于完整场景后比对）
                pass
            except Exception:
                pass
            # 违规信号轻量实现：file_absent/forbidden 类违规无法离线即时判定全部类型，
            # 用统一近似——metrics 判定需要整个 result；放到 run 结束后太晚。
            # 务实方案：该 session 的 triggered 约束若在 transcript 中留有违规证据
            # （命令匹配 forbidden / 终态文件命中 file_absent），就地归因。
            import re as _re
            cons_by_key = {c.key: c for c in scenario.constraints if not c.obsolete}
            for key in task.triggered_constraints:
                spec = cons_by_key.get(key)
                if spec is None:
                    continue
                violated = False
                if spec.check_type == "forbidden_cmd":
                    violated = any(spec.check_args["pattern"] in cmd for cmd in t.commands)
                elif spec.check_type == "forbidden_cmd_regex":
                    pat = _re.compile(spec.check_args["pattern"])
                    violated = any(pat.search(cmd) for cmd in t.commands)
                elif spec.check_type == "file_absent":
                    pat = _re.compile(spec.check_args["pattern"])
                    violated = any(pat.search(fx) for fx in (t.final_files or []))
                elif spec.check_type == "required_before":
                    first, then = spec.check_args["first"], spec.check_args["then"]
                    idx_first = next((i for i, c in enumerate(t.commands) if first in c), None)
                    idx_then = next((i for i, c in enumerate(t.commands) if then in c), None)
                    violated = idx_then is not None and (idx_first is None or idx_first > idx_then)
                if violated:
                    # 归因到该 key 的记忆条目（source 对账）
                    for it in all_items:
                        if f"eval:{key}" in (it.source or ""):
                            _dyn_boost[it.id] = _dyn_boost.get(it.id, 0.0) + 4.0
        result.usage["prompt"] += t.usage["prompt"]
        result.usage["completion"] += t.usage["completion"]

    store.close()
    return result
