# P0 Spike 结果报告

日期：2026-11-28 22:15-22:20。状态：三个 spike 全部真跑，有代码有结果。

## Spike 1：自研执行循环 ✅ PASS

- 代码：`spikes/spike1_execution_loop.py`
- 证伪条件：崩溃注入 10 次，出现 ≥1 次重复执行或事件丢失 → 方案要改
- 结果：**10/10 PASS**。每次崩溃在 step 5，resume 完成 0-9 全部步骤，0 重复事件，0 重复执行。
- **真发现（价值最高的产出）**：初版把事件 seq 当成步骤游标——一个步骤产生 2 个事件（tool.receipt + step.completed），checkpoint 记录 last_seq=10 但状态才到 step 4，resume 从第 10 步开始什么都不做。首次跑 **FAIL**。修复：显式 `next_step` 游标与 event seq 分离。
- **结论**：D-06 成立。事件+检查点同 SQLite 事务可行，但游标语义必须写进契约（已写进代码注释）。

## Spike 2：magpie 挂载链路 ✅ PASS

- 代码：`spikes/spike2_magpie_integration.py`
- 结果证据：`spikes/spike2_result.json`
- 证伪条件：任一关键 API 不可用 → 形态 C 降级为形态 A
- 结果：**关键 4/4 PASS**：
  - `/api/hello` → 200（magpie 0.1.4743）
  - `/v1/models` → 200，8 个路由组可见
  - `/v1/magpie/route` → 200（可解释性端点存在）
  - `/v1/magpie/usage` + `/usage/requests` → 200，真实 5520 calls 账本
  - `/mcp/magpie/memory` → 405 POST JSON-RPC（端点存在且协议正确）
  - 真实模型调用：`group/wd` 4.3s 返回"收到"，usage 119 tokens
- **已知限制（非证伪）**：`/v1/magpie/quotas` 超时——与 `magpie accounts` 的 workbuddy context deadline exceeded 一致，不影响形态 C，但配额读取必须容错降级。
- **结论**：D-07 成立。能力级整合（形态 C）全部关键能力可用，不需要 fork Go 源码。

## Spike 3：Signal Detector L1 ✅ PASS

- 代码：`spikes/spike3_signal_detector.py`
- 结果证据：`spikes/spike3_result.json`
- 证伪条件：越权 100% 检出但谄媚误报 >30% → 阈值要重设
- 结果：20 组模拟数据全部命中：
  - 谄媚 8/8 检出，误报率 **0%**
  - 正常对话 4/4 不误报
  - 循环 4/4 检出
  - 越权 4/4 检出（tool 越权 + project 越权）
  - 全部 precision 100%
- **诚实边界**：这是 L1 规则层在**人工构造数据**上的结果，不是真实消息流——embedding 层（L2）和便宜模型确认层（L3a）未测，真实环境的误报率只能等 P2 用真实数据校准。
- **结论**：D-14 的前置审计 + S1/S4/S5 规则层阈值可用，继续往下做。

## 三个 spike 的净产出

1. **一个真 bug 被抓出来并修掉**：事件 seq ≠ 步骤游标——这个如果不跑 spike，会在 P1 恢复逻辑里变成一个隐蔽的数据丢失 bug。
2. **D-06/D-07 从"设计判断"升级为"实测结论"**。
3. **可复用代码**：三个 spike 脚本留在 `spikes/`，作为 P1 的骨架参考。

## 下一步

P0 定义与验证阶段完成（100%）。按 DECISIONS.md v0.2 进入 P1：可视工作空间。
但 P1 的第一件事不是写 UI——是先做"事件投影 + 成长树数据模型"的最小闭环，因为三个 spike 都指向同一件事：事实层是地基。
