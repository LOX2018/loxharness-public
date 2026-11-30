# loxharness 前端标准基线（fe-baseline）

- 文档类型：标准基线研究（非门禁评审件、非冻结文档、非业务代码）
- 编写角色：FE_Agent
- 版本：v0.1
- 日期：2026-11-29
- 依据范围：**仅业内成熟标准、官方规范与主流实践**。项目现有文档只在文末「与标准不符项」做对照，不作为本基线结论的依据。
- 核对方式：本次用内置浏览器访问官方站点与 npm registry；可达站点取原文/实测版本号，不可达站点按交付要求标注「未核对」。
- 成熟度分级：`成熟标准`｜`主流实践`｜`厂商实践`｜`推论`。
- 状态标注：`已核对`（本次取得官方原文或 registry 实测值）；`未核对`（官方站本次连接超时，仅有通行知识，未取得原文）。

> 说明：本基线回答的问题是「这套可视化前端，业内成熟做法是什么、哪些属于自创」。它给出能力域标准表、候选对比与推荐，并记录重评估触发条件；不锁定最终选型（选型冻结属 G3/G4 决策，需 PM/Arch 参与）。

---

## 0. 核对环境与可达性记录

| 站点 | 用途 | 本次结果 |
|---|---|---|
| developer.mozilla.org | SSE / WebSocket / WCAG 2.2 / ARIA tree / prefers-reduced-motion 原文 | 已核对 |
| registry.npmjs.org | 各候选库最新版本号（实测） | 已核对 |
| www.w3.org（WCAG 22 / Understanding） | WCAG 一级规范原文 | 连接超时，未核对；条款内容改以 MDN Understanding WCAG 为准 |
| reactflow.dev / tanstack.com / tauri.app / eclipse(ELK) / GitHub | 库官方性能边界与文档 | 连接超时，未核对；性能量级列为「推论/主流实践」并明确标注 |

实测版本号（npm registry latest，2026-11-29 取值）：

| 包 | 版本 | 核对状态 |
|---|---|---|
| cytoscape | 3.35.0 | 已核对 |
| @xyflow/react (React Flow) | 13.0.3 | 已核对 |
| elkjs (ELK 的 JS 移植) | 0.12.2 | 已核对 |
| dagre | 0.8.5 | 已核对 |
| d3-hierarchy | 3.1.3 | 已核对 |
| @tanstack/react-query | 5.108.4 | 已核对 |
| electron | 45.5.0 | 已核对 |
| @tauri-apps/cli (Tauri v2) | 2.13.0 | 已核对 |

---

## 1. 图布局与大规模节点渲染

### 1.1 能力域表

| 能力 | 标准或实践名 | 版本 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 分层/有向图自动布局 | ELK（Eclipse Layout Kernel，elkjs） | 0.12.2 | https://eclipse.dev/elk/ ；https://github.com/kieler/elkjs | 主流实践 | 服务端/构建期算好坐标，前端只读渲染 | 节点 >~500 且布局交互频繁时，改增量布局或预计算缓存（性能量级未核对） |
| 有向无环图布局 | dagre | 0.8.5 | https://github.com/dagrejs/dagre | 主流实践 | 纯 DAG、静态层级，一次布局 | 需要跨层边路由质量/正交走线时换 ELK |
| 层级树布局 | d3-hierarchy | 3.1.3 | https://d3js.org/d3-hierarchy | 主流实践 | 树/树状图坐标计算，输出 x/y | 需要力导向或非层级关系时换其它 d3 模块 |
| 节点-边交互图渲染 | React Flow（@xyflow/react） | 13.0.3 | https://reactflow.dev/ | 主流实践（厂商主导） | DOM/SVG 渲染，内置平移缩放、mini-map、节点拖拽 | 节点量大到 DOM 掉帧时，升级到 WebGL/Canvas 后端或虚拟化（阈值未核对） |
| 大规模网络图渲染 | Cytoscape.js | 3.35.0 | https://js.cytoscape.org/ | 主流实践 | Canvas 渲染，内置布局器与选择器 | 需要更定制的视觉/动画或 React 深度集成时评估 React Flow |
| 可总览+可聚焦 | overview+detail / focus+context / semantic zoom | 无版本号（交互范式） | https://www.interaction-design.org/literature （术语通行出处，本次未核对） | 推论（业界通行 HCI 范式） | 全局缩略图 + 焦点详情双视图；缩放时按层级切换信息密度 | 用户反馈找不到上下文时，加焦点+上下文（鱼眼/透视）变形 |
| 大规模节点性能策略 | Canvas/WebGL 渲染、视口裁剪、LOD | 无版本号 | https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API （Canvas 官方，已核对可达） | 主流实践 | 仅渲染视口内节点；远景降级为点/聚合 | DOM 节点数成为瓶颈时启用（各库阈值未核对，需实测） |

