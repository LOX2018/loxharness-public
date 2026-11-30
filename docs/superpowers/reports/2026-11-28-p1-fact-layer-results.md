# P1 事实层最小闭环结果

日期：2026-11-28 22:22-22:28。状态：可运行代码 + 正反两向验证通过。

## 交付物

| 文件 | 作用 |
|---|---|
| `p1/event_store.py` | Event Store + **24 种 EventKind 目录**（必填字段/合法 actor/节点类型）+ 事实与事件同事务 |
| `p1/projection.py` | 成长树只读投影器（seed/root/trunk/branch/bud/leaf/fruit）+ 节点 9 问 + 级联失效 |
| `p1/run_p1_demo.py` | 端到端验证脚本：目标→假设→证伪→返工→评审→体验→验收 |

## 验证结果（正向 5/5 + 反向 1/1）

1. **假设证伪级联 + 返工解除失效**：假设节点 invalidated，工作项返工后 accepted ✅
2. **叶片纪律**：只有 accepted 且 review approved 的 delivery 长叶；内部探索活动只是 bud，不长叶 ✅
3. **节点 9 问**：做什么/为什么/谁负责/验收条件/阻碍/产物/结论/下一步/原始记录入口，9 个字段全部可填 ✅
4. **证据链**：16 条事件，causation 时间戳序合法 ✅
5. **反例（关键）**：假设证伪后**无返工**的工作项保持 premise_invalidated，不长叶 ✅

## 过程中抓出的四个真 bug（这是真跑的价值）

1. **EventKind actor 校验挡住错误**：demo 里 `run_started` 用了 agent actor，被目录当场拒绝（合法 actor 是 scheduler）——契约生效。
2. **payload 未反序列化**：`events()` 返回 JSON 字符串，投影器当 dict 用 → TypeError。修复：读取时反序列化 payload 和 evidence_refs。
3. **级联失效无版本边界**（设计级）：初版 cascade 无条件把所有下游置失效，导致返工后已验收的 v2 也被压成 invalidated。修复：失效带 `invalid_after[entity] = seq`，只有 seq < 失效点且无后续 accepted 的版本才保持失效；返工后的新版本解除失效长叶。
4. **节点类型 None 的语义混淆**：`node_type=None` 本意是"不创建新节点"，被写成"跳过该事件"，导致 artifact/review/user_feedback 的字段映射全丢。修复：分离"不创建节点"和"更新已有节点"。

## 设计结论（升级为契约）

- **前提失效必须有版本/时序边界**：证伪只打击它之前的产物；返工后的新版本重获合法性。这条写进 Event Store 契约。
- **EventKind 目录是编译目标**：24 种 kind 每种带必填 payload + 合法 actor + 节点类型，写入时机械校验——这是 GA-2 缝隙的正式修补。
- **成长树是纯投影**：不是事实源，可随时从 Event Store 重建；节点 9 问全部来自事件字段映射。

## 下一步

P1 剩余：Project Registry（多项目隔离）+ Repo 骨架（FastAPI + SQLite 装配）。之后才做 UI。
