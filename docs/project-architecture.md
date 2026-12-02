# LoxHarness 项目架构与交付时序

**状态：架构基线草案；已生效的用户决策以 `superpowers/DECISIONS.md` 为准，本文件中的新增实现细节在合并进权威决策前均为建议。**  
**日期：2026-11-29。审计范围：代码结构、事实层数据契约、执行时序与交付阶段。**

**数据库更新（2026-11-29）：正式产品主库采用 PostgreSQL，见 [ADR-004](ADR/ADR-004-database-postgresql.md)。SQLite 仅代表现有未迁移原型；本次数据库更新不表示其余架构草案或执行框架已定案。**

## 1. 目标与项目状态

LoxHarness 是一个面向长周期复杂工作的本机 Agent harness。用户只与项目总管交流；总管组织调查、规划、多角色执行、独立评审、体验验收，并汇总可追溯的成果。用户看到真实项目状态和可体验的产物，不需要阅读子 Agent 的全部对话才能了解项目进展。

设计目标依次为：

1. 项目重启后能从持久事实恢复；无法确定的外部运行结果进入核对状态，不能重复派发或谎报成功。
2. 默认按项目、角色和任务收窄权限；数据、工作区、模型和事件不能越界。
3. 每一项交付都能关联任务、运行、不可变产物版本、证据和独立评审。
4. 成长树与项目视图从持久事实计算，不以手写进度或模型自述作为完成凭据。
5. 总管主动推进可逆工作。仅在预算即将突破、外部不可逆操作、无法推断的用户真实偏好，以及只能由用户提供的客观事实或访问凭据这四类情况请求用户介入。

当前仓库不是从零开始的产品实现：它有 SQLite 事件存储、项目策略、成长树投影和 FastAPI 原型，并保留 P0 验证脚本。仓库还没有 React 前端、生产工作队列、已接通的执行器或完整评审闭环。`p1/` 与 `spikes/` 是实现参考与验证代码；不能把原型接口的存在误读为已达到产品验收。

| 状态 | 内容 | 事实来源 |
|---|---|---|
| 决策方向 | harness 品类、Python 核心 + React 前端、PostgreSQL 19 正式主库、magpie 唯一模型出口、DeerFlow 2.0.x 条件化内核、验收即体验、项目隔离 | [`superpowers/DECISIONS.md`](superpowers/DECISIONS.md) D-23–D-27 与 `docs/ADR/` |
| 已有原型 | 事件目录、事件与事实同库事务、项目注册与策略、树投影、FastAPI 读取/写入原型、独立 spike | `p1/`、`loxharness/app.py`、`spikes/` |
| 尚未实现 | 前端、专用命令接口、持久派发队列、运行核对器、完整证据库、版本绑定评审、体验门与真实闭环 | 源码目录现状 |
| 已知能力限制 | magpie quotas 查询可能超时；本机 L0 逻辑隔离不等于 OS 或容器强隔离；L1 信号样例是人工构造数据 | P0 spike 报告 |

### 1.1 决策来源与冲突处理

`DECISIONS.md` 是产品与架构决策的唯一权威清单。实现建议不得默默改写其决策；本文件与决策清单冲突时，以清单为准，并先记录影响范围。旧 spec 或报告中写作“待裁决”的内容不能凌驾于较新的裁决。与代码行为冲突时，代码只证明“现在如何运行”，并不自动构成产品裁决。

本文件采纳清单里的已裁决方向。2026-12-02 OW 裁决（D-23–D-27）确认：DeerFlow 2.0.x 作为条件化执行内核，治理层自研，权威事实仍在 PostgreSQL；DeerFlow 的 checkpoint 只作工作记忆，不作为事件事实源。具体 tag 与四项 spike 门禁见 `docs/gates/DECISION-20261202-ARCH-RESOLUTION.md`。

## 2. 架构取舍

### 2.1 考虑的路径

| 路径 | 结构 | 代价与风险 | 结论 |
|---|---|---|---|
| 把 DeerFlow 或其他上游 harness 作为产品内核 | 直接复用其项目、运行状态与调度，再在其上追加治理 | 运行状态和治理事件来自不同事实源；项目隔离、评审语义及恢复边界与已裁决要求不符；上游细节容易渗透业务 | 条件化采用 DeerFlow 2.0.x 作为执行内核（D-23），但只复用编排/checkpoint/subagent/收据能力；项目、运行状态与治理事件仍由本项目权威层持有 |
| fork / 内嵌 magpie 源码或迁为 Go 核心 | 在进程内连接其内部包与 LoxHarness | 同 magpie 内部实现和发布节奏绑定，转离已裁决的 Python 核心，维护边界与部署成本上升 | 不采用；不 fork magpie |
| Python 模块化单体，以接口挂接 magpie 能力 | 一个产品 API 与领域核心；PostgreSQL 保存权威业务状态；magpie 通过进程、网关和 MCP 能力接口连接 | 需实现领域规则并验证持久执行方案；跨进程调用仍须容错 | 采用；数据库见 ADR-004，执行内核见 ADR-005 修订与 D-23 |

