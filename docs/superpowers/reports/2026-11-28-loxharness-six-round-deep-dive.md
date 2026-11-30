# loxharness 六轮深挖调研报告（Round Report v1）

状态：六轮真实动作（核原文/实测/计算/消解），全部证据可复现。日期：2026-11-28 21:06-21:20。

---

## 轮次 1：事实核查（执行层裁决 + 走查报告的 8 条关键声明）

逐条对 DeerFlow 快照原文验证：

| 声明 | 结果 | 原文位置 |
|---|---|---|
| 嵌套子 agent checkpoint 禁用 | ✓ | subagents.md:35-36 "the nested execution runs with checkpoint history disabled" |
| 子消息不入父 transcript | ✓ | subagents.md:29 + :220（内部 AI/tool 消息留在 delegated graph，不入 parent chat stream；重载时同样边界） |
| 3 次失败后停止保存历史 | ✓ | subagents.md:121 "After three consecutive failed attempts, an uncertain write, or cancellation by the store..." |
| messages/events 模式 422 | ✓ | api-and-client.md:161（`messages`、`events` 等 unsupported modes 返回 422 before execution） |
| queue_maxsize 默认 256 | ✓ | API.md:2208 |
| PAT route-level default-deny | ✓ | API.md:143 |
| run.delivery 五字段条件句 | ✓ | API.md:442 "When outputs changed during the run..."（条件句，非恒有） |
| DeerFlow 依赖 LiteLLM | **✗ 修正** | backend/pyproject.toml **无 litellm**。"ADK pin LiteLLM 1.82" 仅有公开搜索二级来源，未核实 → 执行层报告中 ADK 的这条风险论证降级为"未核实（二级来源）"，不影响主线 |

**结论**：执行层"自研轻执行循环"的裁决主线全部事实站得住，7/8 严格通过。ADK 排除理由中"LiteLLM pin 与 magpie 冲突"降级为待 spike 核实，但 ADK 排除还有其他独立理由（session 级事件无评审语义、durable 需外挂、新栈学习成本），裁决不变。

---

## 轮次 2：magpie accounts 实测——新发现的可靠性风险

实测 `magpie accounts`：

- **workbuddy 全系 4 账号 `context deadline exceeded`**（主力链 weight 5 的头部供应商此刻不可用）
- kiro 0/50 credits、officeace 超时、free-tokens fetch EPROTO（TLS 握手失败）
- codearts 55/9000、qoder-cn 12/100、qwenwork 4.39 credits——credits 池都在低位

**新发现（此前所有设计都漏了）**：免费池可靠性是真实风险。主力链头部模型全挂时，路由会自动滑到 weight 低的 credits 模型——这会静默消耗 credits 且质量下降。LoxHarness 设计必须补：

1. `reconciling` 状态覆盖"magpie 组内全部供应商临时不可用"场景（组级健康检查，不是 run 级）。
2. Role Compiler 的角色绑定要考虑"组 + 兜底组"两级（如总管 = wd，兜底 = dsv4.1 链）。
3. 事件流记录每次实际命中模型 + 降级事件（`model.degraded`），UI 明示当前质量等级——不能让用户以为在用 opus 实际在用 flash。

---

## 轮次 3：成本规模实测（走查数据 × magpie 真实配额）

| 项 | 数值 |
|---|---|
| 场景 A（调研+方案） | 503k tokens/项目：主链 360k + 强模型 140k + 信号 2.7k |
| 场景 B（含编造浪费） | 642k；修复后 542k——**编造链防线净省 ~100k/项目（15-18%）** |
| 强模型占比 | 22-28%；评审调用占比 11-16%（低于 15-20% 预算线 ✓） |
| 免费池覆盖 | 3 亿 token/天 → 单项目 0.5M → 理论可跑 596 个/天；一天 20 个项目仅用 10M |
| credits 池约束 | 门禁强模型 ~140k/项目；若 credits 池 10M/月 → **~70 项目/月上限** |
| 探针双盲成本 | 15% 探针 × 2.1 = 项目总成本 1.16x |

**结论**：你说"经济模型不用考虑"在 token 量级上完全正确（免费池管够）。真正的约束是两个：①强模型都在 credits 池（weight=1），门禁评审的量受 credits 余额约束——需要"credits 池余量低于阈值时门禁排队"的护栏；②免费池可靠性（轮次 2 的发现）。这两个都是路由策略问题，不是成本问题。

---

## 轮次 4：五份架构师设计交叉消解

**5 条一致**（无需动作）：EventKind 分层覆盖走查事件、magpie 唯一模型出口（两份设计独立得出同一接口）、Harness² 对齐结论一致（plugins 永久冻结/prompt 走编译输入）、探针 15% 与门节点互补、评审预算按域校准。

