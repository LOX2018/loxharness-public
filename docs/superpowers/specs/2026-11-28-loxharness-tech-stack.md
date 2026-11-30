# loxharness 技术架构与开源组件选型

状态：历史调研；其中数据库方向已被 `docs/ADR/ADR-004-database-postgresql.md` 更新为 PostgreSQL 正式主库，执行层仍需重新评估。保留原文供选型追溯。

调研方式：2026-11-28 抓取 DeerFlow / Hermes / Rakazo / LLM Space / mem0 / Letta / Zep / LiteLLM / Graphiti / Langfuse / E2B / MCP SDK / React Flow 的官方 README、pyproject.toml 与 LICENSE。未核实项明确标注。

用户约束（2026-11-28）：经济模型暂不考虑；不做「通过现有 harness 跑 MVP」；要做的是替代现有 harness 的产品。

---

## 0. 核心判断：三层拆分

不要问「用哪个开源项目当底座」。正确答案是拆成三层：

```text
┌──────────────────────────────────────────────┐
│ 自研内核（护城河，不能外包）                    │
│ 评审 OS · 角色 Compiler · 证据链 · 项目隔离     │
│ 体验式验收 · 外部探索调度 · 主动性契约           │
├──────────────────────────────────────────────┤
│ 复用组件（成熟能力，拿来即用）                  │
│ 模型网关 · 记忆层 · 沙箱 · 可观测 · 图 UI · MCP │
├──────────────────────────────────────────────┤
│ 上游适配（只做映射，不改核心）                  │
│ DeerFlow 执行适配 · LLM Space 评估适配          │
└──────────────────────────────────────────────┘
```

**判断依据**：loxharness 的差异化在「怎么判断 BOT 干得好不好」和「怎么配备角色」，不在「怎么调模型」「怎么画树」。后者都有成熟开源，重复造是浪费；前者没有现成方案，必须自研。

---

## 1. 为什么三个上游都不做底座

| 项目 | 实测事实 | 为什么不能当底座 |
|---|---|---|
| **DeerFlow** | MIT；2.3.0-dev；Python≥3.12；LangGraph 内核；依赖 `deerflow-harness`；FastAPI + sse-starlette + 可选 redis；自带 projects/subagents/sandbox/observability；PAT 是 route-level default-deny | Project 是「会话分组 + 指令 + 文档架 + 30 条项目记忆」，不是一等隔离边界；把评审/角色/证据塞进去要侵入式改造，等于维护一个分叉 |
| **Hermes** | MIT；Python 3.14；定位「self-improving agent，从经验创建技能并在使用中改进」；6 种终端后端（local/Docker/SSH/Modal/Daytona/Vercel）；gateway 接 5 个 IM；cron；FTS5 会话搜索；Honcho 用户建模；兼容 agentskills.io | 单用户 CLI/gateway 优先，核心是「一个 agent 的成长」，不是「一个项目的多角色治理」；可借它的技能自创和预算机制，不能当底座 |
| **Rakazo** | Apache-2.0；Node 24 + pnpm + Postgres + Docker；每 Bot 一台 computer（浏览器/终端/文件/桌面）；群聊 @ 协作；routines；pages；RLS 多租户；模型 credits | 技术栈重、产品形态是「AI 队友」，治理/评审链不是它的核心；适合借「每 Bot 一台机器」和群聊协作的交互，不适合移植 |

**结论**：三个都只做**机制来源**和**适配目标**，不做地基。地基是自建的薄核心。

---

## 2. 组件选型矩阵

License 均为 2026-11-28 实测抓取；标注「未核实」的不要当既定事实。