### 2.2 边界与初始演进阶段

项目领域、角色、评审、运行与数据概念都已清晰，但当前只有本机单用户、单一产品后端和一个本地数据库。本项目适用“边界清晰、独立模块单体”的阶段：把项目/权限、计划/派发、运行、事实/产物、评审/验收这些**业务概念**分开，但维持一个 API 进程和一个部署单元。不要仅因为未来可能有更多用户或 Agent 就拆服务、拆数据库或建立抽象框架。

需要部署隔离、独立发布、并行跨域开发造成持续冲突或经测量确认的瓶颈，才评估下一阶段的模块契约；需要独立部署的强需求得到验证后才重新评估服务化。模块间依赖单向，HTTP、MCP、PostgreSQL、magpie SDK/HTTP 都由边缘适配器封装，领域规则不能直接依赖具体供应商、文件路径或前端。

### 2.3 逻辑组件图

```mermaid
flowchart TB
  UI[React 用户工作空间] --> API[FastAPI 接口层]
  API --> APP[应用服务 / 命令处理]
  APP --> PROJECT[项目与策略]
  APP --> ORCH[总管 / DAG / Scheduler]
  APP --> REVIEW[Review OS / 体验验收]
  ORCH --> EXEC[运行器与工具边界]
  EXEC --> MAGPIE[magpie 适配器<br/>网关、MCP、账本与健康状态]
  EXEC --> TOOLS[按允许集启用的工具适配器]
  APP --> DOMAIN[领域模型与状态转换]
  PROJECT --> DB[(PostgreSQL：权威业务状态)]
  ORCH --> DB
  EXEC --> DB
  REVIEW --> DB
  DB --> PROJ[只读查询 / 成长树投影]
  PROJ --> API
  DB --> OUTBOX[事务性待办 / 恢复对账]
  OUTBOX --> ORCH
```

`EXEC` 中对外部模型或工具的网络调用必须在数据库事务外进行。调用开始前写入运行意图，调用结果返回后另行提交工具收据、运行状态和事件；不尝试把 PostgreSQL 事务延伸到 magpie 或远程工具。

## 3. 目录建议与模块职责

以当前 Python + React 决策为前提，分批把生产代码移入按功能域命名的包。第一步可继续复用 `p1/` 实现，不必为规划先搬动全部源码。只有当某一功能域出现多个稳定的内聚源码文件时才正式创建对应子目录。

| 目标路径 | 一句话职责 | 不拥有 |
|---|---|---|
| `loxharness/app.py` | 构建 FastAPI 应用、资源生命周期和路由挂接 | 项目政策、评审判定和执行循环 |
| `loxharness/projects/` | 项目目录、项目身份、工作区边界与资源政策 | 模型执行或产品 UI |
| `loxharness/planning/` | 目标、假设、DAG、阶段门、责任关系与总管决策输入 | 数据库连接和供应商调用 |
| `loxharness/orchestration/` | 派发、并发、暂停、恢复、重试判定与外部 run 对账 | 评审结论或成长树状态推断 |
| `loxharness/execution/` | 单个角色运行循环、上下文快照和工具调用策略 | 整个项目的调度及 UI 事件 |
| `loxharness/review/` | 评审任务、信号与挑战、问题关闭、体验门与接受条件 | 生产模型请求的直接发起 |
| `loxharness/evidence/` | 来源登记、收据、产物版本/哈希与证据引用 | 无来源的生成后“补证” |
| `loxharness/persistence/` | PostgreSQL schema、迁移、事务与领域存取 | 决定产品状态转换 |
| `loxharness/integrations/magpie/` | magpie 健康检查、模型、MCP、用量与结果映射 | 保存独立的权威 run 状态 |
| `loxharness/projections/` | 从事实构建成长树和只读查询模型 | 决定或修改业务事实 |
| `frontend/` | React/TypeScript 单项目对话、成长视图、成果与决策展示 | 自行计算或提交 `accepted` 状态 |
| `docs/ADR/` | 按现有大写 `ADR-NNN-...md` 序列记录改变代价大的新决策 | 复制项目完整架构图 |
| `spikes/` | 有边界、有命题的可丢弃探针 | 运行时产品接口 |

