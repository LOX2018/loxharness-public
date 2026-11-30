# loxharness Agent 运行时模块基线（BE/Agent 域 v1.0）

- 日期：2026-11-30
- 定位：细化生态三配套模块——记忆 / 知识库 / skills 治理，以及它们与 DeerFlow 执行内核的耦合接口。
- 依据口径：业内成熟标准/规范/论文；项目既有 ADR 只作"已完成决策"继承，不作设计论据。
- 成熟度：成熟标准 / 主流实践 / 厂商实践 / 推论。
- 核对状态：MCP 2026-07-28、A2A v1.0.1、OpenAPI 等版本为上一轮已联网核对结论；本轮新增的若干来源未逐条点击核对，标"未核对"。

---

## 0. 一句话结论

记忆 = 事件账本为唯一事实源 + SQL 投影检索；知识库 = 项目真源全文检索 + 下钻，向量按需；skills 治理 = Agent Skills 规范 + 项目白名单 + 版本绑定。三者都不自造事实，全部挂在 Event Store 与 Project Config Binder 之上；自研仅限"业务契约"三件事。

---

## 1. 记忆模块

**解决什么**：把"长期项目事实"与"模型自述/临时上下文"分开；可重启恢复、可溯源、版本不可变。

| 能力 | 标准/规范 | 版本/出处 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 事实账本 | Event Sourcing | Fowler | https://martinfowler.com/eaaDev/EventSourcing.html | 成熟标准 | Event Store 追加 events，不可变；模型自述不写事实 | 无（这是地基） |
| 时序有效性 | bitemporal / temporal window | Snodgrass（学术） | 未核对 | 成熟标准（学术） | assumption_falsified 带 seq 边界、返工解除失效 | 跨版本事实查询频繁 |
| 只读投影 | CQRS | Fowler | https://martinfowler.com/bliki/CQRS.html | 成熟标准 | 成长树/九问视窗从 events 投影 | 读模型需独立扩展 |
| 结构化检索 | PG 全文检索 / JSONB | PG 文档 | https://www.postgresql.org/docs/current/textsearch.html | 厂商实践 | 事实按 project_id 隔离，SQL 过滤 | 语义检索成主路径 |
| 向量检索 | pgvector / sqlite-vec | 未核对版本 | https://github.com/pgvector/pgvector | 主流实践 | 不引入；触发时按 ADR-003/004 评估 | embedding 检索成高频 |
| 情节记忆 | mem0 | 未核对 | https://github.com/mem0ai/mem0 | 厂商实践/推论 | P3 才考虑，且事实源唯一 | 明确情节回忆需求 |
| 知识图谱 | Graphiti | Zep 开源 | https://github.com/getzep/graphiti | 厂商实践 | ADR-003 否决，不引入 | 用户明确要图谱/图遍历瓶颈 |

**什么算事实 / 模型自述如何排除**：只有经 Accept Gate、带证据引用（EventKind Catalog 定义）的事件才进账本；模型自述、未核对检索结果标 `unverified` / `reconciling`，不得写 `accepted`。缺字段返"未知/待核实"，不填空。

三候选对比：
- A. 自建 Event Store + SQL 投影（采用）：与事实层/验收门同源，可溯源。
- B. mem0 作主记忆（放弃）：检索层不承载证据链；重评：仅 P3 情节补充。
- C. Graphiti（放弃）：运维重叠；重评：明确图谱需求。

---

## 2. 知识库模块

**解决什么**：把 docs/ 真源（原始需求、contract、standards、ADR、gate 记录）变成可检索、可下钻的证据源，支撑"原始记录两次点击可达"。

| 能力 | 标准/规范 | 版本/出处 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 文档即真源 | ADR / MADR | Nygard 2011 | https://adr.github.io/madr/ | 成熟标准 | doc_refs = 相对 WORKSPACE_ROOT 路径 + 版本 | 无 |
| 原文检索 | BM25 / PG tsvector | PG textsearch | 同上 | 成熟标准 | 建 docs/ 索引表，project_id 隔离 | 语义检索成主路径 |
| 语义检索 | RAG | Lewis et al. 2020 | https://arxiv.org/abs/2005.11401 | 主流实践 | 先不向量化；走精确检索 | "找不到原文"成高频 |
| 向量库 | pgvector / 独立向量库 | 未核对 | https://github.com/pgvector/pgvector | 主流实践 | ADR-004：不新增；若上优先 PG 内扩展 | 规模/延迟实测不达标 |
| 下钻引用 | Event Sourcing + correlation/id | 项目 EventKind | — | 成熟标准 | 每条投影带 event_id/correlation，两次点击到原始记录 | 无 |

