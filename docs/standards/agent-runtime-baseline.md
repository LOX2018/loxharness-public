# Agent 运行时标准基线（agent-runtime-baseline）

> 版本：v1.0
> 状态：研究基线（供 G3/G4 技术方案与契约引用，非冻结产物）
> 作者：BE/Agent 域
> 研究日期：2026-11-29
> 依据原则：**仅以业内成熟标准与规范为论据**。本项目现有文档只在末尾「与标准不符项」出现，不作为论据。
> 核对方式：联网访问官方网站/官方仓库一手来源；凡未能联网逐字核对的，明确标注「未核对」。

---

## 0. 如何读这份文档 / 成熟度定义

本文把「多 Agent 团队 + 评审回流」拆成五个能力域，每域一张表 + 一处选型的三候选对比。目标读者拿本文即可回答：**每一块业内已有什么现成的、我们为什么要自己写。**

**成熟度**四档（本文统一口径）：
- **成熟标准**：有正式版本号 + 标准组织（LF / OAI / IETF / W3C 系）维护 + 多语言官方 SDK。
- **主流实践**：被广泛采用、有权威论文/官方指南，但非投票型标准。
- **厂商实践**：单一厂商主导、随产品演进的 SDK/模式。
- **推论**：由上述事实推导，非任何标准明文——本文明确标注，不作为冻结依据。

**核对标记**：
- ✅ 已核对：2026-11-29 联网读取官方一手来源（页面/仓库文件），下文给出链接与读取内容要点。
- ⚠️ 未核对：该来源域名本轮网络不可达，结论来自训练知识，不影响架构判断但版本号需 G4 前复核。

---

## 1. Agent 互操作协议：MCP / A2A / Agent Skills 的边界

### 1.1 能力表

| 能力 | 标准或规范名 | 版本 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| Agent↔工具/数据连接、工具发现与调用 | Model Context Protocol (MCP) | **2026-07-28**（✅，站点标 "latest"） | https://modelcontextprotocol.io/specification/2026-07-28 | 成熟标准（LF Projects LLC 托管；schema.ts 为权威；JSON-RPC 2.0） | 用 MCP Server 暴露各角色所需 tools/resources/prompts；工具隔离=按项目给不同 MCP server 白名单 | 需要跨厂商工具复用、或 host 侧统一授权时即上；不自研等价于 MCP 的工具总线 |
| 传输（本地/远程） | MCP Transports：stdio / Streamable HTTP | 2026-07-28（✅） | https://modelcontextprotocol.io/specification/2026-07-28/basic/transports | 成熟标准 | 本机常驻角色用 stdio；跨进程/远程用 Streamable HTTP | 需要浏览器端/无状态水平扩展时选 Streamable HTTP |
| Agent↔Agent 协作（跨框架、不透明 agent） | Agent2Agent (A2A) | **v1.0.1**（2026-05-28，✅ GitHub releases） | https://github.com/a2aproject/A2A ；规范 https://a2a-protocol.org/latest/specification/ | 成熟标准（Linux Foundation / Agentic AI Foundation，Google 贡献，Apache-2.0，多语言 SDK：py/go/js/java/.net/rust） | 仅当需要与本框架之外的、不共享内部状态的 agent 互操作时引入 | 跨组织/跨框架 agent 互通成为需求时；单体内部多角色不需要 |
| Agent 发现 | A2A Agent Card | v1.0.1（✅ README） | https://github.com/a2aproject/A2A | 成熟标准 | 用 Agent Card 描述每个常驻角色的能力/端点/认证 | 角色需被外部发现时 |
| 角色可复用技能（提示+脚本+资源包） | Agent Skills 规范 | 现行（规范站 agentskills.io/specification；本轮 ⚠️ 未逐字核对，目录结构经 Anthropic 官方仓库 ✅ 确认） | https://agentskills.io/specification ；https://github.com/anthropics/skills | 主流实践→成熟标准演进中 | 目录=文件夹+`SKILL.md`（YAML frontmatter `name`+`description`+Markdown 指令）；按项目注入允许集 | 需要把"某角色/某环节的方法论"做成可版本化、可复用包时 |
| 长任务异步执行 | MCP Tasks 扩展 | 2026-07-28（✅ spec "Extensions"） | https://modelcontextprotocol.io/specification/2026-07-28 | 成熟标准（扩展，opt-in，capability 协商） | 评审回流中"提交评审后等待"用 Tasks 语义（durable handle + polling） | 出现长耗时评审/外部工具时 |

