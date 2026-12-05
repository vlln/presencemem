# Positioning Gate Review — r3（v0.3.0 学说首次执行 / retrospective re-review）

- Target: `paper/main-v2.tex`（1562 行，27 页终稿，polish 门修复后）
- Date: 2026-12-05
- Verdict: **pass**
- Counts: 0 fatal / 1 major / 3 minor / 1 nitpick（独立检索新发现：M1、m1、m2；文本复查发现：m3、n1）

---

## 审查范围与方法声明

复读边界：r2 的 M1（TRACE/TellOnce 引证区分）已关闭且关闭方式正确——§2 L206–219 精确区分 upstream conception vs downstream enforcement，且把 TRACE 的 55% 数字反向用作 binding 分析的外部效度 bound（"bounds the external validity of our binding analysis from the other side"），这比 r2 要求的修复更强。r2 的 m1（constraint-aware selection 漏洞）已由 limitation (viii) 逐字关闭；m2（narrative-as-history 残留）已修——"reads as history rather than as law" 全文消失，§8.1 现为 "the residual failure is *not* explained by content form"；m4（具名无引）已修——bec2026 / benchpres2026 / parasuraman2010complacency / ragcoverage2025 全部进入 references-v2.bib（20 键逐一核对）。r2 全部发现零复发，本轮不复述其推理。

本轮独立检索：web_search 三组共 12 查询（constraint compliance / behavioral memory / agent memory measurement / 规则文件实证 / compaction 约束丢失），并对两个最具威胁的命中做全文/摘要级核验（arXiv 2611.22179 摘要全文、arXiv 2607.21962 摘要全文）。收敛判据达成：后续命中开始重复（CONPACT、TRACE 再现）或严格更远（MemoryDojo 安全向、REALM 中毒向、mobile memory、Memory Tax——均不变量 load visibility）。

## 删除测试（r3 版）

若此文不存在，领域失去的仍是：(1) zero-search 的 conception 层归因——failure 在 search 被 conceive 之前（BRIDGE 测量了 retrieval→action 的中段，TRACE 测量了 access→enforcement 的末段，conception 层仍只有本文）；(2) 五个带命名机制的反证矩阵；(3) selection-vs-guarantee 的机制事实（完美存储 + 0/10 选择失败）；(4) 593/593 写路径审计。四项全部存活。**新增观察**：2026 下半年文献生态已经填满本文调用链的*其他*环节（见下），这使得本文的 delta 更清晰而非更模糊——它现在可以被精确定位为链条上唯一未被占据的环节，但定位措辞必须反映生态已变。

## 文献生态演变的总体判断（本轮核心发现的地基）

r2 时代的文献格局是" Trace 独占 access-compliance 测量"。本轮检索显示 2026 下半年该生态已显著填充，形成一条分工明确的链条：

| 链条环节 | 占据者 | 与本文关系 |
|---|---|---|
| conception：搜索从未被构想 | **只有本文** | 核心 delta，无人触碰 |
| retrieval→action：检到了但不照做 | BRIDGE（arXiv 2611.22179，NeurIPS 2026） | 见 M1 |
| access→enforcement：注入后执行层 | TRACE/TellOnce（2606.13174，已引） | 已正确区分 |
| presence retention：注入后在 compaction 中丢失 | CONPACT（2608.11242）、Constraint Pinning（2606.22528） | 见 m1 |
| binding 的心理/经济学维度 | Okamoto et al.（AIES 2026，enforcement-information paradox） | 见 m2 |
| 动机层：规则文件实践本身 | AGENTS.md/CLAUDE.md censuses（arXiv 2610.31715；ACM TOSEM 3840295） | 见 m2（正向） |

结论：**presence-guarantee 叙事在 content-form 证伪后不仅仍然成立，且被生态演变反向加强**——Compaction 文献证明 presence 即使初始保证也会在时间轴上丢失（本文的 append-only + verbatim injection 恰好免疫），BRIDGE 证明 presence 之后的 binding 是独立变量（本文 §8.4 的 "binding amplifier conditional on presence" 框架恰好容纳它）。但生态填满意味着"行为测量空白"这个问题陈述不再是本文独占——这构成 M1。

## Findings（按严重度）

### fatal：无。

### major

