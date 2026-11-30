# ADR-003：记忆层不接 Graphiti，用 Event Store 自己做时序事实

状态：Accepted（2026-11-28 22:54）。决策者：Alma（负责人判断）。
关联：ADR-001（SQLite）、p1-fact-layer-results.md、DECISIONS.md D-20。

> **数据库口径更新（2026-11-29）**：正式主库方向已被 [ADR-004：正式产品主库采用 PostgreSQL](ADR-004-database-postgresql.md) 更新；SQLite 相关表述和“SQLite 递归 CTE”仅指当时原型。本文关于不引入 Graphiti 的结论继续有效，但正式检索实现应在 PostgreSQL 之上重新设计，后续扩展另行评估。

## 背景

v0.2 规划里写了"记忆先 SQLite 轻检索，跑通后 Graphiti/mem0"——Graphiti 是当初我（Alma）塞进架构的组件，未经用户要求，也未核实适配性。用户问："Graphiti 是干嘛的，必须以它为标准吗？"

## Graphiti 真实定位（2026-11-28 查官方 README 核实）

- 它是 Zep 公司开源的**时序知识图谱构建框架**，不是 Agent 记忆产品。
- 官方原文："You supply the graph database, LLM, and embedder, and you build the service around it: ingestion, tenancy, access control, and operations."
- 图后端：Neo4j / FalkorDB / Amazon Neptune / Relate(嵌入式)——**不支持 SQLite**。
- 擅长：事实随时间变化（validity window）、来源溯源、语义+关键词+图遍历混合检索。

## 候选对比

| 方案 | 优点 | 代价 | 判定 |
|---|---|---|---|
| 接 Graphiti + Relate 嵌入式图 | 现成的时序图能力 | 双存储(SQLite事件 + Relate图)、重写事实层、官方明说"you build the service around it"(仍需自己做 ingestion/权限/运维) | **否决**：能力重叠 |
| 接 Graphiti + Neo4j/FalkorDB | 完整图能力 | 引入图数据库服务，与"本机 Windows 无 Docker、零运维"冲突 | **否决**：运维成本 |
| **Event Store 自己做时序事实** | 已在 P1 实现：assumption_falsified 带 seq 边界、返工解除失效、causation 因果链、节点9问投影——就是 Graphiti 的 temporal window + provenance | 图遍历要自己写（SQLite 递归 CTE 够用） | **采纳** |
| 纯 mem0 做情节记忆 | 轻量、有 ADD-only 算法 | 是记忆检索不是账本，无法承载评审证据链 | P3 可选补充，不做主事实源 |

## 决策

**不接 Graphiti。事实层 = 自建 Event Store（已实现）+ SQLite 递归 CTE 做图遍历。** mem0 若 P3 需要情节记忆可补，但事实源唯一。

## 重评条件

1. 图遍历成为性能瓶颈（如跨越 >1000 节点的因果链查询）→ 评估 Relate 嵌入式图。
2. 需要语义相似度检索（embedding）→ 加 sqlite-vec 扩展（已核实存在，pip 可装，不需要换库）。
3. 用户明确要求"知识图谱"作为产品功能 → 重新评估 Graphiti。

## 诚实记录

这个组件是我在 v0.2 里未经核实塞进架构的。ADR-001 当初写"Graphiti 接不了 SQLite 就加 Relate"——那是在没查清"我到底需不需要 Graphiti"时给的补救方案。用户追问后才意识到：**能力已经自建，根本不需要它。** 这是选型流程的教训——先问"是不是必须"，再问"怎么接入"。
