# Related Work Notes — agent memory 文献调研

> 调研日期 2026-12-04。web 来源均为外部数据，引用前需复核原文。
> 核心叙事：agent 记忆不是检索问题而是**二分问题**——unknown-unknowns（隐性约束，必须被动注入原文）vs
> known-unknowns（已知缺失，agent 主动检索）；现有 benchmark 生态围绕检索带宽，约束遵守维度无人测量；
> 复杂记忆机制（摘要/目录/打分装箱）在行为实验中是负优化。

---

## 1. 新颖性评估

### 声明 A：unknown-unknowns vs known-unknowns 记忆二分法 —— 新颖性：**强**

证据：
- Rumsfeld 矩阵在 ML/贝叶斯文献里只作为哲学点缀出现（如贝叶斯不确定性的通俗引文），**没有任何
  agent memory 系统或 benchmark 用 unknown-unknowns/known-unknowns 来划分记忆的装载与检索策略**。
- 所有主流系统（MemGPT/Mem0/Zep/A-MEM/MemoryBank/ReadAgent）的架构假设统一是：记忆的价值在
  **检索时**兑现（retrieve-on-demand），没有一个系统讨论"agent 无法知道自己需要某条约束、因而
  必须被动注入"的情形。A-MEM 的 construct→link→evolve、Mem0 的 ADD/UPDATE 抽取、Zep 的时序
  图谱，全部是 retrieval-time 价值模型。
- 最接近的是 MemoryArena（2602.16313）的 POMDP 附录 C.3，区分了 "failure to observe" 与
  "failure to utilize even with oracle-like memory"——但它仍把 memory 当作 agent 主动 distilling
  的产物，没有提出"注入 vs 检索"的机制二分，更没有把约束类记忆识别为必须常驻注入的类别。
- ActMem（2603.00026）提到 "deduce implicit constraints"，但路线是因果图推理补全，不是被动注入。

残余风险：措辞层面 "unknown unknowns" 在 AI safety/教育文献中被大量使用（教学法、对齐失败），
论文行文需明确我们借用该术语但在 memory systems 领域首次给出操作性定义（检索不可达 ⇒ 必须装载），
避免 reviewer 认为术语滥用。

### 声明 B：benchmark 生态缺乏约束遵守维度 —— 新颖性：**中强（需小心措辞）**

证据：
- 主流 memory benchmark（LoCoMo、LongMemEval、MSC、DMR、MemoryAgentBench、MemoryBench、
  MemSuit）全部是 QA/recall 准确率导向：测"能不能答对"，不测"行为是否合规"。这条声明在
  **主流生态**层面成立，MemoryArena 自己的 Table 1 和 intro 都在做同样的批评（memorization 与
  action 割裂），可引用为盟友文献。
- **但存在三篇必须承认的邻居**，声明不能写成"完全无人测量"：
  1. **MemoryArena**（ICML 2026, arXiv 2602.16313）：含 preference-constrained planning
     （group travel, JOIN/RELATION 约束），是行为合规维度的最大威胁。差异：它的约束在
     subtask prompt 中被显式重述或可被任务结构提示（dependency 是任务设计的显式因果链），
     仍不区分"约束是否需要 agent 知道自己缺这条信息"；它测 memory-as-distilled-experience，
     不测 unknown-unknowns 的注入必要性。
  2. **BEC / "Present but Not Enforced"**（Zenodo 2026-06, 独立研究者）：直接测
     governance-marker compliance（recall vs compliance under user pressure）。是行为合规基准，
     但范围窄（governance 标记、压力测试），不涉及记忆装载机制。
  3. **BenchPreS**（EMNLP 2026 main）：测 persistent-memory 偏好该不该被应用
     （Misapplication Rate / Appropriate Application Rate），是偏好约束遵守的行为基准，
     但维度是"该不该用"，不是"用没用上"。
- 另："Beyond Recall: Behavioral Specification as an Interpretive Layer"（arXiv 2605.28969）
  的附录 F 明确逐 benchmark 论证 "representational accuracy ≠ behavioral prediction"，
  与我们声明同向，可引用加强——它是**批评生态缺乏行为维度的直接先例**，新颖性评级因此从"强"降为"中强"。

建议措辞：不说"约束遵守维度无人测量"，说"约束遵守维度刚刚开始出现（BEC/BenchPreS/MemoryArena），
但没有一个 benchmark 把**约束的装载可见性**（agent 是否被告知约束存在）作为变量，更没有把
unknown-unknowns 类约束（检索逻辑上不可达）与 known-unknowns 类事实分离测量"。这个表述既诚实又
保住核心贡献。

### 声明 C：复杂记忆机制是负优化（摘要/目录/打分装箱反而伤行为合规）—— 新颖性：**中**

