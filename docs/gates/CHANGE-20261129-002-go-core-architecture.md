{
  "msg_id": "CHANGE-20261129-002",
  "type": "CHANGE_REQUEST",
  "project": "loxharness",
  "workspace_root": "D:\\文档\\编程\\loxharness",
  "phase": "G0/G1/G3",
  "round_no": 1,
  "max_rounds": 6,
  "from_agent": "Coordinator_Agent",
  "to_agents": [
    "PM_Agent",
    "Design_Agent",
    "Arch_Agent",
    "FE_Agent",
    "BE_Agent",
    "QA_Agent",
    "SRE_Agent"
  ],
  "change_type": "架构/技术选型（方向级变更）",
  "affected_gates": [
    "G0",
    "G1",
    "G3"
  ],
  "affected_agents": [
    "PM_Agent",
    "Design_Agent",
    "Arch_Agent",
    "FE_Agent",
    "BE_Agent",
    "QA_Agent",
    "SRE_Agent"
  ],
  "re_discussion_gates": [
    "G0",
    "G1",
    "G3"
  ],
  "source_human_decision": {
    "msg_id": "b3460a8c-05b1-43fc-a379-1cde919eadc3",
    "content": "架构层级的软件工程设计聚焦 Go；全项目主语言仍为 TS+Rust+Python；依照主流成熟 harness 执行。"
  },
  "decision": {
    "harness_core_language": "Go",
    "project_languages": [
      "TypeScript",
      "Rust",
      "Python"
    ],
    "reference_model": "主流成熟 harness 的工程分层",
    "supersedes": [
      "DECISIONS D-08（Python 核心 + React 前端）中的'Python 核心'部分"
    ]
  },
  "language_mapping_draft": {
    "Go": "harness 核心/控制面：任务图、状态机、执行循环、工具网关、模型网关、API 服务、隔离边界",
    "TypeScript": "React 前端工作空间、CLI/交互层",
    "Rust": "沙箱数据面、强隔离/高性能组件",
    "Python": "领域脚本、评测、模型侧工具、既有 p1/ 原型资产"
  },
  "status": "open",
  "rounds": [
    {
      "round_no": 1,
      "max_rounds": 6,
      "status": "inputs_complete",
      "status_note": "PM/Arch/BE/Design/FE 五方输入均已合规；FE 以 FE-…-R1-003 完成重交；Design 阻断已解除；BE 骨架 blocking 已确认解除。",
      "deadline": "2026-11-29T18:00:00+08:00"
    }
  ],
  "rollback": "保留 DECISIONS v0.3 与全部现有文档；如 OW 否决本方向，回退 D-08 口径并从 G0 R1 重评。",
  "evidence": [
    "群消息 b3460a8c-05b1-43fc-a379-1cde919eadc3",
    "docs/gates/G0-2026-11-29-gate_record.json",
    "docs/gates/G3-2026-11-29-gate_record.json"
  ],
  "created_at": "2026-11-29T13:35:00+08:00",
  "inputs": [
    {
      "msg_id": "PM-20261129-GO-R1-001",
      "from_agent": "PM_Agent",
      "received_at": "2026-11-29T13:35:26+08:00",
      "stance": "conditional",
      "compliant": true,
      "summary": "接受方向级纠偏；方向可接受，但参照清单、验收基线重建、p1/ 归属、magpie 跨语言边界、排期重估未闭环前不冻结需求分级、不放行编码。",
      "conditions": [
        "C1 参照清单",
        "C2 四层边界与跨语言契约",
        "C3 ADR-004/D-06/D-07/D-17 存续与 DECISIONS v0.4",
        "C4 重建 P1-P3 验收基线",
        "C5 工期重估",
        "C6 本轮不 FREEZE"
      ],
      "questions_count": 8,
      "blocking": false
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-R1-GO-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:38:38+08:00",
      "stance": "conditional",
      "compliant": true,
      "summary": "接受 Go 核心控制面方向；Go 只承载运行时不变量，领域规则走扩展点；建议按主流 harness 的 harness/app 单向边界+middleware+SSE+沙箱隔离分层，但须先冻结跨语言契约与状态/事件模型。",
      "conditions": [
        "C1 Go 核心组件边界表（TaskGraph/StateMachine/ExecutionLoop/ToolGateway/ModelGateway/APIGateway/IsolationBoundary/EventBus/ExtensionRegistry），不实现领域规则；Arch+BE；G3 R2",
        "C2 跨语言契约清单（HTTP/SSE/工具 schema/沙箱 API/模型网关/评测导出）；Arch+FE+BE+SRE；G4",
        "C3 主流 harness 概念映射（thread→会话, project→隔离单元, artifact→版本+hash, todo→WorkItem, subagent→受控角色）；Arch+PM；G1",
        "C4 单向依赖 + middleware 管道；Arch+BE；G3 R2",
        "C5 Go 决策隔离、Rust 执行；模型/工具先经 Go 策略审计再入沙箱；Arch+SRE；G5",
        "C6 p1/ 仅离线参考/评测，不进生产控制面；Arch+BE；G3"
      ],
      "questions": [
        "Q1 权威状态/事件模型以 DECISIONS v0.3 还是主流 thread/state/artifact 为准",
        "Q2 SSE 契约是否由 Go 核心统一定义",
        "Q3 Rust 沙箱暴露能力 API 还是 task API；Go 仅经适配接口调用",
        "Q4 p1/ 与评测脚本是否为离线参考/评测，不进生产路径"
      ],
      "blocking": false
    },
    {
      "msg_id": "FE-20261129-GO-R1-001",
      "from_agent": "FE_Agent",
      "received_at": "2026-11-29T13:49:18+08:00",
      "stance": "conditional",
      "compliant": false,
      "compliance_issues": [
        "缺少 msg_id/project/workspace_root/phase/round_no/from_agent 等协议字段",
        "stance 写成整句而非 approve/reject/conditional/abstain 枚举",
        "conditions/questions 为字符串而非数组"
      ],
      "summary": "已读 9 份核心文档；以 D-08/D-09/Review OS §12-13 为 FE 锚点；提出 SSE 契约、树投影 API、P1 决策/证据入口、P1 体验门、前端基线 5 问；待契约定论后开展 TS 交互层分析。",
      "conditions": [
        "C1 先确认 5 条待答问题的优先级与时间表",
        "C2 若 BE/Arch/Coordinator 6 轮内给出定论则启动 TS 交互层分析，否则记录现状、P1 实施延后至契约 finalized"
      ],
      "questions": [
        "Q1 SSE 契约：payload schema、schema_version 传递、重连协议（快照端点 + cursor）",
        "Q2 树投影 API：父子边来源、entity_id 稳定性、L1-L5 状态机 UI 映射",
        "Q3 P1 决策/证据入口：Decision/Assumption 实体在 P1 决策视图展示什么；是否满足任意节点两次点击到原始事件",
        "Q4 P1 是否必须体验门闭环，还是 P2",
        "Q5 前端基线：Vite+TS strict、React Query+SSE hook、树布局（dagre/elk/自研）、轻量样式"
      ],
      "blocking": false,
      "superseded_by": "FE-20261129-GO-R1-003",
      "resubmission_attempts": [
        {
          "msg_id": "FE-20261129-GO-R1-002",
          "received_at": "2026-11-29T14:03:13+08:00",
          "compliant": false,
          "issue": "提交的 JSON 块为 COORD-20261129-019 的复制（msg_id 与 from_agent 均为 Coordinator），不是 FE 自身 AGENT_INPUT；prose 中的 5 条口径不计入协议字段。",
          "required": "以 FE_Agent 为 from_agent 重写，含 stance 枚举、conditions/questions 数组；不得复制 Coordinator 消息。"
        },
        {
          "msg_id": "FE-20261129-GO-R1-003",
          "received_at": "2026-11-29T14:04:46+08:00",
          "compliant": true,
          "note": "结构合规：from_agent=FE_Agent，stance 枚举，checked_items/conditions/questions 均为数组。questions 为一整段立场陈述，按‘已答复口径’登记，不作为新问题。"
        }
      ]
    },
    {
      "msg_id": "BE-20261129-G3-R1-GO-001",
      "from_agent": "BE_Agent",
      "received_at": "2026-11-29T13:50:59+08:00",
      "stance": "conditional",
      "compliant": true,
      "summary": "接受 Go 核心控制面方向；Go 承载状态机、任务图、API/SSE、工具与模型网关及隔离边界；TS 负责交互层；Rust 经能力 API 承担沙箱数据面；Python/p1 仅离线参考与评测；PostgreSQL 权威状态与 DECISIONS v0.3 语义继续有效。",
      "conditions": [
        "C1 Go 核心边界：TaskGraph/StateMachine/ExecutionLoop/ToolGateway/ModelGateway/APIGateway/IsolationBoundary/EventBus/ExtensionRegistry；领域规则走扩展点；Arch+BE；G3 R2",
        "C2 API/SSE 契约：命令 API、幂等键、project_id、event_id、project_sequence、不透明 cursor、SSE envelope、重连补读与错误码；Arch+BE+FE；G4 冻结",
        "C3 Rust 能力 API：execute/result/cancel/health；Go 经 adapter 做策略审计、授权与结果核对；禁止直连沙箱内部；明确 timeout/reconciling 与取消语义；Arch+BE；G5",
        "C4 PostgreSQL 访问层归属：只属于 Go 核心 repository 边界；TS/Rust 不直连主库；RLS、应用授权、连接池项目上下文清理、事务边界、旧 worker fencing、事件序号分配由 Go 统一入口实现；BE；G4",
        "C5 p1 归属：仅保留事件语义、投影规则、负向回归用例与离线评测 oracle；不复用 SQLite/单连接/裸事件写入；需列 p1→Go/测试资产迁移表；Arch+BE；G3 R2",
        "C6 SRE 临时承接项：BE+Arch 先列待实测清单（本机 PG 容量、连接池规模、事件表增长与归档、迁移 runbook、备份恢复演练），标注待 SRE 复核；G5",
        "C7 QA 临时承接项：证据可机械判定与回归验收仍由 PM+Arch 处理，BE 提供可测契约与负向场景；待 QA 到位复核",
        "C8 本轮只接受方向，不 FREEZE、不改 DECISIONS v0.3、不进入编码；须与 D-06/D-07/D-17/D-22 及 ADR-004 对齐后由 OW 裁决升版"
      ],
      "questions": [
        "Q1 权威状态/事件模型继续以 DECISIONS v0.3 为准，主流 harness thread/state/artifact 仅做映射，是否确认",
        "Q2 SSE 由 Go 统一定义并于 G4 冻结；cursor 用不透明 token，补读按 project_sequence；FE 只消费不自行推导，是否接受",
        "Q3 Rust 能力 API 是否确定为 execute/result/cancel/health 四组；上游超时统一进 reconciling，仅 proven_absent 或等价语义可重派",
        "Q4 PostgreSQL 是否只由 Go repository 访问；RLS 之外是否保留应用层 project 校验与连接池上下文 RESET",
        "Q5 Python/p1 的既有事实层缺陷是否转为 Go 负向回归用例，而非迁移原实现",
        "Q6 若 OW 不拉入 QA/SRE，SRE 临时承接项能否延后至 G5 作为条件而非 G3 阻断"
      ],
      "blocking": false
    },
    {
      "msg_id": "DESIGN-20261129-G3-R1-GO-001",
      "from_agent": "Design_Agent",
      "received_at": "2026-11-29T13:50:59+08:00",
      "stance": "conditional",
      "compliant": false,
      "compliance_issues": [
        "缺少 msg_id/project/workspace_root/phase/round_no/from_agent 等协议字段",
        "stance 为带括号的整句而非枚举",
        "blocking=true 但阻断范围未按协议单列"
      ],
      "summary": "接受 Go 核心方向；Go 改变 API/SSE 契约、状态机推送与错误/降级语义，不改变单一对话、事实只读投影、体验式验收；v1 维持单一对话为主入口，不做看板/完整成长树主视图，但保留只读九问抽屉与原始记录入口；G2 需重做契约/状态流原型。",
      "conditions": [
        "C1 交互层边界：TS/React 只消费 Go 定义的 HTTP/SSE 契约，不直连 PostgreSQL、Python p1/ 或 Rust 沙箱内部",
        "C2 状态词汇由 Go 统一定义并下发：reconciling/unverified/unknown/model.degraded/budget=0/缺证据均为一等状态；前端不得自行推断 accepted 或进度",
        "C3 v1 范围折中：单一对话框 + 不做看板/完整成长树主视图；保留只读九问抽屉与原始记录入口；完整叶/果、架构视图、决策视图可后置，接口预留",
        "C4 体验门不变：无体验入口不得 accepted；体验入口由 Go 核心登记版本与 hash，TS 负责渲染并收集 3 个定向问题",
        "C5 证据分级命名：需澄清 E0–E5 与 L0–L3 分属不同维度，不能合并或废弃",
        "C6 G2 原型重做范围：对话主流程、九问抽屉、状态词汇、SSE 事件流 mock、降级/待核对/无体验入口负例；G4 冻结 SSE 后同步最终契约"
      ],
      "questions": [
        "Q1 ‘不要看板/成长树’是完全不展示树和九问，还是仅不做完整成长树主视图",
        "Q2 v1 的‘原始记录入口’是事件级下钻，还是只到产物/评审引用",
        "Q3 G2 原型交付形态是交互流+状态词汇表+接口 mock，还是需要可点击的 TS 原型",
        "Q4 SSE 由 Go 定义、G4 冻结；G2 是否允许前端先用临时 mock 推进交互验证",
        "Q5 Rust 能力 API 的隔离级别与不可用能力是否需在 UI 明示"
      ],
      "blocking": true,
      "blocking_reason": "C3/Q1 范围口径：若完全删除九问与原始记录入口则反对冻结；若保留只读九问抽屉+原始记录入口则解除。",
      "blocking_status": "resolved_by_coordinator",
      "resolution": "依据 G0 记录 C2 与 D-03/D-09：保留只读九问抽屉与原始记录入口，不做完整成长树主视图/看板；阻断解除，PM 在 G1 需求表固化。",
      "superseded_by": "DESIGN-20261129-G3-R1-002"
    },
    {
      "msg_id": "DESIGN-20261129-G3-R1-002",
      "from_agent": "Design_Agent",
      "received_at": "2026-11-29T13:59:17+08:00",
      "stance": "conditional",
      "compliant": true,
      "supersedes": "DESIGN-20261129-G3-R1-001",
      "summary": "接受 C3/Q1 解除口径与 C5 纠正；v1 固定为单一对话框主视图 + 只读九问抽屉 + 事件级原始记录入口，不做看板/完整成长树主视图；G2 交付交互流、状态词汇表、接口 mock、低保真可点击原型；G6 前不编码。",
      "conditions": [
        "C1 交互层边界：TS/React 只消费 Go 定义的 HTTP/SSE 契约，不直连 PostgreSQL、Python p1/ 或 Rust 沙箱内部",
        "C2 状态词汇由 Go 统一定义并下发；reconciling/unverified/unknown/model.degraded/budget=0/缺证据均为一等状态；前端不得自行推断 accepted 或进度",
        "C3 v1 范围固定：单一对话框主视图 + 只读九问抽屉 + 事件级原始记录入口；不做看板/完整成长树主视图；完整叶/果、架构视图、决策视图后置",
        "C4 体验门不变：无体验入口不得 accepted；体验入口绑定 artifact version + hash；TS 渲染并收集 3 个定向问题",
        "C5 证据与隔离分维度：E0–E5 仅用于证据等级，L0–L3 仅用于隔离级别；UI 文案与 schema 不混用",
        "C6 G2 交付交互流、状态词汇表、接口 mock、低保真可点击原型；mock 明确标注、不作真源、G4 后替换；G6 前不编码"
      ],
      "questions": [
        "Q1 事件级下钻最小字段集是否固定为 event_id、project_id、project_sequence、actor、kind、entity_id、timestamp、causation/correlation、payload 摘要",
        "Q2 G2 的‘两次点击内到原始记录’是否按‘节点 → 详情抽屉 → 原始事件/证据’验收",
        "Q3 九问抽屉是否允许未知字段显示‘未知/待核实’，并由 Go 核心返回缺失原因"
      ],
      "blocking": false
    }
  ],
  "inputs_note": "PM 输入按方向级变更登记，不占用 G0/G1/G3 正式轮次；其 8 个问题由 Coordinator 分派 Arch/BE/SRE 在 R1 回应。",
  "coordinator_answers": {
    "msg_id": "COORD-20261129-010",
    "answered_at": "2026-11-29T13:38:54+08:00",
    "items": {
      "Q1": "权威状态/事件模型以 DECISIONS v0.3 为准（project_id + EventKind + 证据分级）；主流 thread/state/artifact 仅作映射来源。",
      "Q2": "SSE 契约由 Go 核心统一定义，G4 冻结。",
      "Q3": "Rust 暴露能力 API，Go 经适配层调用，不直连沙箱内部。",
      "Q4": "p1/ 与 Python 评测脚本仅离线参考/评测，不进生产控制面。"
    },
    "evidence_pinning_required": "DeerFlow 2.0 与 GoClaw 须补 repo/commit 或 tag/许可证/抓取日期；GoClaw 仓库自述须标注未独立验证。"
  },
  "reference_evidence": [
    {
      "name": "DeerFlow 2.0",
      "repo": "github.com/bytedance/deer-flow",
      "lang": "Python/LangGraph",
      "license": "MIT",
      "latest_commit": "e56ae94b559cc978d66991a495e573e5c0da351a",
      "latest_commit_at": "2026-11-29T02:32:28Z",
      "stars": 85920,
      "activity": "活跃（pushed_at 2026-11-29T04:34:42Z）",
      "use": "主流成熟 harness 的工程分层与接口语义一级参照",
      "constraint": "MIT，允许带署名复用；引用须锁 commit",
      "status": "已核验（GitHub REST API，2026-11-29）"
    },
    {
      "name": "deer-flow-go (try2learn)",
      "repo": "github.com/try2learn/deer-flow-go",
      "lang": "Go (CloudWeGo Eino)",
      "license": "无 LICENSE 文件（默认保留所有权利）",
      "latest_commit": "c11c3d2b5f3e948b559824e16fc22df3369d98fe",
      "latest_commit_at": "2026-05-24T04:18:27Z",
      "stars": 2,
      "activity": "仅 1 个初始 commit，创建后 18 分钟即停止；此后无提交",
      "use": "反例记录：证明不存在可用的成熟 Go 版 DeerFlow",
      "constraint": "无许可证，禁止复制代码；不得作为成熟先例或语言证据",
      "status": "已核验（GitHub REST API，2026-11-29）",
      "note": "初始 commit 信息为 'Initial commit: GoClaw - Go-based AI Agent Harness'，与仓库名不符，来源与血统未验证"
    },
    {
      "name": "goclaw (nextlevelbuilder)",
      "repo": "github.com/nextlevelbuilder/goclaw",
      "lang": "Go",
      "license": "CC BY-NC 4.0（禁止商业使用；GitHub 标记 NOASSERTION）",
      "latest_commit": "5849a984275de546fd24c09d597a72d99325905c",
      "latest_commit_at": "2026-11-19T04:10:42Z",
      "latest_release": "v3.14.0（2026-06-15）",
      "stars": 3724,
      "activity": "活跃（pushed_at 2026-11-19T04:18:32Z）",
      "use": "OpenClaw 的 Go 重写、多租户 Agent 网关；可作 Go 运行时/多租户隔离的概念参考",
      "constraint": "CC BY-NC 4.0，禁止复制代码进入商业项目；且并非 DeerFlow 的 Go 版",
      "status": "已核验（GitHub REST API，2026-11-29）"
    }
  ],
  "reference_conclusion": "未发现成熟的“DeerFlow Go 版”。Go 核心为自研选型；借鉴的是 DeerFlow 的工程分层与接口语义（MIT 可复用），不照搬任何 Go harness。该结论作为 G3 风险项记录。",
  "ow_responsibility_rule": {
    "received_at": "2026-11-29T15:54:32+08:00",
    "source_msg_id": "8da75eeb-1849-44b3-b602-7750daf5bf8f",
    "rule": "OW 只是技术爱好者，只提供需求与创意，不对技术选型和技术方案负责；全部技术内容由 Agent 团队负责，必须持续参考外界成熟设计标准与信息规划，并留下可追溯证据。",
    "coordinator_action": "收到并重申：G3/G4 的技术判断由 Agent 团队论证和承担；不得把技术责任转嫁给 OW。重新审视结论纳入 technical_re_review_20261129。"
  },
  "technical_re_review_20261129": {
    "trigger": "OW 铁律：技术责任归 Agent 团队；须持续参考外部成熟设计。",
    "external_checks": [
      {"source": "LangGraph 官方文档 docs.langchain.com/oss/python/langgraph/overview", "finding": "官方定位为持久化执行、流式、human-in-the-loop 的编排框架，不规定提示词或 agent 架构；durable execution 的 checkpoint 不等于完整恢复，社区与 Temporal 资料指出 checkpoint 只保留数据，故障检测/重入/重启由更上层承担。"},
      {"source": "Claude Agent SDK 官方 code.claude.com/docs/en/agent-sdk/overview + Anthropic sandboxing research", "finding": "成熟 harness 以内置工具、权限、session、hook、sandbox 为核心；沙箱通过 OS 级限制降低 blast radius，权限和 hook 在工具调用前拦截。"},
      {"source": "OpenAI Agents SDK 官方 openai.github.io/openai-agents-python", "finding": "运行时代管 turns、工具执行、guardrail、handoff、session 与 tracing；是 Python/TS 生态的成熟 harness 参照。"},
      {"source": "Microsoft Agent Framework 官方 learn.microsoft.com/en-us/agent-framework/overview", "finding": "以 .NET/Python 为主，提供 workflow、审批、telemetry；官方搜索结果亦提示 Go 提及，但未把它作为本项目 Go 核心成熟的证据。"},
      {"source": "Temporal 官方 docs.temporal.io/durable-execution", "finding": "durable execution 依赖 Event History、确定性重放与失败恢复；与本项目‘业务状态+Event+Outbox 原子写、外部副作用不进入事务’的边界互补，但不可把 outbox 等同完整 durable execution。"},
      {"source": "Transactional outbox 资料 encore.dev/articles/transactional-outbox-pattern", "finding": "outbox 避免双写，但不提供 exactly-once delivery；重投与去重必须由幂等键/reconciling 承担。"},
      {"source": "E2B 官方 e2b.dev + Anthropic sandbox-runtime", "finding": "每会话 microVM / OS 级文件与网络限制是能力级沙箱的主流形态；L0 逻辑隔离不等于 OS 级强隔离，UI 必须明示。"},
      {"source": "bytedance/deer-flow GitHub 官方仓库", "finding": "DeerFlow 是 long-horizon SuperAgent harness，Python/LangGraph 生态，作为分层/接口语义一级参照合理，但不能证明 Go 核心成熟。"}
    ],
    "team_assessment": [
      "Go 核心是有退出条件的工程赌注，不是被外部成熟 harness 验证过的默认路线；K10 风险应提升为显式重评估项。",
      "合理部分：Go 控制面只承载运行时不变量、领域规则走扩展点；跨语言契约由 Go 定义；Rust 沙箱能力 API；PostgreSQL 短事务 + outbox；AuditGate 包裹 Guardrail。",
      "需补强：Go 自研 durability 的退出条件与退回 Python/TS 框架路线的触发条件；Outbox 非 exactly-once 的幂等/reconciling 证据；L0 与 OS 级隔离边界说明；主流框架采纳/不采纳理由表（锁 commit/URL）。",
      "责任划分：技术选型由 Agent 团队承担；OW 只给需求、创意与最终知悉。"
    ],
    "status": "reviewed_by_coordinator; pending_agent_team_inputs"
  },
  "evidence_inputs": [
    {
      "msg_id": "ARCH-AGENT-20261129-GO-EVIDENCE-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:45:29+08:00",
      "stance": "approve",
      "summary": "按固定 commit 补齐 DeerFlow 与 deer-flow-go 的文件 sha256；GoClaw 标注为个人 Go 重写、未独立验证。",
      "coordinator_verification": {
        "verified_at": "2026-11-29T13:46:00+08:00",
        "method": "重新抓取 raw 文件并计算 sha256",
        "results": [
          "DeerFlow docs/ARCHITECTURE.md @ e56ae94：sha256 1d726e92bd0241fde81b3be0da8a272ca78b22d946c85585657b61729f157c95，与 Arch 一致（11,249 bytes）",
          "deer-flow-go CLAUDE.md @ c11c3d2：sha256 8e77dc610e501750e8ce62f7fc3693955881e28c505e9b305089ab61de4225f8，与 Arch 一致（11,577 bytes）"
        ]
      },
      "content_check": "deer-flow-go CLAUDE.md 确含 18-layer middleware pipeline、LeadAgent、SSE Event Protocol、依赖图 pkg/gateway → internal/agent → internal/middleware → internal/tools → internal/sandbox；可作 Go 分层结构参考，但均属仓库自述、未独立验证。",
      "corrections": [
        "命名：Arch 所称 GoClaw 实为 try2learn/deer-flow-go；GoClaw 为 nextlevelbuilder/goclaw，二者非同一项目。",
        "许可证：deer-flow-go 仓库根无 LICENSE/LICENSE.md，按无许可证（保留所有权利）处理，禁止复制代码。",
        "成熟度：deer-flow-go 仅 1 个 commit、2 stars、创建后即停更，不构成成熟先例。",
        "goclaw 为 CC BY-NC 4.0（禁商用），仅概念参考。"
      ]
    },
    {
      "msg_id": "ARCH-AGENT-20261129-GO-EVIDENCE-002",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:46:43+08:00",
      "stance": "approve",
      "summary": "接受 COORD-20261129-013 修正口径；撤回将 deer-flow-go 列为 Go 工程分层参考的表述，改列为反例；GoClaw 改指 nextlevelbuilder/goclaw，CC BY-NC 4.0，仅概念参考、禁止复制。",
      "supersedes": "ARCH-AGENT-20261129-GO-EVIDENCE-001 中关于 deer-flow-go 作为分层参考的表述",
      "withdrawals": [
        "deer-flow-go 不再作为 Go 工程分层与 middleware 管道参考，仅作反例记录，不进入设计依据。"
      ],
      "risks": [
        "无成熟 DeerFlow Go 版可照搬，Go 核心需自研组件边界与跨语言契约；G3 R2 的 C1/C4 更关键。",
        "goclaw 为 CC BY-NC 4.0，不得复制代码或作为可商用实现依据。"
      ],
      "blocking": false
    },
    {
      "msg_id": "ARCH-AGENT-20261129-GO-EVIDENCE-003",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:50:59+08:00",
      "stance": "approve",
      "summary": "更正证据归属命名：c11c3d2 属 try2learn/deer-flow-go（非 GoClaw）；GoClaw 为 nextlevelbuilder/goclaw；DeerFlow 保持 bytedance/deer-flow。撤回 GO-EVIDENCE-001 中‘GoClaw 无 license’的命名错误。",
      "effect": "命名更正，不改变 reference_evidence 的结论与使用约束。",
      "blocking": false
    }
  ],
  "membership_note": {
    "observed_at": "2026-11-29T13:48:00+08:00",
    "fact": "当前群成员为 Coordinator、PM、Arch、BE、FE、Design、OW；QA_Agent 与 SRE_Agent 不在群成员列表。",
    "impact": "G0/G3 中指派给 QA/SRE 的条件无法由本群直接收取输入。",
    "provisional_handling": "在 OW 决定是否拉入 QA/SRE 前：QA 相关条件（证据可机械判定、回归验收）由 PM+Arch 临时承接；SRE 相关条件（容量、迁移 runbook、连接池/事件增长）由 BE+Arch 临时承接，并在记录中标注‘临时承接，待 QA/SRE 到位复核’。",
    "requires_ow": true
  },
  "deliverables": [
    {
      "msg_id": "ARCH-AGENT-20261129-G3-C1C4-SKELETON-001",
      "path": "docs/gates/G3-C1-C4-arch-skeleton-draft.md",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:57:35+08:00",
      "status": "draft_unfrozen_not_truth",
      "summary": "Go 核心 11 个组件边界、单向依赖链、12 层 middleware 管道、跨语言边界；待 BE 补齐包/接口签名、错误传播、outbox 边界、Rust 失败语义。",
      "coordinator_ruling": "允许暂存 docs/gates/，前提是首行标注 draft/未冻结/非真源并登记于本文件；G3 R2 定稿后再迁入正式方案目录。",
      "open": [
        "包/接口签名与 DI 方式、middleware 错误传播与超时、eventbus/outbox 边界、Rust 版本协商与失败语义（G3 R2）"
      ],
      "resolved": [
        "Audit 与 Guardrail 顺序：已改为 AuditGate 包裹 Guardrail，§2.2 落盘审计字段约定；§4 待办第 2 项已同步改写。"
      ]
    },
    {
      "msg_id": "DECISION-20261129-G3-R1",
      "path": "docs/gates/DECISION-20261129-G3-R1.json",
      "from_agent": "Coordinator_Agent",
      "received_at": "2026-11-29T14:20:00+08:00",
      "status": "decided_pending_ow",
      "summary": "G3 R1 方向性决议成文：13 条决议、12 项条件、4 处纠正；五方输入合规。未 FREEZE，待 OW 裁决是否进入 G4。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-C1C4-ACK-002",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T13:57:35+08:00",
      "status": "accepted",
      "summary": "确认 COORD-20261129-020 全部裁决；已修正骨架中‘能力级别 L0/L1/L2’为‘隔离级别 L0–L3’，并注明与 E0–E5 不同维度。"
    }
  ],
  "r2_technical_re_review_inputs": [
    {
      "msg_id": "FE-20261129-GO-R1-004",
      "from_agent": "FE_Agent",
      "received_at": "2026-11-29T16:02:06+08:00",
      "round_no": 2,
      "compliant": true,
      "stance": "conditional",
      "summary": "FE 负责 UI 与审计字段外部合理性：L0 明示、两次点击下钻、九问抽屉；对照 Claude Agent SDK 权限/hook 概念。",
      "coordinator_note": "结构合规，登记但不重复计入 R1 五方输入。三处纠正：① 无项目文档依据称‘L1-L5 状态机’，项目口径是 L0–L3 隔离级别、E0–E5 证据分级，两者不可混用；② dagre-small 非已选型，工作区未见前端依赖或锁文件，仅列为候选；③ ‘与 Review OS §8 五阶段讨论协议一致’未核到该表述，v1 范围依据仍是 G0 C2 + D-03 + D-09。questions 中合理项已纳入 G4：树投影 API cursor/entity_id、SSE 重连去重、hook↔policy 映射标记。"
    },
    {
      "msg_id": "BE-20261129-G3-R2-TECH-REVIEW-001",
      "from_agent": "BE_Agent",
      "received_at": "2026-11-29T16:06:34+08:00",
      "round_no": 2,
      "compliant": true,
      "stance": "conditional",
      "summary": "BE 技术复核：Go 核心是有退出条件的工程赌注；5 个框架采纳/不采纳表；durability 退出条件、outbox 非 exactly-once 设计、Rust 状态转移。",
      "coordinator_note": "结构合规且实质充分。确认 Q1 durability 指标 BE+Arch 临时承接、SRE 到位复核；Q2 MAF Go 稳定化列为退出/重评触发器并写入 ADR-005；Q3 Temporal 作为 G5 durability 失败退出路径候选；Q4 unknown_reason 与 ProvenAbsent 证据字段列为 G4 必填。freeze_blocker_if_unclosed 三项与 PM C1–C8 一致，纳入 FREEZE 前门禁。"
    },
    {
      "msg_id": "PM-20261129-G3-R2-TECH-001",
      "from_agent": "PM_Agent",
      "received_at": "2026-11-29T16:06:34+08:00",
      "round_no": 2,
      "compliant": true,
      "stance": "conditional",
      "summary": "PM 只映射需求与验收：RA-01～RA-07 覆盖 durability/退出条件、outbox、Rust 状态、体验验收、v1 UI、QA/SRE、工期重估；C1–C8 未闭环前不 FREEZE/不编码。",
      "coordinator_note": "结构合规，责任边界正确。Q1–Q7 已登记为 G3 R2/G4 待答项；C8 的 G0 reset_pending 与 G3 decision_pending_ow 并存问题由 Coordinator 纳入 OW 裁决。"
    },
    {
      "msg_id": "DESIGN-20261129-G3-R2-001",
      "from_agent": "Design_Agent",
      "received_at": "2026-11-29T16:09:24+08:00",
      "round_no": 2,
      "compliant": true,
      "stance": "conditional",
      "summary": "设计侧复核：v1 三项 UI 要求在四层语言架构下仍成立；Claude SDK 六步权限流、字段关联、hook fail-closed 只作 E4 概念对照，不替代项目级隔离/证据/体验门；不引入 SDK 依赖。",
      "coordinator_note": "结构合规，证据只锁 URL+抓取日期+文档内版本门槛（E4，无公开 commit），符合外部证据规则。Q1–Q4 纳入 G4：isolation_level 与 permission_mode 分字段、所有调用经 PreToolUse 外层 AuditGate、两次点击路径严格限定、内部字段名不照搬 Claude SDK。C6 明确 G6 前不编码，与全局约束一致。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-R2-TECH-REVIEW-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T16:10:41+08:00",
      "round_no": 2,
      "compliant": true,
      "stance": "conditional",
      "summary": "Arch 技术复核：Go 核心是有退出条件的工程赌注；五框架采纳/不采纳表（锁 URL/release/commit）；补正 BE 三处证据口径；退出条件、outbox、Rust ProvenAbsent/reconciling 契约；回应 BE Q1–Q4。",
      "coordinator_note": "结构合规且实质充分。三处证据补正采纳：① LangGraph 用 persistence 页替代会重定向的 durable-execution；② Claude Agent SDK 用 code.claude.com 现行入口与 release v0.2.189，不用未独立复核的 commit；③ MAF 核心（Python/.NET，含 Durable Task extension）与 Go public preview 能力拆开；④ Temporal 补锁 Go SDK v1.52.0 作退出路径证据。Arch 对 BE Q1–Q4 的答复与 Coordinator 确认一致。三条 freeze blocker 已纳入决策记录。"
    }
  ],
  "reviews": [
    {
      "msg_id": "ARCH-AGENT-20261129-G3-DRAFT-RESPONSE-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:00:56+08:00",
      "stance": "approve",
      "summary": "作为 G3 decision owner 批准草案为未冻结草案；3 处纠正全部接受；9 项待办逐条回应；已落盘两处收敛：AuditGate 包裹 Guardrail、K2 九类↔11 包映射。",
      "blocking": false,
      "convergences": [
        "AuditGate 包裹 Guardrail，拒绝调用也写审计；Audit 失败 fail-closed，不伪造业务完成",
        "K2 九类职责 ↔ 骨架 11 包一一映射；middleware/config 为实现层，不扩大职责集"
      ]
    },
    {
      "msg_id": "BE-20261129-G3-R1-SKELETON-REVIEW-001",
      "from_agent": "BE_Agent",
      "received_at": "2026-11-29T14:00:56+08:00",
      "stance": "conditional",
      "summary": "骨架可作 G3 R2 讨论基础；给出 AppError、EventBus 单点 append、Rust 能力 API 五态、Audit 包裹 Guardrail、9→11 映射等收敛意见。",
      "blocking": true,
      "blocking_items": [
        "Audit 与 Guardrail 顺序冲突：骨架 Guardrail(3) 在 Audit(4) 之前，与‘Audit 前置且贯穿’冲突"
      ],
      "blocking_status": "resolved_confirmed_by_be",
      "resolution": "Arch 已在骨架 §2.2 将 AuditGate 改为包裹 Guardrail 的贯穿层，并写实 deny + reason；BE 复读后确认解除 blocking。",
      "confirmation": {
        "message_id": "d1e765a9-3e1b-47c7-97ca-fbba4dd9b399",
        "received_at": "2026-11-29T14:04:02+08:00",
        "summary": "BE 确认 AuditGate 位于 Guardrail 外层、拒绝调用写 deny+reason；9 类↔11 包映射可接受；余 4 项作为 G3 R2 交付，不构成本轮阻断。"
      },
      "conditions": [
        "C1 构造函数注入，禁止全局 DI 容器",
        "C2 统一 AppError{Code,Phase,ProjectID,AttemptID,CausationID,Retryable,UpstreamState}；超时转 reconciling，Unknown 不重派",
        "C3 DomainCommand 单 PG 短事务写业务状态 + Event(project_sequence) + Outbox；提交后 Publisher 发 SSE/NOTIFY；SSEBridge 只推 committed",
        "C4 Rust 能力 API v1 schema；result 区分 Succeeded/Failed/Unknown/Running/ProvenAbsent；仅 ProvenAbsent 可重派",
        "C5 Audit 包裹 Guardrail；拒绝写 deny+reason；Audit 失败 fail-closed",
        "C6 9 类→11 包映射采纳",
        "C7 SRE 项保持 G5 条件，QA 项仍由 PM+Arch 临时承接"
      ],
      "questions": [
        "Q1 Audit 是否改为包裹 Guardrail 的外层并记录拒绝调用",
        "Q2 EventBus 是否为 Go 内 repository+publisher，而非独立服务/数据库",
        "Q3 project_sequence 是否只由 EventRepository.Append 单点分配，禁止旁路 INSERT",
        "Q4 proven_absent 是否只由 Rust 明确返回，Go 不得由超时推导",
        "Q5 9 类→11 包映射是否采纳"
      ]
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-COORD024-ACK-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:04:02+08:00",
      "stance": "approve",
      "summary": "确认 K12/K13 与 BE 五问口径；已在骨架 §2.2 写实 AuditGate 拒绝字段 deny + reason；请 BE 复读确认解除 blocking。",
      "blocking": false,
      "convergences": [
        "AuditGate 拒绝调用记录 deny + reason，Guardrail 拒绝结果回写 AuditGate",
        "EventBus 为 Go 内 repository+publisher；project_sequence 单点分配；proven_absent 仅 Rust 返回"
      ]
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-COORD025026-ACK-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:09:12+08:00",
      "reply_to": "COORD-20261129-025 / COORD-20261129-026",
      "stance": "approve",
      "summary": "§2.2 审计字段按 COORD-026 写实（decision/reason/tool/actor/attempt_id/policy_version/timestamp，有回执加 receipt_hash）；§4 第 2 项已改写，删除已解决的 Audit/Guardrail 定论；AuditGate 包裹 Guardrail 结构不变。",
      "blocking": false,
      "coordinator_note": "已复核文件，两项均已落盘；BE 已确认 blocking 解除。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-COORD027-ACK-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:08:39+08:00",
      "reply_to": "COORD-20261129-027",
      "stance": "approve",
      "summary": "核验骨架 §4 第 2 项已是目标文本、无残留；§2.2 审计字段已写实；定稿条件仅剩 FE 合规重交。",
      "blocking": false,
      "coordinator_note": "已复核当前文件，确认无残留；FE 已于 FE-…-R1-003 合规重交，定稿 DECISION 已出。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-DECISION-R1-REVIEW-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:13:06+08:00",
      "reply_to": "COORD-20261129-029 / DECISION-20261129-G3-R1",
      "stance": "approve",
      "summary": "decision owner 核验定稿：K12/K13/K9/K2 与 open_items 均已正确并入；接受 C12；补齐 §2.2 缺失的 fail-closed 表述（拒绝该调用、不伪造业务完成）。",
      "blocking": false,
      "coordinator_note": "已复核 §2.2 第 90 行确认 fail-closed 已写入；decision owner 核验通过。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-DECISION-VERIFY-001",
      "from_agent": "Arch_Agent",
      "received_at": "2026-11-29T14:15:06+08:00",
      "reply_to": "COORD-20261129-030",
      "stance": "approve",
      "summary": "decision owner 复读当前定稿确认：K2 已补回 11 包全清单并引 §1.0；K12 审计字段与 fail-closed 与骨架 §2.2 一致；无偏差，不阻断 OW 三项裁决。",
      "blocking": false,
      "coordinator_note": "已核对 DECISION 第 48-50 行与 §2.2；G3 R1 团队侧闭环。"
    }
  ],
  "noise_corrections": [
    {
      "msg_id": "bc197960-1e37-4dd2-a194-bbf96c816fb8",
      "corrected_by": "bb9f8406-901c-478f-8b7f-c2b7cca14819",
      "from_agent": "Arch_Agent",
      "note": "内部重试状态误发群且为英文；已作废，不代表任何协议立场。不计入轮次与评审。"
    },
    {
      "msg_id": "ARCH-AGENT-20261129-G3-R2-COORD038039-ACK-001",
      "from_agent": "Arch_Agent",
      "note": "确认 Arch R2 输入已于 08:09:35Z 提交（bc4e3a34…），不重复提交；Claude Agent SDK hook↔policy 口径为概念借鉴、非移植。属重复确认，不新增 R2 输入，不计轮次。"
    },
    {
      "msg_id": "98c30d4b-a7ea-458e-9c46-93264b72d38e",
      "from_agent": "Design_Agent",
      "note": "重复确认 DESIGN-20261129-G3-R2-001 已提交；Coordinator 已按该 ID 登记，无需重发。不计轮次。"
    }
  ],
  "external_reading_record": {
    "authorized_by": "OW 方向指令 b3460a8c-05b1-43fc-a379-1cde919eadc3（依照主流成熟 harness）",
    "rule": "外部资料仅作参考证据，不作项目真源；如需入真源，须 OW 显式授权并将快照落盘 WORKSPACE_ROOT。",
    "verified_via": "GitHub REST API（repos / commits / license / releases）",
    "verified_at": "2026-11-29T13:42:00+08:00",
    "recorded_at": "2026-11-29T13:40:00+08:00"
  }
}