# loxharness v1 架构图与开源组件清单

- 版本：v1.0（2026-11-30）
- 编制：Coordinator（合成自 arch-baseline v1.0 / agent-runtime-baseline v1.0 / fe-baseline v0.1 / product-baseline v1.0）
- 性质：设计基线（非冻结产物）；技术决策权归 Arch + BE/Agent 域，本文件只做汇总与图示，不改动任何基线结论。
- 成熟度口径沿用各基线：成熟标准｜主流实践｜厂商实践｜推论。
- 核对状态：版本号与许可凡标 ✅ 者已在对应基线中联网/registry 核对；标 ⚠️ 者为本轮未逐字核对，G4 前须复核。

---

## 1. C4 Level 1 — 系统上下文

```
                    ┌──────────────────────┐
                    │  你（唯一用户）        │
                    │  只提需求，不看方案    │
                    └───────────┬──────────┘
                                │ 一个对话框
                                ▼
        ┌───────────────────────────────────────────────┐
        │              loxharness（本机单用户）           │
        │  总管 Agent 团队 · 多级自循环 · 可视可溯        │
        └───┬───────────────┬───────────────┬───────────┘
            │               │               │
            │ MCP           │ HTTPS         │ 本地文件/进程
            ▼               ▼               ▼
   ┌────────────────┐ ┌─────────────┐ ┌──────────────────┐
   │ MCP Servers    │ │ 模型厂商 API │ │ 你的工作区        │
   │ (按项目白名单)  │ │ OpenAI/... │ │ D:\...\项目目录   │
   └────────────────┘ └─────────────┘ └──────────────────┘
```

外部依赖只有三类：模型厂商 API、按项目授权的 MCP Server、被授权的工作区目录。没有云服务、没有多租户、没有常驻第三方平台。

---

## 2. C4 Level 2 — 容器图（本机部署）

```
┌───────────────────────── 你的 Windows 本机（单用户，无容器编排）─────────────────────────┐
│                                                                                        │
│ ┌──────────────── 桌面外壳（开发期 localhost Web / 发布期 Tauri v2 候选）───────────┐   │
│ │  UI（React）                                                                      │   │
│ │  ① 唯一对话框   ② 进展视窗·七问   ③ 成长树 / 框架图 / ADR 只读视图   ④ 原始记录抽屉 │   │
│ │  渲染：@xyflow/react(DOM/SVG) + d3-hierarchy；数据：TanStack Query + SSE           │   │
│ │  约束：服务端权威状态，禁乐观更新，缺字段显示"未知·待核实"，WCAG 2.2 AA           │   │
│ └───────────────────────────────────┬───────────────────────────────────────────────┘   │
│                                     │ HTTP (OpenAPI 3.1.1) + SSE (Last-Event-ID 续传)   │
│ ┌───────────────────────────────────▼───────────────────────────────────────────────┐   │
│ │  主程序 = 模块化单体（Python）                                                     │   │
│ │                                                                                   │   │
│ │  ┌─ 接口层 ───────────────────────────────────────────────────────────────────┐   │   │
│ │  │ REST 命令/查询 · SSE 推送 · MCP Host（工具发现/调用/能力协商）               │   │   │
│ │  └────────────────────────────────┬───────────────────────────────────────────┘   │   │
│ │                                   │                                               │   │
│ │  ┌─ 治理层（自研，本项目差异化）──▼───────────────────────────────────────────┐   │   │
│ │  │ Supervisor 总管（六选一动作+依据，四类必问）                                │   │   │
│ │  │ Team/Role Registry（常驻角色 + 临时议题组生命周期）                          │   │   │
│ │  │ Project Config Binder（skills / MCP / 模型 三层允许集 → 运行快照）           │   │   │
│ │  │ Review StateMachine（LangGraph StateGraph：独立产出→交叉评审→回归→PM→总管）  │   │   │
│ │  │ Growth-Tree Projection（事件流纯函数：种子/发芽/枝干/树丫/叶/果）            │   │   │
│ │  │ EventKind Catalog（JSON Schema 2020-12 校验）+ Evidence Grader / Accept Gate │   │   │
│ │  └────────────────────────────────┬───────────────────────────────────────────┘   │   │
│ │                                   │ 调用（同进程库调用）                            │   │
│ │  ┌─ 执行内核（复用，不自研）──────▼───────────────────────────────────────────┐   │   │
│ │  │ DeerFlow（Python / LangGraph 底座）                                         │   │   │
│ │  │ subagent 隔离(context_mode=isolated|snapshot) · batch_task depends_on        │   │   │
│ │  │ checkpoint 续跑 · receipt ledger（工具收据） · tests_passed→UNVERIFIED 判定  │   │   │
│ │  └────────────────────────────────┬───────────────────────────────────────────┘   │   │
│ │                                   │ 读/写                                          │   │
│ │  ┌─ 事实层 ───────────────────────▼───────────────────────────────────────────┐   │   │
│ │  │ PostgreSQL                                                                  │   │   │
│ │  │   events(append-only, project_sequence 单调)                                │   │   │
│ │  │   outbox  ──relay──► SSE                                                     │   │   │
│ │  │   projections（只读读模型：视窗七问 / 成长树 / 框架 / ADR）                  │   │   │
│ │  │   checkpoints（LangGraph checkpointer ≥4.3.0）                              │   │   │
│ │  │ 语义：业务状态 + 事件 + outbox 同事务；对外只承诺"至少一次 + 幂等键"          │   │   │
│ │  └────────────────────────────────────────────────────────────────────────────┘   │   │
│ └──────────────┬───────────────────────────────────────────┬────────────────────────┘   │
│                │ stdio / Streamable HTTP (MCP)             │ stdio（伴随进程）           │
│ ┌──────────────▼──────────────┐              ┌─────────────▼──────────────────────┐      │
│ │ MCP Servers（按项目白名单）  │              │ 模型网关（magpie 单一出口）         │      │
│ │ fs / git / shell / test /   │              │ provider 抽象 · 环节→模型配置 schema │      │
│ │ 检索 / 项目自定义            │              │ fallback · 成本与延迟记账            │      │
│ └─────────────────────────────┘              └─────────────┬──────────────────────┘      │
│                                                             │ HTTPS（唯一出站）            │
└─────────────────────────────────────────────────────────────┼──────────────────────────┘
                                                              ▼
                                                 模型厂商 API（多 provider）
```