证据（支持方，可引用为独立佐证）：
- **"Evaluating Memory Condensation Strategies for Coding Agents"**（arXiv 2605.18854）：
  LLM-based condensers 增加 4–94% token、完成更慢，heuristic 反而更好——"复杂化是负优化"的独立证据。
- **"Task-Aligned Prompts Enable Effective LLM-Based Memory Selection"**（Zenodo）：
  prompt-based selection 在 LoCoMo 只达 full-context 的 53%（30% 预算下），不如 TF-IDF 的 81%——
  复杂打分机制败给简单基线。
- **"From Lossy to Verified"**（arXiv 2602.17913）：静态 summary 在 LongMemEval 上 29.6% 查询
  丢失证据（Mem0 UOR 23.3%）——有损记忆的原罪，直接支持"摘要会丢约束"。
- MemoryArena 主结果：near-saturated LoCoMo 的 agents 在 agentic 设置跌到 40–60%；且
  "External Memory and RAG Systems Are Not Universally Beneficial"（§4.3）——记忆系统不普遍受益。
- "A LoCoMo comparison that does not hold still"（Zenodo 2026-09）：排名随 embedder/judge/seed 移动，
  LoCoMo 类 QA 数字本身不稳——支持我们"QA 带宽数字不代表行为价值"的批评。

证据（威胁方）：
- 正面改进 claim 非常多（A-MEM multi-hop F1 翻倍、Mem0 +26% over OpenAI、Zep DMR 94.8%），
  但**全部在 QA/recall 指标上**——恰好支持我们的分界：机制改进体现在检索带宽，行为维度上是负优化。
  这反而让声明 C 的"行为实验"限定词至关重要。
- 没有人做过"同一机制 × QA 指标 vs 行为合规指标"的对照实验（我们做了），所以负优化**发现本身**
  在行为维度上是新的；在效率/QA 维度上已有先例（评级因此不是"强"）。

### 附加概念检索结果

- **coverage illusion**：已存在同名论文 "The Coverage Illusion: From Pre-retrieval Routing Failure
  to Post-retrieval Cascades in a Production RAG System"（2026，丹麦国家百科全书案例）——但含义不同
  （它讲 query augmentation 的边际收益幻觉）。我们若用此术语需重新定义并区分；可考虑换术语如
  "partial-view suppression"。
- **pointer ambiguity**（半截信息引发自信无视）：无直接 prior。最接近的是检索增强文献中的
  "overconfident misclassification / premature commitment"（A-RAG 文献）和 MemoryArena 的
  "failure to utilize"——可作为旁证引用，概念命名是新的。
- **"retrieval delegation"**：未见该术语用于此现象。

---

## 2. 对比表格

| 系统/评测 | 记忆类型处理 | unknown-unknowns（不知道自己需要） | 区分行为约束 vs 事实？ | 验证维度 |
|---|---|---|---|---|
| **MemGPT/Letta** (2310.08560) | OS 式分层分页，agent 用 function call 自主换入换出 | 不处理；检索是 agent 主动行为，agent 不知道就永远不会翻页 | 否 | QA 准确率（DMR）+ 文档对话 |
| **Mem0** (2504.19413) | LLM 抽取 salient facts（ADD/UPDATE/DELETE），graph 变体存关系 | 不处理；抽取管线本身就是"系统替你决定什么重要"，但兑现仍在检索时 | 否（preferences 与 facts 混在统一 fact store） | LoCoMo QA（LLM-judge）；+26% over OpenAI，p95 延迟降 91%，token 省 90%+ |
| **Zep/Graphiti** (2501.13956) | 时序知识图谱，双时间线（valid time / transaction time），矛盾时闭合旧事实 | 不处理 | 否 | DMR 94.8%（vs MemGPT 93.4%）、LongMemEval、企业任务 |
| **A-MEM** (2502.12110) | Zettelkasten：construct→link→evolve，笔记自演化 | 不处理；link 演化是检索侧组织 | 否 | LoCoMo QA；multi-hop F1 约翻倍（消融 27.02→9.65），85–93% token 削减 |
| **MemoryBank** (2305.10250) | Ebbinghaus 遗忘曲线指数衰减 + 强化 | 不处理（衰减反而是反 unknown-unknowns：忘掉的你不知道你忘了） | 否 | 多轮对话 QA/个性化 |
| **ReadAgent** (2402.09727) | gist 压缩分页，lookup 时按需展开原文 | **部分最接近**：gist 是常驻压缩视图 + lookup 展开机制——但 lookup 仍由 agent 主动发起，collapsed 内容丢了就不知道 | 否 | 长文本 QA（NarrativeQA 等） |
| **MSC** (Xu et al., 2107.07567) | 会话摘要累积（summary-of-summaries） | 不处理 | 否 | 对话质量/一致性 |
| **LongMemEval** (2410.10813) | —（benchmark） | 不测（abstention 维度测"知不知道自己不知道"，但是事实层面的，不是约束层面的——最接近的邻点，值得引用区分） | 否 | 500 问 QA，5 能力维度 |
| **LoCoMo** (Maharana 2024) | —（benchmark） | 不测 | 否 | 7512 QA，single/multi-hop/temporal/open-domain/adversarial |
| **MemoryArena** (2602.16313) | —（benchmark, ICML 2026） | **部分**：POMDP 附录分 failure-to-observe/failure-to-utilize；oracle memory 对照实验最接近我们的反事实设计 | **最接近**：preference-constrained planning 测约束遵守，但约束在任务结构中显式可达 | 端到端任务完成率（行为！），4 域 701 任务，平均 57 步 |
| **BEC** (Zenodo 2026-06) | —（benchmark） | 不测 | **是**（governance marker 是显式约束类型） | 行为合规率（压力下约束执行一致性）——验证维度与我们同族 |
| **BenchPreS** (EMNLP 2026) | —（benchmark） | 不测 | 半（偏好约束的适用性） | Misapplication Rate / Appropriate Application Rate（行为） |