这张表是目标映射，不表示以上所有目录现在都存在。不要创建长期空目录。依赖方向为：`frontend → API → application/use cases → domain → repository interfaces`；`persistence`、`integrations` 等适配器实现边缘契约；投影只能读事实。禁止循环依赖、跨域导入私有实现、领域服务自行开连接或从环境变量读取不相关的全局应用状态。

## 4. 数据事实与事务合同

### 4.1 事实归属

PostgreSQL 是正式产品权威业务状态的主库；成长树、UI 快照和供应商账本摘要都是投影或导入数据，不与本机验收事实竞争权威性。核心记录必须有 `project_id`，以项目范围键和外键约束跨实体关系，服务端授权与 RLS 配合防止跨项目访问。运行帐号、迁移帐号和管理帐号分离，连接池不得串用项目上下文。当前代码仍是 SQLite 两库原型，尚未迁移，不能当作 PostgreSQL 正式实现。

正式业务采用明确的关系表，模型/工具扩展 payload 可用 JSONB。当前通用 `facts.data` 仅为原型结构，不替代所有领域模型。业务表维护有效状态，只追加事件保留变更来源，投影供查询；不因数据库选择而要求全面事件溯源。详细边界及验收见 [ADR-004](ADR/ADR-004-database-postgresql.md)。

P1 最小实体：

| 实体 | 关键字段与规则 |
|---|---|
| `Project` | 服务端生成 ID、名称、领域、真实/演示标志、状态、创建时间；所有读写先验证项目 |
| `Event` | 全局唯一 `event_id`、`project_id`、项目内 `sequence`、时间、actor、kind、entity、correlation、causation、schema version、payload、证据引用；不可更新或删除 |
| 领域关系记录 / 原型 `Fact` | 项目范围主键/唯一键及同项目外键；原型 facts 导入保留来源；正式记录不能用通用 JSON 绕开关系约束 |
| `WorkItem` | 项目、parent、责任人、类型、阶段、状态、最低证据等级、DAG dependency edge；责任树与依赖边是不同关系 |
| `Attempt` / `Run` | 工作项尝试、请求幂等键、上游 ID、执行状态、lease、策略/模型/技能快照；每次修订创建新 attempt |
| `Evidence` | 证据类型、来源引用、等级、哈希/收据、采集时间、关联项目和任务；E0 模型自述不作为完成证明 |
| `ArtifactVersion` | 新版本新 ID，持久内容地址/路径、SHA-256、字节数、作者、来源 run、所属任务；已有版本永不原位改写 |
| `Review` / `Issue` | 固定引用 artifact version + hash、评审人身份与角色、结论、证据、阻断项；新版本的旧批准不自动沿用 |
| `UserInteraction` | 阻塞原因、可选方案、推荐及后果、依赖任务、过期策略、回答/状态；无答案时下游不能假装已确认 |
| `Outbox` | 与计划/请求事实同事务提交、唯一消息 ID、投递与 lease 状态；用于进程重启后恢复派发 |

`Decision`、`Assumption`、MCP/技能版本绑定、支出汇总和角色成绩属于后续闭环依赖，先设计可追溯接口，不为 P1 大量预建永远没有写入者的表。

### 4.2 事件序号和边界

现有 `events.seq` 是 SQLite 原型的全库递增主键；现有接口 `after_seq` 也使用它。PostgreSQL 目标区分全局 `event_id`、项目内 `project_sequence` 和执行 `step_cursor`。普通 sequence/identity 不代表提交顺序，不能让先提交的高编号导致后提交的低编号被补读漏掉。

项目事件在同一短事务内锁定并更新项目计数行、分配 `project_sequence`、写业务状态与事件，然后提交；所有该项目事件写者经过同一入口，不同项目不共用一个全局锁。快照内容与游标来自同一一致读快照；异步投影只报告已应用游标。`LISTEN/NOTIFY` 仅唤醒读取，断线后查询持久事件补读。原型 `after_seq` 的兼容与旧序号映射在迁移中明确处理，不能静默改变其语义。

事件种类用显式枚举目录校验。每类定义发起者、最小 payload、状态前置条件、会影响的聚合和投影规则。供应商上报的原始通知作为适配器收据，验证并映射之后再转成内部事件。权限规则不靠 `actor` 字符串：领域命令从服务端已认证主体派生 actor 和当前允许集，外部请求不能指定任意 `actor` 绕过状态门禁。

### 4.3 事务、幂等与存储