### 为什么是这些边界

| 边界 | 依据 |
|---|---|
| 主程序一个进程（模块化单体） | 单用户本机，部署面最小；故障域靠"网关独立进程"切开即可，不需要 sidecar 网格（12-factor 适用项裁剪，Azure Sidecar pattern 只取单例） |
| 模型网关单独进程 | 网关崩溃/升级不拖垮事实层；网关是唯一出站口，成本与密钥集中 |
| 执行内核同进程 | DeerFlow 是 Python 库，进程内调用省掉一层 IPC 与序列化；跨进程只在需要强隔离时才做（升级触发条件） |
| 事实层与执行内核同库 | 事件与业务必须同事务，跨进程就做不到 Transactional Outbox 的原子性 |

---

## 3. C4 Level 3 — 治理层组件（自研部分逐项）

| 组件 | 职责 | 输入 | 输出 | 不做什么 |
|---|---|---|---|---|
| Supervisor | 每轮六选一（调查/比较/委派/修订/总结/询问）+ 一句依据；只在四类情况打断用户 | 用户消息、项目快照、未闭环项 | 动作 + 依据 + 委派单 | 不生成方案细节（交角色）、不自评验收 |
| Team/Role Registry | 常驻角色集 + 临时议题组（主题下多风格子角色）的创建/回收 | 项目配置、议题类型 | 角色实例 + 生命周期事件 | 不做模型路由（交网关） |
| Project Config Binder | 把 skills / MCP / 模型三层允许集绑成"项目运行快照"，签发者=总管 | 项目配置 | 不可变运行快照 + 版本号 | 不在运行时改配置 |
| Review StateMachine | 独立产出→交叉评审→回归角色→PM→总管→汇报 的状态机；版本绑定 | 产出物 + 评审意见 | 状态迁移事件 | 不做质量判定本身（判定是评审角色） |
| Growth-Tree Projection | 事件流 → 树状态纯函数 | events | 树读模型 | 不接受模型自述，不接受手写进度 |
| EventKind Catalog | 每类事件的 schema + 必填证据级别 | 事件 | 校验通过/拒绝 | 不做业务规则 |
| Evidence Grader / Accept Gate | 验收声明必须有 S0/S1 证据 + 体验入口 | acceptance 事件 | accepted / 拒绝并回退 | 不做发布授权 |

---

## 4. 运行时序（一个真实任务端到端）