**M1. [layer 0｜独立检索新发现] BRIDGE（arXiv 2611.22179，NeurIPS 2026 主会，Chicago/Berkeley）以几乎相同的问题陈述独立确立了"recall ≠ enable"的方法论主张，且其 Rule Application± 探针是现存最接近 load-visibility 变量的仪器——本文对它零引用。**

- 证据坐标：arXiv 2611.22179（2026-11-17，NeurIPS 2026 main conference）。摘要级核验：其最小 RAG 记忆（BRIDGE）与 SOTA 持平——"almost none of those primitives earn their cost"——与本文反复杂化矩阵同结论；其核心主张 "standard benchmarks score what memory retrieves, not what memory enables when the agent acts" 与本文 abstract "Memory systems for LLM agents are designed and evaluated almost exclusively as retrieval problems" 逐义同构；其五个 adversarial probes（Rule Application ±, Pattern Induction Style/Procedural, Dynamic Multiturn）中 "each query can only be solved by applying a remembered rule or pattern it never mentions"——即规则在记忆中但 query 不提及，是本文 uu 构念的系统中介检索版本。
- 威胁评估（双向）：
  1. **问题陈述的新颖性挤压**：本文 abstract/intro 的立意（行为测量缺失、recall-oriented benchmark ecology 测错对象）现已被一篇 NeurIPS 主会论文独立、公开、先发表地确立。贡献 5（benchmark ecology 诊断，L131–133）和 abstract 首句读起来仍有"首先指出"的暗示音色。真正不可共享的 delta——conception 层归因、机制矩阵、selection-vs-guarantee、写路径审计——不受影响，因为它们恰恰是 BRIDGE 完全没有的：BRIDGE 的检索是 system-mediated（query 触发自动检索），agent-conceived search 在其架构里不存在，因此 zero-search 现象层它无法测量也无法证伪本文。
  2. **对贡献 5 精确措辞的压力（ narrower but real）**：贡献 5/§9 称 "no existing instrument varies the load visibility of constraints or separates retrieval-unreachable constraints from retrievable facts"。BRIDGE 的 Rule Application± 探针把"未被 query 提及的规则"放入记忆并测应用——这逼近 retrieval-unfriendly 条件，尽管它 (a) 不对比 injection vs retrieval 通路，(b) 不把 load visibility 作为受控变量变化，(c) 其规则对 system-mediated 检索并非语义不可达。严格读法下本文主张仍可守（"varies … as experimental variable"），但一个读过 BRIDGE 的审稿人会认为措辞过宽。
  3. **正向面（必须同时记录）**：BRIDGE 的 "block-summary memory retrieves the rule but the reader does not act on it, a gap that presenting the rule more prominently largely closes" 是 binding-amplifier-conditional-on-presence 的独立证据——它甚至细化了 amplifier 的所在层（presentation prominence 而非 storage form），与本文 §8.4 caption 的现存框架兼容且加强之。引用它是收益不是成本。
- 为什么 major 而非 fatal：conception 层归因（zero-search）在 BRIDGE 的 system-mediated 架构中无对应物也无张力；两者的 measurement object 不同环。但 BRIDGE 是 NeurIPS 主会、审稿人视野内概率高、问题陈述重叠度是迄今所有邻居中最高——不引用+不区分存在真实拒稿路径（"authors seem unaware of BRIDGE which already established behavioral evaluation of agentic memory"）。
- 要求动作（纯写作）：§2 引用并区分——BRIDGE 测量 system-mediated 检索下的 retrieval→action 段（含 binding 失败与 prominence 修复），本文测量 agent-mediated 检索的 conception 段；两者的问题陈述独立收敛这一事实本身值得一句话点出（它把"行为测量缺失"从本文的 claim 变成正在形成的领域共识，反而削弱审稿人的"so what"路径）；贡献 5 措辞收紧为 "no instrument varies load visibility *as a controlled variable* or contrasts guaranteed injection against retrieval-mediated access"（若实际措辞已含此意，在 §9 加一句对 BRIDGE probes 的显式排除即可）。

### minor

**m1. [layer 0｜独立检索新发现] Compaction-loss 文献簇（CONPACT/COMPINT，arXiv 2608.11242；Constraint Pinning，arXiv 2606.22528）占据 presence 链条的时间维度——未引用，且它们是本文 presence-guarantee 叙事的天然延伸与外部支撑。**

