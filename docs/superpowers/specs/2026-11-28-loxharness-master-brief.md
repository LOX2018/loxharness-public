# loxharness 项目总说明（Master Brief v0.3）

状态：总结性主文档，供架构会战评审。日期：2026-11-28。

本文汇总今晚全部讨论与裁决，是当前唯一的全景入口。细节见同目录三份 spec 与 research 两份调研。

---

## 一、这个项目是什么

**一句话**：loxharness 是一个长周期、多面化、多方向复杂任务的通用 Agent harness——用户只提目标，总管 BOT 自动组建团队、配置资源、完成交付并接受评审。

- **品类**：harness，不是项目 OS。项目是运行单元，不是产品定义。
- **核心矛盾三角**：低认知门槛 × 高任务复杂度 × 可理解的验收。三者缺一不可：缺三则黑箱，缺二则玩具，缺一则专业工具。
- **要解决的行为问题**：一个需要用户喂对标源、喂理念、喂方向才能工作的 harness 就是坏 harness（2026-11-28 晚对话实证）。
- **任务边界**：简单轻任务不是主场景（可做，走轻任务模式）；产品目的是"长而难"。
- **不是**：项目管理软件、Agent 框架、工作流引擎、垂直行业软件、聊天机器人。

---

## 二、三大核心需求与对应机制

| 需求 | 机制 |
|---|---|
| **1. AI 主动，人降级为消费者** | 主动性契约：每轮六选一（调查/比较/委派/修订/总结/询问）+ 一句依据；仅三类必问（预算突破/外部不可逆/偏好无法推断）；询问必附 2-3 候选；可撤销假设（用户一句话撤销，树上可见）；探索预算 10-15% |
| **2. 多级内部自循环，反浅层规划** | 议题组五阶段（Charter→独立产出→交叉评审→收敛→上报）；禁止串行附和；必交被否决方案+理由；反浅层证据门槛（六种伪造形态各配必需证据）；证据分级 |
| **3. 可视化可溯源** | 事件溯源 + 成长树只读投影（种子=目标/根系=约束/树干=架构/分枝=任务/嫩芽=探索/叶片=已验收/果实=发布）；节点 9 问；证据链需求→决策→任务→尝试→运行→产物→评审→验收；无依据百分比禁止 |

---

## 三、评审 OS（全项目最大难点与最大特色）

**为什么核心**：判断 BOT 交流与小组产物是否合适、状态是否恶性蔓延。固定轮次和纯预算都是机械化的评定，不能作为内部核心程序的判据。

- **五层评审对象**：L1 消息 / L2 轮次 / L3 小组 / L4 产物 / L5 流程。L1-L3 是大多数产品不做的部分，也是恶性蔓延最早出现的地方。
- **十个评审维度**：正确性/相关性/新颖性/独立性/收敛性/风险/专业性/用户适配/成本/流程合规。domain pack 可加权。
- **事件驱动触发**：新产物版本、状态转换、停滞、循环、冲突未决、预算异常、外部证据冲突、随机抽检、用户负反馈、Red Team 挑战、模型表现异常。不做"每 N 轮强制评审"。
- **评审角色与独立性**：同行/跨域/Red Team/流程审计/领域专家代理/总管/用户。作者≠评审；同模型不同会话只算职责隔离；评审必须引用 artifact version/message id/evidence id；新版本使旧批准失效。
- **Red Team（内置挑刺）**：只挑战不批准；视角至少两个（目标用户/领域专家/竞品/怀疑者/运营者/监管者）；必须证据+严重度+修复建议；阻断级必须解决或显式接受风险；跟踪挑战命中率校准（太低=噪音，太高=评审太松）。
- **恶性蔓延检测与干预**：谄媚（高同意+零新证据）→注入 Red Team；群体思维（提案方差低）→拆组/换模型；漂移（目标相似度降）→暂停重对齐；循环（embedding 重复）→总结重置；越权→阻断降权；证据衰减→补证据降级；预算异常→暂停重规划；复杂度爆炸→拆范围冻结。每次干预记录 ProcessSignal+Intervention+结果。
- **评审状态机**：pending→in_review→approved / approved_with_risks / changes_requested / need_more_evidence / escalated / paused / killed。
- **证据分级**：E0 模型自述（不算）/ E1 工具收据 / E2 可复现命令 / E3 可读产物+哈希+独立评审 / E4 外部一手来源 / E5 内部文档（≤0.8 随时间衰减）。内部 vs 外部冲突必须调查记录，不能默认信内部。
- **外部现实优先**：内部文档最多 80% 可信；关键决策必须有外部证据；阶段验收前过 Reality Check Gate（至少一个外部验证）；无法外部验证标 unverified；探索预算 10-15% 专用于对外调查。
- **验收即体验**：不给文本给体验——可运行应用/可点击原型/证据卡+Q&A/样例成品/真实 dashboard；无体验入口不 accepted；总管汇报=3 行摘要+体验链接+3 个定向问题；用户反馈 2 分钟内完成；反馈自动转 Issue/ChangeRequest/Accept。

