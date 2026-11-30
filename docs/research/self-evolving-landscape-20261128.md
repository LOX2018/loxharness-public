# 自我进化 Agent 与大厂框架调研

日期：2026-11-28。方式：WebSearch 定位 + 直接抓取 GitHub raw README/LICENSE 核实。所有结论标注核实状态。

---

## 0. 先纠正一个归属问题

用户提到「谷歌开源的三个 agent 自我优化调教项目」。实际核查结果：

| 项目 | 真实归属 | 核实状态 |
|---|---|---|
| **Harness²** | `google-research/harness2`，Google Cloud AI Research | 官方仓库，README 已抓原文，Apache 2.0 |
| **ReasoningBank** | `google-research/reasoning-bank` | 官方仓库，README 已抓原文，论文 2026 |
| **MemSkill** | `ViktorAxelsen/MemSkill`，NeurIPS'26 论文（arXiv 2602.02474） | README 已抓原文，**不是 Google 官方仓库** |
| **SIM / CRSI** | Google Cloud AI + DeepMind + Penn State 论文 | 只有搜索摘要，未抓原文 |
| **OpenEvolve** | `algorithmicsuperintelligence/openevolve`，AlphaEvolve 开源实现 | README 已抓原文，**不是 Google 官方仓库** |

结论：真正「谷歌官方开源」的是 **Harness² 和 ReasoningBank**。MemSkill 和 OpenEvolve 是论文/社区实现。之前把它们统称「谷歌三个」是不准确的。

---

## 1. Harness²（最值得关注，但本机跑不了）

来源：`google-research/harness2`，Apache 2.0，论文 arXiv 2610.14224。

### 它是什么

> Harness = 模型外面让它能当 agent 的系统：提示词、工具、记忆、技能、编排。
> Harnessing = 优化这个系统的过程。

Harness² 是 **plug-and-play 的递归 harness 优化框架**，模型权重不变，只改 harness。两个递归层：

1. **任务级递归**：`Propose–Probe–Compose`——提出编辑 → 在同一任务上探测效果 → 从执行的行为差异里合成改进后的 harness（不需要 ground-truth）。
2. **Harness 级递归**：把每个任务采纳的 harness 和证据支持的教训写进一个持久的 `improvement harness`，指导后续任务。

### 8 个可编辑组件

system prompt、guardrails、memory、tool guidance、subagents、skills、scripts、plugins。

分组：前四个构造上下文；tool guidance/scripts 定义工具接口；subagents 编排委派；plugins 控制中间件。

### 效果（官方数据）

GLM-5 / Gemini 3.5 Flash：WorkBuddy-Bench +11.5 分、JobBench +4.5 分、LAB partial pass rate +11.8 个百分点。递归预算增加还能继续涨。

### 本机可用性：✗

- 要求 **Linux + Python 3.12 + uv**。
- 模型 benchmark 需要 Node 20+、Google Cloud CLI、Vertex AI 认证。
- LAB 需要 Pandoc/Poppler；WorkBuddy-Bench 需要 Docker。
- 本机 Windows 无 Docker（已核实），跑不了完整 benchmark。
- 但 **local demo**（`harness2-demo`）用确定性 editor + 真实 Python 执行，不需要模型凭据——可在 WSL2 试。

### 对 loxharness 的价值

**概念价值极高，代码不能直接用。** 它的 `Propose–Probe–Compose` 正是你的「评审 → 挑刺 → 修订」的自进化版本；8 个组件正好对应你的 skill/角色/memory/工具配置。但它是 benchmark 驱动、单任务优化，不是项目治理。借思路，不接代码。

---

## 2. ReasoningBank（记忆机制，最强参考）

来源：`google-research/reasoning-bank`，论文 2026，README 已抓原文。

### 它是什么

从**成功和失败轨迹**里学习的记忆机制，把推理过程当作记忆内容存下来。提出 memory-aware test-time scaling——记忆和 test-time scaling 双向协同，经验驱动记忆成为 agent 系统的另一个 scaling 维度。

### 实现

- 代码覆盖 SWE-Bench（基于 mini-swe-agent）和 WebArena（基于 browsergym）。
- 支持 GPT / Gemini / Claude 三个模型族。
- WebArena 需要 Docker；有 vendored patched webarena。
- 有 `autoeval` 模块做 LLM-as-judge 获取正确性信号。

### 对 loxharness 的价值

**直接对标你的「经验记忆 + 评审信号」。** 关键可借：

1. 失败轨迹和成功轨迹**同等重要**——你的 Review OS 里被否决方案、退回记录不应丢，正是这个思路。
2. LLM-as-judge 拿正确性信号——但你自己说过不能纯靠内部文档，所以 judge 必须配外部证据（Reality Check Gate）。
3. 记忆内容存的是「推理策略」而非原始对话——比存 transcript 更有用。

本机可用性：SWE-Bench 部分可能可跑（无 Docker 依赖？未核实）；WebArena 必须 Docker，本机不行。

---

## 3. MemSkill（meta-memory，最贴合技能自进化）

来源：`ViktorAxelsen/MemSkill`，NeurIPS'26，arXiv 2602.02474，**非 Google 官方**，Apache 2.0（README badge）。

### 它是什么

学习和进化「记忆技能」的框架，用于长周期 agent。关键区分（原文）：

> MemSkill 进化出的技能**不是**经验/程序记忆本身，而是一种 **meta-memory**——关注「提取什么记忆、怎么记、关注哪里、保留什么忘记什么」。