- 证据坐标：CONPACT（"Lost in Context Compaction"，Penn State/IBM，COMPINT benchmark）测量 side constraints 在 compaction 中静默丢失后的合规崩溃（inbox 实验：compaction 后 30/100 违规 vs 之前 0）；Constraint Pinning 测量 compaction/注入攻击下约束存活（pinning 与 system-channel 0%/0% 违规 vs spotlighting 43%/45%）。
- 评估：不威胁任何主张——其 regime 是"约束初始在场、随后丢失"，本文是"约束从未到场"；但两者共享 presence 这个核心变量，且 Pinning 的结果（system-channel 全量在场 = 0% 违规）是本文 1.00 ceiling 的域外独立复现音色。对 §4.4/§10 的 overflow-regime boundary 讨论，这是该引而未引的一手文献。低风险，引用是加分+防御。
- 修补：§2 或 §10 boundary 段一处引用，一句话区分时间维度。

**m2. [layer 0｜独立检索新发现] 规则文件实证 census（arXiv 2610.31715 "What Open-Source Projects Tell Their Coding Agents"；ACM TOSEM 10.1145/3840295 "Agent READMEs"）把本文 intro 的动机性断言变成了已发表的实证事实——未引用是动机层的可避免弱点；Okamoto et al.（AIES 2026，enforcement-information paradox）提示 binding 维度比本文 testbed 假设的更厚。**

- 证据坐标：arXiv 2610.31715（2026-10，818 词中位数、98.2% 含规则、52.6% 陈述为规则）；TOSEM 3840295（2026-11，2303 份 context files / 1925 仓库的实证研究）。Okamoto et al.（AIES 2026, DOI 10.1609/aies.v9i3.43282）：罚则信息可把合规率压低 53 个百分点——binding 不是二值的"读到即约束"。
- 评估：两篇 census 直接实证了本文 L71–79 的 practitioner-practice 动机（"the memory architecture of choice in the most widely deployed agent products"），引用它们把动机从轶事升级为文献事实——纯收益。Okamoto 是 binding 厚度的提醒，但本文 §8.4 已把 binding 率声明为 observational + 不做 rate estimate，且 limitation (viii)+TRACE 55% bound 已覆盖外部效度，故仅 minor。
- 修补：intro/§2 一处 census 引用（强烈建议）；Okamoto 可选（若引，放 §8.4 binding 段作"binding 受非存在性因素调制"的一个证据点）。

**m3. [layer 1/3｜文本复查] tab:twofactor caption 的 "directives that reach the context bind strongly" 比 abstract 的自我约束（"observational and confounded … we do not read it as a rate estimate"）音色偏强。**

- 证据：L1159–1162 caption "directives that reach the context bind strongly; absent, they bind nothing" vs abstract L45–48 的明确 hedge。caption 末句 "The table licenses the presence factorization, not the claim that form is irrelevant" 部分回收了它，但 "bind strongly" 作为无修饰短语在表格 caption（最被跳读的位置）强度高于正文声明的证据级别。
- 为什么是 minor 而非更高：正文 L1189–1200 与 abstract 的 hedge 都在；这是 calibration 瑕疵不是 overclaim。polish 门级别的一句话修复（"bind strongly in this testbed's post-hoc stratification" 或类似）。不阻断投稿。

### nitpick

**n1. [layer 3] 标题/生态的微妙错位随 BRIDGE 出现而略增**："Agent Memory is Not Retrieval" 的 hook 在 BRIDGE（一篇标题为 "RAG in a Trenchcoat" 的 NeurIPS 论文证明 minimal RAG 在 recall benchmark 上持平 SOTA）存在时，多了一份被并置阅读时误解为"retrieval 无用"的风险——但本文 §8.5/§9 的双 arena 立场已在内文澄清，r2 n1 的判断维持，不改无后果。

## Positive findings（做对了什么，修订时勿破坏）

