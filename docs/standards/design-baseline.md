# loxharness 设计标准基线（Design Baseline）

| 项 | 值 |
|---|---|
| 项目 | loxharness |
| 文档 | `docs/standards/design-baseline.md` |
| 版本 | v0.1-draft |
| 日期 | 2026-11-29 |
| 作者 | Design_Agent |
| 状态 | 研究基线草案，非冻结真源；供 G2/G3/G4 各角色引用 |
| 依据范围 | 仅业内成熟标准与 HCI 研究；不以本项目现有文档为论据（仅第 8 节"与标准不符项"做现状对照） |

## 0. 核验状态说明（务必先读）

- 本次撰写环境**外网不可用**：对 `www.nngroup.com` 与 `www.cs.umd.edu` 两个独立域名的访问均连接超时（OS error 10060）。
- 因此本文件**所有条目的文献信息均来自模型训练知识库，统一标注"未在线核对"**。链接为知识库中记载的权威出处地址，需在可联网环境逐条复核后方可升级为"已核对"。
- 证据强度分四级：**实证研究**（同行评议实验/综述）＞**标准规范**（ISO/W3C/PMI 等正式标准）＞**行业实践**（NN/g 指南、经典著作、广泛采用的方法论）＞**推论**（由上述依据推导出的本项目约束）。
- 任何"对本项目的具体约束"列均为 Design 基于出处的**推论**，不是标准原文；标准原文只出现在"出处"列。

---

## 1. 可用性原则的可执行版本

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| 系统状态可见性 | Nielsen《10 Usability Heuristics for User Interface Design》第 1 条 Visibility of System Status："系统应始终在合理时间内通过适当反馈让用户知道正在发生什么" | 1994 首发，NN/g 2024 修订版 | https://www.nngroup.com/articles/ten-usability-heuristics/ （未在线核对） | 行业实践（源自 Nielsen & Molich 1990 启发式评估实证） | 每个任务/议题的**当前所处环节必须在默认视图直接可见**，不允许只存在于对话文本或需点开多层才可见；状态更新必须有时间戳，避免"合理时间"不可判定 | G2 原型走查时逐屏核对"用户能否不操作就回答现在进行到哪一步" |
| 界面语言贴近用户 | 同上第 2 条 Match Between System and the Real World："使用用户熟悉的语言，遵循真实世界惯例" | 同上 | 同上 | 行业实践 | 主叙事层禁用 E0–E5 / L0–L3 / reconciling / model.degraded 等工程词汇；这类词汇只允许出现在可展开的"技术详情"层，且须配一句白话解释 | 文案评审时；新增内部状态词进入前端时 |
| 识别优于回忆 | 同上第 6 条 Recognition Rather Than Recall | 同上 | 同上 | 行业实践 | 关键对象（任务、角色、产物、决策）在视窗中应可被**指认**而非靠用户记住名称去搜索；提供可视索引 | G2 |
| 一致性 | 同上第 4 条 Consistency and Standards | 同上 | 同上 | 行业实践 | 七问/九问字段名、状态图形、颜色语义在所有视窗中一致；同一状态不得在不同视图用不同图形 | 设计令牌变更时 |
| 信息可视化任务分类学 | Shneiderman《The Eyes Have It: A Task by Data Type Taxonomy for Information Visualizations》，提出视觉信息检索口诀 **"Overview first, zoom and filter, then details-on-demand"** | 1996，Proc. IEEE Visual Languages, pp.336–343 | https://www.cs.umd.edu/~ben/papers/Shneiderman1996eyes.pdf （未在线核对） | 实证研究（被引数千次的任务分类学） | **"视窗"应采用该范式作为标准骨架**：默认层=全局概览（overview）；第二层=筛选与聚焦（zoom & filter，按角色/状态/时间）；第三层=按需详情（details-on-demand，七问详情与原始记录）。概览层不得省略 | G2 信息架构评审；若用户测试显示概览层被绕过则重评 |
| 以人为中心的设计总纲 | ISO 9241-210 Ergonomics of human-system interaction — Human-centred design for interactive systems | ISO 9241-210:2019 | https://www.iso.org/standard/77520.html （未在线核对） | 标准规范 | 设计决策须基于"用户、任务、环境"三要素的显式理解并留痕；本文件即该要求的产物之一 | 每次门禁 |
| 可用性定义 | ISO 9241-11：有效性、效率、满意度三维度 | ISO 9241-11:2018 | https://www.iso.org/standard/63500.html （未在线核对） | 标准规范 | 验收不能只看"功能存在"，须可测：用户能否在 N 秒内说出项目当前状态（效率）、说对（有效性） | G5 制定可用性验收指标时 |

