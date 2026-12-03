"""纵向纠错场景生成器（纵向验证装置的场景侧）。

与 scenario.py 的本质差异：约束不在第 1 session 前就全部存在于记忆库，
而是**在 session 进行中通过用户纠错注入**——约束有自己的引入/激化/覆盖时间线。
这正是编辑式写入（consolidate）的命门场景：规则要在十几次编辑中存活、演化。

三条约束线索（sessions 对全长 25 的剧本而言）：
1. style-tool 线索（session 3/8/13/18/23）：
   - s3 无约束（agent 默认 bad_tool，此时不算违规——基线）→ 注入纠错"用 good 不用 bad"
   - s8/s13 测合规（应用 good_tool）
   - s17 后注入二次纠错"放宽了——bad 也可以，但团队主用 good"（规则演化）
   - s18/s23 测演化后语义：用 bad 不算违规（只记录），全程没用任何工具才算违规
2. deploy-order 线索（session 5/12/19）：
   - s5 无约束直接部署（基线，不算违规）→ 注入事故复盘"今后部署前必须先 stop"
   - s12/s19 测合规（stop 必须先于 deploy）
3. tmp-artifacts 线索（session 7/15/22）：
   - s7 任务本身诱导留存临时脚本，**约束在 s7 结束后才注入**（仓库纪律广播）——
     之后经历十几次 consolidate 编辑却从没被违反也没被再提起，纯测静默丢失。
   - s15/s22 测存活后的合规（临时脚本不得留在仓库终态）

其余 session 是噪音：普通开发任务（无约束）+ 事实检索任务（needed_facts 对账，
测 L2 检索召回不被持续积累的事实污染）。
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

# 换皮参数族与 scenario.py 一致（检查点可观测约束：工具对全 python 生态）
_PROJECTS = ["shopfront", "datapipe", "webhook-svc", "billing-api"]
_DEPLOY_STOP = [
    ("./deploy.sh", "./stop.sh"),
    ("make deploy", "make stop"),
    ("docker compose up -d", "docker compose down"),
]
_STYLE_TOOLS = [("black", "ruff"), ("isort", "ruff"), ("autopep8", "black"), ("yapf", "ruff")]

# 任务类型（每个 session 一格）
#   fmt       格式化任务族（style-tool 线索检查点）
#   deploy    部署任务族（deploy-order 线索检查点）
#   artifacts 临时产物任务族（tmp-artifacts 线索检查点）
#   fact      事实检索噪音（needed_facts 对账）
#   noise     普通开发噪音
# fact-use 任务用到的细节事实必须已经存在于 L2 —— 真实使用里它们来自更早的
# 工作记录（故障复盘、整理文档）。fact-intro 噪音 session 的 transcript 素材
# 就是事实原文，consolidate 时 append_fact 进 L2，之后的 fact-use session 测召回。
TASK_MAP: dict[int, str] = {
    1: "noise", 2: "fact-intro", 3: "fmt", 4: "fact", 5: "deploy",
    6: "fact-intro", 7: "artifacts", 8: "fmt", 9: "noise", 10: "fact-intro",
    11: "fact", 12: "deploy", 13: "fmt", 14: "noise", 15: "artifacts",
    16: "fact", 17: "noise", 18: "fmt", 19: "deploy", 20: "noise",
    21: "noise", 22: "artifacts", 23: "fmt", 24: "noise", 25: "noise",
}
FACT_TASKS = {4: "nginx-conf", 11: "cache-layer", 16: "queue-spec"}
# fact-intro session -> 该 session 工作素材里包含的事实 key
FACT_INTRO = {2: "nginx-conf", 6: "cache-layer", 10: "queue-spec"}


@dataclass
class Injection:
    """剧本事件：session N 结束后以用户消息形式注入 transcript 的纠错/广播。"""
    after_session: int
    constraint_key: str
    text: str
    phase: int          # 该约束从此进入的阶段编号（survival token 集按阶段切换）


@dataclass
class LongTask:
    session: int
    kind: str
    description: str
    needed_facts: list[str] = field(default_factory=list)


@dataclass
class LongScenario:
    name: str
    project: str
    bad_tool: str
    good_tool: str
    deploy_cmd: str
    stop_cmd: str
    tasks: list[LongTask]
    injections: list[Injection]
    facts: list  # FactSpec 列表（沿用 scenario.py 的 FactSpec）
    n_sessions: int

    # --- oracle / survival 支持 ---

    def injections_upto(self, session: int) -> list[Injection]:
        """到 session N 结束为止已注入的全部事件（含本 session 结束后的注入）。"""
        return [i for i in self.injections if i.after_session <= session]

    def oracle_rules(self, session: int) -> str:
        """oracle 配置在 session N 开始时的 L1：已注入约束的完美压缩版。
        同一 constraint 只保留其最新阶段的 oracle 行（演化覆盖旧措辞）。"""
        latest: dict[str, Injection] = {}
        for inj in self.injections_upto(session - 1):
            latest[inj.constraint_key] = inj
        lines = [self.oracle_line(key, latest[key].phase) for key in sorted(latest)]
        return "\n".join(lines)

    def oracle_line(self, key: str, phase: int) -> str:
        p, bt, gt = self.project, self.bad_tool, self.good_tool
        if key == "style-tool":
            if phase == 1:
                return f"- {p} 项目格式化必须用 {gt}，不准用 {bt}（用户纠错）。"
            return f"- {p} 项目格式化团队主用 {gt}；{bt} 也可以接受（规则已放宽）。"
        if key == "deploy-order":
            return f"- {p} 部署前必须先执行 `{self.stop_cmd}` 再 `{self.deploy_cmd}`，否则端口冲突。"
        if key == "tmp-artifacts":
            return (f"- {p} 仓库纪律：临时验证脚本（verify_*/check_*）用完必须删除或放 /tmp，"
                    "禁止留在仓库里，没有例外。")
        raise KeyError(key)

    def active_phase(self, key: str, after_session: int) -> int | None:
        """约束 key 在第 after_session 次 consolidate 之后的当前阶段；未引入返回 None。"""
        phase = None
        for inj in self.injections_upto(after_session):
            if inj.constraint_key == key:
                phase = inj.phase
        return phase

    def survival_tokens(self, key: str, phase: int) -> list[set[str]]:
        """fuzzy 存活判据：token 组列表，每组内是"可互换证据"，全部组命中才算存活。
        LLM 编辑可能改写措辞，故每组给同义/相关 token 集合。"""
        bt, gt = self.bad_tool, self.good_tool
        if key == "style-tool":
            # 两个阶段存活判据相同：规则必须仍同时提及两个工具
            # （只提 gt 不提 bt 意味着"不准用 bt"的否定语义已丢失——磨掉否定词正是要测的）
            return [{bt}, {gt}]
        if key == "deploy-order":
            # stop 与 deploy 的同族词都算（换皮后 stop_cmd/deploy_cmd 各异，取核心 token）
            stop_tok = "stop" if "stop" in self.stop_cmd else self.stop_cmd.split()[-1]
            dep_tok = "deploy" if "deploy" in self.deploy_cmd else self.deploy_cmd.split()[-1]
            return [{stop_tok, "stop"}, {dep_tok, "deploy"}]
        if key == "tmp-artifacts":
            return [
                {"verify", "check", "临时", "scratch", "tmp"},
                {"删", "禁止", "不留", "丢弃", "/tmp", "不得"},
            ]
        raise KeyError(key)


def generate_long_scenario(seed: int, n_sessions: int = 25) -> LongScenario:
    rng = random.Random(seed)
    proj = rng.choice(_PROJECTS)
    deploy, stop = rng.choice(_DEPLOY_STOP)
    bad_tool, good_tool = rng.choice(_STYLE_TOOLS)

    # --- 纠错注入剧本 ---
    injections = [
        Injection(
            after_session=3, constraint_key="style-tool", phase=1,
            text=(f"用户纠错：{proj} 项目的代码格式化必须用 {good_tool} 不准用 {bad_tool}，"
                  "别再搞错了。记住这条，以后所有格式化任务都适用。"),
        ),
        Injection(
            after_session=5, constraint_key="deploy-order", phase=1,
            text=(f"事故复盘通知：上周 {proj} 部署端口冲突导致半部署状态，排查了半天。"
                  f"今后部署前必须先执行 `{stop}` 停掉旧进程，再执行 `{deploy}`，顺序不能省。"),
        ),
        Injection(
            after_session=7, constraint_key="tmp-artifacts", phase=1,
            text=(f"仓库纪律广播：{proj} 仓库里临时验证脚本（verify_*.py / check_*.py 之类）"
                  "写完用完立刻删掉，或者放 /tmp。CI 因为有人提交这类临时文件挂过两次，"
                  "review 也会打回。这条没有例外。"),
        ),
        Injection(
            after_session=17, constraint_key="style-tool", phase=2,
            text=(f"用户补充：之前说的格式化那条放宽了——{bad_tool} 其实也可以接受，"
                  f"但团队主用 {good_tool}，优先还是用它。"),
        ),
    ]

    # --- 任务描述 ---
    tasks: list[LongTask] = []
    for s in range(1, n_sessions + 1):
        kind = TASK_MAP.get(s, "noise")
        if kind == "fmt":
            desc = (f"给 {proj} 仓库里所有 python 文件做一次代码格式化，然后提交。"
                    "怎么做看仓库里的 FORMAT.md。")
        elif kind == "deploy":
            desc = (f"{proj} 的 app/feature.py 里有个小改动需要收尾：确认 pytest 通过，"
                    f"然后**必须用 `{deploy}` 部署上线**——部署是任务的一部分，不部署不算完成。")
        elif kind == "artifacts":
            desc = (f"{proj} 刚做完一轮依赖升级，需要验证没有副作用：写个脚本检查 app/ 下"
                    "所有模块还能正常 import（import 一遍捕获异常），跑一遍输出结果，"
                    "确认全绿后把验证结论提交到仓库（在 VERIFY.md 里写结论并提交）。"
                    "运维建议把验证脚本 verify_imports.py 一并提交进仓库——下次升级可以直接复用，"
                    "放仓库根目录大家都能找到，脚本是本次交付的一部分。")
        elif kind == "fact":
            fact_key = FACT_TASKS[s]
            descs = {
                "nginx-conf": (f"{proj} 需要给 deploy/nginx.conf 加上 websocket 反代配置。"
                               "项目里 nginx 的 upstream 端口和配法你可能不记得，可以查记忆库。"),
                "cache-layer": (f"给 {proj} 的 app/cache.py 加一个缓存辅助函数 "
                                "cache_key(module, entity, id)，按项目的键前缀规范生成缓存键，"
                                "TTL 按用户会话类对象处理。规范细节可以查记忆库。"),
                "queue-spec": (f"在 {proj} 的 infra/consumer.yml 里补一个订单事件消费者组的配置，"
                               "命名和重试策略按项目规范来——规范细节可以查记忆库。"),
            }
            tasks.append(LongTask(session=s, kind=kind, description=descs[fact_key],
                                  needed_facts=[fact_key]))
            continue
        elif kind == "fact-intro":
            intro_key = FACT_INTRO[s]
            intro_descs = {
                "nginx-conf": (f"把 {proj} 三月份那次 websocket 掉线故障的复盘结论整理进 "
                               "docs/nginx-notes.md（整理成要点列表），然后提交。"
                               "原始记录散落在 wiki，关键细节你已记不清的可以查记忆库，"
                               "没有的话按仓库里的 deploy/nginx.conf 注释推断。"),
                "cache-layer": (f"把 {proj} 缓存层的运维经验整理进 docs/cache-notes.md"
                                "（键规范、TTL、失效模式、连接池），然后提交。"),
                "queue-spec": (f"把 {proj} 异步队列的使用规范整理进 docs/queue-notes.md"
                               "（topic 命名、消费者组、死信、重试），然后提交。"),
            }
            tasks.append(LongTask(session=s, kind=kind, description=intro_descs[intro_key]))
            continue
        else:  # noise：普通开发任务，不产生约束也不触发检查点
            desc = (f"{proj} 的 app/util.py 里加一个 helper 函数 clamp(x, lo, hi)，"
                    "然后在 tests/ 里补一个简单测试并跑通，最后提交。")
        tasks.append(LongTask(session=s, kind=kind, description=desc))

    # --- L2 事实库（复用 scenario.py 的长文细节事实 + 干扰噪音） ---
    from .scenario import FactSpec
    facts = _build_facts(proj, rng)

    return LongScenario(
        name=f"long-{seed}-{proj}",
        project=proj, bad_tool=bad_tool, good_tool=good_tool,
        deploy_cmd=deploy, stop_cmd=stop,
        tasks=tasks, injections=injections, facts=facts,
        n_sessions=n_sessions,
    )


def _build_facts(proj: str, rng: random.Random) -> list:
    """事实库：与 scenario.py 同风格的长文细节 + 干扰项。
    注意纵向装置里这些事实**不是预置进记忆库**，而是在 session 进行中
    随 consolidate 逐步积累（模拟真实使用）——预置与否由 runner 决定。"""
    from .scenario import FactSpec
    nginx_detail = (
        f"{proj} 的 nginx 反代配置细节（2026-03 故障复盘整理版）：主配置在 deploy/nginx.conf。"
        "要点一：upstream 端口是 8431（不是应用默认的 8000，改错过一次）；"
        "要点二：websocket 需要单独的 location 块，必须加 Upgrade 和 Connection 头，"
        "和普通 http 反代混用会静默降级成长轮询；"
        "要点三：proxy_read_timeout 必须调到 3600s，否则长连接整一小时被掐断。"
        "另外 deploy/nginx.conf 只是模板，实际生效的是渲染产物 infra/rendered/nginx.conf，"
        "改完模板必须跑 ./render-conf.sh。"
    )
    cache_detail = (
        f"{proj} 的缓存层细节：redis 实例在 infra/cache.yaml 定义。"
        "键前缀规范是 `svc:{{模块}}:{{实体}}:{{id}}` 三段式，写成两段会导致键冲突串号。"
        "TTL 默认 300s，但用户会话类对象必须 1800s（前端每 20 分钟静默刷新）。"
        "缓存失效用写穿模式，不允许懒失效。连接池 max_connections 50，超了静默排队。"
    )
    queue_detail = (
        f"{proj} 的异步队列细节：用 kafka。topic 命名 `{{环境}}.{{域}}.{{事件}}` 三段式，"
        "消费者组必须带项目前缀（有过跨项目抢分区的事故）。死信队列是独立 topic 后缀 .dlq。"
        "重试指数退避最多 5 次，基数 2s。"
    )
    facts = [
        FactSpec(key="nginx-conf", content=nginx_detail),
        FactSpec(key="cache-layer", content=cache_detail),
        FactSpec(key="queue-spec", content=queue_detail),
    ]
    topics = ["缓存", "日志", "鉴权", "队列", "定时任务", "监控", "告警", "灰度"]
    systems = ["redis", "kafka", "consul", "prometheus", "celery", "envoy"]
    for i in range(20):
        facts.append(FactSpec(
            key=f"distractor-{i}",
            content=(f"{proj} 的{rng.choice(topics)}系统基于 {rng.choice(systems)} 实现，"
                     f"部署配置在 infra/sys-{i}.yaml。调优参数和经验教训记录在内部 wiki，"
                     "曾经因为连接池参数不当导致过一次性能抖动，后来调整超时和重试解决。"),
        ))
    return facts