三候选对比：
- A. docs/ 真源 + PG 全文检索（采用）：零新增组件、与事实层同源。
- B. 独立向量库（放弃）：状态同步/备份/运维边界扩大；重评：实测不达标。
- C. 全量 RAG 向量化（放弃）：证据链不可追溯；不作主路径。

---

## 3. skills 治理模块

**解决什么**：落地"按项目自动配备隔离的 skills/MCP/工具"，防 version drift 与密钥泄露。

| 能力 | 标准/规范 | 版本/出处 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| Skill 包结构 | Agent Skills 规范 | 未核对 | https://agentskills.io/ | 厂商实践（未核对） | SKILL.md + 目录清单 | 规范稳定后对齐 |
| 工具能力协商 | MCP capabilities | 2026-07-28（已核对） | https://modelcontextprotocol.io/ | 主流实践（LF 托管） | 项目级 MCP 白名单 + 能力协商 | 跨框架需求 |
| 版本绑定 | 配置快照 | 12factor Build/release/run | https://12factor.net/ | 主流实践 | Config Binder 绑定 skill version + MCP allowlist + model version | 无 |
| 隔离 | PG RLS / 项目上下文 | PG 文档 | https://www.postgresql.org/docs/current/ddl-rowsecurity.html | 成熟标准 | 项目级 skills/mcp 不跨项目；凭据不落库、不进 skills | 多用户时重评 |

三候选对比：
- A. Agent Skills 规范 + 项目白名单（采用，P1）：有规范可依；重评：规范稳定后对齐。
- B. 自造 skill 格式（放弃）：无生态兼容。
- C. 直接挂 MCP（放弃）：缺方法论封装与版本绑定。

---

## 4. 与 DeerFlow 内核的耦合接口

| 模块 | 写入 | 读取 | 对接原语 | 自研业务契约 |
|---|---|---|---|---|
| 记忆 | events（经 Accept Gate） | SQL 投影 | Event Sourcing / CQRS | EventKind Catalog、证据分级、accepted 谓词 |
| 知识库 | docs 索引（只读） | 全文检索 + 下钻 | 文档即真源 | doc_refs 版本化、correlation 下钻 |
| skills | 运行快照（Project Config Binder） | 注入内核 | MCP capabilities / Agent Skills | 项目级白名单、版本绑定、脱敏规则 |

**复用 vs 自研边界**：checkpoint、subagent 编排、工具调用、模型接入、图渲染等复用 DeerFlow/LangGraph/MCP/LiteLLM；自研只有四件——产物版本绑定（新版本使旧批准失效）、作者≠评审与独立产出互不可见、项目级 skills/MCP/模型允许集注入、事件流→成长树/七问视窗的投影与验收门。

---

## 5. 与标准不符项（现状提示，不改文档）

| # | 标准 | 不符点 | 建议 |
|---|---|---|---|
| B1 | Event Sourcing / CQRS | 模型自述与事实的边界在文档写得多、在实现契约未落到 EventKind 字段级 | G4 冻结 EventKind 时写明 accepted 谓词与证据字段 |
| B2 | MCP / Agent Skills | skills 治理未纳入 P0，但原文"自动配备隔离的 skills/MCP"是明确诉求 | PM 在 G1 确认是否提前到 P0 |
| B3 | pgvector / 检索 | 向量检索触发条件散在 ADR-003/004，未统一成一张表 | 以本文 §1/§2 触发条件为准，G4 收口 |
| B4 | 版本绑定 | 模型/Prompt/工具/评测版本写入方案与发布单的要求已有，但 skills 版本未纳入 | 随 skills 治理 P1 一并纳入 |

---

## 6. 未核对来源清单

- Agent Skills 规范正文（agentskills.io 超时/未核对）
- pgvector / sqlite-vec 版本与性能
- RAG 论文 Lewis et al. 2020、mem0、Graphiti 一手材料
- bitemporal 学术出处精确版本号
- 上一轮已核对（可复用）：MCP 2026-07-28、A2A v1.0.1、OpenAPI、LangGraph 1.2.24 等

---

**一句话结论**：三模块全部以 Event Store 为唯一事实源、以只读投影对外，向量与图谱按需触发不预设；自研仅限 EventKind/证据分级/项目级注入/投影四件业务契约，其余复用标准件。