1. 产品状态、关联事件、派发意图和 outbox 项在同一 PostgreSQL 数据库、同一个短事务内提交。执行框架 checkpoint 是否参与这一事务必须另行验证。
2. `event_id`、项目内 `sequence` 和 `next_step` 是三种不同概念；工作游标不能从事件行数反推。已验证的 crash-spike 发现过这一真实错误。
3. `request_id` 与数据库唯一约束防止 API 重试重复建立运行意图。可重试请求必须重用调用标识；第三方副作用仅在该适配器提供并核实幂等合同后才可声称幂等。
4. 数据库事务绝不包住 HTTP、MCP、浏览器或用户等待。一次跨进程调用按“已请求 → 调用中 → 有可核对结果/核对中 → 已记录结果”分阶段提交。
5. PostgreSQL 支持多个执行主体受控并发；连接/session 按事务或执行单元管理，不共享活动事务。任务认领的 `SKIP LOCKED`、同版本写入保护、预算预占和旧 worker 迟到写回需分别设计；换库不等于已选定工作流运行时。
6. 每个 schema 变更有从旧版可重放的迁移；启动先校验迁移版本，再启动 worker。进程不能以静默重建空数据库代替数据迁移。
7. 产品托管本机数据库生命周期；迁移前备份并预检，成功对账后切换，不维护双生产后端。备份同时覆盖 PostgreSQL 数据和版本化产物，独立恢复后检查项目、证据、文件哈希；不能把 WAL 当备份。版本矩阵、备份频率、保留期及恢复目标尚待实施设计。

正式主库选择按最终的多角色并发、项目隔离和长期恢复需求确定为 PostgreSQL，不以本机已有软件为依据，也不等待多用户/跨机后才切换。SQLite 保留为原型来源；驱动、ORM 和工作流框架不随本次数据库决策确定。

### 4.4 产物持久化顺序

大型文件不能和 PostgreSQL 元数据进行跨文件系统原子提交。采用内容寻址路径，先写临时文件并计算哈希，再原子改名到最终内容路径，最后在短 PostgreSQL 事务中登记 `ArtifactVersion` 并写事件。事务失败留下的孤儿文件可以在校验后的清理任务中回收；不得提交“已接受”事件指向不存在或哈希不一致的产物。下载时通过服务端登记 ID 查找文件，拒绝任意绝对路径、`..`、越项目符号链接和超出 workspace 的目标。

## 5. 项目任务主时序

```mermaid
sequenceDiagram
  autonumber
  actor U as 用户
  participant UI as React 工作空间
  participant API as FastAPI / 应用服务
  participant DB as PostgreSQL 业务与事件库
  participant P as Planner / Scheduler
  participant R as Review OS
  participant M as magpie / 工具适配器
  participant PR as 成长树投影

  U->>UI: 提出目标或给阶段反馈
  UI->>API: 提交命令 + 幂等键
  API->>DB: 验证项目与策略；写目标/交互/事件/outbox
  DB-->>API: 提交事务
  API-->>UI: 返回命令 ID、当前状态与事件游标
  API->>P: 通知已有 outbox 项
  P->>DB: 读取目标、假设、证据、决策和项目限制
  P->>DB: 写计划 DAG、阶段门、工作项和待派发任务
  P->>DB: 核对项目∩角色∩任务允许集及预算
  P->>M: 在事务外发起一个已授权的模型/工具调用
  M-->>P: 返回内容、上游 run ID、用量/收据，或超时
  P->>DB: 写 turn 事件、收据、下一游标与工作状态
  DB-->>PR: 读取指定项目新增事实
  PR-->>UI: 按 after_seq 补发持久事件/刷新投影
  P->>DB: 登记产物版本及内容 hash
  DB-->>R: 产物新版本触发相应独立评审和现实检查
  R->>DB: 评审引用精确版本、hash、证据与独立 reviewer
  R->>API: 结果为需补证、退回、升级、暂停或可验收
  API->>DB: 关闭 Issue / 等待反馈 / 安排新 attempt / 提交验收
  U->>UI: 从体验入口体验并提供反馈
  UI->>API: artifact_version + 用户反馈
  API->>DB: 仅在证据、阶段门和评审条件满足时记 `accepted`
  DB-->>PR: 重建成长树、成果和原始事件入口
  PR-->>UI: 显示有依据的状态、体验结果及下一步
```

### 5.1 阶段规则

