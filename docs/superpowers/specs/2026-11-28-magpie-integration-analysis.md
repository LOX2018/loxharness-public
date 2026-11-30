# magpie 整体集成到 loxharness 的架构判断

状态：用户澄清"直接用 magpie 内嵌"= 把 magpie 项目整体作为组件集成（不是只调网关）。日期：2026-11-28。

## 0. 先纠正理解

此前所有文档把"magpie 内嵌"理解成"经 magpie 本机网关调模型"——这是错的理解。
用户原意：**把 magpie 这个开源项目整体拿进 loxharness，作为它的一个组件/子系统**，
利用 magpie 已有的模型池、路由组、订阅额度、库（instructions/MCP/skills/subagents/hooks）、
记忆、预算、usage、artifact、masking 等能力，而不是自己重造这些。

## 1. magpie 本体实测事实（全部来自官方仓库 README / LICENSE / docs，2026-11-28 抓取）

| 项 | 事实 |
|---|---|
| 仓库 | github.com/yetone/magpie（MIT，Copyright 2026 yetone，4000+ stars） |
| 语言/栈 | Go 1.26.8；Wails v3 桌面（GUI 层）；bubbletea TUI；SQLite（sqlitedb）；gateway/middleware |
| 本机二进制 | v0.1.4743，109MB 单文件（magpie.exe + magpie.com） |
| 定位 | "All your plans, one pool. Any agent."——把订阅/API key/本地模型池化，为所有 agent 提供模型 |
| 网关端口 | 127.0.0.1:3425（默认，settings.json 可改）；/v1/chat/completions、/v1/responses、/v1/messages、/v1beta/models/...:generateContent、/v1/models |
| 网关 key | `magpie-<app-id>` 命名应用，usage 按应用分组；本机任何 key 可用 |
| 关键 API | `GET /v1/magpie/route?session=` 查路由组本轮选中模型+fallback；`GET /v1/magpie/quotas` 订阅额度；`GET /v1/magpie/usage` 与 `/usage/requests`（含 session/subagent/parent_agent）；`GET /v1/magpie/usag...` 增量账本 |
| Internal 子系统 | 100+ 包：provider, gateway, agent, agentenv, agentplug, artifact, budget, catalog, library, memory, plugin, pluginrt, usage, usageapi, masking, pii, middleware, routes, sessions, settings, sqlitedb, stats, steady, stall, fasttools, browsermcp, imagemcp, mcpauth, otlp, netguard... |
| Library | instructions / MCP servers / skills / hooks / subagents / slash commands / rules / RTK / billion-context；magpie 负责写入每个 agent 自己的配置文件（只收回自己写的） |
| Memory | 每个 memory 一个 Markdown 文件（YAML front matter），作用域 global/project:<git remote>/agent:<id>；kind = profile/preference/rule/reference/fact/procedure/episode；status = active/candidate/archived/superseded；MCP 暴露 memory_search/save/forget/context；digest 注入 agent instructions；项目按 git remote 共享（所有 clone/worktree） |
| Gateway 能力 | 路由组（12 策略）、fallback、预算（gwbudget）、middleware、session、request hooks、tool gateway（gwtool）、usage 账本 |

## 2. "整体集成"的三种形态（按侵入度排序）

### 形态 A：外部进程 + 网关/API（最浅，等于我之前理解的加强版）
LoxHarness 作为"一个 agent"接 magpie：写 `magpie-<loxharness-app-id>` key，走 /v1 网关，
读 /v1/magpie/route /quotas /usage 做路由可解释和成本账；Library/Memory 通过 MCP 挂载。
- 优点：零 fork、零维护 magpie 源码；可立即用。
- 缺点：magpie 的 GUI/TUI/daemon/agent-wiring 这些"整体能力"没进来；loxharness 仍是独立进程，
  项目隔离/评审 OS 之外的能力（订阅池管理 UI、配置面板）要靠 magpie 自己的界面。
- 判断：这是"以 magpie 为组件"的最低可行形态，但不是用户说的"整体"。

### 形态 B：嵌入 magpie 的 internal 库（Go 进程内，中等侵入）
LoxHarness 核心用 Go 写，import `github.com/yetone/magpie/internal/...`——但 Go 的 internal
包**只允许同 module 内 import**，外部项目无法直接 import。必须：
- 方案 B1：fork magpie 仓库，在 fork 里加 loxharness 的 module/包（同 module 内可用 internal）；
  loxharness = magpie fork + 自己的 review/os/orchestration 包。
- 方案 B2：把 magpie 的 internal 包复制进 loxharness 仓库作为 vendor/子模块（MIT 允许），
  自己维护升级。
