# ADR-001：事实层数据库选型 SQLite

状态：Superseded（2026-11-29，被 [ADR-004：正式产品主库采用 PostgreSQL](ADR-004-database-postgresql.md) 取代）。原 Accepted 日期：2026-11-28。

> 以下保留为 SQLite 原型阶段的历史决策，不再代表正式产品主库选择。当前代码仍使用 SQLite，尚未迁移。旧文关于“没有 Docker 所以不选 PostgreSQL”、spike 已证明所有外部副作用不重复、以及关闭 SQLite 线程检查即解决并发安全的表述，不作为当前结论；正式选型、事务边界与验收限制见 ADR-004。
关联：DECISIONS.md D-06（事件+检查点同事务）、D-21（沙箱 L0）、p0-spike-results.md。

## 背景

loxharness 事实层需要持久化：项目、事件流、检查点、工具收据、策略、事实表。
设计 spec（第 78/118/130 行）直接写了"SQLite 管理"——但那不是决策记录，是结论。
本 ADR 补真正的论证。

## 候选与对比

| 候选 | 优点 | 代价 | 否决理由 |
|---|---|---|---|
| **SQLite** | 零运维、单文件、同步 API、`BEGIN IMMEDIATE` 事务确定性、Python 标准库自带、WAL 支持并发读 | 单写者、不能跨机、大表性能有限 | — |
| PostgreSQL | 强并发、RLS、JSONB、可扩展、生态成熟 | **本机 Windows 无 Docker**（已核实）；要装独立服务+运维；与本阶段"个人开发者本机单用户"不匹配 | 运维成本 > 收益；跨机是未来需求，不是现在 |
| DuckDB | 分析强、列式 | 事务模型偏 OLAP，不适合同事务 OLTP 事实写入 | 场景不匹配 |
| 纯文件（JSONL+内存） | 最简单 | 无原子事务、无并发安全、无索引查询；"事实+事件+检查点同事务"做不到 | 违反 D-06 的核心约束 |
| DeerFlow 自带 SQLite | 现成 | 它的 checkpoint 嵌套关闭、Project 非隔离边界（六轮核查已核实） | 不做底座（已裁决） |

## 决策

**选 SQLite**，但理由**不是 speed**，是三条：

1. **事务确定性**：事实变更 + 事件 + 检查点必须在同一个 `BEGIN IMMEDIATE` 事务里原子提交，这是 D-06 的地基。SQLite 的同步事务模型让这件事变成 10 行代码（spike1 已证明）。
2. **零运维**：本机 Windows 无 Docker，个人开发者维护 Postgres 服务的成本远超收益。
3. **单用户本机**：不需要多客户端并发写；WAL 模式足够支撑前端读 + 后端写的并发分离。

## 已知代价（诚实记录）

- 单写者：多 agent 并发写事件时会串行化（当前并发上限 4，可接受）。
- 不能跨机：若未来要多机部署，需要迁移到 Postgres——这是重评触发器。
- 大表：事件流长期增长后需要分区/归档策略（P3 再设计）。

## 重评条件（什么情况下推翻这个决策）

1. 需要跨机部署或多用户并发写 → 迁 Postgres。
2. 并发写成为瓶颈（压测显示 WAL 锁竞争 > 阈值）→ 迁 Postgres 或引入写队列。
3. 事件表超过 1000 万行且查询退化 → 分区/归档或换库。
4. ~~记忆层接入 Graphiti~~ **已作废（见 ADR-003）**：2026-11-28 用户追问后核实，Graphiti 根本不接（能力已由自建 Event Store 覆盖），本条重评触发器随之删除。保留记录以示选型演进。

## 补充查证（2026-11-28，用户追问后）

| 事实 | 来源 | 影响 |
|---|---|---|
| Graphiti 不支持 SQLite 后端，只支持 Neo4j/FalkorDB/Neptune/Relate(嵌入式) | graphiti 官方 README 原文 | 事实层与图谱层必然分离，除非放弃 Graphiti |
| sqlite-vec 存在（纯 C、pip 可装、vec0 虚拟表） | sqlite-vec 官方 README | P2 embedding 信号检测不用换库 |
| DeerFlow 默认 SQLite，但有 postgres extra | deer-flow pyproject.toml | 与本项目选型一致，但它没接图谱 |

## 验证证据

- `spikes/spike1_execution_loop.py`：10/10 崩溃注入，同事务提交无重复执行。
- `p1/event_store.py`：24 种 EventKind + 事实/事件同事务，已跑通。
- 跨线程陷阱已发现并修复（`check_same_thread=False`）——已记录为代价之一。

## 与"为什么先跑数据库"的关系

用户问：ADR 没出全为什么先跑数据库？

回答：spike 和 P1 最小闭环的目的是**用真跑去证伪 spec 假设**，不是做产品。它抓出了 4 个不跑发现不了的设计 bug（事件 seq 当游标、空集否决、跨线程、NULL 语义）。但用户的质疑成立——没有 ADR 就固化设计是流程缺口。本 ADR 即补齐。