**5 条冲突，全部裁定**：

| # | 冲突 | 裁定 |
|---|---|---|
| 1 | "轮"语义三处不一致（总管上下文/S4 循环检测/议题组阶段） | `turn = 一次 LLM 补全`统一单位；组内检测改按消息数：S1 谄媚 K=4 条/同意率≥0.7（<5 人组），K=5/0.6（≥5 人） |
| 2 | EventKind 不完备（缺 8 种） | 补：assumption_created/falsified、experience_registered、user_interaction_queued/answered、reality_check_completed、premise_invalidated |
| 3 | tool guidance 编辑权 | 单角色局部措辞=总管自主+10% 抽检；跨角色/跨域=评审链轻量批准 |
| 4 | 必问三类 vs 四类 | **四类定案**（+仅用户可提供的客观事实/凭据）——防编造的关键一刀 |
| 5 | S2 群体思维干预无效（走查 B6 实证烧 6-9 次调用） | 干预决策树加前置规则：低方差先跑 premise_audit，前提问题优先于组动力问题 |

4 条自动裁定已生效；冲突 4（四类必问）需要你点头确认。

---

## 轮次 5：竞品深挖（Rakazo README 点名的对标全查）

| 竞品 | 机制（搜索结果，一级来源未抓全文） | 对 loxharness 的意义 |
|---|---|---|
| **Meta Muse** | Hatch agent loop + 每用户专属 Linux VM，推理在 VM 外跑；memory/subagents 内置；Muse Wonder 模型带 Active Memory/Active Focus | 架构最接近：VM 隔离 + 记忆内置。但它没有评审链/证据链 |
| **OpenAI Dots** | 常驻 proactive agent；**个体记忆不可查看/删除/编辑，只有"保留"或"重置"两个选项** | 治理透明度为零——正好反证 loxharness"记忆可查看/可撤销/可审计"是真实痛点 |
| **Claude Duet** | 后台主动 agent，基于 trustworthy agents 框架（与 Claude Code 同源） | 主动性路线相似，但无多角色治理 |
| **Grok Bot** | Bot 记忆私有（保持在角色内）+ 群聊共享上下文但记忆不互通 + approvals + skills + Composio 工具箱 | 多 Bot 记忆隔离与群聊协作已验证；approvals 是它唯一沾"治理"边的机制 |

**结论**：四大家全做"常驻 AI 队友"，无一做评审 OS/证据链/体验式验收/项目隔离。loxharness 的差异化定位（治理层）在消费级竞品中依然是空白，且 Dots 的黑箱记忆把"可审计记忆"变成用户可直接感知的对比点。注意：本轮全部来自搜索摘要（二级来源），只做格局判断不做机制结论——机制级借鉴需要抓全文核实，列入 P1 调研。

---

## 轮次 6：magpie 网关集成面实测

- `GET /api/models` 返回 **255 个模型**，**8 个路由组全部暴露**（group/zl、wd、glm5、k3、dsv4.1、qwen3.8、ss、sj），capabilities 全部 vision+functionCalling=true。
- gateway 模式：`magpie web --gateway` 无桌面可跑，支持 TLS/反代——LoxHarness 后端可以直接指向本机 magpie 网关。
- **集成方式定案**：LoxHarness 经 magpie 本机网关（OpenAI-compatible）调用；role→group 映射在 Role Compiler 完成；8 路由组即插即用。
- **未决**：api-spec 里没有 chat/completions 端点文档，usage/成本回报是否有 API 未知——列入 P0 spike 检查项（实测一次 POST 即知）。

---

## 六轮总收敛

| 类别 | 数量 | 明细 |
|---|---|---|
| 事实核查 | 7✓ 1✗ | 执行层裁决站稳；ADK 一条论证降级 |
| 新发现 | 2 | 免费池可靠性风险（组级健康检查+兜底组+model.degraded 事件）；credits 池门禁排队护栏 |
| 冲突消解 | 5 裁定 | turn 统一、EventKind+8、tool guidance 分级、**必问四类（待你确认）**、premise_audit 前置 |
| 竞品格局 | 4 家确认 | 治理层空白确认；Dots 黑箱记忆反证可审计记忆价值 |
| 集成定案 | 1 | magpie 本机网关 + 8 组即插即用 |
| 待 spike | 2 | magpie usage API 是否存在；ADK LiteLLM pin 核实（低优先级） |

**需要你确认的唯一一条**：必问三类扩为四类（+仅用户可提供的客观事实/访问凭据）。这是防编造链的核心一刀，影响总管自主权分级 A0-A3 的全部判定。

**下一步不变**：P0 三个 spike（自研执行循环最小骨架+崩溃注入、依据引用校验器、Signal Detector L1 规则层）+ 新增两个检查项（magpie usage API、组级健康检查机制）。
