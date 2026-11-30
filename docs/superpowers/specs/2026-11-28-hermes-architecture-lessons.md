# Hermes 为什么生态好：扩展点架构拆解

状态：架构借鉴文档。日期：2026-11-28。

来源：NousResearch/hermes-agent 官方 developer-guide（architecture.md / programmatic-integration.md / observer-hooks.md / creating-skills.md / memory-provider-plugin.md / model-provider-plugin.md）原文抓取。

## 1. 核心洞察

用户问："Hermes 这么热门、这么多维护者，生态为什么好、软件为什么好用、功能设计如何规划？"

答案不是"功能多"，而是：**Hermes 把每一个可变维度都做成了标准扩展点，且每个扩展点遵循同一个模式——"放一个目录/声明一个 profile，零核心代码改动"。**

## 2. Hermes 的架构骨架（架构文档原文）

```text
入口层（6 种）：CLI / Gateway / ACP / Batch Runner / API Server / Python Library
        ↓
AIAgent 核心（run_agent.py）
  ├─ Prompt Builder      ├─ Provider Resolution   ├─ Tool Dispatch
  ├─ Compression&Caching ├─ 3 API Modes           ├─ Tool Registry (70+ tools, 28 toolsets)
        ↓                         ↓
Session Storage (SQLite+FTS5)   Tool Backends: Terminal(7) / Browser(5) / Web(4) / MCP(dynamic)
```

关键：核心极小（prompt/provider/tool 三件事），所有"能力"都在扩展点上。

## 3. 七类扩展点（生态的根）

### 扩展点 1：Skills（首选扩展方式）
- **判定规则明确**：能用 instructions + shell + 现有工具表达 → SKILL.md；需要 API key 管理/精确处理逻辑/二进制流 → Tool。
- **SKILL.md 有完整 front matter**：version/author/license/platforms/tags/requires_toolsets/requires_tools/fallback_for/config/blueprint（cron 定时自动化）/required_environment_variables。
- **条件激活**：工具集不在 → 隐藏；有替代品 → 隐藏。技能不污染无关会话。
- **Verification 章节**：技能必须自带"如何确认成功"——这是技能自我验收的内建契约。

### 扩展点 2：Model Provider Plugins
- **一个目录即插件**：`plugins/model-providers/<name>/__init__.py` 调 `register_provider(profile)` 即接入。
- **发现顺序明确**：bundled → user → installed → legacy，后者覆盖前者（last-writer-wins）。
- **热更新**：运行中的进程下次查找自动加载；`plugins update` 触发强制重扫，整包丢弃再导入（绝不新旧混用）。
- **Profile 隔离**：多个 profile 共存于一个进程，插件按 `$HERMES_HOME` 隔离——和 loxharness 的"项目隔离"同构。

### 扩展点 3：Memory Provider Plugins
- 三类 provider plugin 之一（另两个：Model Provider、Context Engine），全部遵循"放目录/声明 profile"模式。
- **发现顺序刻意反转**（bundled 优先，user 不能 shadow）——因为 memory.provider 按名字选择，shadow 会静默重定向记忆。这个细节说明设计者真的想过失败模式。
- **MemoryProvider ABC**：`is_available()` 明确"NO network calls"——可用性检查必须离线、快速、可预测。

### 扩展点 4：Observer Hooks（只读遥测契约）
- **明确边界**：observer 只报告发生了什么，不改运行时行为；改行为的 wrapper 是另一个契约（middleware）。
- **相关性 ID 完备**：session_id / task_id / turn_id / api_request_id / tool_call_id / parent-child session/subagent/turn。
- **回调超时/抛错直接跳过，永不阻塞主循环**——可观测性不能拖垮执行。

### 扩展点 5：三种编程接口（Programmatic Integration）
- ACP（stdio JSON-RPC，IDE 用）、TUI gateway（WebSocket/stdio，精细控制）、API server（HTTP+SSE，OpenAI 兼容）。
- **三种协议驱动同一个 AIAgent 核心**，只差 wire format——这就是为什么 IDE 插件、自定义 UI、CI 能同时存在还不打架。