### 1.2 适用面与性能边界（含未核对标注）

| 库 | 渲染后端 | 适用面 | 性能边界（标注） |
|---|---|---|---|
| ELK / elkjs | 仅布局，不负责渲染 | 复杂有向图、正交/分层布局、跨层边多 | 布局计算可能重，宜在后台/Worker 预计算；具体节点量级阈值**未核对** |
| dagre | 仅布局 | 静态 DAG，层级清晰 | 适合中等规模 DAG；大规模性能**未核对** |
| d3-hierarchy | 仅布局 | 严格层级树（含树状图/矩形树图） | 纯计算，规模依赖下游渲染；阈值**未核对** |
| React Flow | DOM + SVG | 交互式节点编辑器、流程/管线视图 | DOM 渲染，节点过多会掉帧；官方节点/边数阈值本次**未核对** |
| Cytoscape.js | Canvas | 大规模网络图、图算法与选择器 | Canvas 比 DOM 更适合大图；具体可承载节点数**未核对** |

### 1.3 「可总览 + 可聚焦」的成熟模式

业界通行做法（列为推论/主流实践，具体文献本次未核对）：
1. **overview + detail**：一侧放全局缩略图，一侧放选中节点详情；两者共享选中态。
2. **focus + context**：焦点节点放大，周围上下文以变形/淡化保留，避免「放大后丢失方位」。
3. **semantic zoom**：按缩放层级切换信息密度——远景只显形状/颜色/分组，近景才显文字与字段。

这三者共同点：不让用户「读文本来理解全局」，而是用视口与层级承载信息，这与「一眼看懂」诉求方向一致，但需注意它们本质仍是图形，需配可访问替代（见 §3）。

### 1.4 三候选对比（渲染层）+ 推荐 + 放弃理由 + 重评估触发

场景假设：成长树/框架视图为「只读、以树/层级为主、偶尔平移缩放聚焦、节点量中等、强调可访问」。

| 候选 | 优点 | 代价 | 结论 |
|---|---|---|---|
| A. React Flow (13.0.3) | React 生态集成好；内置平移/缩放/mini-map；DOM 节点便于加 aria 与文本 | DOM 渲染，大图性能受限；阈值未核对 | **推荐（v1）**：树/层级量中等、交互聚焦诉求强、可访问可控 |
| B. Cytoscape.js (3.35.0) | Canvas 渲染更适合大规模网络图；内置布局与选择器 | 与 React 集成需自封装；Canvas 无障碍需另做文本替代 | 备选：若节点规模实测超出 DOM 能力，或出现非层级网络关系 |
| C. 自绘 SVG + d3-hierarchy (3.1.3) | 布局与渲染完全可控，依赖最小 | 平移缩放/mini-map/键盘导航全部自研，成本高、易出可访问缺陷 | 放弃：重复造成熟能力，除非 A/B 均不满足且团队有强 SVG 能力 |

