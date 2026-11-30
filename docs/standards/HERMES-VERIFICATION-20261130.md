# Hermes 指代核查记录（2026-11-30，Coordinator 在线核查）

- 核查人：lox总管（Coordinator）
- 方法：本机 127.0.0.1:10808 代理，`curl --socks5-hostname`；抓 GitHub API 与 raw README。
- 结论：**两位角色"Hermes 查不到一手材料"的判断被推翻**。Hermes 是真实、主流、可核对的开源项目，且生态模块与 OW 描述高度吻合。

## 一、实锤结论

OW 所说"像 Hermes 进行参考规划"的 Hermes = **NousResearch/hermes-agent**（"The agent that grows with you"，自建闭环学习循环的自进化 Agent）。

| 项 | 核对结果 | 来源 |
|---|---|---|
| 仓库 | NousResearch/hermes-agent | https://github.com/NousResearch/hermes-agent |
| star | 266,954（本轮 API 实测） | GitHub Search API |
| 许可 | MIT | README badge + LICENSE 链接 |
| 官方站 | hermes-agent.nousresearch.com/docs | README |
| 中文文档 | README.zh-CN.md 存在 | README |
| 定位 | self-improving AI agent，built-in learning loop | README 原文 |

## 二、官方模块划分（与 OW 诉求逐条对上）

README "Documentation" 表直接列出这些一等模块：

| Hermes 模块 | 官方文档原词 | 对应 OW 的话 / loxharness 生态位 |
|---|---|---|
| Skills System | "Procedural memory, Skills Hub, creating skills" + Compatible with agentskills.io | **skills 治理模块**（AGENT-B 已按 agentskills.io 规范设计） |
| Memory | "Persistent memory, user profiles, best practices" | **记忆模块**（AGENT-B 的 Event Store + 分层） |
| Context Files | "Project context that shapes every conversation" | **知识库模块**（loxharness 的项目级真源注入） |
| Tools & Toolsets | "40+ tools, toolset system" + MCP Integration | **MCP 工具总线 / 白名单** |
| Messaging Gateway | "Telegram/Discord/Slack/WhatsApp/Signal + CLI，single gateway process" | 对应 loxharness "唯一对话框"（但 loxharness 收敛为本地单一对话框） |
| Cron Scheduling | "Scheduled automations, natural language" | 定时主动任务（loxharness 可后置） |
| Subagents | "Spawn isolated subagents, choose provider/model/limits" | 多级自循环 / 临时议题组 |
| Closed learning loop | "agent-curated memory, autonomous skill creation, skills self-improve, FTS5 session search, Honcho user modeling" | 自进化 / 记忆持久化（loxharness 的治理层 + 记忆模块） |
| self-evolution 项目 | hermes-agent-self-evolution（DSPy + GEPA 优化 skills/prompts/code） | Prompt/skills 版本化与回归（loxharness G3/g5 评测） |

## 三、对 loxharness 生态基线的修正

1. ecosystem-baseline.md §0 关于"Hermes 指代无法确认"的段落作废，以本记录为准。
2. Hermes 的模块划分（skills / memory / context files / tools+MCP / subagents / gateway / cron / self-evolution）验证了生态基线的模块清单方向正确；且证明了 skills 治理、记忆分层、知识库（上下文文件）是成熟 Agent 框架的标配，不是过度设计。
3. 差异点需保留：Hermes 是"通用个人助理 + 云上自进化 + 多渠道网关"，loxharness 是"本机单用户 + 工程管理内化为运行时 + 成长树可视可溯 + 反浅层评审门"。可复用其模块形态，不可照搬其产品定位（尤其云端/多渠道/自进化奖惩不在 loxharness v1 范围）。
4. 关键可借鉴点：Hermes 兼容 agentskills.io 开放标准 + Honcho 用户建模 + FTS5 会话检索——与 AGENT-B 基线的 skills 规范、记忆检索方向一致，互相印证。

## 四、核对来源
- https://api.github.com/search/repositories?q=hermes+agent+in:name （本轮实读）
- https://raw.githubusercontent.com/NousResearch/hermes-agent/main/README.md （本轮实读，17.1 KB）
- https://github.com/NousResearch/hermes-agent （仓库主页，API 确认 star/license）
- https://0xNyk/awesome-hermes-agent （生态目录：skills/plugins/memory providers/tools/surfaces/guides）
- https://github.com/NousResearch/hermes-agent-self-evolution （DSPy+GEPA 自进化）

## 五、边界
本轮只核对仓库存在性、star、许可、README 公开的模块清单与文档索引；未逐页精读各模块实现细节，也未评估 Hermes 能否直接作为 loxharness 执行内核（执行内核已定 DeerFlow，ADR-005）。Hermes 在本项目中定位为**生态模块设计参考范式**，非内核替换。