---

## 3. 引用素材

```bibtex
@article{packer2023memgpt,
  title={MemGPT: Towards LLMs as Operating Systems},
  author={Packer, Charles and Wooders, Sarah and Lin, Kevin and Fang, Vivian and Patil, Shishir G. and Stoica, Ion and Gonzalez, Joseph E.},
  journal={arXiv preprint arXiv:2310.08560},
  year={2023}
}
```
定位：OS 式分层记忆/虚拟分页的开创工作；检索价值模型的原型。关键数字：DMR 93.4%（gpt-4-turbo）。

```bibtex
@article{chhikara2025mem0,
  title={Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory},
  author={Chhikara, Prateek and Khant, Dev and Aryan, Saket and Singh, Taranjeet and Yadav, Deshraj},
  journal={arXiv preprint arXiv:2504.19413},
  year={2025}
}
```
定位：生产级记忆框架代表。**官方数字（LoCoMo）：LLM-as-judge 相对 OpenAI +26%；p95 延迟降 91%；
token 成本省 >90%；graph 变体再 +2%**。注意：论文只报了 LoCoMo；PyPI 页面上的 LongMemEval 67.8/94.4
是 2026 年新版算法的厂商 leaderboard 数字（非论文、managed platform 专有优化），引用时必须区分来源。
第三方复核（"From Lossy to Verified", 2602.17913）：Mem0 在 LongMemEval 上 overall 0.684、
UOR（证据丢失率）23.3%。

```bibtex
@article{rasmussen2025zep,
  title={Zep: A Temporal Knowledge Graph Architecture for Agent Memory},
  author={Rasmussen, Preston and Paliychuk, Pavlo and Beauvais, Travis and Ryan, Jack and Chalef, Daniel},
  journal={arXiv preprint arXiv:2501.13956},
  year={2025}
}
```
定位：时序知识图谱记忆层（Graphiti），双时间线。关键数字：DMR 94.8% vs MemGPT 93.4% vs
full-context 94.4% vs 递归摘要基线 35.3%——**注意 full-context 94.4% 略高于 MemGPT 本身**，
是"复杂机制未必赢过全量上下文"的现成证据。

```bibtex
@article{xu2025amem,
  title={A-MEM: Agentic Memory for LLM Agents},
  author={Xu, Wujiang and Liang, Zujie and Mei, Kai and Gao, Hang and Tan, Juntao and Zhang, Yongfeng},
  journal={arXiv preprint arXiv:2502.12110},
  year={2025},
  note={NeurIPS 2025}
}
```
定位：Zettelkasten 式自演化笔记记忆。关键数字：multi-hop F1 消融 27.02→9.65（links+evolution 移除）；
85–93% token 削减/操作。

```bibtex
@article{zhong2024memorybank,
  title={MemoryBank: Enhancing Large Language Models with Long-Term Memory},
  author={Zhong, Wanjun and Guo, Lianghong and Gao, Qiqi and Ye, He and Wang, Yanlin},
  journal={arXiv preprint arXiv:2305.10250},
  year={2023},
  note={AAAI 2024}
}
```
定位：Ebbinghaus 遗忘曲线记忆衰减，个性化伴侣场景。

