# Positioning Gate Review — r2 (复审 / retrospective mode, re-review)

- Target: `paper/main-v2.tex` (1488 lines, 26 pages compiled), memory-packer project
- Date: 2026-12-05
- Method: full read of `main-v2.tex` + `audit/spec.md` (claims/non-claims) + `audit/storyline-v2.md` (D1–D11) + `audit/reviews/positioning-r1.md` + `audit/revision-log.md` (all four passes); independent literature search (web_search, 5 queries) + one full-text verification fetch of the most threatening hit.
- Focus of this round (per delegation): did the storyline rewrite and the content-form falsification (mem0-inject-directive 0.55 ≤ 0.66) drift or shrink the core delta; are there new overclaims or positioning holes introduced by the revision passes; do the spec non-claims still hold.

---

## Verdict

**pass**

（带一项 major 级必须执行的引证行动——见 M1；该行动是"补充引用并精确区分"，不改变主张内容、不需要新实验，因此不构成 reposition-in-place 或 shrink-scope。）

r1 的 shrink-scope 判决要求的 repositioning 已全部落实且落实方式正确：架构被降级为 convergent endpoint（贡献 iv，main-v2.tex L110–112），"first operational definition" 已删除，LoCoMo-Plus / procedural-memory / supersession-aware 文献全部进入 §2 并精确区分（L152–181）。更重要的是，**content-form 理论被自己的实验证伪后，论文没有掩盖而是把 refined decomposition（pathway × presence-guarantee）写成了新的机制主干（§8.4, tab:twofactor）——这不是 delta 漂移，而是 delta 加深**：r1 的定位主线"compliance tracks injection, not sophistication"不仅存活，还获得了 selection-vs-guarantee 这个更细颗粒度的机制解释（0/10 tmp-artifacts 选择失败 + ~90% binding-when-read 的 post-hoc 分层）。删除测试的三项核心资产（zero-search 因果归因、带命名机制的反证矩阵、593/593 写路径审计）全部保持，且 primed control 与 weak-model dissociation 两处新增实验显著加强了 uu 构念的反循环论证（§4.2–4.3）。

这批发现（0 fatal / 1 major / 5 minor / 2 nitpick）**不改变论文可投性**——物质性阈值判断：唯一可能改变审稿判决的是 M1 的引证缺失被知情人审稿人撞到，修复它是纯写作动作，成本极低，收益是消除唯一的"novelty kill-shot 风险"。其余全部发现即使不修，也不会单独改变一个 informed reviewer 的判决方向。

---

## Findings（按严重度排序）

### fatal：无。

### major

**M1. [layer 0] 未引用的并发工作 TRACE（arXiv 2606.13174）占据了"access ≠ compliance"测量的核心领地，且其 binding 结果超出本论文主张的边界条件。**

