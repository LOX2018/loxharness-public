# loxharness 架构标准基线（Arch 域）

- 版本：v1.0（2026-11-29）
- 作者：Arch_Agent（经 Coordinator 落盘，内容未经协调员改动）
- 方法：所有判断只以业内标准的名称/版本/官方出处为依据；本项目现有文档只允许出现在末尾"现状对照"，不作论据。
- 核对状态：**本轮无外网**（docs.temporal.io / martinfowler.com / wikipedia.org / 12factor.net 均连接超时 os error 10060）。下表"官方链接"是规范的规范地址，来自通用知识，**未逐条点击核对**；能在本机快照实读的标为"本地已核对"。凡未核对者不得当作已验证事实写入冻结文档。
- 成熟度口径：成熟标准＝有规范/经典论文且长期稳定；主流实践＝业界广泛采用但无单一规范；厂商实践＝单一厂商定义语义；推论＝判断，非标准。

---

## 0. 结论先行

1. 长时任务持久化：**LangGraph checkpoint + 自有 Transactional Outbox** 做 v1，Temporal 作为"任务跨服务编排复杂化"时的升级项；不要自研 checkpoint/outbox 语义。
2. 事实层：**PostgreSQL + Transactional Outbox**（事件与业务同事务），Saga 只用于跨外部不可逆动作；幂等键强制。
3. 进程形态：**模块化单体 + 一个伴随网关进程**（模型网关），按 12-factor 中适用项约束，不引入容器编排/sidecar 网格。
4. 上游复用：**DeerFlow 2.0.x（Python/LangGraph）作为条件化执行内核，LangGraph 作其底座，自研按 2 真 + 2 薄收窄**；G4 前必须通过四项配置可行性 spike（纯 PG 持久化 / Redis 非必装 / RAGFlow 可禁用 / 工具审批可开启），失败转薄 LangGraph；判据用 CHAOSS 指标 + OpenSSF Scorecard + SPDX/OSI，而非"找不到某语言版本"。
5. 文档：**C4（Context+Container+Component 三层）+ MADR 格式 ADR + arc42 轻量裁剪**。

---

## 1. 长时任务持久化执行

**解决什么**：Agent 多级讨论/评审横跨分钟到小时，进程重启、模型超时、外部调用不确定时，必须能从已提交的进度续跑，且不把"没做完"说成"完成"。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 工作流状态持久化 | Temporal Durable Execution | Temporal Cloud/Server 现行版 | https://docs.temporal.io/durable-execution | 厂商实践 | 不用其服务器；借其语义做设计对照 | 出现跨服务长事务、超时重试矩阵难自证时 |
| 确定性重放 | Temporal 确定性约束 / Azure Durable Functions orchestrator 确定性规则 | Azure Durable Functions 官方文档 | https://learn.microsoft.com/azure/azure-functions/durable/durable-functions-overview | 厂商实践（两厂商同构＝主流实践） | 时间/随机/IO 只经工具收据进入事件，节点本身纯函数 | 需要工作流版本迁移时 |
| 版本化 | Temporal `patched/getVersion`、Worker Versioning(Build ID) | 官方文档 | https://docs.temporal.io/versions | 厂商实践 | 领域命令带 schema_version，事件不可变 | 已冻结事件需在新版工作流中重放时 |
| Checkpoint | LangGraph persistence / checkpoint | LangGraph 现行版 | https://langchain-ai.github.io/langgraph/concepts/durable_execution/ | 主流实践 | v1 采用；thread_id + checkpoint_id + 幂等节点 | 出现多执行主体并发抢同一 thread 时 |
| 至少一次/恰好一次 | 上述各家一致：任务至少一次，副作用需幂等 | 各家官方语义页 | 同上 | 主流实践 | 显式宣称"至少一次 + 幂等键"，**不宣称恰好一次** | 无（这是上限，不是缺口） |

### 三候选对比
| 候选 | 优点 | 放弃/采用理由 | 触发重评估 |
|---|---|---|---|
| Temporal | 语义最完整，版本化/回放成熟 | **放弃 v1**：需常驻服务器与独立运维，违反本机单用户"一键可用" | 需要跨服务 saga 或运维可托管时 |
| LangGraph checkpoint | 与 DeerFlow 同栈、可嵌入式、无额外服务 | **采用**：本地快照已核对其支持 batch_task depends_on、重启恢复、receipt ledger；但自带 checkpoint 仅 SQLite、无自动恢复 UI | 并发执行体>6 或需要跨语言恢复时 |
| 纯自研 checkpoint/outbox | 完全可控 | **放弃**：spike1 已证 seq 与 step cursor 极易混淆，无社区回归基线 | 仅在无任何成熟选项时保留为逃生舱 |

---

## 2. 事件溯源与可靠消息