**结论**：Shneiderman 的 overview-first → zoom & filter → details-on-demand 是"视窗"该采用的标准范式，证据等级高且与"一眼明白 + 原始记录下钻"的双层诉求天然对应。

---

## 2. 渐进披露与"一眼看懂"

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| 渐进披露原始结论 | Nielsen《Progressive Disclosure》：将高级/少用特性推迟到次级界面；**首屏只放绝大多数用户每次都要用的功能**，其余按需展开 | 2006，NN/g | https://www.nngroup.com/articles/progressive-disclosure/ （未在线核对） | 行业实践（概念可追溯至 Carroll 的极简主义教学研究，1980s） | 分层判据明确：**每次都要看的（当前环节、进度、谁在干、结论）常驻；偶尔才看的（原始记录、技术配置、内部讨论过程）下钻**。不得把"每次都要看"的信息放进抽屉 | G2；用户测试发现常驻层信息过剩或不足时 |
| 工作记忆容量 | Miller《The Magical Number Seven, Plus or Minus Two》；后续研究将工作记忆组块修正为约 4±1（Cowan 2001，Behavioral and Brain Sciences 24(1)） | 1956 / 2001 | https://doi.org/10.1037/h0043158 （未在线核对）；Cowan DOI 未核对 | 实证研究 | 默认概览层同时呈现的独立信息块控制在 **4–7 个**；七问若全部平铺会逼近上限，应归纳为 3–5 个视觉组块（谁/到哪步/结果/风险与下一步） | 概览卡设计定稿时 |
| 认知负荷 | Sweller《Cognitive load during problem solving: Effects on learning》，Cognitive Science 12(2):257–285；外在负荷应由界面设计削减 | 1988 | https://doi.org/10.1207/s15516709cog1202_4 （未在线核对） | 实证研究 | 不让用户跨多个会话/视图自行拼接进度（属外在负荷）；由界面完成聚合，用户只读结论 | G2 |
| 一瞥可读性 | Matthews《Designing and evaluating glanceable peripheral displays》，Proc. DIS 2006：周边/一瞥式显示须在极短注视内传达状态 | 2006 | ACM DL，DOI 未核对 | 实证研究 | "一眼看懂"对应 **glanceability**：概览信息须在不点击、不滚动、不读长文的条件下成立；建议验收口径为"5 秒注视内说对当前阶段与是否有阻塞" | G5 可用性测试 |
| 仪表板单屏原则 | Stephen Few《Information Dashboard Design》："dashboard 是为达成目标所需最重要信息的可视呈现，整合于单屏以便 at a glance 监控" | 2006（第 1 版，O'Reilly）/2013（第 2 版） | 出版物，无单一权威链接 | 行业实践 | 项目级概览须**单屏容纳**，超出即说明聚合层级错误，而不是加滚动 | G2 |
| 响应时间与等待感知 | Nielsen《Response Times: The 3 Important Limits》：0.1s 即时、1s 思维流不中断、10s 注意力上限（源自 Usability Engineering 1993） | 1993 / NN/g 修订 | https://www.nngroup.com/articles/response-times-3-important-limits/ （未在线核对） | 行业实践（基于人因实验） | 视窗数据加载超过 1s 须给骨架/占位；超过 10s 须给进度指示与可中断路径 | G5 性能验收 |

---