1. **Intake**：验证用户和项目 ID，记录请求及目标。路由可建议轻任务或项目模式，但路径选择必须可解释、可回放；用户强制的模式覆盖作为显式事实保留。
2. **Sensemaking**：总管读取现有目标、约束、决定、证据和风险。对仅用户能提供的信息建立 `UserInteraction`；其它不确定部分标记为可撤销 `Assumption`，并在所有下游上下文中保留“假设”身份。
3. **Plan**：把结果整理为 milestones、work items 和无环依赖图；阶段出口作为 gate 节点纳入依赖，不得仅在对话里写“阶段通过”。不可并行的依赖阻塞明确的下游工作。
4. **Charter / Compose**：议题组先各自读取同一版本的输入独立产出，再交叉评审、提出至少一个被否决替代方案、形成可审计结论，返回责任负责人。子会话只是协作方式，持久任务与证据仍由 LoxHarness 负责。
5. **Execute**：Scheduler 创建 attempt/run 和 outbox 记录，执行前重新校验许可、预算及依赖。进程只能收到这一项目、角色与任务有效交集内的上下文、Skills 和工具。
6. **Record**：保存模型响应、工具收据、版本化产物和成本来源。模型自述不是测试收据；未知成本记录 `unknown`，不构造假精度。
7. **Review / Red Team**：按新产物版本、异常信号、阶段门和外部事实冲突触发评审；评审不能由该版本作者自身代替。阻断 Issue 必须修复或通过显式风险接受流程关闭。
8. **Experience / Acceptance**：为真实可预览或运行的版本提供体验入口。只把与评审精确绑定的版本、满足的证据门、真实用户反馈与所有阻断状态作为接受依据。无可体验入口时不能把交付叶片标为 accepted。
9. **Projection / Report**：由已提交事件重建树和阶段摘要。报告指向产物、证据、决策与具体事件；对缺字段直接显示“未知/待补”，不生成进度百分比填空。

用户处于等待回答状态时，互不依赖的工作项可继续；回答只解锁它依赖的工作。项目暂停停止新派发但保存当前状态；取消要与上游实际取消结果区别显示。用户不可见的内部探索不得被映射为已交付成果。

## 6. 运行状态、恢复与事件流时序

```mermaid
stateDiagram-v2
  [*] --> proposed
  proposed --> ready: 目标/输入充分
  proposed --> waiting_user: 需要用户事实或边界裁决
  waiting_user --> proposed: 用户回答后重评计划
  ready --> running: 策略/依赖通过，意图已持久化
  running --> reconciling: 外部请求超时或 worker 重启
  reconciling --> running: 确认上游在运行或恢复到结果
  reconciling --> ready: 确认从未派发，保留原 request_id
  running --> reviewing: 有真实产物版本
  reviewing --> changes_requested: 阻断项待修
  changes_requested --> ready: 新 attempt
  reviewing --> need_more_evidence: 证据不够
  need_more_evidence --> ready: 补证任务已建
  reviewing --> accepted: 体验与独立签核均满足
  ready --> waiting_dependency: DAG 上游未通过
  waiting_dependency --> ready: 前置 gate 已通过
  ready --> paused: 项目暂停/策略阻断
  running --> paused: 挂起新派发，保留正在执行项
  running --> failed: 可确认的不可恢复失败
  ready --> cancelled: 请求取消且尚未派发
  running --> cancelled: 上游已确认取消
```

可重放依据和注意事项：

- 进程启动先迁移/检查 schema，再扫描到期 lease 与尚未投递的 outbox；恢复器不能仅凭 `status='running'` 就重新调用模型。
- 每个上游请求在发起前先持久化本地 `request_id`、目标 provider/group、关联 attempt、派发时间与策略快照。若上游承认并返回稳定 run ID，写回并按该 ID 查询真实状态。
- 如果超时后不能证明调用是否开始，标为 `reconciling`，暂停该 attempt 的重复派发，优先查询 magpie usage/route/session 与已登记的上游 ID。Quota 或 usage 查询超时自身作为“观测缺失”记录；不把缺失当作失败或成功。
- 只有确认上游未收到请求且工具操作没有外部副作用时才可安全重派；有幂等 token 时复用同一 token；无法证明时保留待核对状态，交总管向用户简短说明并继续可并行工作。
- 单角色 tool-call 成功收据、产品持有的下一执行步骤游标和事实事件在相应 PostgreSQL 提交边界内记录；框架 checkpoint 原子性另行验证。跨文件产物依照第 4.4 节顺序处理。
- SSE 只推送已经提交的事件。客户端重连先获取指定项目快照游标，再用**该项目 sequence** 补读；事件不得先于数据库事实通知用户“完成”。
- Agent role/model/skill/policy 快照附加到 run。事后配置变更不能改变正在运行的权限，也不能重写已发生事件的含义。

## 7. 对外接口与执行安全

业务操作使用命令 API，当前原型 `/api/health`、`/api/projects`、`/api/kinds` 和项目事件/树/策略查询可作为 P1 兼容过渡面。计划中的命令包含：

