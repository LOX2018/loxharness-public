# loxharness 生态基线（Arch 域 v1.1）

- 日期：2026-11-30
- 版本：v1.1（修正 §0 Hermes 指代结论，依据 HERMES-VERIFICATION-20261130.md 在线核查）
- 定位：回答"loxharness 除了执行内核，还需要哪些能力模块、业内怎么解、我们最小怎么做、模块间怎么耦合"。
- 依据口径：只以业内成熟标准/规范/实证研究的名称、版本、官方出处为依据；项目现有文档与既有 ADR 只作"已完成决策/现状"继承，不作设计论据。
- 成熟度：成熟标准 / 主流实践 / 厂商实践 / 推论。
- 核对状态：Hermes 指代已由 Coordinator 用 10808 代理在线核实（见 HERMES-VERIFICATION-20261130.md）；其余官方链接多为规范地址、来自通用知识，未逐条点击核对，见 §7。

---

## 0. 关于 Hermes 指代（已在线核实）

**结论**：OW 所说"像 Hermes 进行参考规划"的 Hermes = **NousResearch/hermes-agent**（"The agent that grows with you"，MIT，本轮 GitHub API 实测 266,954 star，官方站 hermes-agent.nousresearch.com/docs）。它是真实、主流、可核对的开源自进化 Agent 框架，**推翻了本基线 v1.0 与后端基线里"Hermes 查不到一手材料"的判断**。核对详情见 docs/standards/HERMES-VERIFICATION-20261130.md。

Hermes 官方一等模块与本生态的对应关系：

| Hermes 官方模块 | 官方原词 | loxharness 生态位 |
|---|---|---|
| Skills System | Procedural memory, Skills Hub, 兼容 agentskills.io | skills 治理模块（§2.3） |
| Memory | Persistent memory, user profiles | 记忆模块（§2.1） |
| Context Files | Project context that shapes every conversation | 知识库模块（§2.2） |
| Tools & Toolsets + MCP | 40+ tools, toolset system, MCP Integration | MCP 工具总线（§1） |
| Messaging Gateway | 多渠道单网关进程 | 唯一对话框（loxharness 收敛为本地单一对话框） |
| Subagents | 隔离子代理、可选 provider/model/limits | 多级自循环 / 临时议题组 |
| Cron Scheduling | 自然语言定时任务 | 定时主动任务（loxharness 后置） |
| Closed learning loop + self-evolution | 技能自创建/自改进、FTS5 会话检索、Honcho 用户建模、DSPy+GEPA | 治理层 + 记忆 + 评测回归 |

**借鉴边界**：Hermes 是"通用个人助理 + 云上自进化 + 多渠道网关"，loxharness 是"本机单用户 + 工程管理内化为运行时 + 成长树可视可溯 + 反浅层评审门"。可复用其**模块形态**（skills/memory/context-files/tools/subagents 这一套生态分层），不可照搬其产品定位——云端、多渠道、自进化奖惩不在 loxharness v1 范围。Hermes 在本项目定位为**生态模块设计参考范式**，执行内核仍是 DeerFlow（ADR-005），不用 Hermes 替换内核。

---

## 1. 生态能力模块总表（v1）

| 层 | 模块 | 状态 | 核心职责（一句话） |
|---|---|---|---|
| 表达层 | 唯一对话框 / 进展视窗 / 成长树视图 / ADR / 原始记录入口 | P0 | 事实只读投影；原始记录两次点击可达 |
| 治理层（自研差异化） | Supervisor 总管 | P0 | 六选一主动动作 + 四类必问（偏好/凭据/不可逆/仅用户知） |
| 治理层 | Team/Role Registry | P0 | 常驻角色 + 临时议题组；委派/隔离/恢复 |
| 治理层 | Review StateMachine | P0 | 内部探讨→交叉评审→回归角色→PM→总管→汇报用户 |
| 治理层 | Project Config Binder | P0 | 项目级 model/skills/MCP 绑定成运行快照 |
| 治理层 | Growth-Tree Projection | P0 | 成长树节点 = 事件流纯函数 |
| 治理层 | EventKind Catalog + Accept Gate | P0 | 无证据不写 accepted；缺字段返未知 |
| 执行内核（复用） | DeerFlow（LangGraph 底座） | P0 | subagent / batch_task / checkpoint / receipts |
| 运行时配套 | **记忆模块** | P0（最小） | 事实写入 Event Store；检索投影；版本化不可变 |
| 运行时配套 | **知识库模块** | P0（最小） | 项目真源索引 + 检索；原始记录下钻；向量按需 |
| 运行时配套 | **skills 治理模块** | P1 | 项目级 skills 隔离/注入/版本化 |
| 工具与集成 | MCP 工具总线 | P0 | stdio/HTTP 工具；项目白名单；脱敏 |
| 事实层 | PostgreSQL + Outbox + Projections + Checkpoints | P0 | append-only events；事务同提交；project_sequence 游标 |
| 进程/接入 | 模型网关 LiteLLM | P0 | provider 抽象 + 环节→模型 + 成本记账（含 unknown） |
| 分发 | Tauri v2 | P2 | 发布期桌面壳 |