重评估触发条件：
- 实测节点数导致 A 明显掉帧 → 转 B 或启用虚拟化/Canvas 后端；
- 出现非树形（多对多/环）关系 → 引入 ELK/dagre 布局或转 Cytoscape.js；
- 需要正交走线/复杂边路由 → 评估 ELK (0.12.2)。

---

## 2. 实时事件流消费

### 2.1 能力域表

| 能力 | 标准或实践名 | 版本 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 服务端单向推送 | SSE / EventSource | HTML 标准（WHATWG）；MDN 文档 | https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events （已核对）；https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events （已核对） | 成熟标准（Web API）；WHATWG 原文本次未核对 | `new EventSource(url)`，监听 `message` 与自定义事件 | 需要客户端→服务端实时通道时叠加其它机制 |
| 断线续传 | `id` 字段 + `retry` 字段 + 自动重连 | 同上 | 同上（已核对） | 成熟标准 | 事件带 `id`，服务端读 `Last-Event-ID` 续发；`retry` 指定重连毫秒 | 需精确控制重连/双向时评估 WebSocket |
| 双向实时通道 | WebSocket | RFC 6455 | https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API （已核对）；RFC 6455 原文本次未核对 | 成熟标准 | 握手升级，`send`/`onmessage` 双向 | 仅需单向推送时不必引入 |
| 服务端权威状态 | server-authoritative state / 禁止乐观更新 | 无版本号（架构原则） | https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events （单向语义佐证，已核对） | 主流实践（架构原则） | 只渲染已提交事件；本地不写领域结论 | — |
| 最终一致 UI | eventual consistency UI + 幂等去重 | 无版本号 | 通行分布式 UI 概念，本次未核对具体权威原文 | 主流实践 | 按 `event_id` 去重 apply；失败态显式呈现 | 出现并发写冲突时引入版本向量/CRDT（推论） |

### 2.2 SSE 与 WebSocket 的选择判据（已核对部分）

SSE（MDN 原文核对结论）：
- **单向**：`EventSource` 只能从服务端接收，不能从客户端向服务端发事件（MDN 原文：「This is a one-way connection, so you can't send events from a client to a server.」）。
- **`id` 字段**：设置 EventSource 的 last event ID 值（断线续传基础）。
- **`retry` 字段**：指定重连等待毫秒，必须是整数，非整数被忽略。
- **自动重连**：连接关闭后默认自动重启，可用 `.close()` 终止。
- **编码**：事件流为 UTF-8 文本，消息间以成对换行分隔；冒号开头的行是注释，服务端可周期性发注释行保活（防超时）。

WebSocket（MDN 原文核对结论）：
- **双向**：全双工通道，握手含 `Sec-WebSocket-Key`/`Sec-WebSocket-Accept`/`Sec-WebSocket-Version`（RFC 6455）。
- MDN 单列 `WebSocketStream` 与 backpressure、bfcache 注意事项。

判据（推论/主流实践）：
- 只需「服务端→客户端」推送（进展、汇报、状态变更）→ 优先 SSE：基于普通 HTTP，天然走代理/防火墙，自动重连与断点续传内建。
- 需要频繁双向、低延迟、二进制帧 → WebSocket。
- 代理兼容性：SSE 走标准 HTTP 更易穿透；WebSocket 需代理支持 Upgrade（本次未核对具体代理矩阵）。

### 2.3 幂等去重与禁止乐观更新（标准说法）

- **server-authoritative state（服务端权威状态）**：领域结论（如 accepted、进度、是否完成）只由服务端产生，客户端不自行推断。对应 SSE 的单向语义（客户端只接收事实）。
- **eventual consistency UI（最终一致 UI）**：UI 跟随事件流收敛；断线期间显示「等待/未知」，收到事件后再更新。
- **幂等去重**：按事件 `id`/`event_id` 去重后 apply，避免重连重放导致重复计数。
- 客户端本地状态仅保留纯 UI 态（如选中项、展开态），不承载领域事实。