| 接口职责 | 预期行为 |
|---|---|
| 读取项目与 workspace snapshot | 返回当前有事实支持的摘要、树节点、成果/状态和 `project_sequence` 游标 |
| 接收用户目标或反馈 | 验证主体、项目范围、幂等键；返回 202 和持久命令 ID；不接受调用者指定 `actor` |
| 查询交互待答项与提交回答 | 对每项用户问题显示缺失信息原因、选项、推荐后果与阻塞范围 |
| 查看已提交事件 / SSE 补读 | 只能读取单个获准项目、cursor 单调递进、重复连接幂等 |
| 预览或下载产物 | 接受已登记产物 ID 和版本；校验 project、路径、哈希 |
| 暂停/恢复/取消 | 校验状态机；与本机任务和上游 run 的已确认状态分别记录 |

**原型发现的边界缺口**：`POST /api/projects/{pid}/events` 接受来访 JSON 指定的 actor/kind/payload 并直接写事件；它适合本机验证 event schema，不是安全的产品命令接口。真实产品不能将该写入口开放为任意业务事件创建端点；命令处理器须从调用主体派生 actor、对状态转换和引用验证后生成事件。

默认拒绝执行危险工具。当前 L0 是项目 ID 校验、数据查询限定、独立目录和允许集，不提供进程、容器或操作系统级文件隔离。没有经过验证的 sandbox 时不向模型开放任意 shell、主机写入或任意网络。

## 8. 实现准备阶段与验收

### 8.1 P1 可视工作空间

1. **先修数据边界与约束**：迁移方案、项目 ID、`Fact` 项目复合键、项目内事件序号、阶段/事件目录校验、零预算语义、文件路径约束、请求主体和 actor 来源。
2. **收敛持久层事务边界**：PostgreSQL 短事务、连接池与项目上下文、业务状态+事件+outbox 同事务、并发写保护、提交有序事件补读；按 ADR-004 预检并迁移原型两库，专门隔离 demo/验证库。
3. **用版本化聚合修正投影规则**：每次 `artifact_version_created` 清除上一版本授权；`review.verdict` 必须绑定 version/hash/reviewer；`accepted` 必须检查交付类型、准确版本的评审、阻断项、证据和体验记录。以回归场景证明旧版本批准不能让新版本长叶。
4. **建立应用命令与只读查询接口**：把 FastAPI 从原型路由缩为装配；从项目、事实、投影模块暴露明确用例；把通用原始事件写入口限制为本机调试。
5. **做出一条可恢复的持久闭环**：一个用户目标、一个 DAG 工作项、真实事件和树投影；重启后读取同一项目数据；断点补读；两项目数据与工作区负向案例。
6. **接入 React 项目工作空间**：总管对话、实际摘要、成长树/节点详情、产物预览、决策/证据原始入口、暂停与空/失败/等待状态。UI 只呈现来自 API 的事实，不写本地伪进度。
7. **接受门做正反演练**：一个可读/可运行成果由不同职责评审、用户体验并接受；同一任务的旧批准套用新版本、缺体验、缺证据、阻断 Issue 开放等负例必须拒绝验收。

P1 验收必须包含重启恢复、项目读写隔离、路径逃逸拒绝、默认拒绝、权限交集、预算明确为 0 时拒绝派发、旧版本批准失效、拒绝任意调用者伪造 actor、事件游标单调补读、树重建一致、错误状态透明。演示项目和真实项目分别标识；演示事件不能污染真实项目。

### 8.2 P2 真实执行闭环

P1 的事实命令与应用服务稳定后，再实现 outbox worker、lease 与恢复对账、magpie 连接检查和适配、受限工具/MCP 注入、角色与模型快照、能被挂起/取消的真实任务、多角色独立讨论、Review OS、Red Team、体验注册、接受门。首先只开放通过 L0 政策边界的只读和经验证工具；未达到 L1/L2 强隔离时显式提示。

验收用至少一个真实软件交付任务并按既有裁决带 research 最小域做跨域验证。至少运行一次真实模型调用、真实工具收据、真实产物、两职责评审、缺陷被退回、修订版本通过和用户体验；记录上游 model degradation、未知成本、timeout/reconciling 行为。`spike3` 合成消息成功不是现实消息流的阈值校准，不得作为 Review OS 真实效果声明。

### 8.3 P3 评估与有限自进化

先用固定任务和历史样本检查检测器、评审者、角色与策略的基线效果；探针占比和门禁模型按 `DECISIONS.md` 配置。LLM Space 作为显式导出/调试适配器，不能把导入日志或试验结论未经审查写成项目事实。只有经过对照试验、外部 Reality Check、独立审批、版本固定且演练成功回滚后，候选流程才能提升；插件/安全边界等已冻结规则不由自进化模块修改。

### 8.4 验收语义

