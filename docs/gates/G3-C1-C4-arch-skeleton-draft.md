# G3 C1/C4 架构骨架（草案）

状态：**draft / 未冻结 / 非项目真源**。供 G3 R2 讨论与 BE 对接；G6 前不编码。
责任人：Arch + BE。期限：C1/C4 → G3 R2。
依据：`docs/gates/CHANGE-20261129-002-go-core-architecture.md`、`COORD-20261129-010/013/014/015/016`。

## 0. 证据边界（已锁定，不再反复）

| 来源 | 级别 | 用途 | 禁止 |
|---|---|---|---|
| `bytedance/deer-flow`，MIT，`e56ae94`，`docs/ARCHITECTURE.md` | 一级参照 | 分层与接口语义（harness/app 单向边界、middleware chain、SSE、SandboxProvider、Isolation） | 不照搬其 Python/LangGraph 实现 |
| `try2learn/deer-flow-go`，无 LICENSE，单 commit `c11c3d2` | 反例记录 | 仅记“存在单提交实验仓库”；其 CLAUDE.md 的 18 层 middleware / LeadAgent / SSE **属仓库自述、未独立验证** | 不作成熟论据、不复制代码、不作 GoClaw |
| `nextlevelbuilder/goclaw`，CC BY-NC 4.0，`5849a98` | 二级概念参考 | Go 运行时 / 多租户隔离的概念参考 | 禁商用、禁复制代码 |

**结论**：不存在成熟的“DeerFlow Go 版”；Go 核心是自研选型，借鉴分层与接口语义，不照搬。

## 1. C1：Go 核心组件边界表（骨架）

原则：Go 核心只承载**运行时不变量**；领域规则（评审判定、成长树语义、体验入口、domain pack 内容）走扩展点，不进核心。

### 1.0 K2 九类核心职责 ↔ 骨架 11 包映射（G3 R2 收敛用）

K2 的 9 类是职责口径，骨架 11 包是落包口径；不并列、不二选一。映射如下（一个职责可由多包协作，一包只归属一个主职责）：

| K2 核心职责 | 骨架落包 | 关系说明 |
|---|---|---|
| TaskGraph | `internal/taskgraph` | 一一对应；门节点语义在 taskgraph，判定逻辑在扩展点 |
| StateMachine | `internal/statemachine` | 一一对应；CAS/版本保护 |
| ExecutionLoop | `internal/execution` | 一一对应；驱动 middleware |
| ToolGateway | `internal/tools` | 一一对应；允许集/收据 |
| ModelGateway | `internal/model` | 一一对应；magpie 适配、降级 |
| APIGateway | `pkg/gateway` | 一一对应；HTTP+SSE 唯一出口 |
| IsolationBoundary | `internal/sandbox` | 一一对应；**适配接口**，Rust 实现数据面 |
| EventBus/Outbox | `internal/eventbus` | 一一对应；事务性 outbox |
| ExtensionRegistry | `internal/extension` | 一一对应；核心只定义契约 |
| （K2 无单列；middleware 管道运行时） | `internal/middleware` | 横切关注点，承载 C4 管道，不新增核心职责 |
| （K2 无单列；配置作为最底层依赖） | `internal/config` | 基础依赖，不新增核心职责 |

差异说明：`middleware` 与 `config` 是为落实 C4 和可测试性拆出的实现层，不扩大 K2 的职责集；G3 R2 定稿时以 K2 九类为职责真源、11 包为工程落包，并在 ADR-005 写明该映射，避免两套命名并存。

| 组件（建议包名） | 职责 | 明确不拥有 | 关键上游依赖 |
|---|---|---|---|
| `pkg/gateway` | HTTP 命令 API + SSE 唯一出口；loopback 绑定、认证、命令路由；`project_id` 上下文注入 | 不实现领域规则；不自行计算进度 | `internal/agent`、扩展注册表 |
| `internal/taskgraph` | 目标→DAG、版本、依赖边、无环校验；阶段门作为门节点 | 不做调度、不保存执行状态 | 无（纯领域结构） |
| `internal/statemachine` | 状态转换与 CAS/版本保护；`proposed→ready→running→reviewing→accepted` 等由 DECISIONS v0.3 定义 | 不存外部副作用事实；不推断评审结论 | `internal/eventbus` |
| `internal/execution` | 单角色 turn 循环；驱动 middleware 管道；委派/并发上限 | 不做项目级编排；不做模型提示词工程 | `taskgraph`、`statemachine`、middleware |
| `internal/middleware` | 管道层：上下文→沙箱→策略/审计→记忆/上下文→循环检测→模型→工具→SSE | 不直接持有领域判定；不跳过审计 | `tools`、`model`、`sandbox` 适配接口 |
| `internal/tools` | 工具注册表、schema、允许集交集、guardrail、工具收据 | 不执行沙箱内命令；不决定工具语义结果 | `internal/sandbox` 适配、`internal/config` |
| `internal/model` | magpie 网关适配、路由组绑定、`model.degraded`、用量收据、超时→`reconciling` | 不自建模型网关；不保存权威 run 状态 | `internal/config`、扩展注册表 |
| `internal/sandbox` | 隔离**适配接口**：能力 API（进程/文件系统/网络）抽象；由 Rust 实现数据面 | 不实现具体隔离；不绕过 Go 策略 | Rust 能力 API（外部进程/服务） |
| `internal/eventbus` | `EventKind` 目录校验、`project_sequence`、事务性 outbox、SSE 提交后推送 | 不做成长树投影；不写本地伪进度 | PostgreSQL（待 G3 正式方案） |
| `internal/extension` | 扩展注册表与发现顺序：评审 OS、体验门、成长树投影、domain pack | 不被核心反向 import；不自动提升版本 | 无（核心只定义契约） |
| `internal/config` | 系统→项目→角色→任务四层交集、默认拒绝、运行时快照 | 不读无关全局环境；不改历史快照 | 无（最底层） |

