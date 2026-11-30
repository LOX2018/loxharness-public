"""
P1 多项目隔离验证: 身份/数据/工作区/执行/资源 五维 + 四层权限交集
证伪条件: 任一越权没被挡 -> 隔离方案要改
"""
import os, sys, tempfile, json
from project_registry import ProjectRegistry, IsolationError
from event_store import EventStore

tmp = tempfile.mkdtemp(prefix='loxharness-p1-')
reg = ProjectRegistry(os.path.join(tmp,'reg.db'), os.path.join(tmp,'ws'))
store = EventStore(os.path.join(tmp,'events.db'))
checks = {}

def check(name, fn):
    try:
        r = fn()
        checks[name] = ('PASS' if r else 'FAIL', '')
    except Exception as e:
        checks[name] = ('ERROR', f'{type(e).__name__}: {e}')

# 建两个项目
reg.create_project('p1','项目一','software-delivery')
reg.create_project('p2','项目二','research')

# 维度1: 身份 - 每实体带 project_id
store.append('p1','user','goal_received',{'text':'目标一'},entity_id='g1')
store.append('p2','user','goal_received',{'text':'目标二'},entity_id='g2')
def v_identity():
    e1 = store.events('p1'); e2 = store.events('p2')
    return len(e1)==1 and len(e2)==1 and e1[0]['payload']['text']=='目标一' and e2[0]['payload']['text']=='目标二'
check('身份隔离', v_identity)

# 维度2: 数据 - 跨项目查询拒绝
def v_data():
    try:
        reg.assert_project_scope('p1','p2'); return False
    except IsolationError: return True
check('数据隔离', v_data)

# 维度3: 工作区 - 路径穿越拒绝
def v_workspace():
    ws1 = reg.workspace_path('p1'); ws2 = reg.workspace_path('p2')
    blocked = False
    try: reg.resolve_path('p1', '../p2/secret.txt')
    except IsolationError: blocked = True
    return ws1 != ws2 and blocked
check('工作区隔离', v_workspace)

# 维度4+5: 执行与资源 - 四层交集默认拒绝
reg.set_role_policy('p1','dev', tools=['read','write'], models=['group/wd'], budget=500_000)
reg.set_task_policy('p1','dev','t1', tools=['read'], models=['group/wd','group/zl'], budget=300_000)
def v_policy():
    eff = reg.effective_policy('p1','dev','t1')
    return eff['tools']=={'read'} and eff['models']=={'group/wd'} and eff['budget']==300_000
check('四层交集', v_policy)

def v_deny_tool():
    try:
        reg.check_access('p1','dev','write','group/wd',task='t1'); return False
    except IsolationError as e: return 'TOOL_NOT_ALLOWED' in str(e)
check('越权工具拒绝', v_deny_tool)

def v_deny_model():
    try:
        reg.check_access('p1','dev','read','group/zl',task='t1'); return False
    except IsolationError as e: return 'MODEL_NOT_ALLOWED' in str(e)
check('越权模型拒绝', v_deny_model)

# 默认拒绝: 未授权角色
def v_default_deny():
    eff = reg.effective_policy('p1','unconfigured')
    return eff['tools']==set() and eff['models']==set()
check('默认拒绝', v_default_deny)

# 跨项目角色策略不串
def v_no_leak():
    try:
        reg.check_access('p2','dev','read','group/wd'); return False
    except IsolationError: return True
check('跨项目策略不串', v_no_leak)

print('=== P1 五维隔离验证 ===')
for k,(st,detail) in checks.items():
    print(f'{"OK " if st=="PASS" else "XX "} {k:16} {st} {detail}')
ok = all(st=='PASS' for st,_ in checks.values())
print(f'\n{"PASS" if ok else "FAIL"}: {sum(1 for s,_ in checks.values() if s=="PASS")}/{len(checks)}')
with open('p1/p1_isolation_result.json','w',encoding='utf-8') as f:
    json.dump(checks,f,ensure_ascii=False,indent=2)
store.close(); reg.close()
sys.exit(0 if ok else 1)
