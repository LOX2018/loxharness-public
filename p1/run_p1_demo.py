"""
P1 最小闭环验证: 事件写入 -> 成长树投影 -> 节点9问 -> 证据链溯源
模拟一个真实项目: 用户提目标 -> 假设 -> 证伪 -> 返工 -> 评审 -> 体验 -> 验收
"""
import os, json, sys
from event_store import EventStore
from projection import GrowthTreeProjector, NINE_FIELDS

DB = os.path.join(os.path.dirname(__file__), 'p1_demo.db')
if os.path.exists(DB): os.remove(DB)
s = EventStore(DB)
P = 'proj-001'

# 1. 目标 (种子)
s.append(P,'user','goal_received',{'text':'为自媒体账号做内容日历工具'},entity_id='goal-1')
s.append(P,'supervisor','mode_routed',{'mode':'project','score':5})
s.append(P,'supervisor','project_created',{'name':'内容日历','domain':'software-delivery'})
# 2. 假设 (根系) - 编造的假前提
a1 = s.append(P,'supervisor','assumption_created',
    {'statement':'用户每周发布3篇','basis':'无(编造)'}, entity_id='assumption-1')
# 3. 工作项 (分枝) + 执行 (嫩芽)
s.append(P,'planner','work_item_created',{'title':'内容策略设计','kind':'delivery','assignee':'design-lead'},
         entity_id='wi-strategy')
s.append(P,'scheduler','run_started',{'run_id':'r1','role':'design-lead'},entity_id='wi-strategy')
# 4. 评审发现前提造假 -> 证伪 + 级联失效 (走查 GB-4 修补)
s.append(P,'redteam','challenge_created',{'claim':'每周3篇无E1证据','severity':'blocking'})
s.append(P,'reviewer','assumption_falsified',
         {'assumption_id':'assumption-1','evidence':'no tool_receipt found'},entity_id='assumption-1')
s.append(P,'reviewer','premise_invalidated',
         {'assumption_id':'assumption-1','refs':['wi-strategy']},entity_id='wi-strategy')
# 5. 返工 -> 新产物 -> 评审通过 -> 体验 -> 验收
s.append(P,'agent','artifact_version_created',{'version':2,'hash':'abc123def456'},entity_id='wi-strategy')
s.append(P,'reviewer','review.verdict',{'verdict':'approved','reviewer_role':'tech'},entity_id='wi-strategy')
s.append(P,'reviewer','reality_check_completed',{'result':'pass','method':'user_trial'})
s.append(P,'supervisor','experience_registered',{'artifact_version':2,'template':'prototype'},entity_id='wi-strategy')
s.append(P,'user','user_feedback',{'artifact_version':2,'verdict':'accept'},entity_id='wi-strategy')
s.append(P,'supervisor','accepted',{'artifact_version':2},entity_id='wi-strategy')
# 6. 内部活动(不该长叶)
s.append(P,'scheduler','run_started',{'run_id':'r2','role':'researcher'},entity_id='explore-only')

# 投影
tree = GrowthTreeProjector(s, P)
nodes = tree.project()
summary = tree.summary()

print('=== 成长树投影 ===')
for eid, n in summary.items():
    print(f"  {eid:18} type={n['type']:8} status={n['status']:20} {n['label'][:30]}")

# 验证1: 假设证伪级联失效
a1_status = nodes['assumption-1']['status']
wi_status = nodes['wi-strategy']['status']
print(f'\n验证1 假设证伪级联: assumption={a1_status}, work_item={wi_status}')
v1 = a1_status=='invalidated' and wi_status=='accepted'  # 返工后解除失效才是对的

# 验证2: 只有 accepted delivery 长叶, 内部活动不长叶
leaf_types = [eid for eid,n in nodes.items() if n['type']=='leaf']
explore_type = nodes['explore-only']['type']
print(f'验证2 叶片: {leaf_types} | 内部活动类型={explore_type}')
v2 = leaf_types==['wi-strategy'] and explore_type=='bud'

# 验证3: 节点9问全覆盖
d = tree.node_detail('wi-strategy')
missing = [f for f in NINE_FIELDS if f not in d]
print(f'验证3 节点9问字段: {len(NINE_FIELDS)}个, 缺失={missing}')
print(f'  做什么={d["做什么"]} | 谁负责={d["谁负责"]} | 产物={d["产物"]} | 结论={d["结论"]}')
v3 = not missing

# 验证4: 事件链可溯源
evs = s.events(P)
chain_ok = all(e['causation_id'] is None or e['causation_id'] < e['seq'] for e in evs)
print(f'验证4 事件链: {len(evs)}条事件, 因果序合法={chain_ok}')
v4 = chain_ok and len(evs)>=15

# 验证5: 事实与事件同事务 (facts表)
facts = s.conn.execute("SELECT COUNT(*) FROM facts").fetchone()[0]
print(f'验证5 事实记录: {facts}条 (本demo未写fact, 由spike1验证过同事务)')

ok = v1 and v2 and v3 and v4
print(f'\nP1 最小闭环: {"PASS" if ok else "FAIL"}')
with open(os.path.join(os.path.dirname(__file__),'p1_demo_result.json'),'w',encoding='utf-8') as f:
    json.dump({'summary':summary,'detail':d,'checks':{'v1':v1,'v2':v2,'v3':v3,'v4':v4},'pass':ok},f,ensure_ascii=False,indent=2)
s.close()
sys.exit(0 if ok else 1)
