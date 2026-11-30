# loxharness 语言栈决策：Go 还是 Python

状态：裁决文档。日期：2026-11-28。

触发：用户指出"是否采用 Go 作为核心，要评估其他 harness 如何设计，其他应该都是 Python 核心"。

## 1. 核实数据（GitHub API language 字段，2026-11-28）

| 项目 | 角色 | 主语言 |
|---|---|---|
| bytedance/deer-flow | 长周期 SuperAgent harness | **Python** |
| NousResearch/hermes-agent | 自我成长 agent | **Python** |
| SWE-agent/SWE-agent | 软件工程 agent | **Python** |
| openai/openai-agents-python | 多 agent 工作流框架 | **Python** |
| google/adk-python | agent 开发套件 | **Python** |
| crewAIInc/crewAI | 角色化多 agent 框架 | **Python** |
| langchain-ai/langgraph | agent 状态图 | **Python** |
| getzep/graphiti | 时序知识图谱 | **Python** |
| letta-ai/letta-code | 自改进 agent | TypeScript |
| All-Hands-AI/OpenHands | 软件开发 agent | TypeScript |
| elie222/rakazo | 常驻 AI 队友 | TypeScript |
| **yetone/magpie** | **模型/订阅池 + 网关** | **Go（唯一）** |

结论：**用户记忆正确**。所有以"agent 编排/执行/harness"为核心的项目都是 Python 或 TypeScript；Go 只有一个 magpie，而 magpie 不是 harness——它是模型路由与订阅池管理的基础设施。

## 2. 关键洞察：magpie 和 loxharness 不在同一层

| 层 | 职责 | 代表项目 | 语言 |
|---|---|---|---|
| L0 基础设施 | 模型/订阅池化、路由、网关、凭据 | magpie | Go |
| L1 执行框架 | agent 循环、工具、状态图 | LangGraph、OpenAI Agents SDK、ADK | Python |
| L2 Harness | 长周期任务、编排、评审、治理 | DeerFlow、Hermes、SWE-agent | Python |
| L3 应用 | 垂直场景 | OpenHands、Rakazo | TS/Python |

magpie 是 loxharness 的**下层组件**，不是同类物。组件集成不需要语言一致——HTTP + MCP 就是跨语言边界。

## 3. 三种形态的语言代价（修正上一版分析）

| 形态 | 语言 | 代价 |
|---|---|---|
| A 网关 API | Python 核心自由 | magpie 的 GUI/daemon 能力没进来 |
| **C 内嵌子进程 + 共享配置** | **Python 核心自由** | 两个进程；magpie 崩溃需拉起（但 magpie 自带 daemon + fallback） |
| B fork Go 源码融合 | **必须 Go** | 为了集成一个 L0 组件，牺牲整个 L2 harness 生态（LangGraph/Graphiti/ReasoningBank/MemSkill/Hermes 的 Python 实现全部不可直接复用）；Wails GUI 要剥离；magpie 迭代极快（0.1.4743），跟版成本高 |

**判断：B 形态是因小失大。** 用户说的"整体集成"，正确理解应该是"把 magpie 的全部能力作为 loxharness 的组件来用"（能力级整合），不是"源码级同语言融合"（形态 B）。能力级整合用 C 形态即可，且保持 Python 核心。

## 4. 裁决建议

**Python 3.12+ 核心 + magpie 作为内嵌进程（形态 C）+ React 前端。**

- Role Compiler → magpie gateway group 映射（HTTP /v1 + /v1/magpie/route 可解释）
- Library / Memory → MCP 挂载（magpie 已提供 magpie-memory MCP server）
- usage / quotas → /v1/magpie/usage、/v1/magpie/quotas（直接喂 SpendEvent）
- 每个 loxharness 项目 → 一个 magpie gateway-key（usage 分账 + 项目隔离映射）
- 组级健康检查 + 兜底组 + model.degraded 事件（覆盖免费池可靠性风险）

## 5. 保留的退路

若后续证实 magpie 的某个核心能力必须进程内访问且不开放 API（极可能不会出现，integrating.md 显示网关/MCP/管理 API 齐全），再局部 fork 那个子系统，而不是整体转 Go。

## 6. 证据边界

- 语言字段：GitHub API 实测（一级来源）
- magpie 能力清单：官方 README / docs/integrating.md / docs/subsystems/*（一级来源）
- 主流 harness 为何选 Python：生态常识 + 依赖推断（二级判断，未逐项目抓取 ADR）