---

## 2. 能力模块 × 业内标准对照

### 2.1 记忆模块

**解决什么**：把"事实"从模型自述中剥离；支持长期项目跨重启、可版本化、可溯源。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 事件账本作事实源 | Event Sourcing | Fowler 2005–2010 | https://martinfowler.com/eaaDev/EventSourcing.html | 成熟标准 | ADR-003：自建 Event Store，事实写 events 表（不可变） | 需时间旅行审计时 |
| 时序有效性窗口 | Temporal Data / bitemporal | Snodgrass 等 | — | 成熟标准（学术） | assumption_falsified 带 seq 边界；返工解除失效 | 查询跨版本事实频繁时 |
| 读写投影分离 | CQRS | Fowler bliki 2011 | https://martinfowler.com/bliki/CQRS.html | 成熟标准 | 成长树/九问视窗 = 只读投影 | 读模型需独立扩展时 |
| 检索（结构化） | PostgreSQL 全文检索 / JSONB 索引 | PG 16/17 文档 | https://www.postgresql.org/docs/current/textsearch.html | 成熟标准（厂商实践） | 事实/引用先走 SQL 与 JSONB 过滤 | 语义检索成为高频需求时 |
| 会话检索 | FTS5 会话检索 + LLM 摘要（Hermes 实证） | Hermes README | https://github.com/NousResearch/hermes-agent | 主流实践（已在线核对） | 跨会话回忆走全文检索 + 摘要，不引新库 | 检索质量不达标时 |
| 向量相似度检索 | pgvector / sqlite-vec | pgvector 0.8.x | https://github.com/pgvector/pgvector | 主流实践 | 先不引；按 ADR-003/004 触发条件评估 | embedding 检索成为主路径 |
| 情节记忆（可选） | mem0 / Honcho 用户建模 | mem0、Honcho 项目 | https://github.com/mem0ai/mem0 | 厂商实践/推论 | P3 才考虑；事实源唯一，不写权威账本 | 明确情节回忆需求 |
| 图/知识图谱 | Graphiti（Zep） | Zep 开源 | https://github.com/getzep/graphiti | 厂商实践 | ADR-003 否决：在 PG 上设计检索，不引入图库 | 明确要知识图谱 / 图遍历成瓶颈 |

三候选对比（记忆）：
- A. 自建 Event Store + SQL 投影（采用）：与事实层/验收门同源，可溯源命中三核心。
- B. Graphiti + 图库（放弃）：运维成本 + 能力重叠；重评触发：明确图谱需求/图遍历成瓶颈。
- C. mem0/Honcho 作主记忆（放弃）：是检索/建模层，不承载证据链；重评触发：仅 P3 补充。

### 2.2 知识库模块

**解决什么**：把项目真源（原始需求、contract、standards、ADR、gate 记录）变成可检索、可下钻的证据源，支撑"原始记录两次点击可达"。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 文档即真源 + 相对路径引用 | docs-as-source / ADR | Nygard 2011 | https://adr.github.io/madr/ | 成熟标准 | doc_refs 统一相对 WORKSPACE_ROOT + 版本号 | 无 |
| 项目上下文注入 | Context Files（Hermes 实证） | Hermes README | https://github.com/NousResearch/hermes-agent | 主流实践（已在线核对） | 项目级真源注入每次会话，范围随项目隔离 | 无 |
| 原文检索 | 全文检索（BM25 / tsvector） | PG textsearch | https://www.postgresql.org/docs/current/textsearch.html | 成熟标准 | 建立 docs/ 索引表，按 project_id 隔离 | 语义检索成主路径 |
| 语义检索 | RAG（Lewis et al. 2020） | arXiv 2005.11401 | https://arxiv.org/abs/2005.11401 | 主流实践 | 先不向量化；走精确检索 | "找不到原文"成高频 |
| 向量库 | pgvector（PG 内） / 独立向量库 | pgvector | 同上 | 主流实践 | ADR-004：不新增；若上优先 PG 内扩展 | 规模/延迟实测不达标 |
| 原始记录下钻 | Event Sourcing + correlation id | Fowler / 项目 EventKind | 同上 | 成熟标准 | 每条投影带 event_id/correlation，两次点击可达 | 无 |