1. **TRACE 区分的执行质量超出要求**：§2 L206–219 不仅完成 upstream/downstream 区分，还主动把对方的 55% 数字转化为本文 binding 分析的外部效度 bound——这是把威胁性文献转化为证据链一部分的教科书操作。
2. **r2 全部四项行动零残留关闭**：limitation (viii) 逐字处理了 constraint-aware selection 开放面（含 "we do not claim selection is worthless in general" 的精确 calibrate）；narrative-as-history 因果暗示已根除；四个缺失 bib 键全部补齐。
3. **非 claims 零违反（r3 复核）**：spec L29–39 九条逐条对照终稿——ceiling saturation 的 rule-of-three 上界写进 abstract；3.2× 数字被显式标注为 "a descriptive ratio of two post-treatment quantities, not an efficiency estimate"（r2 m5 的隐患被预先拆除）；letta 优势保持 directional-only；compression-timing 保持 design-principle 降级。三轮 defense+polish 迭代未把任何 non-claim 偷渡回 claim。
4. **content-form 证伪后的 presence-guarantee 叙事在定位层仍然成立**（本轮核心问题）：§8.4 的 pathway × presence 分解自洽——abstract 的 hedge（observational, confounded, not a rate estimate）、tab:twofactor caption 的 license 限定、limitation (viii) 的 as-deployed 限定三层一致。更重要的是它通过了本轮的外部检验：BRIDGE 的 prominence-closes-binding 发现与 CONPACT 的 presence-loss-over-time 发现都落入该框架的预测位置而非与之张力。该叙事不是被证伪理论的残骸，而是被外部生态独立加强的存活理论。
5. **chains-of-evidence 的自知**：§10 把 authorship threat 列为 "the most serious one in the paper" 并明确指出外部规则移植是 "the validation this design most needs and has not received"——在 positioning 层，这种对 testbed 自造性的 foregrounding 恰恰是对 BRIDGE/TRACE 类外部分布文献的正确互补姿态。

## Claim ceiling vs. current claims（r3 终稿版）

| 主张 | 证据上限 | 终稿强度 | 判定 |
|---|---|---|---|
| zero-search conception 归因 | 四处复现+primed control+弱模型解离；生态中无竞品 | scoped 正确 | 支持 |
| 反证矩阵 | 强（testbed 制度内） | 正确，pilot/single-round 自标 | 支持 |
| 593/593 写路径审计 | 铁证 | "measurement, not discovery" 定位正确 | 支持 |
| presence-guarantee factorization | 对 as-deployed selection 强；外部生态（Pinning/CONPACT）独立加强 | 三层 hedge 一致 | 支持（m3 一处 caption 音色） |
| benchmark ecology 诊断 | "varies as controlled variable" 读法可守 | 绝对版措辞在 BRIDGE Rule Application± 面前偏宽 | 见 M1 |
| "行为测量缺失"问题陈述 | 2026 上半年成立 | BRIDGE（NeurIPS 2026）已独立公开发表同构陈述 | 见 M1——需转为"独立收敛"叙事 |

## Required actions（全部纯写作，按杠杆排序）

1. **[M1]** 引用并区分 BRIDGE（arXiv 2611.22179）：§2 一段（区分 system-mediated vs agent-mediated 检索体制；点明问题陈述的独立收敛）；§9 或贡献 5 措辞收紧为 "as a controlled variable / contrasts guaranteed injection"；可选：§8.4 引其 prominence 发现作为 binding-amplifier 的独立证据。
2. **[m1]** 引用 CONPACT（2608.11242）与/或 Constraint Pinning（2606.22528）于 §10 boundary 或 §2，覆盖 presence 的时间维度。
3. **[m2]** intro 或 §2 引用至少一篇 AGENTS.md/CLAUDE.md census（2610.31715 或 TOSEM 3840295）支撑动机实证化。
4. **[m3]** tab:twofactor caption "bind strongly" 加 testbed/post-hoc 限定。

物质性阈值判断：行动 1 必须做（唯一真实拒稿路径——不是被抢先，而是被判定 unaware）；2–3 低成本高防御收益；4 是一句话。全部完成后 positioning 层无已知未关闭缺陷。**无任何行动要求新实验、改变主张类型或移动 non-claims——故 verdict 为 pass 而非 reposition-in-place。**

## 与 r1/r2 的关系

r1 shrink-scope → 已执行；r2 pass+1major(TRACE) → 已关闭零复发。本轮发现全部为文献生态演进产物（M1/m1/m2）加一个 polish 级残留（m3）——r2 预言的 "novelty has a shelf life" 在 BRIDGE 上兑现：它不是埋掉本文的威胁，而是把本文从"唯一喊话者" reposition 为"最早且最完整的测量者"的外部压力。该 reposition 是措辞级的，不是 claim 级的。
