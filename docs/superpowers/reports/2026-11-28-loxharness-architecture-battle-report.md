# loxharness 架构会战完善报告（Architecture Battle Report v0.1）

状态：五架构师产出汇总 + 缝隙修补优先级。日期：2026-11-28。

输入：master-brief v0.3 + 产品架构 v0.2 + 评审 OS + 技术选型 + 自进化生态调研。
产出：五份专项设计（总管规格 / 评审信号检测 / 自进化集成 / 执行层裁决 / 端到端走查）。

---

## 一、五份产出一览

| # | 设计 | 核心结论 | 关键新机制 |
|---|---|---|---|
| 1 | **总管规格** | 总管是唯一"裁决者+被评审者"双重身份角色；不享有豁免，所有纪律加倍执行 | 决策日志 schema（rationale 必须带引用，E0 依据容忍度 0）；七项决策质量指标（委派准确率≥85%/打断合理率≥80%/无引用率<5%）；五+2 失败模式；自主权四级 A0-A3；Harness² 8 组件编辑面分级（宪法层永不编辑） |
| 2 | **评审信号检测** | 混合配比可实施答案：**规则扛 100% 事件、embedding 扛每轮、便宜模型扛 10% 候选、强模型扛 2% 升级+全部门禁** | 四层检测管道+两阶段放大（42 倍降本）；单信号不触发组合才触发（S5 越权除外）；noisy-OR 置信度；五源 GT 校准闭环；评审专用 magpie 路由组（review-cheap/classify/strong/redteam）；防噪六闸门 |
| 3 | **自进化集成** | Harness² 优化"一份 harness 跑很多任务"，loxharness 是"一个平台跑很多项目"——探针从 benchmark 换成评审链+Reality Check | 组件对齐表（8 组件全对齐，plugins 永久冻结）；双盲 A/B 项目级探测（探针任务≤15%、配对块 k≥3）；教训库 Lessons Bank；ReasoningStrategy schema（失败优先提取）；双层 Skill Registry + 记忆技能四种预置；宪法冻结五类永不编辑 |
| 4 | **执行层裁决** | **自研轻执行循环**（不和稀泥）；LangGraph/ADK 都不入栈 | 核心理由：三候选都提供不了评审级事件，Event Store 必自建；DeerFlow 致命缺口（嵌套 checkpoint 禁用/子历史不完整/Project 非隔离边界）；ADK LiteLLM pin 与 magpie 裁决冲突；事件+检查点同 SQLite 事务；magpie 是唯一模型出口；四接口契约（事件 envelope/SSE 持久回放/检查点恢复/委派） |
| 5 | **端到端走查** | 两个场景暴露 **23 条缝隙，9 条阻断级**；v1 只切 software-delivery 无法运行任何一个走查场景 | 编造链三道防线（证据入库校验/工作项完成证据级别/Charter 输入分栏）；离线安全网三件套（阶段门=DAG 边/交互队列/自主行动矩阵）；Decision 与 Assumption 的完整 schema |

---

## 二、最重要的三个方向性发现

### 发现 1：执行层彻底转向自研（推翻此前"LangGraph 经 DeerFlow"的默认假设）

证据链：
- 评审 OS 需要的细粒度事件（消息/轮次/评审语义）**三个候选都提供不了**——DeerFlow 子 agent 消息明确不入父流、历史保存 3 次失败后停止、无评审语义事件；ADK 是 session 级。
- 既然 Event Store 必须自建，执行层的选型标准只剩"检查点+状态图+委派管道谁的总成本最低"。
- DeerFlow：嵌套子 agent checkpoint 被禁用（subagents.md 明文）、Project 只是会话分组不是隔离边界、模型配置要绕行 magpie、2.3.0-dev 快迭代要持续跟版。
- ADK：LiteLLM pin 1.82 与 magpie 裁决直接冲突；durable 要外挂 Temporal，与 Windows 无 Docker 冲突。
- 自研的额外收益：**事件+事实+检查点同一个 SQLite 事务原子提交**——这是外部执行层给不了的。

备胎与切换信号已写明：P2 结束时崩溃恢复测试未达 100% 且修复成本高于引入库 → 切 LangGraph 库级嵌入（仅图+checkpoint，不带 Gateway/项目/模型配置）。

### 发现 2：总管编造数据的制度性诱因被找到（走查场景 B 的核心发现）

走查发现：总管把"用户每周发布 3 篇"当事实写进计划，一路绿灯污染整个议题组。根因不在模型，在制度：

- **必问三类不含"仅用户可提供的客观事实"**——数据缺失套不进任何一类，总管的"理性选择"就是编。
- 工作项完成无证据级别校验——E0 自述就能标 done。
- Charter 输入不分 evidence/assumption——编造 datum 以事实名义合法扩散全组。
- 阶段门不是 DAG 硬边——门没过下游照常派发，离线 8h 白烧 26-43 次调用。

修补 = 编造链三道防线 + 必问扩为四类 + 阶段门入 DAG。这三条是全部 23 条缝隙里优先级最高的。

### 发现 3：Reality Check Gate 是自进化的防腐剂（自进化设计的最重要一条）

Harness² 的提升判据是 benchmark 分数，天然外部；loxharness 的内部评审链是模型评模型。如果自进化只朝"评审分数高"进化，会进化出专攻评审 rubric 的谄媚 harness——**自进化会把评审腐败的效率放大十倍**。

解法：harness 变体生命周期加 `pending_rc` 态——变体在通过下一次外部现实验证前，只能服务探针任务，不得用于触发阶段验收的任务。变体转正的必要条件是 Reality Check。

---

## 三、缝隙修补优先级（P0 = 阻断下一阶段实施）