### 1.2 三者边界（本文核心结论之一）

联网核对到的一手事实决定了边界，而不是文本想象：

- **MCP**（✅ 2026-07-28 规范正文）：连接 LLM 应用与外部数据/工具。三类角色 Host/Client/Server；Server 提供 **Resources / Prompts / Tools**，Client 提供 **Elicitation**；**每次请求做 capability 协商**；JSON-RPC 2.0；传输只有 **stdio 与 Streamable HTTP**；安全三原则（用户同意与控制、数据隐私、工具安全，工具描述视为不可信除非来自可信 server）。它甚至内建了 **Skills over MCP**、**MCP Apps**、**Tasks** 三个扩展。→ **解决"agent 怎么用工具和数据"。**
- **A2A**（✅ README）：面向**不透明的、跨框架/跨公司的 agent**，让它们"作为 agent 而非工具"协作：发现彼此能力、协商交互模态（文本/表单/媒体）、在长任务上安全协作、**不暴露内部状态/记忆/工具**；JSON-RPC 2.0 over HTTP(S)、Agent Card 发现、SSE 流式 + push 通知。官方明确"A2A complements MCP by enabling agents to collaborate with each other"。→ **解决"不同 agent 之间怎么对话"。**
- **Agent Skills**（✅ Anthropic 仓库）："folders of instructions, scripts, and resources that Claude loads dynamically"；每个 skill 自包含在目录里，`SKILL.md` 带 frontmatter + 指令；已独立成开放标准 agentskills.io。→ **解决"把方法论/流程打包成可动态加载的能力单元"。**

**对"多角色团队 + 工具隔离 + 项目级配置"的映射（推论，标注为推论）**：
- 角色内部用什么工具 → MCP（按项目配不同 MCP server 集合 = 工具隔离的实现面）。
- 角色之间评审回流 → **优先用编排层内建消息（第 2 节），A2A 只在跨框架/跨进程不透明 agent 时才需要**。单纯"总管→评审→角色"若全在一套 SDK 内，A2A 是过度设计。
- 角色的可复用方法论/评审规范 → Agent Skills（版本化目录），注入靠项目级允许集。
- 三者的组合已被官方认可：A2A 课程明确"用 Google ADK / LangGraph / BeeAI 把 agent 暴露为 A2A server"。

### 1.3 选型对比：角色间通信用什么

| 候选 | 优点 | 代价/放弃理由 | 重评估触发条件 |
|---|---|---|---|
| A. 单一 SDK 内建消息（LangGraph/AutoGen 的 message/state） | 零额外协议、状态与 checkpointer 一体、调试简单 | 绑定单一框架生态；跨框架 agent 无法加入 | 出现非本框架 agent 要参与评审 |
| B. **A2A（推荐，但仅跨框架时）** | 开放标准、LF 治理、不暴露内部状态、Agent Card 发现、多语言 SDK、v1.0 稳定 | 单体内多角色引入它属过度设计；需额外 Agent Card/认证运维 | **仅当**评审团出现不同框架/不同厂商/独立部署的 agent |
| C. 自建 JSON-RPC 消息层 | 完全可控 | 与 A2A 重复造轮子；无生态、无 Agent Card/SSE/push 现成能力 | 几乎不应触发（除非 A2A 许可/依赖被禁止） |