```
用户: "我想要一个能按番茄钟计时的小工具"
  │
  1  UI ──POST /projects/{id}/messages──► 接口层
  2  接口层 ──► Supervisor：读项目快照 + 未闭环项
  3  Supervisor ──► 六选一：委派（依据：需求已明确，无规划歧义）
  4  Team Registry ──► 组建临时议题组（PM/实现/评审，不同风格子角色）
  5  Review StateMachine ──► 建 thread，进入"独立产出"阶段
  6  DeerFlow ──► 子任务并行，context_mode=isolated（互相看不见）
        ├─ MCP: fs/git 读写工作区
        └─ 模型网关: 环节→模型（实现用大模型，摘要用小模型）
  7  每次状态变化 ──同事务──► events + outbox
  8  relay ──► SSE(id=project_sequence) ──► UI 增量 apply（幂等去重）
  9  评审：交叉评审（作者≠评审）→ 有否决则回归生产角色（旧批准失效）
 10  PM 评审 → 总管评审 → 汇报用户（摘要 + 体验入口 + 定向问题）
 11  Accept Gate：有可运行产物 + 体验事件落库 → 阶段成果长叶
 12  全部完成上线 → 结果
```

关键不变式（机械拒绝，非建议）：
- 没有阶段成果不能直接结果；
- 假设被推翻但未返工不能长叶；
- 旧版本批准不能给新版本长叶；
- 无 S0/S1 证据、无体验入口 → 不能 accepted；
- 缺字段一律显示"未知·待核实"，不填空、不算百分比。

---

## 5. 数据与事件流

```
写路径（单事务）:
  业务状态变更 ─┐
  事件 append ──┼─► BEGIN … INSERT events / UPDATE state / INSERT outbox … COMMIT
  outbox 记录 ──┘
读路径:
  outbox ──relay（至少一次）──► SSE ──► UI（按 event_id 幂等去重）
  事件 ──► projections（视窗七问 / 成长树 / 框架 / ADR）──► 只读查询
恢复:
  进程重启 ──► 读 checkpoint + 未投递 outbox ──► 续跑（不重跑已完成节点）
```

三条硬约束：
1. 事件不可变、project_sequence 单调，重放两次结果必须一致。
2. 对外只承诺"至少一次 + 幂等键"，不宣称恰好一次。
3. reconciling（外部结果未知）是独立状态，不转成功也不转失败。

---

## 6. 开源组件清单

### 6.1 采用（v1 主路径）

| # | 组件 | 版本 | 许可 | 层 | 用途 | 核对 |
|---|---|---|---|---|---|---|
| 1 | DeerFlow | 2.0.x（G4 锁定具体 tag） | MIT | 执行内核 | 子任务编排、context 隔离、checkpoint、工具收据、验收判定 | ⚠️ 待四项 spike |
| 2 | LangGraph | 1.2.24 | MIT | 执行内核/状态机 | StateGraph 表达评审回流，checkpointer 断点续跑 | ✅ pyproject |
| 3 | langgraph-checkpoint | ≥4.3.0 | MIT | 事实层 | 线程级持久化 | ✅ pyproject |
| 4 | magpie（模型出口） | 现行，版本待 G4 锁定 | 见上游许可 | 模型网关 | 唯一模型出口、多 provider 统一、配额与成本记账 | ⚠️ 版本/许可待核 |
| 5 | MCP Python SDK | ≥1.30.0 | MIT | 接口层 | MCP Host/Server，stdio + Streamable HTTP | ✅ pyproject |
| 6 | PostgreSQL | 19（D-27） | PostgreSQL License | 事实层 | 事件表 + outbox + projections + checkpoints | ⚠️ 迁移未实施 |
| 7 | @xyflow/react（React Flow） | 13.0.3 | MIT | UI | 成长树/框架图 DOM/SVG 渲染，平移缩放、mini-map | ✅ npm registry |
| 8 | d3-hierarchy | 3.1.3 | ISC | UI | 树层级坐标计算 | ✅ npm registry |
| 9 | @tanstack/react-query | 5.108.4 | MIT | UI | 服务端状态缓存、失效、重取 | ✅ npm registry |
| 10 | React | 待 G4 锁定 | MIT | UI | 前端框架（React Flow 的运行前提） | ⚠️ 未在基线锁定 |
| 11 | Tauri v2 CLI | 2.13.0 | MIT / Apache-2.0 | 桌面壳 | 发布期打包候选（体积小、复用系统 WebView） | ✅ npm registry |
| 12 | OpenAI Evals | 主线（版本待 pin） | MIT | 评测 | rubric / pairwise / cot_classify 评测模板 | ✅ README |
| 13 | OpenTelemetry（可选） | 待 G5 | Apache-2.0 | 可观测 | 本地 trace/metric（SRE 域本轮未产出，暂不锁定） | ⚠️ 未评估 |

### 6.2 规范类依赖（非代码组件，但决定契约）