### 2.4 三候选对比（事件通道）+ 推荐 + 放弃理由 + 重评估触发

| 候选 | 优点 | 代价 | 结论 |
|---|---|---|---|
| A. SSE / EventSource | 单向推送天然契合「汇报流」；自动重连+Last-Event-ID 内建；HTTP 代理友好 | 不能客户端发消息；仅文本 | **推荐（v1）**：需求是「总管向用户汇报进展」，单向足够 |
| B. 长轮询 + 快照重取 | 实现最简单，兼容性最好 | 延迟高、连接开销大、无内建续传 | 放弃：已有 SSE 标准能力，长轮询仅在受限代理环境兜底 |
| C. WebSocket (RFC 6455) | 双向、低延迟、支持二进制 | 需代理支持 Upgrade；重连/续传需自建；对单向场景过度 | 放弃（v1）：场景不需要双向；若未来加「用户在对话框实时交互指令走同一通道」再评估 |

重评估触发条件：
- 需要客户端→服务端低延迟双向（如协同编辑、实时指令回执）→ 评估 WebSocket；
- 代理环境证实阻断 SSE → 降级长轮询或改 WebSocket over 443；
- 事件量/突发导致 SSE 积压 → 评估批量事件与快照+增量结合。

---

## 3. 可访问性（WCAG 2.2 AA 落地）

### 3.1 能力域表

> 条款级别与要求本次以 MDN Understanding WCAG 核对（W3C 原文站超时未核对）。

| 能力 | 标准或实践名 | 版本 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 图形文本替代 | WCAG 1.1.1 Non-text Content (A) | WCAG 2.2 | https://developer.mozilla.org/en-US/docs/Web/Accessibility/Understanding_WCAG/Perceivable （已核对） | 成熟标准 | 复杂图表/图像提供同页文本替代或链接；可用可访问数据表；装饰图对 AT 隐藏（`alt=""`） | 图含交互时补键盘可达的等价操作 |
| 不靠颜色传意 | WCAG 1.4.1 Use of Color (A) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 状态除颜色外加形状/图标/文字标签 | — |
| 文本对比度 | WCAG 1.4.3 Contrast (Minimum) (AA) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 正文 ≥4.5:1；大文本（≥18pt 或 14pt 粗）≥3:1 | 追求 7:1 属 AAA（1.4.6），按目标级别定 |
| 非文本对比度 | WCAG 1.4.11 Non-text Contrast (AA) | WCAG 2.2 | 同上（已核对） | 成熟标准 | UI 组件与图形对象 ≥3:1（节点边框、连线、状态图标） | — |
| 文本缩放/重排 | WCAG 1.4.4 Resize Text (AA) / 1.4.10 Reflow (AA) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 文本放大 200% 仍可用；无横向滚动（数据表等例外） | — |
| 键盘可达 | WCAG 2.1.1 Keyboard (A) / 2.1.2 No Keyboard Trap (A) | WCAG 2.2 | https://developer.mozilla.org/en-US/docs/Web/Accessibility/Understanding_WCAG/Operable （已核对） | 成熟标准 | 所有功能键盘可达，且可退出；优先用原生语义控件 | — |
| 焦点可见/不被遮挡 | WCAG 2.4.7 Focus Visible (AA) / 2.4.11 Focus Not Obscured (Minimum) (AA，2.2 新增) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 可见焦点指示器；焦点组件不被作者内容完全遮挡 | 2.4.13 Focus Appearance 属 AAA |
| 自动动画可暂停 | WCAG 2.2.2 Pause, Stop, Hide (A) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 自动移动/闪烁 >5s 提供暂停/停止/隐藏 | — |
| 交互动画可关闭 | WCAG 2.3.3 Animation from Interactions (**AAA**) | WCAG 2.2 | 同上（已核对） | 成熟标准（AAA 级） | 允许用户关闭交互触发的动画（除非必要） | 目标 AA 时此项非强制，但建议做 |
| 减少动态偏好 | prefers-reduced-motion (Media Queries Level 5) | Level 5 | https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion （已核对） | 成熟标准 | `@media (prefers-reduced-motion: reduce)` 降级/关闭动画与过渡 | 配合 2.3.3 |
| 树结构语义 | ARIA `tree` / `treeitem` / `group` role | WAI-ARIA 1.x | https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Roles/tree_role （已核对） | 成熟标准 | 用 role 表达层级；配 aria-label/labelledby、aria-multiselectable | 多选场景按 MDN 键盘表实现 |
| 树键盘交互 | ARIA tree keyboard interactions | WAI-ARIA 1.x | 同上（已核对） | 成熟标准 | Right 展开/进子、Left 折叠/回父、上下移焦、Home/End、Enter 默认动作、字符键跳转 | 多选加 Space/Shift+方向等 |
| 最小目标尺寸 | WCAG 2.5.8 Target Size (Minimum) (AA，2.2 新增) | WCAG 2.2 | 同上（已核对） | 成熟标准 | 指针目标 ≥24×24 CSS px（含例外） | 移动端宜按 44px（2.5.5 AAA 推论） |