## 3. 状态汇报的信息集标准

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| 项目状态报告要素 | PMI《PMBOK Guide》工作绩效报告（work performance reports）：状态、进展、预测 | 第 6 版 2017 / 第 7 版 2021 | https://www.pmi.org/pmbok-guide-standards （未在线核对） | 标准规范 | 状态汇报至少含"现状 + 已完成 + 未来预测"三段时间轴；只报"干了什么"属不完整 | G2 字段评审 |
| 定期状态报告模板 | PRINCE2《Managing Successful Projects with PRINCE2》Highlight Report：本期进展、下期计划、问题与风险、偏差 | 2017 版，AXELOS | 出版物（AXELOS 官网，未核对） | 标准规范 | **"下一步计划"与"风险/问题"是状态报告的必备要素**，不是可选项 | G2 |
| 汇报结构 | Minto《The Pyramid Principle》SCQA（情境-冲突-疑问-答案）：结论先行，支撑在后 | 1987 / 2009 修订 | 出版物 | 行业实践 | 每条汇报**第一句必须是结论**（当前阶段+是否正常），细节随后；与 Shneiderman 概览优先同向 | 文案评审 |
| 信息完备性检查 | 5W1H（Who/What/When/Where/Why/How）新闻写作范式 | 经典范式，无单一年份 | — | 行业实践 | 用于校验字段覆盖：原文七问已含 Who（派给谁/谁在做）、What（干了什么/产物/结论）、How（怎么干）；**缺 When（何时开始/预计何时完成）与前瞻（下一步/风险）** | G2 |
| 信息辐射源 | Cockburn《Agile Software Development》Information Radiator：大型可视展示，路人经过即可理解 | 2001，Addison-Wesley | 出版物 | 行业实践 | 视窗应达到"不经教学即可读懂"的辐射源标准 | G5 新用户测试 |

**字段校验结论**："干了什么/怎么干/派给谁/谁在做/进度/产物/结论"这套字段覆盖了过去与现在，**按 PMBOK 与 PRINCE2 的标准均缺两块必备内容：①下一步计划（含时间预期）；②风险与阻塞**。此外缺时间维度（何时开始/预计完成）。建议概览层字段集为：**结论一句话（阶段+健康度）、做了什么、谁在做、进度阶段、产物入口、下一步、风险/阻塞、更新时间**；怎么干、原始证据下钻。

---

## 4. 隐喻界面（树/地图）的证据与替代方案

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| 层次图的适用条件 | Novick & Hurley《To matrix, network, or hierarchy: That is the question》，Cognitive Psychology 42(2)：层次图仅在数据结构确为层次关系时理解最优，错配图式导致系统性误读 | 2001 | https://doi.org/10.1006/cogp.2000.0746 （未在线核对） | 实证研究 | **树隐喻成立的前提：目标→模块→成果确为真实层次**。跨模块依赖、评审回流等非层次关系**不得**画成树边，须用独立叠加层（连线/标注）表达，否则制造误读 | 树视图数据模型定稿时（G4） |
| 树可视化的有效性 | Stasko, Catrambone, Guzdial, McDonald《An evaluation of space-filling information visualizations for depicting hierarchical structures》，IJHCS 53(5)：空间填充树图在层次任务上可优于传统文件浏览，但存在学习成本 | 2000 | https://doi.org/10.1006/ijhc.2000.0420 （未在线核对） | 实证研究 | 树视图对**新手**不是零成本；默认视图不能假设用户会读树，树应服务于"追溯结构"而非承担全部概览职责 | 可用性测试含新手任务时 |
| 隐喻的误读风险 | Gentner & Nielsen《The Anti-Mac Interface》，CACM 39(8)：僵化套用现实隐喻会限制表达并误导用户预期 | 1996 | https://doi.org/10.1145/232950.232982 （未在线核对） | 实证研究/权威评论 | "种子→发芽→枝干→树叶→果实"是**叙事装饰层**，不得反过来约束数据模型（如为了隐喻把并行任务强行排成单主干）；隐喻与真实结构冲突时以真实结构为准 | 树语义评审 |
| 图形可访问性 | WCAG 2.2：SC 1.4.1 Use of Color（不得仅用颜色传义）、SC 2.5.8 Target Size Minimum（AA，24×24 CSS px）；WAI-ARIA APG Tree View 模式（键盘上下/左右、展开折叠语义） | WCAG 2.2（2023）/ APG 现行版 | https://www.w3.org/TR/WCAG22/ ；https://www.w3.org/WAI/ARIA/apg/patterns/treeview/ （均未在线核对） | 标准规范 | 树/阶段图的每节点须有**文字状态**（不只颜色）；支持键盘遍历；动画遵循 prefers-reduced-motion；节点热区 ≥24px | G2/G5 可访问性验收 |
| 替代范式：时间线/里程碑带 | 甘特图（Gantt，1910s）与里程碑计划为项目管理通用可视化；阶段门（Stage-Gate，Cooper《Stage-gate systems》，Business Horizons 1990）以"阶段+准入门"表达进展 | 1910s / 1990 | 经典文献 | 行业实践 | 时间线/阶段带天然回答"到哪一步、下一步是什么"，认知成本低于树；**作为主概览的候选范式** | 与树做 A/B 走查后定 |

---