| 规范 | 版本 | 用在哪 | 核对 |
|---|---|---|---|
| JSON Schema | 2020-12 | 事件/Agent 输出/配置校验的统一底座 | ✅ |
| OpenAPI | 3.1.1 | UI ↔ 主程序 的同步 HTTP 接口 | ✅ |
| AsyncAPI | 3.1.0 | 事件通道正式契约（需要时） | ✅ |
| MCP 规范 | 2026-07-28 | 工具/资源/提示词边界，能力协商 | ✅ |
| Agent Skills | 现行 | skills 包结构（目录 + SKILL.md） | ⚠️ 未逐字核对 |
| A2A | v1.0.1 | 仅在跨框架 agent 接入时 | ✅（v1 不用） |
| WCAG | 2.2 AA | UI 可访问性验收条款 | ✅（以 MDN 为准） |
| C4 / MADR / arc42 | 现行 | 架构文档与 ADR 载体 | ⚠️ arc42 未核对 |
| CHAOSS / OpenSSF Scorecard / SPDX | 现行 | 上游复用判据 | ⚠️ CHAOSS 未核对 |

### 6.3 备选（有明确触发条件才启用）

| 组件 | 版本 | 许可 | 什么时候才用 |
|---|---|---|---|
| Cytoscape.js | 3.35.0 | MIT | React Flow 实测掉帧 / 出现非树形多对多关系 |
| elkjs（ELK） | 0.12.2 | EPL-2.0（注意 copyleft） | 需要正交走线、跨层边多的复杂图 |
| dagre | 0.8.5 | MIT | 纯 DAG 静态层级布局 |
| OpenAI Agents SDK | 0.26.0 | MIT | 若整体转 OpenAI 栈，用 handoff/guardrail/tracing 替代表达 |
| RouteLLM | 论文 v4 + 代码 | 未核 | 有足量偏好数据、成本成为瓶颈时 |
| FrugalGPT 级联 | 论文 v1 | — | 延迟不敏感且成本高时 |
| Temporal | 现行 | MIT | 出现跨服务长事务、需要成熟版本迁移时 |
| OpenTelemetry 全套 | 现行 | Apache-2.0 | 本地日志不足以定位问题时 |

### 6.4 明确不采用（附理由）

| 组件 | 理由 |
|---|---|
| 自研 Go 执行内核 | 需重写 checkpoint/outbox/回放，无可引用维护基线；CHAOSS/SPDX 判据下不如复用 |
| 自研 checkpoint / outbox 语义 | 已有成熟实现；自研易混淆 seq 与游标（本项目 spike 已实测过） |
| EventStoreDB + Kafka | 多服务常驻，单机自用成本不成比例 |
| Electron | 体积/内存对只读可视化过重；Tauri 优先 |
| A2A（v1） | 单体内部同框架多角色，A2A 是过度设计；跨框架才引入 |
| AutoGen / AG2 | 参考其事件驱动设计，不直接采用（selector 自治与"总管强控回流"不一致） |

---

## 7. 自研 vs 复用边界（一句话版）

复用：执行、持久化、消息投递、模型接入、图布局渲染、评测模板。
自研按 **2 真 + 2 薄** 收窄（D-25）：
1. **真自研**：评审对象绑定产物版本、新版本使旧批准失效；
2. **薄策略**：作者≠评审、独立产出互不可见的隔离策略（复用 DeerFlow subagent 隔离原语）；
3. **薄策略**：项目级 skills/MCP/模型允许集注入与运行快照（复用 DeerFlow 配置原语）；
4. **真自研**：事件流→成长树/视窗七问的投影与验收门。

禁止重造 DeerFlow 已提供的 memory / skills / subagents / RAG 原语。

---

## 8. 已知缺口与风险

| # | 项 | 影响 | 处理 |
|---|---|---|---|
| R1 | DeerFlow 2.0.x 具体 tag 未 pin，四项 spike 未实测，CHAOSS 维护指标未实测 | 复用决策的量化依据与配置可行性未闭合 | G4 前完成四项 spike，并补 Bus factor / 发布节奏 / issue 关闭率 |
| R2 | PostgreSQL 版本与"一键托管"能力未验证 | 安装体验可能伤害新手友好 | 回退方案：SQLite(WAL) + 同事务 outbox |
| R3 | React Flow 节点量级阈值未核对 | 成长树规模化后可能掉帧 | 原型阶段实测，超限转 Cytoscape |
| R4 | elkjs 为 EPL-2.0 | 若作为运行时依赖需评估许可兼容 | 只做构建期/备用，不进主路径 |
| R5 | 模型网关成本记账未设计 | 单用户成本失控无感知 | 网关 schema 增加 max_cost + 月度累计 |
| R6 | 可观测性（SRE 域）本轮无产出 | 出问题只能看结构化日志 | G5 前补最小监控集与恢复演练 |