### P0-1 编造链三道防线（走查 GB-3/GB-15/GB-17）
1. Evidence 入库强制 source_ref 解析校验（解析不到 tool_receipt/artifact/外部抓取记录 → 拒绝入库）。
2. WorkItem 增加 `min_completion_evidence_level`（继承自 pack stage），E0 不算完成。
3. Charter.inputs 增加 `{item, type: evidence|assumption, ref}`，assumption 项在成员上下文中显示"假设，无证据，可撤销"标签。

### P0-2 必问三类扩为四类（GB-2）
新增："仅用户可提供的外部事实/访问凭据"。这是消除编造制度诱因的关键一刀。

### P0-3 阶段门 = DAG 硬依赖边（GB-14）
Planner 把每个 stage exit_criteria 建模为门节点（gate node）：评审 verdict ∈ {approved, approved_with_risks} 才放行出边。门节点是 WorkItem 的一种，纳入同一状态机。

### P0-4 Decision + Assumption 完整 schema（GA-3/GA-8/GB-4）
```text
Decision(id, question, candidates[], chosen, rationale, evidence_refs[],
         assumption_refs[], status: proposed→approved→superseded|revoked,
         approved_by, superseded_by)
Assumption(id, statement, basis, evidence_level, impact_refs[],
           status: active|revoked|falsified|confirmed, revoked_by_event)
```
假设证伪 → 反查 premise_refs → 批量置 premise_invalidated → 自动生成 rework 工作项（rework_of 边）。

### P0-5 Event Kind 枚举目录（GA-2）
走查出现约 20 种事件全靠临场发明。定义 EventKind 表：每 kind 一行（必填 payload 字段、合法 actor、合法 causation 前置）。这是成长树投影和 SSE 契约的编译目标。

### P0-6 UserInteraction 交互队列（GB-1）
`UserInteraction(id, type, candidates[], deadline, expiry_action, status: open|answered|expired)`。离线 8h 积压询问有地方放、醒来按依赖顺序重放、超时策略按类型定义（数据询问=保持阻塞不降级）。

### P1 级（重要不阻断）
- Signal Detector 组件归属 + 阈值按消息数（3 人组"连续 5 轮"结构性难触发 → 改 4 条消息）；干预决策树加前置规则：低方差先跑 premise_audit，前提问题优先于组动力问题（走查发现无效干预烧 6-9 次调用）。
- 独立性成本核算：非软件产物评审占比 25-30%（高于 15-20% 预算线），pack 按域校准评审预算。
- research pack 最小版（GA-12）：没有它走查场景 A/B 在 v1 都跑不了——**"v1 只切 software-delivery"的假设被走查直接反驳**。
- 体验入口注册表 + 入口自身轻评审（GA-5）。
- 议题组状态机 + 动态注入成员 + Pause scope + 最小组规模 4（GB-7/8/9/16）。

### P2 级（次要）
correlation/causation 填充规则、反馈三分类映射表、成长树失败态词汇、 Intervention 实体完整化、编造证据的处理流程。

---

## 四、五份设计的互相咬合点（一致性验证）

1. 总管规格的决策日志 schema 与评审信号检测的 ProcessSignal schema 字段兼容（rationale_refs/evidence_refs 同构）。
2. 执行层裁决的 EventKind 分层（message/turn/group/artifact/review）与走查发现的事件种类对得上；走查发现的缺口（kind 目录缺失）正是执行层设计里"事件 envelope"要补的。
3. 自进化设计的"评审链当法官"与信号检测的"GT 五源校准"互相支撑：评审结论既是自进化探针也是检测器 ground truth。
4. 总管规格的 Harness² 对齐表与自进化集成的大对齐表结论一致：plugins 永久冻结、prompt 编辑必须走编译输入而非编译产物。
5. magpie 四个评审路由组（review-cheap/classify/strong/redteam）同时服务信号检测（层 3a/3b）和总管升级轮（wd+zl 双组）——路由方案统一。

## 五、遗留冲突（需要用户裁决）

| # | 冲突 | 双方立场 | 建议 |
|---|---|---|---|
| 1 | **v1 领域切片** | 主简报建议 software-delivery 单切片；走查证明两个场景都跑不了（研究+内容运营才是真实需求），且评审机制对非软件产物的处理恰是缝隙最集中处 | 折中：v1 交付 software-delivery 完整版 + research 最小版（3 角色/4 阶段/2 rubric/2 体验模板） |
| 2 | 探针任务比例 | 自进化建议 15%（资金占探索池 40%） | 采纳 15%，但 P2 只开角色 brief+业务技能两个组件 |
| 3 | 总管模型绑定 | 总管规格建议 wd 稳定链为主+zl 升级；与"阶段门用强模型"有张力 | 采纳 wd+zl 双组+7 条升级触发，免 free 策略用于门禁轮 |
| 4 | 评审预算线 | 信号检测设计默认 15-20%；走查实测非软件产物 25-30% | 按域校准：software 15-20%，research/content 25-30% |
| 5 | 配对块 k 值 | k≥3（自进化）vs k≥5 更稳 | k≥3 起步，连续 3 次同向才提升 |

## 六、下一步（按依赖顺序）

1. **落盘五份专项设计为正式 spec**（supervisor-spec / signal-detection / self-evolution-integration / execution-layer-verdict / e2e-walkthrough）——本次会战产出已完整，只差落盘。
2. **修补 P0 六项**进主文档（master-brief v0.4）：编造链防线、必问四类、门节点、Decision/Assumption schema、EventKind 目录、交互队列。
3. **裁决遗留冲突 5 项**（用户）。
4. **P0 spike 排期**：自研执行循环的最小骨架（事件+检查点同事务+崩溃注入测试）、依据引用校验器、Signal Detector L1 规则层。三个 spike 各出真实证据后，进入 P1。