| 领域 | 选型 | License | 为什么选它 | 不选什么 |
|---|---|---|---|---|
| **模型网关** | **magpie 内嵌路由**（用户裁决 2026-11-28） | 现成 | 已实测核实（`magpie group help`）：路由组 `group/<id>` 支持 12 种策略（smart/order/rotate/usage/pace/weight/free/fast/cheap/drain/expiring/fit）、`weight=` 按模型配比、`classifier=`+`effort=auto` 难题分给强模型、`stays=` 会话粘性、`magpie provider fallback` 容灾、`magpie accounts` 订阅额度管理。主力链/稳定链/视觉链等组已在运行（主力链 v5 于 2026-11-28 重编） | ~~LiteLLM~~ 不再需要；不自建模型网关 |
| **单 Agent 执行图** | LangGraph（经 DeerFlow harness） | MIT（DeerFlow 已核实；LangGraph 本仓库未单独核实） | 成熟的状态图/检查点；DeerFlow 已验证可用；子 Agent 有 checkpoint 选项 | 不用 Temporal/Airflow（重，且不是为 LLM 循环设计） |
| **项目级编排** | 自研 | — | 评审触发、议题组、角色责任树是产品核心，必须自己控制 | 不用 LangGraph 直接当项目编排层（会双编排冲突） |
| **沙箱（本机）** | 进程 + 受限工作目录 + 允许集 | — | 本机 Windows 无 Docker（已核实）；先做逻辑隔离，UI 明示级别 | 不假装已隔离；不开放任意 shell |
| **沙箱（远端可选）** | E2B 或 Daytona | E2B 开源（已核实）；Daytona 未核实 | 需要真隔离时接远端；SDK 简单 | 不自建 Firecracker/gVisor（维护成本过高，未核实可行性） |
| **项目记忆（时序图谱）** | Graphiti | Apache-2.0（未单独核实，Zep 开源栈） | 时序知识图谱：事实随时间变化、保留 provenance、支持规定/学习本体、增量更新——正好匹配「可溯源 + 决策替代留历史」 | 不用静态 RAG（无法表达「决策被替代」） |
| **情节/偏好记忆** | mem0 | 开源 SDK（license 未核实） | 新算法：ADD-only 提取、实体链接、多信号检索、时序推理；LoCoMo 92.5（官方数据，含托管优化，开源略低） | 不把 mem0 当项目事实源（它是记忆，不是账本） |
| **有状态 Agent** | Letta（仅参考） | 源码在 letta-code（license 未核实） | MemGPT 后继，有 agent harness + App Server + SDK | 不接：主栈已转 TS，方向不稳；只借「分层记忆」思想 |
| **工具协议** | MCP Python SDK | MIT（已核实） | 标准协议，stdio/HTTP/SSE 全支持；工具即 schema | 不自造工具协议 |
| **技能标准** | agentskills.io 兼容格式 | 开放标准（Hermes 已兼容，已核实） | 技能可移植，不与自家格式绑死 | 不用私有 skill 格式 |
| **可观测/评估** | Langfuse（自托管） | MIT（已核实） | trace/token/cost/评分一体；可自托管；DeerFlow 已支持 Langfuse 集成 | 不只用 LangSmith（数据在云端） |
| **调试导入** | LLM Space | MIT（已核实） | run-event JSONL 导入，正好接 DeerFlow 事件 | 不当主产品 |
| **图/树 UI** | @xyflow/react（React Flow） | MIT（已核实） | 节点式 UI 成熟；成长树、依赖图、责任树都用它 | 不用 D3 从零画（成本高）；attribution 保留即可（MIT 不强制付费） |
| **前端栈** | React + TypeScript + Vite | 通用（未逐一核实） | 与 React Flow 同栈，生态成熟 | — |
| **后端栈** | Python 3.12+ FastAPI + SQLite→Postgres | FastAPI 见 DeerFlow 依赖（已核实） | 与 DeerFlow/Python 生态一致；SQLite 本机起步，Postgres+pgvector 支撑图谱 | — |
| **浏览器/RPA** | Playwright | 未核实 | 用户原始需求含「接管无 API 的 UI」；Rakazo 已证明每 Bot 一台电脑有价值 | 首版不做完整 RPA，先留接口 |

---

## 3. 关键架构决策