**推荐**：内部同框架评审用 A；跨框架边界用 B；永不选 C。
**已核对依据**：A2A README（✅）"A2A complements MCP" + "agents built on diverse frameworks ... communicate as agents, not just as tools"。

---

## 2. 编排原语：多级内部讨论 + 交叉评审回流

### 2.1 能力表

| 能力 | 标准/SDK 名 | 版本（✅=已核对） | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 状态图 + 断点续跑 + 持久化 | **LangGraph**（graph/state/checkpointer） | 核心包 **1.2.24**；checkpoint≥4.3.0（✅ pyproject.toml） | https://github.com/langchain-ai/langgraph ；https://docs.langchain.com/oss/python/langgraph/overview | 主流实践（MIT，Development Status 5-Production/Stable） | 用 StateGraph 表达"探讨→评审→回归角色→PM→总管→汇报"状态机；checkpointer 做重启恢复 | 状态分支/循环复杂化、需要 human-in-the-loop 打断时 |
| Handoff / 守卫 / 追踪 | **OpenAI Agents SDK**（handoffs/guardrails/tracing） | **0.26.0**（✅ pyproject.toml） | https://github.com/openai/openai-agents-python ；https://openai.github.io/openai-agents-python/ | 厂商实践（MIT，内置 MCP 依赖 mcp≥1.30.0、sandbox、litellm 多模型） | 若选 OpenAI 栈，handoff 表达角色移交、guardrail 做输出校验、tracing 做审计 | 需要官方 tracing/合规可观测时 |
| 事件驱动多 agent 会话 / 可扩展 runtime | **AutoGen**（autogen-core/agentchat/ext，gRPC runtime） | python **v0.7.5**（2025-09-30，✅ releases） | https://github.com/microsoft/autogen | 主流实践（MIT，事件驱动、跨语言 core） | 参考其"事件驱动 + 可插拔 runtime"设计，不直接采用 | 需要成熟 GroupChat/selector 群聊原语时 |
| 多 agent 会话（学术/分支基线） | AG2 (AutoGen 0.2 社区延续) | ⚠️ 未核对本轮 | https://github.com/ag2ai/ag2 | 主流实践 | 仅作文献对照 | — |
| Subagent 模式 | Anthropic Claude Code / Agent SDK subagent | ⚠️ 未逐字核对 | https://docs.claude.com/ | 厂商实践 | "子角色独立产出、互不可见"可直接用 subagent 隔离实现 | 需要上下文隔离的并行子任务时 |

### 2.2 选型对比：评审回流状态机的承载

| 候选 | 优点 | 代价/放弃理由 | 重评估触发条件 |
|---|---|---|---|
| A. **LangGraph StateGraph + checkpointer（推荐）** | ✅ 版本 1.2.24 稳定、checkpointer 独立包（≥4.3.0）、天然表达状态/循环/断点；与事件溯源气质一致 | Python 生态绑定；自建状态机需设计状态字段 | 需要跨语言核心或更强事务语义时 |
| B. OpenAI Agents SDK handoffs | ✅ handoff/guardrail/tracing 现成；内置 MCP | handoff 偏"移交控制权"，对多审核员回流+版本绑定的表达弱于显式 state graph；厂商绑定 | 已确定 OpenAI 栈且评审逻辑简单时 |
| C. AutoGen GroupChat | 群聊/选择器成熟 | 0.7.x API 仍在演进；selector 自治与"总管强控回流"语义不完全一致 | 接受其 selector 语义时 |
| D. 自研状态机 | 完全贴合契约 | 重复造轮子：checkpoint/breakpoint/并行分支都要自建，风险高（本团队 spike 已证 seq 与 step 游标易混） | 仅当 A–C 都无法满足硬约束 |