三候选对比（知识库）：
- A. docs/ 真源 + PG 全文检索（采用）：零新增组件、与事实层同源。
- B. 独立向量库（放弃）：状态同步/备份/运维边界扩大；重评触发：实测不达标。
- C. 纯 RAG 向量化全部文档（放弃）：证据链不可追溯；不作主路径。

### 2.3 skills 治理模块

**解决什么**：让"按项目自动配备隔离的 skills/MCP/工具"落地，同时防止 version drift 与密钥泄露。

| 能力 | 业内标准名 | 版本/出处 | 官方链接 | 成熟度 | 本项目最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| Skill 包结构 | Agent Skills 规范（Hermes 兼容） | agentskills.io | https://agentskills.io/ | 主流实践（Hermes 已采用） | 按 SKILL.md + 目录清单组织 | 规范稳定后对齐 |
| 技能自创建/自改进 | Procedural memory（Hermes 实证） | Hermes README | https://github.com/NousResearch/hermes-agent | 主流实践（已在线核对） | v1 不自动改技能；仅记录技能版本与来源 | 有回归评测后评估 |
| 工具能力协商 | MCP capabilities | MCP 2026-07-28 | https://modelcontextprotocol.io/ | 主流实践（LF 托管） | 项目级 MCP 白名单 + 能力协商 | 跨框架需求出现 |
| 版本绑定 | 配置快照 + 不可变版本 | 12-factor: Build/release/run | https://12factor.net/ | 主流实践 | Config Binder 绑定 skill version + MCP allowlist + model | 无 |
| 隔离边界 | 项目上下文 + RLS | PostgreSQL RLS | https://www.postgresql.org/docs/current/ddl-rowsecurity.html | 成熟标准 | 项目级 skills/mcp 不跨项目；凭据不落库 | 多用户时重评 |

三候选对比（skills）：
- A. Agent Skills 规范 + 项目白名单（采用，P1）：有规范可依、Hermes 生态已验证；重评触发：规范稳定后对齐。
- B. 自造 skill 格式（放弃）：无生态兼容。
- C. 直接挂 MCP（放弃）：缺方法论封装与版本绑定。

---

## 3. 模块耦合矩阵（谁依赖谁）

| ↓依赖 / 被依赖 → | EventStore(PG) | DeerFlow 内核 | 记忆 | 知识库 | skills | MCP | 治理层 | 前端视窗 |
|---|---|---|---|---|---|---|---|---|
| EventStore(PG) | — | checkpoint/receipt 落点 | 事实写入 | 原文/引用 | — | 工具结果 | 事件分类 | 投影源 |
| DeerFlow 内核 | 读写 | — | 读写事实 | 检索引用 | 注入 skill | 调工具 | 受委派 | — |
| 记忆模块 | 事实源 | 提供上下文 | — | 交叉检索 | — | — | 汇报依据 | 投影 |
| 知识库模块 | 引用源 | 检索工具 | 交叉检索 | — | — | — | 证据 | 下钻源 |
| skills 治理 | 版本记录 | 运行快照注入 | — | — | — | 白名单同源 | 配置绑定 | — |
| MCP 工具总线 | 结果落账 | 工具调用 | — | — | 白名单 | — | 权限 | — |
| 治理层 | 分类/门 | 委派 | 读 | 读 | 绑定 | 授权 | — | 汇报 |
| 前端视窗 | 只读投影 | — | 只读 | 只读 | — | — | 只读 | — |

依赖方向原则：**事实层是唯一权威源**；所有"状态/进度/成长树"都是只读投影；执行内核不写业务事实，只经治理层写事件；模块之间不得绕过 Event Store 私传状态。

---

## 4. 标准来源 → 生态落点映射