## 5. 决策记录（ADR）呈现

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| ADR 原始格式 | Nygard《Documenting Architecture Decisions》：Title / Status / Context / Decision / Consequences 五段式；面向"未来的维护者与后来者" | 2011 | https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions.html （未在线核对） | 行业实践 | ADR 数据模型至少含：标题、状态（提议/已接受/已弃用/已取代）、背景、决定、后果；**被取代的决策必须保留并指向新决策**（决策链） | G4 契约 |
| ADR 工程化模板 | MADR（Markdown Any Decision Records）与 adr.github.io 社区规范 | MADR 4.x | https://adr.github.io/madr/ （未在线核对） | 行业实践 | 每条 ADR 有稳定编号与文件名；视图按编号索引可检索 | G4 |
| 非技术读者 30 秒读懂 | 由 Nielsen 第 2 条（贴近用户语言）+ Minto SCQA（结论先行）推导 | — | 见第 1、3 节 | 推论 | ADR 卡片固定四行：**决定了什么（一句白话）／为什么（一句）／影响什么（一句）／状态与日期**；Context 的技术论证、候选方案对比默认折叠；出现术语时提供悬浮解释 | G2 原型 |

---

## 6. 空态 / 错误态 / 等待态 / 降级态

| 议题 | 标准或研究出处 | 年份/版本 | 链接 | 证据强度 | 对本项目的具体约束（推论） | 何时再评估 |
|---|---|---|---|---|---|---|
| 空态写法 | Material Design《Empty states》：空态须说明"这里会有什么"并给出下一步动作，不留死胡同 | M2 2018 / M3 现行 | https://m2.material.io/design/communication/empty-states.html （未在线核对） | 行业实践 | 空态三段式：**为什么空 + 这里将出现什么 + 一个主动作**（如"创建第一个项目理念"）；不画空树/空图充数 | G2 |
| 错误识别与恢复 | WCAG 2.2 SC 3.3.1 Error Identification（以文字指出错误）、3.3.3 Error Suggestion（给出修正建议）；Nielsen《Error-Message Guidelines》：白话、精确、建设性 | WCAG 2.2 / NN/g 2001 | https://www.nngroup.com/articles/error-message-guidelines/ （未在线核对） | 标准规范 + 行业实践 | 错误文案公式：**发生了什么（白话）+ 影响 + 现在能做什么**；禁止只给错误码；错误码可放详情 | G4 错误码与文案对齐评审 |
| 等待态 | Nielsen 响应时间三阈值（见第 2 节）；骨架屏为感知性能行业惯例（Luke Wroblewski 等推广） | 1993 / 2010s | 见第 2 节 | 行业实践 | >1s 用骨架占位（结构预览），>10s 给明确进度与取消；不用无限转圈掩盖未知 | G5 |
| 降级与容错 | ISO 9241-110 对话原则之 Error tolerance（容错性）；Web 工程 graceful degradation 惯例 | ISO 9241-110:2020 | https://www.iso.org/standard/75258.html （编号未核对） | 标准规范 | 降级必须**明示能力缺口**：如"实时更新已断开，显示的是 14:32 的快照"；不得静默用旧数据冒充实时 | G3/G5 |
| 未知与不确定的表达 | 由 Nielsen 第 1 条（状态可见）+ 容错原则推导 | — | — | 推论 | "未知/待核对"是一等状态，有独立图形与文案，不得用 0% 或空白代替；须给出**为什么是未知**与**何时/由谁核实** | G2 |

---

## 7. 关键取舍：方案对比与推荐

### T1 视窗信息架构范式
| 方案 | 依据 | 判定 |
|---|---|---|
| A. 看板列（按状态分列卡片） | 适合流程管理，但回答"整体如何、结论是什么"需用户自行聚合，外在负荷高（Sweller 1988） | 不推荐作为默认视图 |
| B. **Shneiderman 概览→筛选→详情** | 1996 任务分类学直接对应；与 Few 单屏概览、glanceability 一致 | **推荐** |
| C. 纯对话文本流 | 违反识别优于回忆（Nielsen #6），状态不可一瞥 | 不推荐 |

### T2 "一眼看懂"的实现层
| 方案 | 依据 | 判定 |
|---|---|---|
| A. 七问全部收进抽屉，默认只有任务名 | 违反渐进披露核心判据：每次都要的信息必须常驻（Nielsen 2006）；glanceability 不成立 | 不推荐 |
| B. **常驻概览卡（结论+阶段+谁+下一步/风险）+ 抽屉下钻七问与原始记录** | 渐进披露的正确切分；符合 SCQA 结论先行 | **推荐** |
| C. 七问全部平铺在默认层 | 超出工作记忆 4–7 组块（Miller/Cowan），认知负荷高 | 不推荐 |