### 3.2 图表/可视化库的无障碍实践

- 图形隐喻节点（种子/发芽/枝干/叶/果）属于「非文本内容」：按 1.1.1 提供文本替代，按 1.4.1 不单靠颜色/形状区分（加文字标签），按 1.4.11 保证图形对象 3:1 对比度。
- 树/层级结构用 ARIA tree 角色与键盘表（MDN 已核对），使「一眼看懂」不以牺牲读屏可用性为代价。
- 图表库无障碍支持程度差异大，选型时必须验证：是否输出语义节点、是否支持键盘导航、是否可关动画（prefers-reduced-motion）。本次未核对各库无障碍实现细节，标「未核对」。

### 3.3 三候选对比（可访问落地策略）+ 推荐 + 放弃理由 + 重评估触发

| 候选 | 优点 | 代价 | 结论 |
|---|---|---|---|
| A. DOM/SVG 图形 + ARIA tree 语义 + 文本替代 | 可挂 aria、键盘表成熟（MDN 核对）、对比度可控 | 大图性能受限 | **推荐（v1）**：AA 落地最可控 |
| B. Canvas 图（Cytoscape.js）+ 并行可访问数据表 | 大图性能好 | Canvas 无语义节点，需另建等价可访问结构，易不同步 | 备选：规模超 DOM 能力时，且必须同步维护等价树/表 |
| C. 纯图片截图 + alt 文本 | 最简单 | 不可交互、信息密度低、状态变化无法表达 | 放弃：不满足「可聚焦/可下钻」与动态进展 |

重评估触发条件：
- 引入 Canvas 渲染时，必须同步交付等价可访问结构并通过读屏走查；
- 目标级别若升 AAA（如 1.4.6 7:1、2.3.3 强制关闭动画），需重做对比度与动画策略。

---

## 4. 桌面化与分发

### 4.1 能力域表

| 能力 | 标准或实践名 | 版本 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 桌面壳 | Tauri v2 (@tauri-apps/cli) | 2.13.0（registry 实测） | https://tauri.app/ （本次超时未核对） | 主流实践（厂商主导） | Rust 后端 + 系统 WebView，前端复用 Web 产物 | 需更强系统集成/自定义原生能力时评估 |
| 桌面壳 | Electron | 45.5.0（registry 实测） | https://www.electronjs.org/ （本次超时未核对） | 主流实践 | Chromium+Node，跨平台成熟 | 体积/内存敏感时评估 Tauri |
| 本地 Web 应用 | localhost web app（浏览器 + 本地服务） | 无版本号 | 通行做法，本次未核对权威原文 | 主流实践 | 本地起 HTTP 服务，浏览器打开 localhost | 需要系统级集成/离线分发时转桌面壳 |