| 状态 | 必要证据 |
|---|---|
| `complete`（内部工作完成） | 该活动自身要求的产物/收据与完成条件；不等于用户交付已接受 |
| `approved`（特定版本技术或同行评审） | 版本 ID + 精确内容 hash + reviewer 职责 + 引用证据 + 无作者自审 |
| `accepted`（用户交付验收） | 对应版本可读/可体验、要求的分级证据齐全、所有必须的独立 reviewer 通过、阻断 Issue 关闭、体验反馈/门禁结论有来源且事件提交完成 |
| `released`（发布） | 可追踪的发布版本与经授权的外部发布事实；不能仅由 `accepted` 推断 |

事件入库完整和 DB 重建只证明事实投影可重放，不证明分配的任务真的完成。所有对外验收结论必须说明当前证据级别与未验证限制。

## 9. 代码审读中复现的实施阻断项

以下问题来自**只读复现**，作为 P1 修复/验收案例。验证仅使用临时 SQLite 工作区，没有修改产品文件。

| 优先级 | 可复现事实 | 风险 | 必要回归条件 |
|---|---|---|---|
| 阻断 | 在 `alpha` 先建立 `facts.id='shared-id'`，再从 `beta` 更新同 ID 后，查询仍返回 `alpha` 行但其内容已被 `beta` 覆盖 | 项目事实边界被打穿；因果 `event_seq` 也可能指向另一项目事件 | `Fact` 主键/更新条件包括 `project_id`；两项目可以各自保有相同域 ID，彼此的内容、sequence 引用不变 |
| 阻断 | 版本 1 上出现一次 approved 后创建版本 2，提交 `accepted(artifact_version=2)`，投影仍将实体标为 `leaf` | 旧批准被新版本继承；且 API 对任何 EventKind 开放时可跳过事实门禁 | reviewer verdict 与 acceptance 都验证 exact version + hash；新版本失效旧 review；缺体验或证据时禁止 `accepted` |
| 高 | 任务策略 budget 明确保存为 0 时，`effective_policy()` 忽略这个零值，返回上层 100 | 资金停止或用户限制失效 | 零是有效上限；派发检查将有效预算解释为零并拒绝新增 run |
| 高 | `workspace_path('..')` 返回 `workspace_root` 的父目录；原型 project ID 没有安全格式限制 | 目录分配可逃出工作区根目录；路径检查不能只依赖展示层或输入约定 | 项目 ID 服务端生成和验证；创建、解析、读写全走同一规范化根目录校验，并覆盖 symlink/路径逃逸负例 |
| 高 | 两个项目分别追加首条 event，事件表 `AUTOINCREMENT` 序列给第二项目返回 2；`EventStore` 行 ID 是数据库级，不是项目级 | `after_seq` API 与项目内 sequence 文档口径不一致，未来 SSE 重连与因果追踪契约模糊 | 持久化并唯一约束 project-local `sequence`，另有 event_id；双项目断点补读集成案例 |
| 高 | 已验收的工作项随后出现 `premise_invalidated`，投影最终把已验收节点更改回 `branch/premise_invalidated` | 后来发现的前提失效不应抹掉历史验收事实；当前节点状态缺少版本化或撤销语义 | 将历史 acceptance、当前 valid/revoked、rework attempt 分开投影；失效采用显式撤销/重新验收事件，不原位覆盖接受历史 |
| 高 | 项目策略库与 event store 使用不同 `.db`，不能在单个 SQLite 事务里提交项目/工作区创建和关联初始事件 | 首次创建中途失败会留下半成品项目；隔离与事实初始化不可原子恢复 | 新建项目事务与 workspace provision saga 可恢复，失败 cleanup 有记录；项目 active 之前不开放工作 |
| 中 | `EventStore` 和 `ProjectRegistry` 跨线程复用一个 `check_same_thread=False` SQLite connection | 单连接被多个 FastAPI 线程交错使用时，事务边界无法由 `check_same_thread=False` 保证 | 每事务独立 connection 或单写者入口；并发集成用例验证无事务串扰 |

**优先级的依据**：以上顺序按错误是否会造成跨项目数据泄漏、错误交付验收、无意启动外部工作或无法恢复排序。它不等于“行业最佳实践差距”或按代码行数排期。

## 10. 明确暂缓的事情与重评触发

- 暂缓拆服务和容器编排；PostgreSQL 已是正式主库方向，并非等待未来规模增长才启用。
- 暂缓新增 Graphiti/mem0，以 PostgreSQL 业务表、事件和只读检索维护事实来源；语义检索或扩展需独立评估，不因换库自动引入。
- 暂缓任意 shell、主机文件写入、无边界浏览器和自动发布。只开放有经核验权限、receipt 和使用目的的工具。
- 暂缓大一统工作流框架、依赖注入容器、字符串路由与框架式插件系统；当前明确 Python 函数、协议/类型及一层适配器足够。
- 暂缓“每次接受必须若干 LLM 评审调用”之类固定成本保证；触发按事件与风险政策决定，阶段验收要求来自当前域包与权威清单。
- magpie quota API 超时不能阻塞基本模型执行，但相关预算状态必须清楚显示观测缺失或未知；若约束策略需要准确剩余配额才能安全派发，则暂停派发，等待恢复或显式限制。

