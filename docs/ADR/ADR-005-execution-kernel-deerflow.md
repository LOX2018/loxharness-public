# ADR-005: 执行内核复用 DeerFlow（Python/LangGraph），v1 放弃自研 Go 内核

- 状态：Accepted（2026-11-30），Amended（2026-12-02，C1/C2/C3 与 LoopForge 路径裁决）
- 决策依据：Arch + BE 基于标准基线的独立判断；Coordinator 仅做流程留痕，不代拍板。OW 已知悉并确认"内核方案定了"。
- 关联：ADR-004（事实层 PostgreSQL）、docs/standards/arch-baseline.md §4、docs/standards/architecture-v1-20261130.md、docs/standards/VERIFICATION-20261130.md

## Context（背景）
原始需求点名"利用 DeerFlow 与 LLM Space 快速搭建"，并以"快速可用"为隐含验收（用户动机是快速搭建体系）。此前 CHANGE-20261129-002 把技术路线转向"自研 Go 内核"，依据仅为"找不到成熟 Go 版"——这不是可核对的选型判据。

按 OW 要求，选型只依据业内成熟标准/量化判据，不复述现有文档结论：
- 复用判据：CHAOSS 指标（Bus factor / Release Cadence / Issue Resolution）、SPDX/OSI 许可证、OpenSSF Scorecard、可替换性与逃生舱成本（推论，无单一标准）。
- DeerFlow（MIT，工作区快照实读）：subagent 隔离、batch_task depends_on、context_mode=isolated/snapshot、receipt ledger（工具收据）、tests_passed→UNVERIFIED 判定、重启恢复语义——直接命中"反浅层规划 / 证据分级 / 版本化验收"。
- 自研 Go 内核：无成熟先例，需重写 checkpoint/outbox/回放，无可引用的维护度与许可基线。

## Decision（决策）
1. v1 执行内核 = **DeerFlow 2.0.x（Python / LangGraph 底座），条件化 pin**；具体 tag 在 G4 冻结。G3→G4 之间必须通过一次配置可行性 spike，四项硬约束同时成立：① 能否只用 PostgreSQL 持久化；② Redis 是否非必装；③ RAGFlow 是否可禁用；④ 工具审批是否可开启。任一失败先转薄 LangGraph / 其他 harness（C），不直接回 Go。
2. 自研 Go 内核不进入 v1 开发，仅作"有实测触发条件的逃生舱"。触发条件：出现性能/单二进制/强隔离的实测硬需求，且给出与复用路线的工期/风险/成本实测对比。禁止把 Go 作为并行试验分支或无数据切换。
3. 事实层 = PostgreSQL 19 + Transactional Outbox（事件与业务同事务），对外只承诺"至少一次 + 幂等键"，不宣称"恰好一次"。
4. 进程形态 = 模块化单体 + **magpie 单一模型出口**；LiteLLM 不并行部署，不引容器编排/sidecar 网格。
5. 自研边界 = **2 真 + 2 薄**：① 产物版本绑定、新版本使旧批准失效（真自研）；④ 事件流→成长树/七问视窗投影与验收门（真自研）；② 作者≠评审、独立产出互不可见的隔离策略（薄策略）；③ 项目级 skills/MCP/模型允许集注入与运行快照（薄策略）。禁止重造 DeerFlow 已提供的 memory / skills / subagents / RAG 原语。

## Amendment 2026-12-02（C1/C2/C3 与复用路径）

OW 已批准以下裁决，详见 `docs/gates/DECISION-20261202-ARCH-RESOLUTION.md`：

- C1：DeerFlow 2.0.x 条件化 pin + 四项 spike 门禁；失败转薄 LangGraph；Go 仅逃生舱。
- C2：magpie 为唯一模型出口，LiteLLM 不并行。
- C3：自研收窄为 2 真 + 2 薄，禁止重造 DeerFlow 原语。
- LoopForge：作为架构/数据契约参照；C 混合为主，P1 先走 B 最小切片，A（fork）仅引擎级硬需求。

本修订不撤销 ADR-005 的内核方向，只收窄版本、边界与网关口径。

## Alternatives（备选与否决理由）
| 候选 | 结论 | 理由（标准判据） |
|---|---|---|
| DeerFlow（Python/LangGraph） | 采用 | MIT 合规、能力命中三核心、同栈复用成本最低 |
| 自研 Go 内核 | 放弃 v1 | 无成熟先例、需重写 checkpoint/outbox/回放、无维护度基线；"找不到 Go 版"非判据 |
| Temporal 编排 | 放弃 v1 | 需常驻服务器 + 独立运维，违反本机单用户"一键可用"；留作跨服务编排复杂化时的升级项 |

## Consequences（后果）
- 正：守住"首版可体验"时限（≤8 周跑通一个真实任务）；三核心有现成抓手。
- 负：绑定 Python 生态；DeerFlow 2.0 为断代重写，1.x 集成作废，迁移成本需在 spike 中确认；维护指标（Bus factor/发布节奏/issue 关闭率）仍需复核。
- G4 需冻结：DeerFlow 2.0.x 具体 tag、LangGraph/LangChain 兼容版本、PostgreSQL 19、React 版本。
- 条件：四项 spike 未通过前，不得宣称"纯 PG / 无 Redis / 无 RAGFlow / 工具审批可开"已成立。

## 未核对项
DeerFlow CHAOSS 维护指标、LangGraph 概念页（重定向）、arc42 原文；详见 docs/standards/VERIFICATION-20261130.md。

## References
- docs/standards/arch-baseline.md §4（上游框架复用判据）
- docs/standards/architecture-v1-20261130.md（容器图与组件清单）
- docs/standards/VERIFICATION-20261130.md（来源在线核对记录）