---

## 四、老师/家长模型

- **模型=学生**：有强有弱，各有所长。
- **Harness=老师+家长**。老师负责教：角色 brief、好坏样例、rubric、技能 SOP、脚手架、复盘。家长负责判断与奖惩：成绩单（任务数/质量/通过率/返工率/成本/证据合规/用户反馈）、奖励（更多预算/更大自主权/更好模型/晋升/保留记忆技能）、惩罚（降预算/限工具/降模型/重训/退役）。
- **模型画像 ModelProfile**：strengths/weaknesses/context/cost/各能力分/latency/reliability。
- **角色分配 = 能力矩阵 × 模型画像 × 历史成绩**。
- 奖惩必须证据化、记录为 Decision、可追溯可回滚、渐进调整；同一模型在不同角色可有不同成绩。

---

## 五、系统架构

七层组件图（L0 接入层 → L1 项目层 → L2 编排层 → L3 执行层 → L4 事实层 → L5 评估层 → L6 体验层）。

核心组件：Supervisor（总管循环）、Mode Router（轻/项目模式路由）、Role Compiler（能力矩阵×模型画像×历史成绩→角色配备）、Planner（目标→工作项 DAG，禁环）、Scheduler（队列/并发/依赖/暂停）、Discussion Engine（议题组五阶段）、Review Engine（评审链）、Agent Runtime（单角色执行）、Model Router（→magpie）、Tool/MCP Hub（允许集在执行边界强制）、Skill Registry（双层：业务技能+记忆技能 meta-memory）、Memory Store（四作用域：全局/项目/角色/任务）、Capital Ledger（后话）、Event Store（事实+事件同事务）、Artifact Store（不可变版本+哈希）、Experience Gate（体验入口注册/反馈转 issue）、Growth Tree（只读投影）。

数据流：目标 → Mode Router → Role Compiler → Planner → Scheduler → Agent Runtime（magpie 模型/MCP 工具/记忆/外部探索）→ Review OS（全程信号+门禁+Red Team）→ 通过 → Artifact → Experience Gate → Event Store → 成长树/Langfuse/LLM Space。

---

## 六、技术选型（已裁决 2026-11-28）

| 领域 | 选型 | 状态 |
|---|---|---|
| **模型路由** | **magpie 内嵌**（12 种 routing 策略、weight 配比、classifier+effort=auto 难度分流、stays 粘性、provider fallback、accounts 订阅额度）。已有组：zl 主力链/wd 稳定链/glm5/k3/dsv4.1/qwen3.8/ss 难易分流/sj 视觉链 | 用户裁决+已实测核实；LiteLLM 删除 |
| **执行层** | LangGraph（经 DeerFlow）或 Google ADK 2.0（graph runtime + Task API，更贴议题组） | 待 spike 裁决 |
| **工具协议** | MCP Python SDK（MIT） | 已核实 |
| **技能格式** | agentskills.io 兼容；双层技能（业务+记忆技能） | Hermes 已兼容 |
| **记忆** | 正式检索/事实存储随主库使用 PostgreSQL；不因换库自动引入 Graphiti/mem0，需后续独立评估 | 见 ADR-003/ADR-004 与 DECISIONS v0.3 |
| **可观测** | Langfuse 自托管（MIT） | 已核实 |
| **调试** | LLM Space 导入（MIT） | 已核实 |
| **UI** | React+TS+Vite + React Flow（MIT） | 已核实 |
| **后端** | Python 3.12+ FastAPI；PostgreSQL 为 v1 正式主库，产品托管本机数据库生命周期 | 已按 ADR-004 确立方向，尚未迁移实施 |
| **沙箱** | 本机 L0 逻辑隔离起步（UI 明示级别）；远端 E2B 可选 | Windows 无 Docker 已核实 |
| **上游** | DeerFlow/Hermes/Rakazo 只做机制来源+适配目标，不做底座（MIT/Apache-2.0 已核） | 已裁决 |
| **经济模型** | 后话；预算上限作为可配置策略字段；评审有效性不得用成本判定 | 用户裁决 |

