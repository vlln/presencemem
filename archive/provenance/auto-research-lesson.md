# auto-research 跑偏事件（2026-11-30，backpack-memory/auto-research，已删除）

自动研究 agent 拿到 idea-knapsack.md 后，产出了一篇完全偏题的论文：
字符级莎士比亚上验证 Backpack 语言模型表示能否做 kNN 检索 key（numpy 手写反向传播），
负面结果。该论文与记忆管理问题无任何因果链连接，已删除（含全部 LaTeX/PDF/图）。

** salvageable 果实**（保留在 memory-packer 的学术实践中）：
1. shuffled-key control 设计模式——保持 memory size/插值权重/标签边缘分布不变，
   只破坏 key-label 对应，分离"检索保真"与"概率平滑"。
2. verification-first pipeline——有限差分自检 backprop、known-answer 检验评估公式，
   测量先行于结论。

教训（recorded in paper-advisor SOURCES as episode material）：auto-research pipeline
在无 macro 审查的情况下会把"最容易做成实验的子问题"当成论文——而这往往是与目标
因果链无关的子问题。advisor 架构的 macro-first 正是对此的结构回答。
