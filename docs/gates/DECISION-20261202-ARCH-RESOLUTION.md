# OW 裁决记录：C1/C2/C3、复用路径与主库（2026-12-02）

- 裁决人：OW（LOX2018）
- 记录时间：2026-12-02 12:48（北京时间）
- 状态：**decided**，替代 G0/G3 中对应待决项
- 依据：
  - issue #1 交付：`requirement.md` §8/§10、`design.md` §17、`review.md`、`delivery.md` §7B（运行工作区，2026-12-02 08:45）
  - `docs/gates/G3-recheck-20261130.md` R1–R5 与 §4 三候选对比
  - `docs/ADR/ADR-005-execution-kernel-deerflow.md`
  - OW 2026-12-01 关于腾讯 LoopForge 的评估授权（issue #1 评论）

## 1. 裁决内容

### C1 执行内核

- v1 执行内核采用 **DeerFlow 2.0.x（Python / LangGraph 底座），条件化 pin**；具体 tag 在 G4 冻结。
- G3→G4 之间执行一次**配置可行性 spike**，四项硬约束必须同时通过：
  1. 能否只用 PostgreSQL 持久化；
  2. Redis 是否非必装；
  3. RAGFlow 是否可禁用；
  4. 工具审批是否可开启。
- 任一硬约束失败，先转 **C：薄 LangGraph / 其他 harness**，不直接回 Go。
- 自研 Go 内核**不进入 v1 开发**，仅作为有实测触发条件的逃生舱：出现性能、单二进制、强隔离的实测硬需求，且给出与复用路线的工期/风险/成本实测对比，才允许启动。
- 明确否决「开发阶段并行试 Go、不可行再换语言」的做法；Go 不是试验分支。

### C2 模型网关

- **magpie 为唯一模型出口**；LiteLLM 不并行部署。
- 模型调用、配额与成本记账统一经 magpie 适配器；观测缺失按 `reconciling`/未知处理，不伪装成成功或失败。

### C3 自研边界

- 采用 **2 真 + 2 薄**：
  - 真自研：① 产物版本绑定、新版本使旧批准失效；④ 事件流→成长树/七问视窗的投影与验收门。
  - 薄策略：② 作者≠评审、独立产出互不可见的隔离策略；③ 项目级 skills/MCP/模型允许集注入与运行快照。
- 禁止重造 DeerFlow 已提供的 memory / skills / subagents / RAG 原语。

### LoopForge 复用路径

- 将腾讯 LoopForge 作为**架构与数据契约参照**，不作为直接照搬的实现。
- 路径选择：**C（混合）为主**；P1 先走 **B（不 fork，领域层运行在 LoopForge 之上）最小切片**；A（fork 源码）仅在出现引擎级硬需求时启用。
- 据此重开 ADR-004/005 的受影响条款；LoopForge 默认 MySQL 不改变本项目主库选择。

### 正式主库

- 正式主库锁定 **PostgreSQL 19**；LoopForge 默认 MySQL 仅作参照，不跟随。
- 权威事实只在 PostgreSQL；DeerFlow 持久化配置为 PG；RAGFlow 禁用；Redis 单用户不引入；checkpoint 仅作工作记忆。

## 2. 门禁动作

| 门禁 | 原状态 | 本裁决后动作 |
|---|---|---|
| G0 | `reset_pending` | 按本裁决重开 G0 R1，只补需求输入与影响范围，不重开已裁决架构 |
| G1 | 记录缺失 | 补录需求澄清 DECISION，引用本记录 |
| G2 | 记录缺失 | 以本轮前端页面规划与交互原型作为原型评审输入 |
| G3 | `decision_pending_ow` | 标记 `resolved_by: DECISION-20261202-ARCH-RESOLUTION`；G3→G4 门禁为 C1 四项 spike |
| G4 | 未开启 | 冻结 DeerFlow 2.0.x 具体 tag、PostgreSQL 19、React 版本 |

## 3. 受影响文档

- `docs/superpowers/DECISIONS.md`：新增 D-23–D-27，更新 D-06/D-07/D-08 口径。
- `docs/ADR/ADR-005-execution-kernel-deerflow.md`：修订内核版本、spike 门禁、Go 逃生舱、模型网关与自研边界。
- `docs/project-architecture.md`：更新决策方向与架构取舍表中的内核结论。
- `docs/standards/architecture-v1-20261130.md`：更新组件表、模型网关与 §7 自研边界。
- `docs/standards/arch-baseline.md`：补 2.0.x pin 与 spike 门禁说明。
- 上一轮运行工作区的 `requirement.md` / `design.md` / `review.md` / `delivery.md` 需按本裁决回写并入库；本轮先落权威裁决，文档回写由后续流程完成。

## 4. 未决与风险

- DeerFlow 2.0.x 具体 tag、LangGraph/LangChain 兼容版本待 G4 锁定。
- 四项 spike 尚未实测；在通过前不得宣称「纯 PG / 无 Redis / 无 RAGFlow / 工具审批可开」已成立。
- LoopForge 复用成本与三路径工期未量化，属待核实。
- PG 19 为本机/产品托管版本目标，迁移 runbook 尚未产出。

## 5. 证据等级

| 结论 | 等级 | 来源 |
|---|---|---|
| DeerFlow 2.0 为 ground-up rewrite、1.x 仅维护 | 已核实 | G3-recheck-20261130 §R1（Coordinator 一手实读） |
| DeerFlow 2.0 自带 memory/skills/subagents/RAG 原语 | 已核实 | 同上 |
| 四项 spike 硬约束 | 推论/待实测 | G3-recheck-20261130 §4、§6 |
| LoopForge 为 Go+MySQL、MIT、架构同源 | 已核实 | issue #1 评论；LoopForge GitHub API/README（2026-12-01） |
| 三路径成本量化 | 未核实 | 本轮无实测数据 |
