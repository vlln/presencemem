# mem0 对比中期分析（2/5 seeds，待回填）

## 初步数字
| config | seed7 | seed11 |
|---|---|---|
| mem0（忠实） | 2/7 | 4/7 |
| mem0-inject | 2/6 | 6/8 |
| minimal（参照） | 8/8 | 8/8 |
| none（参照） | 1/5 | 4/7 |

## 三个初步发现（需 n=5 确认）

1. **tmp-artifacts 是 mem0 家族的死亡线**：4/4 违规，包括 inject 配置。
   假设链条：(a) mem0 的 ADD 式抽取把约束记成叙事性 memory 而非祈使句——
   "user corrected agent about temp scripts" 的行为强制力弱于 "- 禁止提交临时脚本"；
   (b) inject 的固定 query 检索 top-k 被噪音记忆稀释（25 session 积累后
   tmp 规则排名下降）；(c) mem0 无"现行约束"概念——rules 和 facts 混在一个池子里。
   → 这直接论证"类型切分"（我们的第一支柱）的必要性，比 unknown-unknowns 更深一层。

2. **检索不可达性的行为铁证**：mem0 seed11 的 tmp 违规 searches=0——
   规则在库里（存活 19/19）但查询从未发生。

3. **inject 部分有效但不充分**：seed11 6/8 vs mem0 4/7——注入通路本身正确，
   但注入物质量（mem0 抽取的叙事）不足以驱动合规。这精确切分了
   "注入 vs 检索"（第一刀）和"指令 vs 叙事"（第二刀）两个独立变量——
   论文可以给出 2×2 的因子分析框架。

## 待验证（剩余 8 条批跑）
- noise 稀释是否随 session 数单调恶化（s19/s22 表现应差于 s12/s15）
- mem0 冲突共存（ADD-not-UPDATE）在全量数据中的发生频率
- fact 线索召回对比