| 标准 | 落到哪个模块 | 用途 |
|---|---|---|
| Hermes 生态模块形态 | skills/memory/context-files/tools/subagents | 生态分层参考范式（非内核） |
| W3C Trace Context / OpenTelemetry | 全链路（运维域细化） | 一次用户请求跨 subagent/工具/模型的因果链可追踪 |
| MCP（2026-07-28） | MCP 工具总线 / skills | 工具发现/能力协商；项目白名单 |
| Agent Skills 规范 | skills 治理 | skill 包结构与清单 |
| LangGraph checkpoint | DeerFlow 内核 / EventStore | thread_id + checkpoint_id 续跑 |
| Event Sourcing / CQRS | EventStore / 记忆 / 前端视窗 | 事实源 + 只读投影 |
| 3-2-1 / RPO/RTO（运维域） | 事实层备份 | 恢复与演练 |
| C4 / MADR / arc42 | 前端视图 / 文档 | 框架图 + ADR 呈现 |
| LLM-as-judge / rubric（Agent 域） | 评审回流 | 交叉评审判定 |
| WCAG 2.2 AA | 前端视窗 | 可访问性验收 |

---

## 5. v1 范围三分

| 分档 | 模块 |
|---|---|
| P0 必须有 | 执行内核 DeerFlow；治理层全部（Supervisor/Registry/Review SM/Config Binder/Growth-Tree/EventKind+Gate）；记忆最小集（Event Store + SQL 检索投影）；知识库最小集（docs 索引 + 全文检索 + 下钻）；MCP 白名单；PG+Outbox；LiteLLM；前端四视图 |
| P1 | skills 治理（规范对齐）；完整成长树；临时组并行探讨 |
| P2/后置 | 向量检索（pgvector）；mem0/Honcho 情节记忆；Tauri 桌面壳；图遍历/Graphiti；Hermes 式 cron 定时任务与自进化（仅在触发条件满足） |

---

## 6. 对当前架构决策的影响（不改现有文档）

| # | 标准 / 既有决策 | 影响 | 证据 | 建议 |
|---|---|---|---|---|
| E1 | 复用判据（CHAOSS/SPDX） | 内核选 DeerFlow，自研只用治理层；新模块凡有现成标准实现先复用 | ADR-005 | 保持 |
| E2 | Event Sourcing / CQRS | 记忆、知识库、视窗都必须是只读投影，不得写权威状态 | ADR-004 / 架构 §8.1 | 保持 |
| E3 | MCP / Agent Skills | skills 治理与 MCP 白名单同源，避免两套权限 | ADR-005 治理第③条 | P1 对齐规范 |
| E4 | ADR-004 PG 为主 | 所有新模块（记忆/知识库/skills 版本）状态落 PG，不引新库 | ADR-004 | 保持 |
| E5 | 记忆层策略 | 原始需求没"知识图谱"，只要求长期需求/唯一对话；ADR-003 不接 Graphiti 符合不过度设计 | 原始需求 / ADR-003 | 统一文档口径 |
| E6 | Hermes 生态验证 | skills/memory/context-files 是成熟框架标配，非过度设计；但其云上自进化/多渠道不在 v1 | HERMES-VERIFICATION | 借鉴模块形态，不照搬定位 |

---

## 7. 未核对来源清单

- Hermes 指代与各模块：**已由 Coordinator 在线核实**（见 HERMES-VERIFICATION-20261130.md），本节不再列为未核对。
- Agent Skills 规范 agentskills.io 正文（Hermes 确认兼容，规范正文未逐页精读）
- MCP 规范 2026-07-28 官方页正文
- pgvector / sqlite-vec 官方版本与性能阈值
- RAG 论文 Lewis et al. 2020（arXiv 2005.11401）
- mem0 / Honcho 项目细节
- Fowler Event Sourcing / CQRS、Nygard ADR、MADR、12-factor、Postgres textsearch/RLS 官方页正文

---

**一句话结论**：内核之外，v1 必须配齐治理层 + 记忆最小集 + 知识库最小集 + MCP 白名单 + PG Outbox + LiteLLM；skills 治理与向量检索走 P1/P2；所有模块以"事实层唯一权威 + 只读投影"耦合。Hermes 已确认为 NousResearch/hermes-agent，其 skills/memory/context-files/tools/subagents 生态分层验证了本方案方向，作为参考范式的借鉴，不作为内核替换。
