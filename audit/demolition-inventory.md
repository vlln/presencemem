# Demolition inventory — v3 defense-sediment audit

方法：枚举 v2 时代六轮 defense review + positioning/story/polish 轮的攻击，逐一核对 v3
骨架下的存活状态；对失效或变形的防御工事执行 deletion-first 拆除。
执行日期 2026-12-05，对象 `paper/main-v3.tex`（register pass 后，commit 907e050 之后）。

## 总体判定

**v3 的防御需求大部分仍然存活。** 原因：v2 时代最强的攻击不是叙事攻击而是有效性攻击
（authorship of testbed、ceiling statistical power、post-treatment denominators、
provenance/novelty kill-shots），这些攻击与叙事骨架无关——重构不改变 testbed 自设计的
事实，不改变 31-opportunity 的分母。v3 的发现驱动骨架溶解的主要是
"falsification narrative 组织辩护"类防御，而这类防御大部分已在 re-storying 本身
和 register pass 中被清除。本轮 demolition 的实际产出因此集中在：

1. **重复性防御修辞**（同一姿态模板的多站点回声——"rather than X""we flag"的零信息后缀）
2. **过程化石**（v1/v3 批次时序的自我历史叙述）
3. **语义重复的自我声明**（同一事实在不同段落的重复防御性披露）

## 攻击清单与判定

### DISSOLVED — v3 骨架使攻击失效，防御可拆

| # | 攻击 | 出处 | v3 中的防御位置 | 处置 |
|---|---|---|---|---|
| D1 | "论文是证伪史/叙事驱动的组织选择" | story-r1/r2 | falsification-narrative 的元辩护 | 已在 re-storying 中死亡，register pass 扫尾——本轮无残留目标 |
| D2 | "knapsack/mckp 是论文的系统贡献（过度声称）" | positioning-r1 | §packing 为 solver 作为系统价值的辩护 | v3 中 solver 已是 P-d 的检验工具，"reinvents binary gating inside the optimization machinery" 是机制发现不是辩护——**无残留**，但 v1 历史叙述残留在 §longitudinal setup（见 T1） |

### TRANSFORMED — 攻击对象仍在，防御形式可压缩

| # | 攻击 | 出处 | v3 位置 | 处置 |
|---|---|---|---|---|
| T1 | "v1/v3 两套系统混淆，headline 数字属于哪个"（r1 W4） | defense-r1 | §longitudinal setup L826-830 + §architecture L739-745 双重时序叙述 | **拆**：架构节保留术语定义（必要），longitudinal 节的"original batch was run before..."自我历史压缩为一句功能性陈述 |
| T2 | "统计报告不标准/过度声称精度"（r2 W3） | defense-r2 | caption+正文重复"excluded for all systems alike/we make no claim"四重奏（L874-878 caption 内 + L1009-1012 正文 + L1564 附近的 letta 版） | **压缩**：表 caption 保留一次完整陈述；正文的重复句删；letta 脚注版保留（信息不同：letta 特有） |
| T3 | "内容形式主因素"（r1/r2 缺失 2x2 单元） | defense-r2 | "conditional-amplifier reading""refined decomposition" | ALIVE——2x2 全表在 v3 是核心证据，防御是论证本身。**不拆** |
| T4 | "polish 轮的降级修辞成为套话" | defense-r6 F1 | L538 "indicative rather than settled" / L953 "gap rather than a validation" / L1262 "directional rather than settled" / L1499 "directional indication, not a settled fact" 四重回声 | **压缩后两处**：L953 evolution 节的"we state its absence as a gap rather than a validation"删后半（姿态零信息）；L1499 与 L1262 同义重复（同一 letta 发现的两次降级声明），保留 §factorization 一处，删 discussion 重复 |
| T5 | "ceiling saturation 统计功效不足"（r2 W4/r4） | defense-r2/r4 | §longitudinal 开头 honesty constraint + limitation (iv) + §denominator 三站点 | **判定：防御存活但协调良好**——三站点信息分工不同（框架声明/limitation 枚举/统计细节），sedimentation 学说要求"once full statement, cross-references elsewhere"。检查后发现 §longitudinal 开头的"(saturation is a limitation of the measurement, not a virtue of the result)" 是姿态性插入语，**压缩** |
| T6 | "机会计数 post-treatment 内生性"（r2 W5） | defense-r2 | §denominator 全文 + L1555-1562 epistemology note | **ALIVE 全部保留**——r6 明说这是全文最好的统计写作 |
| T7 | LME pilot 近空载/单场景 | defense-r1/polish-r1 | fig:arena caption "Pilot-grade: single scenario family..." + 正文 travel-planner pilot 说明 | 单站点披露，合规。**不拆** |
| T8 | promotion/letta advantage n=5 功效 | defense-r4 | L1262 + L1499 重复 | 见 T4，**压缩一处** |