### 扩展点 6：Terminal/Browser/Web 多后端
- Terminal 7 后端（local/Docker/SSH/Modal/Daytona/Vercel+plugin）、Browser 5、Web 4、MCP 动态。
- **能力按后端抽象**，同一套工具 API 跑在不同执行环境上——"可插拔沙箱"不是设计目标，是自然结果。

### 扩展点 7：Context Engine 可替换
- 压缩策略是 ABC（default = lossy summarization），可做 memory-only / hybrid 等变体。
- 与 ReasoningBank/MemSkill 的"记忆技能"思路一致：把"怎么记"本身也做成可替换组件。

## 4. 为什么用户觉得"好用"——从架构反推

| 体验 | 架构根因 |
|---|---|
| 什么模型都能用 | Model provider 是插件，模型注册表从用户配置生成，不硬编码 |
| 技能丰富且能共享 | SKILL.md 标准格式 + 条件激活 + verification 内建 + 开放分享 |
| 不会被功能拖慢 | 技能按工具集/工具条件隐藏；observer hook 超时跳过；provider 检查禁网络调用 |
| 多端一致（CLI/TUI/桌面/IDE） | 三种协议驱动同一个 AIAgent 核心，UI 层只是 wire format |
| 生态能增长 | 每个扩展点都是"放一个目录"，贡献门槛极低；清晰的判定规则（skill vs tool）让贡献者知道往哪放 |
| 升级不破坏用户改动 | 插件发现顺序 + last-writer-wins + 只收回自己写过的东西（magpie library 也用了同款理念） |

## 5. 对 loxharness 的架构教训（不是抄功能，是抄扩展点设计）

| loxharness 组件 | 该学的 Hermes 模式 | 具体动作 |
|---|---|---|
| Domain Pack | SKILL.md 的 front matter 契约 + 条件激活 | 每个 pack 声明 requires_toolsets/requires_tools，条件加载；pack 自带 verification 段 |
| Skill Registry 双层 | skill vs tool 的判定规则 | 写进文档：能用 instructions+工具表达 → 业务技能；需要精确逻辑 → 工具 |
| Role Compiler | Provider Profile 模式 | 角色 = 一个 profile（name/mission/model_group/skills/mandate/budget），注册制 + 发现顺序 |
| Review OS 的 detector | Observer Hooks 的相关性 ID + 超时跳过 | 信号检测走 observer 契约：session/task/turn/correlation 全链路 ID，检测器超时不阻塞主循环 |
| 项目隔离 | Provider 的 profile 隔离 | 每个项目一个 profile home（配置/记忆/插件/usage 全隔离），同进程多 profile |
| 执行层后端 | Terminal 多后端抽象 | Tool/MCP Hub 的执行后端抽象（本机 L0 / 远端 E2B），同一套工具 API |
| 成长树 | observer 事件流 | 树是 observer 事件的投影，跟 Hermes 的 telemetry 同源——不另造事件系统 |

## 6. 对"挂载 vs 锁死"的回应

用户说得对：积木就是拼的。Hermes 自己就是证据——它的核心只有 prompt/provider/tool 三件事，
其余全靠挂载（skills 目录、provider 目录、memory provider ABC、observer hooks、三种 wire protocol）。
**生态好不是因为功能多，是因为每个扩展点的"挂载成本"趋近于零。**

loxharness 该抄的是这个：**定义清楚扩展点契约 + 发现顺序 + 覆盖规则 + 隔离边界 + 热更新**，
而不是纠结"用哪种语言把 magpie 焊死进来"。magpie 本身也是这个模式的产物（gateway-key 分账、
Library/MCP 注入、memory MCP server），挂上去就行。

## 7. 证据边界

- 扩展点机制：Hermes 官方 developer-guide 原文（一级来源）✓
- 页码/行号：见 run_script-stdout-c123fe93b416.log 的抓取结果
- "为什么好用"的因果推断：架构反推（二级判断），非官方声明