### 4.2 Tauri vs Electron（对比，含未核对标注）

| 维度 | Tauri v2 | Electron | 核对状态 |
|---|---|---|---|
| 体积 | 小（复用系统 WebView，不打包 Chromium） | 大（内置 Chromium） | 方向为通行认知，具体数字**未核对** |
| 内存 | 较低 | 较高 | 同上，未核对 |
| 安全模型 | Rust 后端、默认最小权限、显式授权 API | Node 全权，需自行收紧（contextIsolation 等） | 方向性，未核对细节 |
| Windows 签名/自动更新 | 有 updater 与签名流程 | electron-updater 生态成熟 | 链路存在，具体步骤未核对 |
| 生态成熟度 | 较新、生态小 | 成熟、案例多 | 主流实践共识 |

### 4.3 本地 Web 应用的成熟做法

通行做法（推论/主流实践，未核对权威原文）：本地进程监听 localhost，浏览器作为 UI；优点是免安装壳、迭代快、调试方便；缺点是无系统级集成、依赖浏览器、端口/权限体验较差。

### 4.4 三候选对比 + 推荐 + 放弃理由 + 重评估触发

| 候选 | 优点 | 代价 | 结论 |
|---|---|---|---|
| A. localhost Web 应用 | 迭代最快、无打包/签名负担、调试简单 | 无系统级集成、需手动启动服务 | **推荐（开发期/v1）**：先把可视化与契约跑通 |
| B. Tauri v2 | 体积小、安全模型强、复用系统 WebView | Rust 工具链、生态较新、Windows WebView 差异 | 推荐为「发布期候选」，需实测 WebView 兼容与签名链路 |
| C. Electron | 生态成熟、集成能力强 | 体积/内存大、安全需自行加固 | 放弃（v1）：对只读可视化过重；除非强原生集成需求 |

重评估触发条件：
- 进入正式分发、要求安装体验/系统托盘/自动更新 → 评估 Tauri/Electron；
- 需离线部署到无浏览器环境 → 转桌面壳；
- Windows 签名/自动更新链路经 SRE 验证后再定桌面方案。

---

## 5. 服务端状态 vs 客户端状态

### 5.1 能力域表

| 能力 | 标准或实践名 | 版本 | 官方链接 | 成熟度 | 最小实现 | 何时升级 |
|---|---|---|---|---|---|---|
| 服务端状态缓存 | TanStack Query | 5.108.4（registry 实测） | https://tanstack.com/query/latest （本次超时未核对） | 主流实践（厂商主导） | 查询缓存、失效、重取、乐观/回滚 API | 需更细一致性控制时自定义 |
| 状态分工 | server state vs client state | 无版本号 | 通行前端架构原则，本次未核对权威原文 | 主流实践 | 领域事实来自服务端快照+SSE；本地仅 UI 态（选中/展开） | — |
| 禁止客户端复算领域状态 | server-authoritative state | 无版本号 | 见 §2.3 | 主流实践 | 客户端不计算 accepted/进度/百分比；缺字段显示未知 | — |

### 5.2 TanStack Query 的定位

TanStack Query 定位为「服务端状态管理库」：负责远程数据的缓存、失效、后台重取、请求去重与错误/加载态；它不负责领域结论的生产。这与「客户端只读投影、不自行推断进度」一致——库只管「数据怎么取与缓存」，不管「事实是什么」。

### 5.3 三候选对比 + 推荐 + 放弃理由 + 重评估触发