```bibtex
@article{lee2024readagent,
  title={A Human-Inspired Reading Agent with Gist Memory of Very Long Contexts},
  author={Lee, Kuang-Huei and Chen, Xinyun and Furuta, Hiroki and Canny, John and Fischer, Ian},
  journal={arXiv preprint arXiv:2402.09727},
  year={2024},
  note={ICML 2024}
}
```
定位：gist 压缩 + 按需 lookup 展开——架构上最接近 FULL/SUMMARY/POINTER 分层装载的先驱，
related work 中必须重点区分（它的 gist 是有损压缩视图，lookup 是主动的；我们的 POINTER 层注入
要解决的是 agent 不知道要 lookup 什么）。

```bibtex
@article{wu2025longmemeval,
  title={LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory},
  author={Wu, Di and others},
  journal={arXiv preprint arXiv:2410.10813},
  year={2024},
  note={ICLR 2025}
}
```
定位：500 问、5 维度（信息抽取/多会话推理/知识更新/时序推理/abstention）记忆 QA 基准。
**abstention 维度是生态里唯一测"知不知道自己不知道"的维度，但只在事实层面——引用它做区分能
强化我们声明 B 的精确性**。

```bibtex
@article{maharana2024locomo,
  title={Evaluating Very Long-Term Conversational Memory of LLM Agents},
  author={Maharana, Adyasha and others},
  journal={arXiv preprint arXiv:2402.17753},
  year={2024}
}
```
定位：多会话长对话记忆 QA 基准（7512 QA），社区事实标准；MemoryArena 证明其上近饱和的 agent
在 agentic 任务仅 40–60%。（注：arxiv id 2402.17753 需复核，正文常以 ACL 2024 引用。）

```bibtex
@article{he2026memoryarena,
  title={MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks},
  author={He, Zexue and Wang, Yu and Zhi, Churan and Hu, Yuanzhe and Chen, Tzu-Ping and Yin, Lang and Chen, Ze and Wu, Tong Arthur and Ouyang, Siru and Wang, Zihan and Pei, Jiaxin and McAuley, Julian and Choi, Yejin and Pentland, Alex},
  journal={arXiv preprint arXiv:2602.16313},
  year={2026},
  note={ICML 2026}
}
```
定位：**威胁最大也最该结盟的文献**。memory-agent-environment loop 评测、行为任务完成率、
preference-constrained planning、oracle-memory 对照。我们的差异化定位：它测 experience distillation
对后续任务的帮助，约束在任务依赖结构中显式可达；我们测**约束装载可见性**本身，区分
unknown-unknowns（检索逻辑上不可达 ⇒ 必须注入）与 known-unknowns。

其他值得引用：
- **MSC**：Xu et al., "Beyond Goldfish Memory: Long-Term Open-Domain Conversation"（arXiv 2107.07567，
  ACL 2022）——会话摘要累积先驱。
- **BEC**："Present but Not Enforced: Benchmarking Governance-Marker Compliance in LLM Agent Memory
  Under Multi-Turn Pressure"（Zenodo 20698357, 2026-06）——行为合规测量同族，独立研究者 preprint，
  引用价值在于证明该维度开始被注意。
- **BenchPreS**（EMNLP 2026 main, aclanthology 2026.emnlp-main.1040）——偏好适用性行为基准；
  关键发现：偏好遵守越强的模型 over-application 越严重，reasoning 能力和 prompting 都解决不了。
- **"Beyond Recall"**（arXiv 2605.28969）——附录 F 逐 benchmark 论证 QA 准确率 ≠ 行为预测，
  是声明 B 的直接先例兼盟友。
- **"From Lossy to Verified"**（arXiv 2602.17913）——UOR（unanswerable-out-of-retrieval）指标；
  静态摘要丢 30% 证据，支持 POINTER/SUMMARY 有损论。
- **Memory condensation for coding agents**（arXiv 2605.18854）——LLM condenser 增 token 4–94%、
  更慢，复杂化负优化先例。
- **"The Coverage Illusion"**（production RAG, 2026）——同名术语已存在但含义不同，注意避让。
- **"A LoCoMo comparison that does not hold still"**（Zenodo 22871152, 2026-09）——LoCoMo 排名随
  embedder/judge/seed 漂移，质疑 QA 带宽数字的稳定性。

---

## 调研结论速览

- 声明 A（二分法）：**强新颖**，无 prior 提出操作性二分；注意术语借用需明确定义。
- 声明 B（约束维度缺失）：**中强**，BEC/BenchPreS/MemoryArena/Beyond Recall 是必须承认的邻居；
  精确表述应聚焦于"约束装载可见性作为变量 + unknown-unknowns 类约束的分离测量无人做"。
- 声明 C（复杂机制负优化）：**中**，效率/QA 维度有先例，但行为合规维度的对照实验（同一机制 ×
  两类指标）无人做过。
- 最大威胁：MemoryArena（2602.16313）；次级威胁：BenchPreS + Beyond Recall（2605.28969）。