**解决什么**：让"进度/成长树/汇报"成为持久事实的只读投影，杜绝模型自述冒充完成；进程崩溃时事件不丢不重。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 状态即事件序列 | Event Sourcing | Martin Fowler eaaDev，2005–2010 | https://martinfowler.com/eaaDev/EventSourcing.html | 成熟标准 | append-only 事件，project_sequence 单调 | 需要时间旅行审计时 |
| 读写模型分离 | CQRS | Martin Fowler bliki，2011 | https://martinfowler.com/bliki/CQRS.html | 成熟标准 | 事件表 + 只读投影视图 | 读模型需要独立扩展时 |
| 同事务落事件 | Transactional Outbox | Chris Richardson / microservices.io | https://microservices.io/patterns/data/transactional-outbox.html | 成熟标准 | 业务状态+事件+outbox 同事务；relay 投递 | 投递延迟不可接受时改 CDC |
| 长事务补偿 | Saga | Garcia-Molina & Davidson, SIGMOD 1987 | https://microservices.io/patterns/data/saga.html | 成熟标准（论文） | 仅用于发布/外部不可逆动作 | 跨服务事务增多时 |
| 重试去重 | Idempotency Key | IETF httpapi idempotency-key draft；Stripe API | https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ | 主流实践 | request_id 幂等；reconciling 仅 proven_absent 可重派 | 无 |

### 三候选对比
| 候选 | 优点 | 结论 | 重评估触发 |
|---|---|---|---|
| EventStoreDB + Kafka/CDC | 吞吐与生态最强 | 放弃：多服务常驻，超出本机自用 | 事件量达百万级/需多消费者 |
| PostgreSQL + Transactional Outbox | 单进程可托管、与本地 PG 一致 | **采用** | PG 托管能力不成立时回退 SQLite(WAL)+同事务 outbox |
| 内存队列 + 定时落库 | 简单 | 放弃：崩溃即丢事件，直接违反可溯源 | 仅原型阶段允许 |

---

## 3. 单用户 Windows 本地应用分层与进程边界

**解决什么**：目标用户不懂运维，安装后必须可用；同时隔离模型网关崩溃、避免把云架构套到本机。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 显式依赖与隔离 | The Twelve-Factor App：Dependencies/Config | 12factor.net（2011） | https://12factor.net/ | 主流实践 | 锁文件 + 版本固定；配置与代码分离，密钥不落库 | 无 |
| 构建/发布/运行分离 | 12-factor：Build, release, run | 同上 | 同上 | 主流实践 | 配置快照与版本化产物绑定 | 无 |
| 日志即事件流 | 12-factor：Logs | 同上 | 同上 | 主流实践 | 结构化事件日志 + 脱敏；不写项目外路径 | 无 |
| 伴随进程 | Sidecar pattern | Azure Architecture Center | https://learn.microsoft.com/azure/architecture/patterns/sidecar | 主流实践（云）/推论（本机） | 模型网关作单一伴随进程，健康检查+重启 | 网关多实例时 |
| 12-factor 不适用项 | Port binding / Stateless processes / X-as-a-service / Scale-out | 12factor.net | 同上 | 推论 | 本机应用保留有状态事实层，不强行无状态 | 改为多用户服务时重估 |

### 三候选对比
| 候选 | 结论 | 理由/触发 |
|---|---|---|
| 模块化单体 + 单一伴随网关进程 | **采用** | 部署面最小，故障域清晰；触发：并发>6 或网关需独立升级 |
| 多进程 sidecar 网格 | 放弃 | 本机无编排、无服务发现，运维转嫁用户 |
| 纯单体含网关 | 放弃 | 网关崩溃拖垮事实层；可临时用于原型 |

---

## 4. 上游框架复用判据（量化）

**判据本体（标准来源）**：Bus factor、Release Cadence、Issue Resolution Duration 属 CHAOSS 指标模型（https://chaoss.community/）；许可证用 SPDX 标识（https://spdx.org/licenses/）与 OSI 认证（https://opensource.org/licenses）；安全健康用 OpenSSF Scorecard（https://scorecard.dev/）；可替换性/逃生舱成本无单一标准，标为**推论**。

| 判据 | 标准/出处 | 成熟度 | 本项目用法 | 实测状态 |
|---|---|---|---|---|
| Bus factor | CHAOSS Bus Factor | 主流实践 | <2 判高风险 | 未核对（无外网，无法取贡献者分布） |
| License | SPDX / OSI | 成熟标准 | 非 OSI 批准不用作底座 | 本地快照显示 DeerFlow 为 MIT（本地已核对其文档声明） |
| 发布节奏 | CHAOSS Release Cadence | 主流实践 | 近 90 天无发布扣分 | 未核对 |
| Issue 关闭率 | CHAOSS Issue Resolution | 主流实践 | 长期低关闭率扣分 | 未核对 |
| 可替换性/逃生舱成本 | 推论 | 推论 | 量化：替换执行内核需重写的组件数 × 人日 | 推论 |