**谷歌系自进化项目集成**（详见 research/self-evolving-landscape-20261128.md）：

| 项目 | 归属 | 借什么 | 级别 |
|---|---|---|---|
| Harness² | google-research，Apache 2.0 | Propose–Probe–Compose 双递归 + 8 可编辑组件分类；本机跑不了（Linux+Docker），借思路不接代码 | P0 |
| ReasoningBank | google-research | 成功+失败轨迹都存推理策略；memory-aware test-time scaling | P0 |
| MemSkill | 非 Google 官方（NeurIPS'26） | meta-memory：技能分业务+记忆两层；技能从困难样本进化 | P1 |
| OpenEvolve | 非 Google 官方 | 仅可评分实验的进化引擎；评分函数不能外包 | P2 |

**大厂框架**：OpenAI Agents SDK / Google ADK 2.0 / Claude Agent SDK / CrewAI 均已核 README，无一家做项目治理层（微软 Agent Framework 404 未核实，不纳入）。

---

## 七、项目隔离

- **五维隔离**：身份（实体带 project_id、Agent/Run ID 服务端生成）/ 数据（每表强制过滤+项目内 sequence）/ 工作区（独立目录+路径穿越拒绝）/ 执行（允许集+UI 明示级别）/ 资源（模型允许集/并发/预算/速率）。
- **配置继承**：系统→项目→角色→任务，四层交集，默认拒绝。
- **隔离级别**：L0 逻辑隔离 → L1 进程 → L2 容器 → L3 VM/云沙箱。没验证过的级别不开放对应工具。
- **跨项目共享**：默认禁止，只能显式提升（候选→测试→评审→发布→版本化，带来源与证据）。

---

## 八、差异化定位（用户已认可）

Harness² 已占"harness 自进化"品类。loxharness 立于其上，差异化 = **多角色治理 + 评审 OS + 项目隔离 + 体验式验收**。大厂框架无一家做治理层。

---

## 九、路线与阶段

| 阶段 | 目标 | 出口判据 |
|---|---|---|
| P0 定义与 spike | 执行层裁决（LangGraph vs ADK）、评审信号 spike、隔离 spike | 每个 spike 有真实证据 |
| P1 可视工作空间 | 单项目/单对话/成长树/事件日志/逻辑隔离 | 重启不丢；树节点 9 问可答；演示不改真实状态 |
| P2 真实执行闭环 | 角色配备/议题组/评审链/产物/体验门 | 代表任务端到端；故意缺陷样例必须被退回；超时转 reconciling |
| P3 评估与自进化 | 固定样本/实验/提升回滚 | 同配置可复现；未知成本标 unknown；回滚成功 |

v1 领域切片建议 software-delivery（质量标准最硬，最能验证评审机制），未最终裁决。

---

## 十、已裁决事项（决策记录）

1. 品类 = harness（不是项目 OS）；项目是运行单元。
2. 评审是核心环节——能集成就集成（Harness²/ReasoningBank/MemSkill），不是"必须自研"。
3. 模型路由 = magpie 内嵌，不自建网关。
4. 上游（DeerFlow/Hermes/Rakazo）不做底座。
5. MVP 不通过现有 harness（alma）跑——loxharness 就是要替代它的东西。
6. 经济模型后话；预算上限是可配置策略；评审有效性不得用成本判定。
7. 差异化定位认可（立于 Harness² 之上做治理层）。
8. 验收=体验，不给文本。

---

## 十一、开放问题

1. Review OS 信号检测的实现方式（规则 / embedding / 便宜模型 / 强模型交叉评审的混合配比）——本次架构会战重点。
2. 执行层：LangGraph vs Google ADK 2.0。
3. v1 领域切片：software-delivery vs 竞品调研。
4. 记忆扩展：PostgreSQL 之上的语义检索、图谱或 mem0 是否引入，以及接入时机。
5. 沙箱策略：L0 到什么程度，何时上 E2B。
6. 总管自身的能力规格（它自己怎么配备）——本简报尚未覆盖。