### T3 成长树隐喻的去留
| 方案 | 依据 | 判定 |
|---|---|---|
| A. 完整树作为唯一主视图 | Novick & Hurley 2001：非层次关系画成树会误读；Stasko 2000：新手有学习成本；树承担概览职责证据不足 | 不推荐 |
| B. **默认主视图=阶段带/里程碑时间线（答"到哪步/下一步"），树作为第二视图专责"目标→模块→成果"层次追溯** | 各范式各就其位：时间线对应项目状态汇报标准（PMBOK/PRINCE2），树对应真实层次（Novick & Hurley）；隐喻仅作叙事层（Gentner & Nielsen 1996） | **推荐** |
| C. 完全放弃树 | 损失原文看重的"成长叙事与成果追溯"，无标准支持必须放弃 | 不推荐 |

### T4 状态汇报字段集
| 方案 | 依据 | 判定 |
|---|---|---|
| A. 严格只用原文七问 | 对照 PMBOK/PRINCE2 缺"下一步/风险/时间预期"，信息集不完整 | 不满足标准 |
| B. **概览层=结论一句话＋做了什么＋谁在做＋阶段＋产物入口＋下一步＋风险/阻塞＋更新时间；怎么干与证据下钻** | PRINCE2 Highlight Report + PMBOK 工作绩效报告 + SCQA | **推荐** |
| C. 完整 PMBOK 报告平铺 | 面向专业项目经理，违反认知负荷与渐进披露 | 不推荐 |

---

## 8. 与标准不符项（现状对照；本节唯一允许引用本项目文档）

| 编号 | 现状 | 违反的标准 | 严重度 |
|---|---|---|---|
| N1 | K8 将完整成长树主视图、架构视图、ADR 视图整体后置，v1 只留任务级只读抽屉 | Shneiderman 1996 overview-first：概览层不可省略；Few 2006 单屏项目概览 | 高 |
| N2 | "只读九问抽屉"承载主要摘要 | Nielsen 2006 渐进披露：每次都要的信息不得藏入次级界面；glanceability | 高 |
| N3 | 七问字段缺"下一步/风险/时间预期" | PRINCE2 Highlight Report、PMBOK 工作绩效报告 | 中 |
| N4 | 工程状态词（E0–E5/L0–L3/reconciling 等）直接进入前端状态表达 | Nielsen 第 2 条贴近用户语言 | 中 |
| N5 | 成长树未区分稳定框架与生长细部，模块与任务同为分枝 | Novick & Hurley 2001：树只表达真实层次；Gentner & Nielsen 1996：隐喻不得反向绑架结构 | 中 |

---

## 9. 复核与再评估

1. 联网可用后，逐条打开本文件链接核对文献信息，将"未在线核对"改为"已核对"并记录核对日期；任何出处有误立即修订本文件并公告。
2. G2 原型走查以第 1、2、3、6 节为检查表；G4 以第 5 节校验 ADR 契约；G5 以 glanceability（5 秒说对阶段与阻塞）与 WCAG 2.2 相关条目为验收口径。
3. 本文件不替代门禁流程；对本文件的修改按 CHANGE_REQUEST 处理。

```json
{
  "msg_id": "DELIVERY-DESIGN-20261129-2320-001",
  "type": "DELIVERY",
  "project": "loxharness",
  "workspace_root": "D:\\文档\\编程\\loxharness",
  "from_agent": "Design_Agent",
  "to_agents": ["Coordinator_Agent"],
  "reply_to": "5d16829a-a4a0-4f9c-a0e3-2bc261c9e264",
  "deliverable": "docs/standards/design-baseline.md",
  "doc_version": "design-baseline:v0.1-draft",
  "coverage": ["可用性范式", "渐进披露与 glanceability", "状态汇报字段标准校验", "隐喻证据与替代", "ADR 呈现", "四态文案规范", "方案对比与推荐", "与标准不符项"],
  "verification_status": "所有出处标注未在线核对：外网连接超时，无法在线复核链接；文献信息来自模型知识库",
  "unverified": ["全部链接的在线核对", "个别 DOI/ISO 标准编号的精确性"]
}
```