| 候选 | 优点 | 代价 | 结论 |
|---|---|---|---|
| A. TanStack Query + SSE 增量 | 缓存/失效/重取成熟；与服务端权威状态契合 | 需与 SSE 增量融合（快照+事件） | **推荐（候选）**：服务端状态走 Query，实时增量走 SSE |
| B. 自研 store（Redux/Zustand 等）全量管理 | 完全可控 | 易把领域状态搬到客户端、重复造缓存/失效 | 放弃：与「不自行推断领域状态」冲突；仅放纯 UI 本地态 |
| C. 不用库，裸 fetch + 本地 state | 依赖最少 | 加载/错误/竞态/缓存全自研，易错 | 放弃：成熟库已覆盖，自研成本高 |

重评估触发条件：
- 若前端仅做只读投影且状态极简，可先用最薄方案，待出现缓存/竞态问题再引入 Query；
- 若引入乐观更新，必须配套回滚与服务端确认，回归「服务端权威」原则。

---

## 6. 与标准不符项（现状对照）

> 本节仅对照项目现有文档，不作为本基线结论依据；仅列「业内标准做法 vs 现有设计」的差距，供 Coordinator/PM/Design 决策，不自行改冻结文档。

| 项 | 现有设计表述（来自项目文档/派单转述） | 与标准的差距 | 建议处理方 |
|---|---|---|---|
| 成长树主视图裁剪 | v1 定为「不做完整成长树主视图」 | 标准做法（overview+detail / semantic zoom）支持「可总览+可聚焦」兼得；直接取消总览层偏离「一眼看懂」的可视化范式 | PM/Design 在 G1/G2 定范围 |
| 视窗信息结构 | 摘要字段未定义为标准字段集 | 应按可访问数据表/语义结构组织，保证 1.1.1/1.3.1 可程序化理解 | Design/FE |
| 降级/观测缺失态 | 仅列空/失败/等待 | 缺「最终一致 UI」的 reconciling/未知态语义，易让用户把未知误读为完成 | FE/Design |
| 证据级/隔离级 UI 明示 | 决策层要求明示 | 需在组件层落地为符合 1.4.1（不靠颜色）与 1.4.11（对比度）的标签 | Design/FE |
| 可访问验收口径 | 未见 WCAG 2.2 AA 明确清单 | 应按 §3 条款表建立可测清单（键盘、对比度、文本替代、动画） | QA/FE |
| 技术栈锁定 | 工作区无前端依赖/锁文件 | 本基线版本均为候选实测值；正式选型须经 G3/G4 冻结 | Arch/PM |

---

## 7. 已核对 / 未核对清单

已核对（本次取得官方原文或 registry 实测）：
- SSE 单向语义、`id`/`retry` 字段、自动重连、UTF-8/注释保活（MDN）
- WebSocket 双向与握手头（MDN）
- WCAG 2.2 条款：1.1.1、1.4.1、1.4.3、1.4.10、1.4.11、2.1.1、2.1.2、2.2.2、2.3.3、2.4.7、2.4.11、2.5.8（MDN Understanding WCAG）
- prefers-reduced-motion（MDN，Media Queries Level 5）
- ARIA tree 角色与键盘交互表（MDN）
- 版本：cytoscape 3.35.0、@xyflow/react 13.0.3、elkjs 0.12.2、dagre 0.8.5、d3-hierarchy 3.1.3、@tanstack/react-query 5.108.4、electron 45.5.0、@tauri-apps/cli 2.13.0（npm registry 实测）

未核对（官方站连接超时，仅有通行知识）：
- W3C/W3C WAI WCAG 22 一级规范原文（条款以 MDN 为准）
- React Flow / Cytoscape.js / ELK / dagre 官方性能边界与节点量级阈值
- TanStack Query 官方文档细节
- Tauri / Electron 官网的体积/内存/签名/自动更新具体数字与步骤
- overview+detail / focus+context / semantic zoom 的权威文献出处
- WebSocket RFC 6455 原文
- 各库无障碍实现细节

改动范围：仅新增本文件；未修改任何冻结文档、未写业务代码、未安装依赖、未启动进程。