### 3.1 自研内核的五块

| 组件 | 为什么必须自研 | 最小形态 |
|---|---|---|
| **Review OS** | 没有现成方案判断「BOT 交流是否恶性蔓延」 | 信号检测（谄媚/loop/漂移/越权）+ 事件驱动触发 + Red Team + 干预 |
| **Role Compiler** | 「给个 RAG 就是专家」是错的；角色配备是产品核心 | 能力矩阵 × 模型画像 × 历史成绩 → 角色名单与权限 |
| **Evidence Ledger** | 内部文档最多 80% 可信，必须有独立证据链 | E0–E5 分级、来源分级、Reality Check Gate |
| **Project Isolation** | 项目是一等隔离边界，上游都没有 | project_id 强制、四层权限交集、跨项目显式提升 |
| **Experience Gate** | 验收靠体验不靠文本 | 体验入口注册、反馈转 issue、无入口不 accepted |

### 3.2 数据流（一次任务）

```text
用户目标
  → Mode Router（轻任务/项目模式）
    → Role Compiler（配备角色 + 模型 + 技能 + 权限）
      → Planner（目标→工作项 DAG）
        → Scheduler → Agent Runtime（LangGraph 执行）
          ├─ magpie 路由组 → 模型（按角色/难度/预算选组）
          ├─ MCP Hub → 工具
          ├─ Graphiti/mem0 → 记忆
          └─ 外部探索 → Web/浏览器
        → Review OS（全程信号 + 门禁评审 + Red Team）
          → 不通过 → 修订（新 attempt，旧批准失效）
          → 通过 → Artifact（版本 + hash）
        → Experience Gate（体验入口 → 用户反馈）
      → Event Store（事实 + 事件同事务）
        → Growth Tree 投影 / Langfuse / LLM Space
```

### 3.3 隔离边界

- 身份：所有实体带 project_id，Agent/Run ID 服务端生成。
- 配置：系统 → 项目 → 角色 → 任务，四层取交集，默认拒绝。
- 执行：本机 L0 逻辑隔离（目录 + 允许集），UI 明示；远端沙箱可选。
- 记忆：项目内共享，跨项目只能显式提升（带评审 + 版本）。

---

## 4. 三个最容易踩的坑

1. **把 DeerFlow 的 project 当项目隔离**：它只是会话分组 + 指令 + 文档架，不是边界。直接用会出数据泄露。
2. **把 mem0/Graphiti 当事实源**：它们是记忆/检索，不是账本。事实源必须是自建的 Event Store + Evidence Ledger。
3. **把 React Flow 的树当进度**：树是投影，不是事实。没有评审通过的产物不能在树上长叶。

---

## 5. 未决问题（需要用户裁决，不是问「要不要写」）

1. **底座语言栈**：Python 核心（贴 DeerFlow/Hermes）还是 TS 核心（贴 Rakazo/Langfuse/React）？我的判断：Python 核心 + React 前端，因为执行生态在 Python。
2. **本机沙箱策略**：接受 L0 逻辑隔离（能跑但不强），还是必须先解决真隔离（Windows 无 Docker，成本高）？我的判断：先 L0，UI 明示，不假装隔离。
3. **v1 领域**：先做软件交付还是竞品调研？我的判断：软件交付——质量标准最硬，最容易验证评审机制是否有效。
4. **记忆层顺序**：先接 Graphiti（时序图谱，重）还是先用 SQLite + 简单检索（轻）？我的判断：先轻后重，等评审机制跑通再上图谱。

---

## 6. 与既有文档的关系

- `2026-11-28-loxharness-product-architecture.md`：产品定义与组件架构（是什么）。
- `2026-11-28-loxharness-review-os.md`：评审机制（核心难点）。
- 本文：技术栈与组件选型（用什么建）。
- `2026-11-28-loxharness-pilot.md`：验证计划（已被用户否决「通过现有 harness 跑」的部分，保留度量框架）。
