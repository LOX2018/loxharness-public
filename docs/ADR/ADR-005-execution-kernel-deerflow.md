# ADR-005: 执行内核复用 DeerFlow（Python/LangGraph），v1 放弃自研 Go 内核

- 状态：Accepted（2026-11-30）
- 决策依据：Arch + BE 基于标准基线的独立判断；Coordinator 仅做流程留痕，不代拍板。OW 已知悉并确认"内核方案定了"。
- 关联：ADR-004（事实层 PostgreSQL）、docs/standards/arch-baseline.md §4、docs/standards/architecture-v1-20261130.md、docs/standards/VERIFICATION-20261130.md

## Context（背景）
原始需求点名"利用 DeerFlow 与 LLM Space 快速搭建"，并以"快速可用"为隐含验收（用户动机是快速搭建体系）。此前 CHANGE-20261129-002 把技术路线转向"自研 Go 内核"，依据仅为"找不到成熟 Go 版"——这不是可核对的选型判据。

按 OW 要求，选型只依据业内成熟标准/量化判据，不复述现有文档结论：
- 复用判据：CHAOSS 指标（Bus factor / Release Cadence / Issue Resolution）、SPDX/OSI 许可证、OpenSSF Scorecard、可替换性与逃生舱成本（推论，无单一标准）。
- DeerFlow（MIT，工作区快照实读）：subagent 隔离、batch_task depends_on、context_mode=isolated/snapshot、receipt ledger（工具收据）、tests_passed→UNVERIFIED 判定、重启恢复语义——直接命中"反浅层规划 / 证据分级 / 版本化验收"。
- 自研 Go 内核：无成熟先例，需重写 checkpoint/outbox/回放，无可引用的维护度与许可基线。

## Decision（决策）
1. v1 执行内核 = DeerFlow（Python / LangGraph 底座）。自研仅限治理层四件事：① 产物版本绑定、新版本使旧批准失效；② 作者≠评审、独立产出互不可见；③ 项目级 skills/MCP/模型允许集注入；④ 事件流→成长树/七问视窗的投影与验收门。
2. 自研 Go 内核放弃 v1，降为"有实测触发条件的逃生舱"。触发条件：出现性能/单二进制/强隔离的实测硬需求，且给出与复用路线的工期/风险/成本实测对比。
3. 事实层 = PostgreSQL + Transactional Outbox（事件与业务同事务），对外只承诺"至少一次 + 幂等键"，不宣称"恰好一次"。
4. 进程形态 = 模块化单体 + 单一伴随模型网关（LiteLLM），不引容器编排/sidecar 网格。

## Alternatives（备选与否决理由）
| 候选 | 结论 | 理由（标准判据） |
|---|---|---|
| DeerFlow（Python/LangGraph） | 采用 | MIT 合规、能力命中三核心、同栈复用成本最低 |
| 自研 Go 内核 | 放弃 v1 | 无成熟先例、需重写 checkpoint/outbox/回放、无维护度基线；"找不到 Go 版"非判据 |
| Temporal 编排 | 放弃 v1 | 需常驻服务器 + 独立运维，违反本机单用户"一键可用"；留作跨服务编排复杂化时的升级项 |

## Consequences（后果）
- 正：守住"首版可体验"时限（≤8 周跑通一个真实任务）；三核心有现成抓手。
- 负：绑定 Python 生态；DeerFlow 维护指标（Bus factor/发布节奏/issue 关闭率）本轮未联网核对，需在 10808 代理下复核。
- G4 需冻结：DeerFlow 具体版本 pin、PostgreSQL 版本、React 版本。

## 未核对项
DeerFlow CHAOSS 维护指标、LangGraph 概念页（重定向）、arc42 原文；详见 docs/standards/VERIFICATION-20261130.md。

## References
- docs/standards/arch-baseline.md §4（上游框架复用判据）
- docs/standards/architecture-v1-20261130.md（容器图与组件清单）
- docs/standards/VERIFICATION-20261130.md（来源在线核对记录）