### 机制

- **Skill-conditioned memory construction**：每段用一组相关技能，一次性构造记忆。
- **Skill evolution from hard cases**：定期挖掘困难样本，改进现有技能、提出新技能。
- **Reusable skill bank**：共享、进化的技能库，支持跨数据集和跨基座模型迁移。
- 高通量评估：多 API key 轮询。
- 可中断训练恢复：从 checkpoint 恢复 controller/optimizer/operation bank/designer state。
- Benchmark：LoCoMo、LongMemEval、HotpotQA、ALFWorld。

### 对 loxharness 的价值

**这是你「技能如何配备、如何共享、如何自进化」的直接答案。** 你的 skill registry 应该分两层：

1. **业务技能**：怎么做一个任务（开发、调研、写内容）。
2. **记忆技能（meta）**：怎么记、记什么、忘什么——用 MemSkill 的机制自动进化。

这个区分我之前没做，是漏掉的。

---

## 4. OpenEvolve / AlphaEvolve（可评分问题的进化器）

来源：`algorithmicsuperintelligence/openevolve`，AlphaEvolve 开源实现，非 Google 官方。README 已抓：7600+ stars，MAP-Elites + island populations，被数百篇论文引用。

### 它是什么

用 LLM 变异程序，用 MAP-Elites 和岛屿种群进化。**前提：问题必须可评分**（"point it at any problem you can score"）。

### 对 loxharness 的价值

**只适用于可评分的部分**：harness 参数、代码优化、提示词进化。不适合评审性/社交性任务。如果你的自进化基金要自动化，可以用它做「可评分实验」的引擎，但评分函数要你自己定义——而评分函数正是评审 OS 的核心，不能外包。

---

## 5. 大厂框架对比（README 已抓）

| 框架 | 归属/License | 定位 | 关键能力 | 对 loxharness |
|---|---|---|---|---|
| **OpenAI Agents SDK** | OpenAI / 未在 README 明示（需单独核实） | 轻量多 agent 工作流，provider-agnostic（100+ LLM） | Agents/handoffs/tools/guardrails/human-in-the-loop/sessions/tracing；**Sandbox agents**（长周期容器）；agents-as-tools | handoffs 和 guardrails 可借；sessions 太浅 |
| **Google ADK 2.0** | Google / Apache 2.0（已核实） | code-first Python 框架，model/deployment-agnostic | **graph-based workflow runtime**（routing/fan-out/loops/retry/state/HITL/nested）；**Task API**（结构化 agent-to-agent 委派，多轮任务模式）；modular multi-agent | 最接近你要的执行层；Task API 比 handoffs 更贴合「议题组」 |
| **Claude Agent SDK** | Anthropic / 未核实 | Python SDK，捆绑 Claude Code CLI | query() 异步流；permission_mode/allowed_tools/disallowed_tools；cwd；完整工具集 | 权限模型可借；绑定 Claude 生态，不做底座 |
| **CrewAI** | CrewAIInc / MIT（已核实） | 高层多 agent 编排 | Crews（角色自治协作）+ Flows（事件驱动精确控制） | 角色概念最接近你的常驻/临时角色，但无治理层 |
| **Microsoft Agent Framework** | Microsoft / 未核实 | 搜索摘要称 2026-04-03 GA，合并 AutoGen + Semantic Kernel | **README 404，未核实** | 不纳入判断，等核实 |

### 共性判断

**没有一家做「项目治理层」。** 它们全都在解决「怎么让 agent 跑起来、怎么委派、怎么调工具」，没有一家解决：

- 怎么判断 BOT 交流是否恶性蔓延（Review OS）
- 怎么配备角色并让它专业（Role Compiler）
- 项目级隔离与证据链
- 体验式验收

**所以三层拆分的结论不变：自研内核 + 复用组件 + 上游适配。**

---

## 6. 集成建议（按优先级）

| 项目 | 集成方式 | 优先级 | 理由 |
|---|---|---|---|
| **Harness²** | 借 `Propose–Probe–Compose` 思路 + 8 组件分类，自研实现 | P0 | 概念最贴近自进化；代码因 Linux/Docker 约束不能直接接 |
| **ReasoningBank** | 借「成功+失败轨迹都存推理策略」的数据格式 | P0 | 直接补 Review OS 的经验记忆闭环 |
| **MemSkill** | 借 meta-memory 技能机制，建双层 skill registry | P1 | 技能自进化是明确需求，但依赖 skill 体系先成型 |
| **Google ADK** | 评估作执行层替代 LangGraph 的可能 | P1 | Task API + graph runtime 比 LangGraph 更贴合议题组 |
| **OpenEvolve** | 只用于可评分实验 | P2 | 评分函数本身不能外包 |
| **OpenAI Agents SDK** | 借 handoffs/guardrails 设计 | P2 | 非必需，ADK 已覆盖 |
| **CrewAI** | 借角色抽象 | P3 | 无治理层，参考价值有限 |
| **Claude Agent SDK** | 借权限模型 | P3 | 绑定生态，不做底座 |

---

## 7. 需要用户裁决的一点

用户说的「谷歌三个项目」与核查结果不一致。我找到的是：Harness²（Google 官方）、ReasoningBank（Google 官方）、MemSkill（论文，非官方）、SIM/CRSI（论文，未核实）、OpenEvolve（社区实现，非官方）。

如果用户心里有另外三个具体项目，需要给出名字；否则按本文的五个候选推进。