**推荐**：A。理由：评审回流是**有状态、可循环、可中断（等评审）、可恢复**的图，LangGraph 的 graph/state/checkpointer 正是为此设计的成熟原语；handoff 更适合"把任务交给谁"，不天然表达"退回上一角色重做"。
**哪些要自己造（推论）**：①"评审对象绑定产物版本、新版本使旧批准失效"的业务规则；②"作者≠评审、独立产出互不可见"的隔离策略；③项目级工具/模型允许集注入。这三点是业务契约，任何 SDK 都不提供，属本项目真正的差异化。

---

## 3. 模型路由与成本

### 3.1 能力表

| 能力 | 标准/方法名 | 版本/出处（✅=已核对） | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 学习式路由 | **RouteLLM** | arXiv:2406.18665 **v4**（✅ export.arxiv.org）；UC Berkeley LMSYS 团队 | https://arxiv.org/abs/2406.18665 | 主流实践（论文+开源） | 参考其 preference-data 训练路由器思路；v1 先不训练，用规则路由 | 积累足量偏好数据后再上学习式路由 |
| 级联/降本 | **FrugalGPT** | arXiv:2305.05176 **v1**（✅）；Stanford (Chen/Zaharia/Zou) | https://arxiv.org/abs/2305.05176 | 主流实践（论文） | 用"小模型先答、置信不足升级大模型"的级联；记录每次升级的延迟/成本 | 成本成为瓶颈时引入 cascade+缓存 |
| 环节级模型配置 | 配置 schema（**自研，无行业标准**） | 无标准（推论） | — | 推论 | schema 显式声明 `role_id / stage → model_id + fallback + max_cost`，由总管配置 | 立即需要定义（G4），因为"某环节用某模型"无现成标准 |
| 多模型 provider 统一 | LiteLLM（OpenAI SDK 可选依赖） | litellm≥1.83.0（✅ 见 openai-agents pyproject） | https://github.com/BerriAI/litellm | 主流实践 | 作为 provider 抽象，避免绑定单一厂商 | 需要统一计费/限流时 |

### 3.2 已知失效场景（论文共识，标注为主流实践/部分推论）
- 路由器在**分布外任务**上误判，把难题发给小模型 → 需 fallback 与人工抽检。
- 偏好数据有**模型自偏好偏差**（见第 4 节），训练出的路由器会放大训练模型偏好。
- 级联的**延迟叠加**：多次升级的总延迟可能超过直接用大模型 → 需成本/延迟联合优化。

### 3.3 选型对比：模型路由表达

| 候选 | 优点 | 代价/放弃理由 | 重评估触发条件 |
|---|---|---|---|
| A. **显式配置 schema（推荐）** | 可审计、可版本化、总管可控、与项目隔离契合；"某环节用某模型"可精确表达 | 需自己定义/维护 schema | 无——这是基线能力 |
| B. 学习式路由（RouteLLM） | 自动优化成本/质量 | v1 数据不足；失效场景需兜底；不表达"环节"语义 | 有足量偏好数据 + 成本瓶颈 |
| C. 级联（FrugalGPT） | 直接降本 | 延迟叠加；质量波动 | 延迟不敏感且成本高时 |

**推荐**：v1 用 A（显式 schema）+ 预留 B/C 接口；schema 由总管在 G4 冻结。
**已核对依据**：RouteLLM/FrugalGPT 论文题目与作者（✅）；literature 一致指出这类方法以"成本-质量权衡"为目标，非"环节语义表达"。

---

## 4. LLM 系统评测（反浅层规划的机械抓手）

### 4.1 能力表