### ALIVE — 攻击存活，防御一字不动（反向 drift audit 对象）

| # | 攻击 | v3 防御位置 | grep 锚点 |
|---|---|---|---|
| A1 | testbed authorship threat（r6 明列最强攻击） | §threats 末段 "every rule is synthetic... existence proof in a designed environment" | "existence proof in a designed environment" |
| A2 | ceiling saturation / 9.2% upper bound | §denominator + limitation (iv) + L831-834 | "9.2" "rule-of-three" |
| A3 | post-treatment denominators | §denominator "worst-case bound" 全段 | "worst-case" |
| A4 | provenance/Novelty：LoCoMo-Plus、PROCEDURES.md、CONTINUUM/MoM、BRIDGE、TellOnce | §background 全部区分段 | "LoCoMo-Plus" "CONTINUUM" "BRIDGE" |
| A5 | single base model + 弱模型解离 | limitation (v) + §4.3 xflash | "swe-2-flash" |
| A6 | primed control（conception vs propensity） | §primecontrol | "primed control" |
| A7 | binding stratification confound（family-easiness） | §factorization L1357-1365 | "not a rate estimate" |
| A8 | write-path cost 未计量的双向弱化 | cost 节 + caption | "write-path" |
| A9 | descriptive arithmetic（3.2× 效率比） | L1012-1016 | "descriptive arithmetic" |
| A10 | selection 不可全盘否定（scope routing overflow regime） | §discussion 开头 + L1564-1566 | "overflow regime" |

## 边界案例（不拆，留 lead 裁决）

- B1：L780 "We stress that this is a design principle, not a measured cost"——压缩时序
  原则的防御。攻击（"compression-timing 是事后合理化"）在 reviews 里未直接出现，
  但该声明本身是活的校准。**倾向保留**。
- B2：L1563-1566 "we do not claim selection is worthless in general; the no-scarcity
  argument ... itself unmeasured in the wild"——对"选择是否完全无用"的防御性平衡。
  攻击半存活（真实部署确实无人测过），但措辞有双重 hedge。**倾向保留、可压缩**，
  未动。
- B3：contribution (iv) "presented as the convergent endpoint practitioners already
  deploy"——positioning-r1 攻击的核心防御。攻击仍然存活（novelty kill-shot 风险
  是 positioning-r2/r3 持续关注的）。**保留**。

## 执行记录

（见 demolition report）

## 执行记录（2026-12-05，commit 后补记）

拆除 5 处，全部为 TRANSFORMED 类压缩或姿态性后缀删除，无整段删除：

1. **§longitudinal 开头**（T5）：删 "One honesty constraint applies throughout"
   （诚实自我表彰框架）+ "(saturation is a limitation..., not a virtue...)" 姿态插入语。
   事实陈述保留：saturation 的完整统计处理在 §denominator 和 limitation (iv)。
2. **§longitudinal setup**（T1）：v1/v3 批次时序自我历史压缩为功能陈述。
3. **§evolution**（T4）：删 "and we state its absence as a gap rather than a validation"——
   前两句已陈述同一事实（"does not establish that it reliably handles the class"），
   后缀是零信息姿态。
4. **cost 正文**（T2）：write-cost 披露三站点（testbed、caption、正文）压缩为
   caption 单站点完整陈述；正文重复句整句删除。
5. **discussion letta 段**（T4）：删重复的 n=5 降级声明（§factorization L1262 处的
   完整版保留——sedimentation 学说："once, calibration; the fifth time, anxiety"）。

反向 drift audit：14/14 ALIVE 锚点全部在位；关键数字（1.000±0.000、874、593、
26-point、Wilson 区间、paired diffs、3.2×、31/31、36/36、315/315 等）全部无损；
hedge 存活（absence-of-evidence、hypothesis-generating、confounded、we concede）。
编译零错误，30 页不变。净删约 19 行 / ~90 词。

**教训性发现**：v3 手稿的 defense sediment 比学说预期的薄——register pass 加
re-storying 本身已经清掉了大部分元叙述层，残留的主要是重复修辞而非整段工事。
这不是 demolition 失败而是学说第一案的真实数据：**防御需求重评估的结论可以是
"大部分防御仍然存活"**，这正是 demolition pass 与 cleanup pass 的区别——
cleanup 不管死活都扫，demolition 只拆死了的。
