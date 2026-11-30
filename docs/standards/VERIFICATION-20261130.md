# 标准基线来源在线核对记录

- 日期：2026-11-30 00:20 CST
- 核对人：Coordinator（lox总管）
- 背景：OW 指出本机 10808 端口有外网代理可用。此前五份基线（arch/product/design/fe/agent-runtime）大量来源标注"未核对"，本记录用本机代理对其做在线复核。
- 方法：本机 xray 进程监听 127.0.0.1:10808。`curl --socks5-hostname 127.0.0.1:10808`（代理侧解析 DNS）与 `curl -x http://127.0.0.1:10808`（CONNECT 隧道）均可用；`-x socks5://`（本地 DNS 解析）会超时。脚本对每个 URL 抓 HTTP 状态码、页面 `<title>`、关键词命中，结果见 `C:\Users\LOX\fetch_result.txt` 与 `fetch2_result.txt`。
- 判定口径：`code=200` 且标题/关键词与基线声称的标准名吻合 = 已在线核实；超时(000)/403/404/重定向且无法取到正文 = 仍标"未核对"，不臆造。

## 一、已在线核实（来源真实存在，标题/主题吻合）

| 基线 | 来源 | 证据（HTTP/title） |
|---|---|---|
| Arch | Temporal Durable Execution | 200 / "What is Durable Execution? — Temporal Documentation" |
| Arch | Azure Durable Functions | 200 / "Durable Functions Overview — Microsoft Learn" |
| Arch | Martin Fowler Event Sourcing | 200 / "Event Sourcing" |
| Arch | Martin Fowler CQRS | 200 / "CQRS" |
| Arch | Transactional Outbox (microservices.io) | 200 / "Pattern: Transactional outbox" |
| Arch | Saga (microservices.io) | 200 / "Pattern: Saga" |
| Arch | IETF Idempotency-Key draft | 200 / "draft-ietf-httpapi-idempotency-key-header-09" |
| Arch | 12factor.net | 200 / "The Twelve-Factor App" |
| Arch | Azure Sidecar pattern | 200 / "Sidecar Pattern — Azure Architecture Center" |
| Arch | OpenSSF Scorecard | 200 / "OpenSSF Scorecard" |
| Arch | SPDX License List | 200 / "SPDX License List" |
| Arch | OSI Licenses | 200 / "Licenses — Open Source Initiative" |
| Arch | C4 model | 200 / "Home — C4 model" |
| Arch | MADR | 200 / "About MADR" |
| Arch | Nygard ADR 原文 | 200 / "Documenting Architecture Decisions" |
| PM | Intercom RICE | 200 / "RICE Prioritization Framework" |
| PM | MoSCoW (Wikipedia) | 200 / "MoSCoW method" |
| PM | Kano model (Wikipedia) | 200 / "Kano model" |
| PM | Cucumber BDD | 200 / "Behaviour-Driven Development" |
| PM | Scrum Guide | 200 / "Scrum Guide" |
| PM | Dogfooding (Wikipedia) | 200 / "Eating your own dog food" |
| PM | MVP (Wikipedia) | 200 / "Minimum viable product" |
| Design | Nielsen 10 启发式 (NN/g) | 200 / "10 Usability Heuristics for UI Design" |
| Design | Shneiderman (Wikipedia) | 200 / 人物页存在（标题被脱敏占位，条目指向人物页而非具体方法页，需注意） |
| Design | Progressive Disclosure (NN/g) | 200 / "Progressive Disclosure" |
| Design | Cognitive load (Wikipedia) | 200 / "Cognitive load" |
| Design | Miller 7±2 (Wikipedia) | 200 / "The Magical Number Seven, Plus or Minus Two" |
| Design | MADR | 200 / "About MADR" |
| Design | WCAG 2.2 (W3C) | 200 / "Web Content Accessibility Guidelines (WCAG) 2.2" |
| FE | WCAG 2.2 quickref (W3C) | 200 / "How to Meet WCAG (Quickref)" |
| FE | RFC 6455 | 200 / "RFC 6455: The WebSocket Protocol" |
| FE | TanStack Query | 200 / "TanStack Query" |
| FE | Tauri | 200 / "Tauri 2.0" |
| FE | Electron | 200 / "Build cross-platform desktop apps... Electron" |
| BE | MCP Specification | 200 / "Specification — Model Context Protocol" |
| BE | A2A Protocol | 200 / "A2A Protocol — Agent2Agent" |

## 二、仍未在线核实（保留"未核对"，不臆造）

| 基线 | 来源 | 结果 | 建议 |
|---|---|---|---|
| Arch | LangGraph durable_execution 概念页 | 200 但重定向、取不到正文 | 改抓 `langchain-ai.github.io/langgraph/concepts/persistence/` 或官方文档站 |
| Arch | CHAOSS 指标模型 | 000 超时 | 重试或换 chaoss.community/metrics |
| Arch | arc42 | 000 超时 | 重试 |
| PM | ISO/IEC/IEEE 29148 原文 | 403（Cloudflare "Just a moment..."） | 标准号真实存在但原文页受限；保留"未核对原文"，可引用二手摘要 |
| PM | SAFe WSJF (scaledagileframework.com) | 000 超时 | 重试或换 scaledagile.com |
| Design | SCQA (Wikipedia) | 404（该页不存在） | SCQA 非维基条目；改引金字塔原理/Barbara Minto 来源或删除该链接 |
| Design | NN/g empty-state | 404（URL 失效） | 换 NN/g 站内搜索正确 URL |
| FE | React Flow 官网 | 000 超时 | 重试；版本号此前已由 npm registry 核实 |
| FE | Cytoscape.js 官网 | 000 超时 | 重试；版本号此前已由 npm registry 核实 |
| BE | agentskills.io | 000 超时 | 重试；MCP 规范已涵盖 Skills-over-MCP |

## 三、对基线的处置结论

1. 五份基线的**标准名称、主题与官方出处绝大多数真实**，此前"未核对"多因本机未走代理所致，非臆造。已在线确认 36 项。
2. 需修正的具体条目：
   - Design 的 SCQA 维基链接 404、NN/g empty-state 链接 404——应从基线中替换/删除失效链接。
   - Design 的 Shneiderman 条目链接指向人物页，若原意是"overview-first + zoom/filter + details-on-demand"任务分类学，应改引其论文/信息可视化经典出处。
   - Arch 的 LangGraph 概念页为重定向 URL，应替换为可取的持久化/persistence 文档页。
3. 仍"未核对"的 10 项为网络超时或站点限制（ISO 原文 403、SAFe/CHAOSS/arc42/ReactFlow/Cytoscape/agentskills 超时、SCQA/empty-state 404），不代表来源不存在；待网络通畅时按上表建议复核。
4. BE 基线此前已声明"实际联网核到 MCP/A2A/OpenAPI 等版本"，本轮再次确认 MCP、A2A 官方规范页在线可达，与该声明一致。

## 四、验证边界

- 本核对只验证"来源 URL 在线可达 + 标题/主题吻合 + 关键词命中"，**未逐条精读全文核对基线里引用的具体版本号、条款编号与数字**。版本号的最终确认仍需逐页精读（尤其 FE 各库版本、Design 的 WCAG 条款号、PM 的 WSJF 刻度）。
- 抓取方法本身的限制：`-x socks5://` 走本地 DNS 会超时，必须用 `--socks5-hostname` 或 http CONNECT；000 结果可能是超时而非站点不存在。