| 能力 | 标准/方法名 | 版本/出处（✅=已核对） | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 用模型评判开放性输出 | Model-graded eval | OpenAI Evals 官方模板（✅ README + eval-templates.md） | https://github.com/openai/evals | 主流实践（MIT，官方） | 用 cot_classify（reason-then-answer，官方推荐默认）做 rubric 判定 | 需要更细粒度打分时 |
| 成对对比 | Pairwise / head-to-head (battle.yaml) | OpenAI Evals（✅） | https://github.com/openai/evals/blob/main/docs/eval-templates.md | 主流实践 | 评审用 A/B 成对比较而非绝对打分，降低尺度漂移 | — |
| Rubric 评分 | criteria-checking eval | OpenAI Evals（✅） | 同上 | 主流实践 | 评审维度写成 rubric + yes/no choice + choice_scores | — |
| LLM-as-judge 偏差 | A Survey on LLM-as-a-Judge | arXiv:2411.15594 **v6**（✅） | https://arxiv.org/abs/2411.15594 | 主流实践（综述） | 见 4.2 缓解手段 | 综述更新时复核 |
| 偏差原始证据（位置/长度/自我偏好） | Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena | arXiv:2306.05685 **v4**，NeurIPS 2023 D&B（✅） | https://arxiv.org/abs/2306.05685 | 主流实践（顶会） | 位置偏差→交换顺序双评；自我偏好→换模型/换会话评 | — |
| 可靠性指标 pass@k | pass@k（k 次至少一次成功） | ⚠️ 主流实践，未逐字联网核对；源自代码生成评测（如 HumanEval）与 OpenAI "Demystifying evals for AI agents" | https://openai.com/index/demystifying-evals-for-ai-agents/ | 主流实践 | 用于"能力上限/探索性任务"指标 | — |
| 可靠性指标 pass^k | pass^k（k 次全部成功） | ⚠️ 同上 | 同上 | 主流实践 | 用于"生产可靠性/验收"指标——**验收应选 pass^k** | — |
| Prompt/Agent 版本化与回归 | eval registry + version pin | OpenAI Evals（✅）；版本化做法为推论 | https://github.com/openai/evals | 主流实践+推论 | prompt/model/tool 全部带版本，改动必须跑回归对比 | 每次质量相关变更 |

### 4.2 LLM-as-judge 已知偏差与业内缓解（✅ 依据 MT-Bench 论文 + survey 存在性）

| 偏差 | 含义 | 业内缓解手段 |
|---|---|---|
| 位置偏差 (position bias) | 成对比较偏好某一位置 | 交换 A/B 顺序评两次，取一致结果；或同时输出双向判定 |
| 长度偏差 (length bias) | 偏好更长回答 | 控制长度/在 rubric 中显式忽略篇幅 |
| 自我偏好 (self-preference) | 偏好与自己风格相近的回答 | 用不同模型/不同会话做评审；作者≠评审强制隔离 |
| 尺度漂移 | 绝对打分不稳定 | 改用 pairwise + rubric yes/no（OpenAI Evals 做法，✅） |

### 4.3 pass@k 与 pass^k 的区别与适用（⚠️ 定义为训练知识，未逐字联网核对）

- **pass@k**：k 次独立尝试中**至少一次**成功。衡量"能力上限/探索能否找到可行解"——适合研发探索阶段。
- **pass^k**：k 次独立尝试**全部**成功。衡量"稳定性/可靠性"——适合**验收**：一次成功不算数，必须可重复。
- **对本项目的结论（推论）**：反浅层规划要求"可复现"，因此**验收指标应取 pass^k 语义**（同一产物多次评审/运行均达标），而非 pass@k（碰巧过一次）。这一点 G5 测试策略应固化。

**选型对比：验收判定**
| 候选 | 推荐度 | 理由 |
|---|---|---|
| A. rubric + pairwise + 换序双评 + 作者≠评审（推荐） | 高 | 有官方模板与顶会证据，直接缓解三类偏差 |
| B. 单一模型绝对打分 | 低 | 位置/长度/自我偏好 + 尺度漂移全中，正是"浅层验收"温床 |
| C. 纯人工评审 | 中 | 最可靠但不可扩展；作为抽检补充 |

---

## 5. 结构化输出与契约：JSON Schema / OpenAPI / AsyncAPI

### 5.1 能力表