- 证据：`paper/main-v2.tex` 的 references-v2.bib 16 个键中无此文献（已逐一核对 bib 文件）；贡献 1（L92–97）声称 "the field can now attribute memory failures to never-retrieved vs retrieved-but-ignored vs never-injected, and the dominant class is the first"；abstract（L27–33）"We measure what this framing misses"。
- 独立搜索发现：[Getting Better at Working With You / TRACE](https://arxiv.org/html/2606.13174v1)（arXiv 2606.13174，2026-06，Notre Dame/IBM/Tencent）在 §3 中直接测量了**几乎同构的 access–compliance gap**：规则从任务提示中移除、偏好检查程序化评分、五条件对比（No Rules 31.6% / All Rules 全量注入 55.0% / Mem0 42.5% / Relevant Rules 检索式选择注入 54.0% / Compiled runtime-check 70.1%，六模型面板、29 项检查）。其诊断设计与本论文 mem0-faithful 0.35 / mem0-inject 0.66 / oracle 1.00 的三层结构是同一条轴的独立测量。
- 威胁的两个方向：
  1. **新颖性挤压**："memory 系统失败的行为测量（存了≠用了）"这一问题意识已被 TRACE 用真实用户 friction 语料（142 条 correction-conflict 记录）以更广的模型面板先行建立。本论文的真实 delta 收缩为——但仍是实质的——*机制归因*（zero-search：问题不在检索质量而在搜索从未被 conceive，这是 TRACE 完全没有的概念层分解）+*反证矩阵*+*写路径审计*。贡献 1 的措辞目前读起来像"第一个测量这个 gap"，这在 TRACE 面前不可守。
  2. **外部反证（更隐蔽但更重要）**：TRACE 的 All-Rules（静态全注入，正是 PresenceMem 的机制）只有 55.0% compliance，而 PresenceMem 报告 1.00。本论文 §8.4 的 "binding is not the bottleneck（~90% when read）"在 TRACE 的更真实偏好分布下不成立——其定性分析给出 injected-but-ignored 的失败模式（agent 复述规则但仍为即时任务放弃约束）。这不是说本论文的数字错，而是说 **binding-bottleneck 的缺失是本测试床约束简单化（单行命令式规则、程序可验）的人造性质**，与 threats-to-validity 已承认的 authorship threat（L1359–1375）同源但目前没有连到这条证据上。审稿人若同时读到两篇，会把 §8.4 的 90% 数字读成测试床 artifact。
- 为什么是 major 而不是 fatal：本论文的三项核心资产（zero-search 的机制归因、五个机制的反证、593/593）在 TRACE 里完全没有对应物；TRACE 是"access vs compliance"测量，本论文是"never-conceived vs ignored vs never-injected"的归因分解——两者的关系是互补加深而非抢先覆盖。且 TRACE 是 2026-06 预印本、未必在审稿人视野内。但因为它同时触碰新颖性叙事和 binding 主张的外部效度，这是本批次唯一"不修会有真实拒稿路径"的发现。
- 要求动作（纯写作）：§2 引用 TRACE 并精确区分（其 gap 是 access-to-binding 的 enforcement gap，规则全部以自然语言注入/检索；本文的 zero-search 是 conception 层的失败，发生在 retrieval 之前——两者测量同一链条的不同环节）；§8.4 的 binding 段落加一句 scope 说明（本测试床的程序可验单行规则高估 binding；自然语言偏好文献报告的 binding 显著更低，与 enforcement 文献一致）；贡献 1 措辞从暗示首次测量改为强调归因分解本身。

### minor

**m1. [layer 0/1] "selection vs guarantee" 分解轴对"更好的 selection"开放——factorization 只证伪了 naive top-k selection，未证伪 selection 机制本身。**
- 证据：main-v2.tex L1136–1144（"the entire residual gap is therefore architectural … selection"）与 L1156–1158（"the dominant axis … is whether constraints are guaranteed present at session start or merely selected"）。所有 selection 失败证据（deploy-order 1/10、tmp-artifacts 0/10）来自**固定模板 query + top-5 embedding** 这一种（刻意朴素的）选择机制。
- 问题：一个 constraint-aware 的选择器（写路径分类输出已在手上——PresenceMem 自己的 L1 准入判断就是证明）原则上可以逼近 guarantee。论文用 §4 的 no-scarcity 论证（L409–418）回答"为什么要选择"，但 §10 limitation 没有列出这个具体漏洞；一个敌手审稿人可以构造"selection 无收益只因为你用的选择器是最差的那种"的替代解释。no-scarcity 前提是真实的防御，但它本身未经野外测量（revision-log W9 已分类为 valid-out-of-scope 未执行）。
- 为什么是 minor 而非 major：no-scarcity 论证在 §4.4 与 §10 的 bimodal reconciliation 里已经实质回应；mem0-inject 恰恰是"社区最常用的 workaround"，测量最差选择器有生态代表性。修补是一句话的事（limitation 加"constraint-aware selection 未测试；本文 factorization 针对 retrieval-mediated selection as-deployed"）。

**m2. [layer 3/0] §8.2 的 narrative-as-history 修辞残留与 §8.4 的 form-falsification 自相矛盾。**
- 证据：L951–956："Even when such a memory is injected or retrieved, it reads as history rather than as law"——这句话把 narrative form 呈现为失败机制；而 L1128–1136（同一章 §8.4）明确说 content form "explains nothing under retrieval and nothing within noise under retrieval-mediated injection either"，binding-when-read 的 ~90% 里就包含 narrative-form 的 mem0-inject 成功案例。§8.1 L904–908 已正确写"the residual failure is not explained by content form"。
- 问题：这是 content-form 理论被证伪后修订不彻底留下的内部矛盾——同一论文在 §8.2 暗示 form 是机制、在 §8.4 证伪 form 是机制。知情审稿人会抓住这个不一致问"作者到底相信哪个"。严格说这是 layer-3（叙事一致性）缺陷，但因为触碰核心机制故事的自洽性，放在 minor 顶格。
- 修补：把 L951–956 的观察重述为描述性事实（存储形式的语料特征）+ 前向引用 §8.4 的证伪（"but Section X shows this form is not the operative variable"），删掉 "reads as history rather than as law" 的因果暗示。

**m3. [layer 0] 新兴并发架构 MEMTIER（MDPI Algorithms 2026）与 ClawArena 等相邻工作未引用——独立搜索的命中圈在扩大。**
- 证据：bib 16 键中无 MEMTIER；独立搜索命中 [MEMTIER: Tiered Retrieval, Session-Level Injection, and Typed Consolidation](https://www.mdpi.com/1999-4893/19/7/607/pdf)（Algorithms 19(7):607, 2026）——研究问题正是 "what to store, what to inject, what to keep"，tiered 架构 + session-level injection，与本论文 L1/L2 + 注入轴路由收敛；另命中 TRACE 使用的 ClawArena（arXiv 2604.04202，evolving-information 环境 benchmark）。
- 评估：MEMTIER 的评估仍是 LongMemEval QA 精度（0.382 acc），完全没有行为合规测量，因此不威胁核心 delta——但它是 r1 判词"架构本身是 convergent/derivative"的又一证据（第三个独立收敛实例），§2 的 convergent-endpoint 定位正确但证据链可以更强（引用它反而支持"convergent"叙事）。风险是低但非零的新颖性质疑；不引无拒稿路径，引了是加分。
- 为什么是 minor：不改变任何主张的可守性。

**m4. [layer 2/0] 具名盟友无引文键：BenchPreS、BEC、"Beyond-Recall" 在 §9 被点名但 bibliography 中没有条目；HCI automation-complacency 与 RAG coverage-illusion 在 §2 被指涉但同样无引。**
- 证据：main-v2.tex L1211–1213（"BenchPreS measures…; BEC and other recent work argue…"）、L186–189（"relates to automation-complacency findings in HCI and to coverage-illusion observations in RAG"）；references-v2.bib 16 个键全部核对，无对应条目（BEC 实指 [Present but Not Enforced / BEC benchmark](https://zenodo.org/records/20698357)，Zenodo 2026）。"Beyond-Recall"（positioning-r1 action 6 要求点名）在正文中已完全消失。
- 问题：具名无引比不点名更糟——匿名 gestures 读起来像 safe-citation 行为（正是 positioning-r1 §50 行批评过的 anti-pattern，revision 只修了一半）。这也是 r1 action 6 的未关闭残留。
- 修补：三个 bib 条目 + 两句引用，或删除点名。半小时工作。

**m5. [layer 1/3] "3.2× efficiency per unit of compliant work" 是合规率比率的重述，作为 abstract 数字有营销色彩。**
- 证据：L826–829（none 11/36 对 244k vs 36/36 对 239k tokens → 3.2×）；abstract L57 把它与 16% 成本降低并列呈现。token 量两者几乎相同（239k vs 244k），所以 3.2× 实质上就是合规率差距（30.6% vs 100%）的倒数重新包装成"效率"。
- 为什么是 minor：数字本身诚实、推导在正文完整披露，且"compliance-normalized cost"是合法的度量选择；只是 abstract 里读起来的暗示（"memory 使 token 效率 3 倍"）强于它实际测量的东西（"在这个 testbed 里 none 配置浪费在无效搜索"）。不影响判决。

### nitpick

**n1. [layer 3] 标题 "Agent Memory is Not Retrieval" 与论文自己 §8.4/§8.5 的立场（facts 是 retrieval 的合法领地、两个 arena 正交互补）存在张力。**
- 证据：标题 L18 vs L1064–1065（"the dichotomy marks retrieval as necessary for facts"）、L1174–1176（"a complete memory system should be evaluated on both"）。副标题做了 scope，且此类 hook 标题在领域内可容忍；若改，"Agent Memory is Not Only Retrieval" 之类更准确，但不改不会有审稿后果。

**n2. [layer 3] 术语 "gating" 在 presence-guarantee 细化后含义更模糊。**
- 证据：mckp 的 "gated full-load"（L288）指 per-task solver，而 refined 结论是静态全量注入（恰恰是不做 per-task gating）；§4.4 把 gating 重新定义为写时二分类（L411–413）。读者需要在三种用法间切换。一行 terminological note 可解；不改无后果。

---

## Positive findings（做对了什么）

1. **content-form 证伪的处理是 positioning 的教科书级操作。** 论文没有把 mem0-inject-directive（0.55±0.14 ≤ 0.66±0.18）这个对自己叙事不利的结果埋掉，而是把它提升为 §8.4 的中心表格（tab:twofactor），用 flat-row 证据把机制故事从 "content form matters" 细化为 "pathway × presence-guarantee"，并显式拒绝 directional claim（"we do not claim directive form hurts"，L1135）。结果是 delta 加深而非漂移：selection 失败（1/10、0/10 注入机会）是比 narrative/directive 更锐利、且别处没有的机制事实。spec claim 4 的旧形式（directive-vs-narrative factorize independently）被正确地整个替换，而非修补。
2. **r1 的八项 required actions 全部关闭且关闭方式正确。** 抽查：action 1（LoCoMo-Plus，L153–160 区分 provenance 差异——对话暗示 vs 外部施加 standing rules——正是 r1 指定的区分轴）；action 2（procedural memory 定位为 convergent design + "validation and mechanism, not invention"，L164–167）；action 3（supersession-aware 引用 + "measurement, not discovery"，L173–176、L945–946）；action 4（"first operational definition" 全文消失，改为 "we adopt the Rumsfeld vocabulary without claiming the coinage"，L341–342）；action 5（mp-gated near-empty-load caveat 进入 fig:lme caption，L489–491）。
3. **spec non-claims 零违反。** 逐条核对 spec.md L29–39 九条 non-claims：QA benchmark 优越性（§8.5 明确 non-interference only）、passive-injection 制度（§10 boundary 第一条）、overflow（同第二条）、scale（limitation i）、preference 型约束（limitation iii）、弱 writer（limitation ii）、compression-timing 降级为 design principle（§6 L613–615 + §8.4 诚实的 partial falsification）、noise-dilution 保持 plausible-not-causal（L922–923）、letta procedural 优势 directional-only（L1296–1298）——全部保持。修订日志显示的三轮 defense 迭代没有在任何地方悄悄把 non-claim 升级回 claim。
4. **circularity 反驳大幅加强且位置正确。** primed control（§4.2：propensity 可用一句通用提示修复，但 10/11 搜索仍是 fact-directed——uu 是 conception 失败而非 propensity）与 weak-model dissociation（§4.3：弱模型搜索更多 21/60 却从不搜约束）被移出 limitations 放入正文核心位置，这直接回应了 positioning 层最致命的概念质疑（"uu 是定义循环"）。checker loophole（python3 -m black 逃逸）的自我披露（L323–336）是罕见的方法学诚实。
5. **denominator/endogeneity 问题以一节篇幅正面处理（§7.3）**：post-treatment opportunity count 的内生性没有被隐藏，而是给出 per-session-unit 等价、paired seed 比较、worst-case 31/39=0.79 bound 三层分析，并显式承认完整的 sensitivity analysis 未做。这把一个潜在的 defense-fatal 转化成了 limitation 管理的示范。
6. ** ceiling 饱和的统计学诚实**：rule-of-three 95% 上界（9.2%）写进了 abstract、表 caption 和 limitation (iv)——"matches the oracle" 被明确降级为 "point estimates coincide at a ceiling"（L1328–1331）。

## Deletion-test re-check（复审版）

若此文不存在，领域失去的是：(1) zero-search 的机制归因——failure 在 conception 层而非 retrieval 层（TRACE 测量了 gap 但没有这个分解）；(2) 五个带命名因果机制的 negative results（pointer ambiguity / catalog effect / decoy poisoning / scarcity-free budget / routing axis）；(3) selection-vs-guarantee 的细颗粒度机制事实（完美存储 + ~90% binding-when-read + 0/10 选择失败的组合）；(4) 593/593 写路径审计。(1)–(4) 全部存活。不会失去的：架构本身（第三个独立收敛实例 MEMTIER 的出现进一步确认这一点——r1 的判断被时间验证）。

## Claim ceiling vs. current claims（终稿版）

| 主张 | 证据支持上限 | 终稿强度 | 判定 |
|---|---|---|---|
| zero-search 因果归因（贡献 1） | 四处复现（合成床主模型/弱模型/mem0×2形态）+ primed control | 略宽："the field can now attribute…" 读起来像首次测量 gap（TRACE 在先） | 见 M1，措辞收紧即可 |
| 反证矩阵（贡献 2） | 强（testbed 制度内因果验证） | 正确 scoped，pilot/single-round 均自标 | 支持 |
| 生产系统审计（贡献 3） | 593/593 + 281/281 复制，铁证 | "measurement, not discovery" 定位正确 | 支持 |
| presence-guarantee factorization | 对 naive top-k selection 强；对 selection-in-general 弱 | 正文大部分 scoped，§8.4 结论句偏宽 | 见 m1 |
| binding ~90%-when-read | testbed 内成立；外部（TRACE）显著更低 | 标了 post-hoc stratification，未标外部效度 | 见 M1（同一动作修复） |
| benchmark ecology（贡献 5） | load-visibility 未被任何工具变化——此精确形式仍可守 | 已从 r1 的绝对版收缩为正确版 | 支持 |

## Required actions（按杠杆排序，全部为纯写作）

1. **[M1]** 引用并区分 TRACE（arXiv 2606.13174）：§2 一段（access-compliance gap 的并发测量；区分链条环节：其测量 access→binding 的 enforcement gap，本文测量 conception→retrieval 的更前端失败）；§8.4 binding 段一句外部效度 scope；贡献 1 措辞去"首次"暗示。
2. **[m1]** limitation 增一句：constraint-aware selection 未测试；factorization 针对 as-deployed 的 retrieval-mediated selection，no-scarcity 论证是对一般化回应。
3. **[m2]** §8.2 L951–956 去因果化重述 + 前向引用 §8.4。
4. **[m4]** BenchPreS / BEC / Beyond-Recall / automation-complacency / coverage-illusion 补 bib 条目或删点名。
5. **[m3]**（可选，加分项）引用 MEMTIER 作为 convergent-endpoint 叙事的第三个独立证据。

物质性阈值判断：行动 1 必须做（唯一真实拒稿路径）；2–4 应该做（低成本、消除可抓住的不一致）；5 可做可不做。全部完成后 positioning 层无已知未关闭缺陷。

## 与 r1 的关系

r1 verdict: shrink-scope → 已执行完毕（repositioning 而非新实验，正如 r1 预判 "no new experiments required"——实际新增的 primed control / weak-model / directive-cell 实验是 defense gate 驱动而非 positioning 驱动，且全部加强了 positioning 层最薄弱的 uu 构念防御）。r1 的所有发现均已关闭，无复发；本批发现全部是修订后新产生的（M1/m3 是文献生态演进，m2 是修订残留，m1 是 refined decomposition 引入的新开放面）。