### 三候选对比（DeerFlow / LangGraph / 自研）
| 候选 | 依据标准打分 | 结论 | 重评估触发 |
|---|---|---|---|
| DeerFlow（Python，MIT） | 许可证合规（本地已核对）；本地实读快照含 subagent、batch_task depends_on、context_mode=isolated/snapshot、receipt ledger、tests_passed 对 go/cargo/python/node/maven 的 UNVERIFIED 判定、重启恢复语义＝命中"反浅层规划"最强能力 | **采用为执行内核** | 实测维护指标不达标，或需强隔离/Go 控制面有真实载荷数据 |
| LangGraph | DeerFlow 的 checkpoint 底座，同栈复用成本最低 | **采用为底座** | DeerFlow 抽象层不可用 |
| 自研 Go 内核 | 无成熟先例；需重写 checkpoint/outbox/回放；许可证与维护指标无可引用基线 | **放弃 v1** | 出现"性能/单二进制/强隔离"的实测硬需求，且给出与复用路线的工期/风险/成本对比 |

> 说明：原文点名"利用这两个工具快速搭建"；"未发现成熟 Go 版"不是标准判据，正确推论是用 Python 版，而非自研内核。此判断基于上面这套量化判据，不基于任何项目文档结论。

---

## 5. 架构文档标准

**解决什么**：让"框架结构直接描绘 + ADR 呈现"有标准载体，而不是自造图形口径。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 四层视图 | C4 model（Context/Container/Component/Code） | Simon Brown，c4model.com | https://c4model.com/ | 成熟标准 | v1 做 Context+Container+Component 三层静态图 | 需要代码级生成时 |
| 决策记录 | ADR | Michael Nygard，2011 | thinkrelevance.com/blog/2011/11/15/documenting-architecture-decisions | 成熟标准 | 每条决策含 Context/Decision/Consequences/Alternatives/Status | 无 |
| ADR 模板 | MADR | adr.github.io/madr | https://adr.github.io/madr/ | 主流实践 | 用 MADR 模板统一字段 | 无 |
| 文档结构 | arc42 | arc42.org | https://arc42.org/ | 主流实践 | 裁剪采用"目标/约束/容器/运行时/横切/决策"六节 | 团队扩大时补全 |

### 三候选对比
| 候选 | 结论 | 理由/触发 |
|---|---|---|
| C4 + MADR + 轻量 arc42 | **采用** | 覆盖"框架描绘+ADR 呈现"且成本低 |
| 全量 arc42（12 节） | 放弃 | 单用户项目文档负担过重；团队>5 人再补 |
| 仅 Markdown 叙述 | 放弃 | 无结构，无法满足"一眼看懂" |

---

## 6. 对当前方案的标准检验（仅列与标准不符项，不改任何现有文档）

| # | 标准 | 不符点 | 证据 | 建议 |
|---|---|---|---|---|
| S1 | Transactional Outbox / 幂等键 | 自研 durability 未见"至少一次 + 幂等键"的标准语义书面声明；seq 与 step cursor 混淆风险已实测 | spike1 结论（项目内事实，仅作现状证据） | 补书面语义与实测证据后再进 G6 |
| S2 | CHAOSS + SPDX/OSI 复用判据 | Go 转向依据为"找不到成熟 Go 版"，非判据；无 Bus factor/License/维护指标评估 | CHANGE-20261129-002（现状证据） | 用第 4 节判据重评；未评前不冻结 |
| S3 | C4 / MADR / arc42 | ADR-004 存在但模板字段与 Alternatives 覆盖不全；框架/ADR 视图无标准载体 | docs/ADR/、docs/gates/（现状证据） | 按 C4 三层 + MADR 补 |
| S4 | 12-factor：Logs / Config | 日志脱敏与"不写项目外路径"要求未见落地检查项 | 现有运维章节（现状证据） | 纳入 G5 |
| S5 | CHAOSS 阈值校准 | spike3 为合成数据，不得作真实消息流的阈值证据 | P0 报告（现状证据） | 阈值标为初始值，G5 前用真实流校准 |
| S6 | Durable Execution 至少一次语义 | 发布/回滚 runbook 缺失，"果实=上线"无标准发布准入 | 现有发布策略（现状证据） | 补发布准入清单与回滚 runbook |

---

## 7. 未核对来源清单（本轮无外网，逐条待核）

- Temporal durable execution / 确定性约束 / 版本化 三个官方页（链接见 §1）
- Azure Durable Functions 确定性规则（§1）
- LangGraph durable_execution / persistence（§1）
- Martin Fowler：Event Sourcing、CQRS（§2）
- Chris Richardson：Transactional Outbox、Saga 原文（§2）
- IETF idempotency-key draft、Stripe 幂等请求（§2）
- 12factor.net、Azure Sidecar pattern（§3）
- CHAOSS 指标模型、OpenSSF Scorecard、SPDX、OSI（§4）
- C4 model、MADR、Nygard ADR 原文、arc42（§5）

**本地已核对**：`docs/research/upstream/bytedance/deer-flow/docs/guide/subagents.md`（本轮通过 file:// 实读，含 checkpoint 仅 SQLite、无自动恢复 UI、batch_task depends_on、tests_passed UNVERIFIED 判定、receipt ledger 等具体语义）。