评估新依赖或拓扑演进前，至少核对：是否解决当前已经观察到的故障、是否比模块内修复成本低、是否改变项目事实/项目隔离、能否在本机部署与重启、能否保留旧事件/产物与回滚路径。

## 11. 项目导航

## 12. 实施边界增补（与前文规则一并生效）

- **用户介入判据**以权威决策清单里的四类必问为准：预算突破、外部不可逆操作、无法推断的用户偏好、只有用户能提供的客观事实或访问凭据。Intake/执行中的“等待用户”必须注明属于哪一类。总管需要有持续推进记录，但只持久化其行动类型、说明、依据引用和影响工作项，不要求或收录隐藏思维链。
- **数据库部署基线**改为产品托管的本机 PostgreSQL，应用使用受限帐号和连接池；事件按项目短事务排序，不要求所有产品写入全局串行。具体 API/worker 进程拓扑、框架及版本支持矩阵仍待执行架构评估。
- **模式迁移**从现有两份 SQLite 原型库读取 `projects`、`policies`、`events`、`facts`，导入新的 PostgreSQL 产品数据库：先备份和只读预检，转换项目游标与关系引用，保存旧 ID/事件来源映射，核对记录数、项目数、引用和产物哈希后才切换。原库保持不变，不双写；损坏或来源不明的记录隔离报告，不补造验收证据。
- **EventStore 原子性边界**在原型中仅覆盖同一 SQLite 文件；正式状态、项目策略、事件和 outbox 在同一 PostgreSQL 短事务提交。磁盘目录、进程创建、模型/工具请求不属于该事务；框架自身 checkpoint 的协调也不能凭共用主库就视为解决。
- **版本与验收绑定**使用不可变 artifact version，而非工作项一个永远沿用的 approval 布尔值。新版本创建时立即使该交付的先前评审失效；每位 reviewer 引用 `artifact_version_id + sha256`；accepted 命令重新在事务里核对同版本全部 gate、证据、体验记录及阻断项。仅运行一次投影、改 `entity_id` 或模型说“已修复”均不能通过门禁。
- **项目隔离故障**包括同域内两个项目使用同一 fact ID、前一项目后的事件游标、已接受项之后的前提失效、空目录不存在项目 ID 校验和路径内符号链接。以 service 命令和持久层验证，而不是仅测试某个 helper；每个失败用例均应断言受保护数据原样不变。
- **测试存储纪律**：每个单元/集成测试调用独立临时根目录与数据库，由测试 fixture 自动清理。demo 是可删除的显式 seed fixture，`kind='demo'` 且必须在 UI 全程标注；启动正式服务不得创建名为 demo 却标为 real 的项目。直接调用 `run_p1_demo.py` 会删写其旁边的已有 DB/JSON，未经目标路径复核禁止在正式数据目录运行。
- **数据库迁移与安全监听**按 ADR-004 执行：仅向用户本机回环监听、迁移失败停止启动写者，不回退为空库或静默改用 SQLite。magpie 无法确认上游状态仍置 `reconciling`；其生命周期和执行组件不因本次数据库记录而定案。
- **更完整/更严格的验收门**以实际项目契约和 DECISIONS.md 为范围。机械校验表明事件字段结构可解析，不表示 role/actor、project、因果 ID、Evidence source_ref 或调用主体合法；每次转换必须核实该类实体、调用者和精确版本的状态。

- 已裁决事项：[`superpowers/DECISIONS.md`](superpowers/DECISIONS.md)
- 产品意图与审核验收规则：[`superpowers/specs/2026-11-28-loxharness-master-brief.md`](superpowers/specs/2026-11-28-loxharness-master-brief.md)、[`superpowers/specs/2026-11-28-loxharness-review-os.md`](superpowers/specs/2026-11-28-loxharness-review-os.md)
- 数据库当前裁决：[`ADR-004-database-postgresql.md`](ADR/ADR-004-database-postgresql.md)；原型历史：[`ADR-001-database-sqlite.md`](ADR/ADR-001-database-sqlite.md)
- P0 验证：[`superpowers/reports/2026-11-28-p0-spike-results.md`](superpowers/reports/2026-11-28-p0-spike-results.md)
- P1 事实层实现事实：[`superpowers/reports/2026-11-28-p1-fact-layer-results.md`](superpowers/reports/2026-11-28-p1-fact-layer-results.md)
- 项目当前入口和源码范围：仓库根目录 [`AGENTS.md`](../AGENTS.md)