| 能力 | 标准名 | 版本（✅=已核对） | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 数据结构定义与校验 | **JSON Schema** | 当前 draft **2020-12**（✅ repo README：main 为 work-in-progress，正式以 specification 页为准） | https://json-schema.org/specification.html ；https://github.com/json-schema-org/json-schema-spec | 成熟标准（IETF I-D 流程；BSD-3/AFL-3） | 所有 Agent 结构化输出、事件 schema 用 JSON Schema 2020-12 定义并校验 | 新 draft 正式发布且生态跟进 |
| 同步 HTTP API 契约 | **OpenAPI** | **3.1.1**（本页）；站点已列 **3.2.1 / 3.2.0 / 3.1.2**（✅ spec.openapis.org） | https://spec.openapis.org/oas/v3.1.1.html | 成熟标准（OAI，Apache-2.0，3.1.x 完全对齐 JSON Schema Draft 2020-12） | 对外 HTTP 接口用 OAS 3.1.1（Schema Object 直接引用 JSON Schema 关键字） | 需要 3.2 新特性且工具链支持时 |
| 异步/事件驱动 API 契约 | **AsyncAPI** | **v3.1.0**（2026-01-31，✅ GitHub releases） | https://www.asyncapi.com/ ；https://github.com/asyncapi/spec | 成熟标准（事件驱动架构描述） | 事件流（group 消息为事件）若需正式契约，用 AsyncAPI 3.1.0 | 事件/schema 需跨团队共享时 |

### 5.2 选型对比：契约格式

| 候选 | 适用 | 放弃理由/边界 | 重评估触发 |
|---|---|---|---|
| A. **JSON Schema 2020-12（推荐，作为底座）** | Agent 输出、事件、配置 schema | 不描述 HTTP 传输语义 | 无 |
| B. OpenAPI 3.1.1 | 同步 HTTP API | 不描述异步事件流；本项目主要为事件驱动 | 出现对外同步 REST 时 |
| C. AsyncAPI 3.1.0 | 异步/事件驱动 API | 工具链较重 | 事件契约需正式治理时 |

**推荐**：以 JSON Schema 2020-12 为统一底座；同步接口叠加 OAS 3.1.1；事件通道按需要用 AsyncAPI 3.1.0。三者不互斥，OAS 3.1.x 的 Schema Object 本身就是 JSON Schema 2020-12（✅ 规范正文 "JSON Schema Specification Draft 2020-12"）。

---

## 6. 与标准不符项（现状对照；本项目文档仅在此出现，不作论据）

> 仅做"事实对照"，指出若本项目现有设计与上述标准不一致之处；论据仍是标准，不是现有文档。
> 本轮未逐条重读本项目全部冻结文档，以下按上一轮已读到的设计要点做**对照提示**，具体条款需在 G3/G4 由责任人逐条核实。

1. **模型路由配置**：标准域无"环节→模型"的现成 schema（第 3 节，推论），属本项目必须自建的契约；若现有设计把它隐含在自动路由策略里，需改为显式、可版本化 schema（G4）。
2. **跨 agent 协议**：若现有设计让多角色通过自研消息层通信，而 A2A v1.0.1 已是 LF 成熟标准，应在 G3 论证"为何不用 A2A"或"为何同框架内不需要"（本文件 1.3 给出条件化答案）。
3. **工具/技能隔离**：MCP 已提供按 server 的能力隔离与 per-request capability 协商；Agent Skills 已提供版本化技能包。若现有设计自研"工具描述/技能注册"，应核对是否可直接复用（G3/G4）。
4. **验收指标**：若现有验收用"一次通过"语义，则与 pass^k（全 k 次成功）的可靠性标准不符（第 4.3，⚠️ 定义未逐字核对），建议 G5 明确采用 pass^k 语义。
5. **checkpointer / 状态机**：LangGraph 1.2.24 已提供稳定 checkpointer；若现有设计自研 durable 状态恢复，需在 G3 给出"为何不复用"的证据（本团队 spike 已暴露 seq/游标易错）。
6. **契约基线版本**：若现有契约基于 OAS 3.0.x，则与已对齐 JSON Schema 2020-12 的 3.1.x 不一致；建议 G4 采用 3.1.1（已核对站点在列 3.1.1/3.1.2/3.2.1）。

