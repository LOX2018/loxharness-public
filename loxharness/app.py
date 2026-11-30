"""
loxharness P1 Repo 骨架: FastAPI 装配
只装配, 不实现业务逻辑: 项目/事件/成长树/隔离 四个领域通过依赖注入挂接
"""
import os, sys, tempfile
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'p1'))
from event_store import EventStore, EVENT_KINDS
from projection import GrowthTreeProjector
from project_registry import ProjectRegistry, IsolationError

DATA_DIR = os.environ.get('LOXHARNESS_DATA', os.path.join(os.path.dirname(__file__), '..', '.data'))
os.makedirs(DATA_DIR, exist_ok=True)

class State:
    reg = None; store = None
state = State()

@asynccontextmanager
async def lifespan(app):
    state.reg = ProjectRegistry(os.path.join(DATA_DIR,'reg.db'), os.path.join(DATA_DIR,'ws'))
    state.store = EventStore(os.path.join(DATA_DIR,'events.db'))
    # 开发种子: 两个项目
    for pid, name, domain in [('demo-sw','阅读清单','software-delivery'),('demo-rs','竞品调研','research')]:
        if not state.reg.project_exists(pid):
            state.reg.create_project(pid,name,domain)
    yield
    state.reg.close(); state.store.close()

app = FastAPI(title='loxharness P1', version='0.1.0', lifespan=lifespan)

class EventIn(BaseModel):
    actor: str
    kind: str
    payload: dict
    entity_id: str | None = None
    correlation_id: str | None = None
    causation_id: int | None = None
    evidence_refs: list | None = None

@app.get('/api/health')
def health(): return {'status':'ok','phase':'P1'}

@app.get('/api/projects')
def projects():
    rows = state.reg.db.execute('SELECT id,name,domain,kind,status FROM projects').fetchall()
    return [dict(zip(['id','name','domain','kind','status'],r)) for r in rows]

@app.get('/api/kinds')
def kinds():
    return {k:{'required':v[0],'actors':sorted(v[1]),'node':v[2]} for k,v in EVENT_KINDS.items()}

@app.post('/api/projects/{pid}/events')
def append_event(pid: str, ev: EventIn):
    if not state.reg.project_exists(pid): raise HTTPException(404,'project not found')
    try:
        seq = state.store.append(pid, ev.actor, ev.kind, ev.payload, ev.entity_id,
                                 ev.correlation_id, ev.causation_id, ev.evidence_refs)
    except ValueError as e: raise HTTPException(400, str(e))
    return {'seq':seq}

@app.get('/api/projects/{pid}/events')
def list_events(pid: str, after_seq: int = 0):
    return state.store.events(pid, after_seq)

@app.get('/api/projects/{pid}/tree')
def growth_tree(pid: str):
    if not state.reg.project_exists(pid): raise HTTPException(404,'project not found')
    t = GrowthTreeProjector(state.store, pid)
    nodes = t.project()
    return {eid:{'type':n['type'],'status':n['status'],'fields':n['fields'],'events':n['events']}
            for eid,n in nodes.items()}

@app.get('/api/projects/{pid}/tree/{eid}')
def node_detail(pid: str, eid: str):
    t = GrowthTreeProjector(state.store, pid)
    t.project()
    d = t.node_detail(eid)
    if not d: raise HTTPException(404,'node not found')
    return d

@app.get('/api/projects/{pid}/policy/{role}')
def effective_policy(pid: str, role: str, task: str | None = None):
    try: return state.reg.effective_policy(pid, role, task) | {'tools':sorted(state.reg.effective_policy(pid,role,task)['tools']),'models':sorted(state.reg.effective_policy(pid,role,task)['models'])}
    except IsolationError as e: raise HTTPException(403,str(e))