**明确不进 Go 核心**：评审判定规则、成长树节点语义、体验入口注册与反馈转 issue、domain pack 内容、证据级别判定。以上通过 `internal/extension` 的契约接入，核心只发事件与提供读取接口。

## 2. C4：单向依赖链 + middleware 管道（骨架）

### 2.1 依赖方向（禁止逆向 import）

```
pkg/gateway
  → internal/execution
    → internal/middleware
      → internal/tools | internal/model | internal/sandbox(adapter)
        → internal/config
  → internal/taskgraph | internal/statemachine | internal/eventbus | internal/extension

internal/extension 只依赖核心定义的契约；核心不 import 扩展实现。
Rust 能力 API 通过 internal/sandbox 适配层被调用，Go 不绑定具体实现。
```

### 2.2 middleware 管道顺序（参照 DeerFlow 官方链路，加入本项目审计前置）

| 序 | 层 | 钩子 | 目的 | 本项目差异 |
|---|---|---|---|---|
| 1 | ProjectContext | BeforeAgent | 注入 `project_id`、workspace、策略快照 | 对应 ThreadData，但项目是一等隔离单元 |
| 2 | SandboxAcquire | BeforeAgent/AfterAgent | 获取/释放 Rust 能力会话 | 适配接口，不绑定实现 |
| 3 | AuditGate（包裹 Guardrail） | 全钩子 + WrapToolCall 外层 | **所有调用（含被拒绝调用）都先进入审计记录**；被拒绝调用写 `decision=deny` 及完整审计字段（见下方“审计字段约定”）；内层 Guardrail 执行允许集交集检查 | 解决“Audit 前置且贯穿”与列表序号的冲突：审计是包裹层，不是紧邻工具执行的某个序号点 |
| 4 | Guardrail（被 AuditGate 包裹） | WrapToolCall | 工具允许集交集检查；默认拒绝，拒绝结果（`decision=deny` + `reason` 等字段）回写 AuditGate | 默认拒绝 |
| 5 | ContextBuilder/Memory | BeforeModel/AfterModel | 注入可撤销假设、证据标签、压缩 | 假设/证据标签必须保留身份 |
| 6 | TaskGraphSync | BeforeAgent/AfterModel | 计划模式、todo 同步 | 阶段门作为 DAG 边 |
| 7 | LoopDetection | AfterModel | 循环/漂移信号 | 对应 Review OS 扩展点的 observer 契约 |
| 8 | TokenUsage/Spend | AfterModel | 用量与成本收据 | 未知成本标 unknown |
| 9 | ModelCall | BeforeModel/AfterModel | 经 ModelGateway 调用 magpie | 降级写 `model.degraded` |
| 10 | ToolExecution | WrapToolCall | 经 ToolGateway + Guardrail + Audit | 工具收据落库 |
| 11 | SSEBridge | AfterAgent | 只推送已提交事件 + 项目补读游标 | 事件不先于事实通知“完成” |
| 12 | AfterAgent 逆序 | AfterAgent | 释放沙箱、异步记忆更新 | 与 BeforeAgent 对称 |

**审计字段约定（AuditGate 拒绝记录，COORD-20261129-026 / K12）**：`decision=deny`、`reason`、`tool`、`actor`、`attempt_id`、`policy_version`、`timestamp`；有回执时附加 `receipt_hash`。审计写入失败按 **fail-closed** 处理（拒绝该调用），但不得伪造业务完成。各字段随事件写 PostgreSQL 事务，不写本地伪记录。

**observer 边界**：评审/验收触发通过 EventBus 上的 observer 契约接入；observer 只报告事实、不改运行时行为；超时/抛错跳过，不阻塞主循环（参照 Hermes observer 契约与 DeerFlow SSE 事件流）。

## 3. 跨语言边界

- **TypeScript**：只消费 Go 定义的 HTTP/SSE 契约；不写本地伪进度；状态词汇由 Go 事件流给出。
- **Rust**：暴露能力 API（进程/文件系统/网络）；Go 经 `internal/sandbox` 适配调用；**隔离级别（L0–L3）**由 Go 决策并显式标注，UI 按 D-21 明示。E0–E5 是证据分级，与隔离级别是不同维度，两者不合并、不互相替代。
- **Python**：`p1/` 与评测脚本仅离线参考/评测，不进生产控制面；复用须转成有契约的适配器或独立服务。

## 4. 待 BE 补齐（G3 R2）

1. 组件表落到具体包/接口签名与依赖注入方式（不用全局 DI 容器）。
2. middleware 管道的错误传播、超时与降级策略（Audit 顺序已定，见 §2.2）。
3. `internal/eventbus` 与 PostgreSQL 短事务、事务性 outbox 的边界（框架 checkpoint 是否同事务另行验证）。
4. Rust 能力 API 的版本协商与失败语义（超时/不可达如何映射为 `reconciling`）。

## 5. 非目标

- 不创建工程目录、不编码（G6 未过）。
- 不把外部快照写入 `docs/superpowers/` 或门禁真源（需 OW 显式授权）。
- 不把 deer-flow-go 作为设计依据；不复制 goclaw 代码。