- 优点：真正"整体作为组件"——provider/gateway/library/memory/usage 全在进程内，
  不需要单独跑 magpie 二进制；可以共享 SQLite、复用 session/route/receipt 逻辑。
- 缺点：Go 技术栈锁定（用户原本预期 Python 核心 + React 前端）；fork 维护负担；
  magpie 迭代极快（版本号 0.1.4743、docs 里有大量 issue 号），跟版成本高；
  Wails GUI 层要剥离，只保留 internal 核心。
- 关键判断：**如果"整体集成"是硬需求，语言栈必须跟着 magpie 走 Go**——
  否则只能走 A 或 C。这是必须先裁决的第一分叉。

### 形态 C：magpie 作为内嵌子进程 + 共享配置目录（折中）
LoxHarness 启动时拉起 `magpie serve --gateway`（或复用已在运行的实例），
共享 ~/.config/magpie 配置；通过 magpie gateway-key 给每个 loxharness 项目发独立 key
（实现项目级 usage 分账）；Library/Memory 通过 MCP 挂载；magpie 的 GUI 供用户管理订阅。
- 优点：不 fork、不锁语言（Python 核心可直接走 HTTP/MCP）；能力全部可用；
  项目隔离用 gateway-key + usage 分账实现（每个 project 一个 key）。
- 缺点：两个进程、两个部署单元；magpie 崩溃要检测拉起（这正是我们发现的可靠性问题）；
  "整体"程度介于 A 和 B 之间。
- 判断：**对个人开发者+Windows 无 Docker，C 是工程上最现实的"整体集成"**。
  但用户要的"整体作为组件"如果指源码级融合，只有 B。

## 3. 与 loxharness 架构的五维对齐

| magpie 已有 | loxharness 原计划 | 对齐结论 |
|---|---|---|
| 模型路由组（12 策略）+ fallback + accounts 额度 | Model Router（Role Compiler 输出 role→group） | 直接复用，不重造；角色绑定 group，路由可解释用 /v1/magpie/route |
| Library（instructions/MCP/skills/hooks/subagents/rules） | Skill Registry（双层）+ Tool/MCP Hub + Role Compiler 的角色 brief | **部分复用**：magpie Library 管"给各 agent 注入什么"，loxharness 的 Review OS/角色编译/双层技能是 magpie 没有的治理层，要建在其上 |
| Memory（Markdown 文件 + scope/kind/status + MCP + digest） | 四作用域 Memory Store + 巩固/衰减 | **部分复用**：magpie memory 的 scope(kind/status) 与 loxharness 四作用域高度相似但按 git remote 分项目；loxharness 的"项目=一等隔离边界"与 magpie 的 git-remote 项目定义不同，需适配；E0-E5 证据分级是 loxharness 独有 |
| budget/gwbudget + usage/usageapi（含 subagent 归属） | Capital Ledger（后话）+ SpendEvent | **直接复用账本层**：magpie 的 usage/requests 已含 session/subagent/parent_agent——正好喂 SpendEvent；loxharness 的评审预算分池要另建 |
| gateway/middleware/route hooks + masking/pii | Review OS 的执行边界强制 + 凭据不落地 | **复用 masking/pii**（密钥脱敏在 magpie 已实现）；策略引擎仍是 loxharness 自己 |

**结论**：magpie 整体覆盖了 loxharness 技术栈矩阵里"复用组件"那一层的 80%
（模型路由/库/记忆/账本/脱敏/可观测），而且质量远超从零选型。原计划里
LiteLLM、自建 memory store、自建 usage 账本、自建 MCP hub 都可以砍掉——
前提是采用形态 B 或 C。

## 4. 需要用户裁决的三个问题

1. **集成形态**：A（网关 API）/ B（fork Go 源码融合）/ C（内嵌子进程+共享配置）——
   这是"整体作为组件"的确切含义，决定了语言栈和全部架构。
2. **语言栈**：若 B，loxharness 核心必须 Go；若 A/C，可保持 Python 核心。
3. **项目隔离映射**：magpie 的 project = git remote（给所有 clone 共享），
   loxharness 的 project = 一等隔离边界（任务/证据/评审）。两者如何映射？
   建议：loxharness project 对应一个 magpie gateway-key（usage 分账），
   项目记忆通过 magpie memory 的 project:<key> scope 存储，key 用 loxharness project_id 而非 git remote。

## 5. 下一步（不写好不罢休）

- 若选 B：抓 magpie 的 internal/gateway、internal/library、internal/memory 的核心源码结构，
  设计 loxharness 作为 magpie fork 的模块布局 + Wails GUI 剥离方案。
- 若选 C：实测 magpie serve --gateway 的启动、gateway-key 分项目、MCP 挂载 Library/Memory 的完整链路。
- 形态未定前，不写任何集成代码。