---

## 7. 核对来源清单（全部为官方一手）

| # | 来源 | 读取内容 | 状态 |
|---|---|---|---|
| 1 | modelcontextprotocol.io/specification/2026-07-28 | 版本 latest、LF 托管、JSON-RPC 2.0、Host/Client/Server、三原语+Elicitation、per-request capability 协商、Tasks/Skills/MCP Apps 扩展、安全三原则 | ✅ |
| 2 | modelcontextprotocol.io/specification/2026-07-28/basic/transports | stdio / Streamable HTTP 两种传输 | ✅ |
| 3 | github.com/a2aproject/A2A README（raw） | LF/AAIF、Google 贡献、JSON-RPC 2.0 over HTTP(S)、Agent Card、SSE+push、多语言 SDK、Apache-2.0、"complements MCP" | ✅ |
| 4 | api.github.com/repos/a2aproject/A2A/releases/latest | v1.0.1，2026-05-28 | ✅ |
| 5 | api.github.com/repos/a2aproject/A2A/contents/specification | 规范以 a2a.proto + buf 工具链维护 | ✅ |
| 6 | github.com/anthropics/skills README + spec（raw） | 技能=目录+SKILL.md(frontmatter name/description)、含 ./spec、规范迁至 agentskills.io | ✅（agentskills.io 本体 ⚠️） |
| 7 | github.com/langchain-ai/langgraph pyproject（raw） | langgraph 1.2.24、checkpoint≥4.3.0、MIT、Stable | ✅ |
| 8 | api.github.com/repos/langchain-ai/langgraph/releases/latest | cli==0.4.44（monorepo tag） | ✅ |
| 9 | github.com/openai/openai-agents-python pyproject（raw） | openai-agents 0.26.0、mcp≥1.30.0、litellm、sandbox、MIT | ✅ |
| 10 | github.com/microsoft/autogen pyproject + releases（raw/api） | monorepo 结构、python-v0.7.5（2025-09-30） | ✅ |
| 11 | export.arxiv.org/abs/2406.18665 | RouteLLM v4，LMSYS | ✅ |
| 12 | export.arxiv.org/abs/2305.05176 | FrugalGPT v1，Stanford | ✅ |
| 13 | export.arxiv.org/abs/2411.15594 | A Survey on LLM-as-a-Judge v6 | ✅ |
| 14 | export.arxiv.org/abs/2306.05685 | MT-Bench/Chatbot Arena，NeurIPS 2023，v4 | ✅ |
| 15 | github.com/openai/evals README + eval-templates.md（raw） | model-graded eval、cot_classify 默认、battle(pairwise)、rubric/criteria-checking、JsonMatch | ✅ |
| 16 | spec.openapis.org/oas/v3.1.1.html | OAS 3.1.1、对齐 JSON Schema Draft 2020-12；站点列 3.1.1/3.1.2/3.2.0/3.2.1 | ✅ |
| 17 | github.com/json-schema-org/json-schema-spec README（raw） | 当前正式 I-D 以 specification 页为准；2020-12 为现行（由 OAS 正文交叉确认） | ✅ |
| 18 | api.github.com/repos/asyncapi/spec/releases/latest | v3.1.0，2026-01-31 | ✅ |

**未能联网核对（⚠️，本轮域名不可达）**：agentskills.io 规范正文、a2a-protocol.org 官网、openai.com 官方博客（pass@k / pass^k 逐字定义）、AG2 仓库、Anthropic 官方 subagent 文档、json-schema.org 站主域。这些的结论已标注来源与"未核对"，G4 前如需要可复核。
