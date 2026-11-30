"""
P1 事实层: Event Store + EventKind 目录 + 事实/事件同事务
来源: architecture-battle-report GA-2 (EventKind 缺失) + six-round-deep-dive 轮4 (补8种)
"""
import sqlite3, json
from datetime import datetime, timezone

# EventKind 目录: kind -> (必填 payload 字段, 合法 actor 集合, 节点类型)
# 节点类型: seed/root/trunk/branch/bud/leaf/fruit/None(不投影)
EVENT_KINDS = {
    # 目标与结构
    'goal_received':        (['text'],            {'user'},           'seed'),
    'mode_routed':          (['mode','score'],    {'supervisor'},     None),
    'project_created':      (['name','domain'],   {'supervisor'},     None),
    'roster_compiled':      (['roles'],           {'role_compiler'},  None),
    'plan_created':         (['items'],           {'planner'},        None),
    'work_item_created':    (['title','kind'],    {'planner'},        'branch'),
    # 证据与假设 (补8种中的4种)
    'assumption_created':   (['statement','basis'],{'supervisor'},    'root'),
    'assumption_falsified': (['assumption_id','evidence'],{'reviewer'},'root'),
    'evidence_added':       (['level','source_ref'],{'agent'},        'root'),
    'reality_check_completed':(['result','method'], {'reviewer'},     None),  # 补
    # 执行
    'run_started':          (['run_id','role'],    {'scheduler'},      'bud'),
    'tool.receipt':         (['tool','exit_code'], {'agent'},          None),
    'artifact_version_created':(['version','hash'],{'agent'},         None),
    'model.degraded':       (['from','to','reason'],{'gateway'},      None),  # 轮2新发现
    # 评审
    'review.requested':     (['artifact_version'], {'scheduler'},     None),
    'review.verdict':       (['verdict','reviewer_role'],{'reviewer'},None),
    'challenge_created':    (['claim','severity'], {'redteam'},       None),
    'premise_invalidated':  (['assumption_id','refs'],{'reviewer'},   None),  # 补
    # 体验与交互 (补8种中的4种)
    'experience_registered':(['artifact_version','template'],{'supervisor'},None),  # 补
    'user_interaction_queued':(['question','type'],{'supervisor'},    None),  # 补
    'user_interaction_answered':(['answer','ref'],{'user'},           None),  # 补
    'user_feedback':        (['artifact_version','verdict'],{'user'}, None),
    'accepted':             (['artifact_version'],{'supervisor'},     'leaf'),
    'released':             (['version'],          {'supervisor'},     'fruit'),
}

def now():
    return datetime.now(timezone.utc).isoformat()

class EventStore:
    def __init__(self, path):
        self.conn = sqlite3.connect(path, isolation_level=None, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=FULL")
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT NOT NULL,
            ts TEXT NOT NULL,
            actor TEXT NOT NULL,
            kind TEXT NOT NULL,
            entity_id TEXT,
            correlation_id TEXT,
            causation_id INTEGER,
            payload TEXT NOT NULL,
            evidence_refs TEXT NOT NULL DEFAULT '[]',
            schema_version INTEGER NOT NULL DEFAULT 1
        );
        CREATE INDEX IF NOT EXISTS idx_ev_project_seq ON events(project_id, seq);
        CREATE TABLE IF NOT EXISTS facts (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            kind TEXT NOT NULL,
            data TEXT NOT NULL,
            event_seq INTEGER NOT NULL,
            updated_at TEXT NOT NULL
        );
        """)

    def append(self, project_id, actor, kind, payload, entity_id=None,
               correlation_id=None, causation_id=None, evidence_refs=None,
               fact=None):
        """事实变更与事件同事务。fact=(id, kind, data) 可选。"""
        spec = EVENT_KINDS.get(kind)
        if not spec:
            raise ValueError(f"unknown kind: {kind}")
        required, allowed_actors, _ = spec
        missing = [k for k in required if k not in payload]
        if missing: raise ValueError(f"{kind} missing payload: {missing}")
        if actor not in allowed_actors:
            raise ValueError(f"{kind} actor {actor} not allowed")
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            cur = self.conn.execute(
                "INSERT INTO events(project_id,ts,actor,kind,entity_id,correlation_id,causation_id,payload,evidence_refs,schema_version) "
                "VALUES(?,?,?,?,?,?,?,?,?,1)",
                (project_id, now(), actor, kind, entity_id, correlation_id, causation_id,
                 json.dumps(payload, ensure_ascii=False), json.dumps(evidence_refs or [])))
            seq = cur.lastrowid
            if fact:
                fid, fkind, fdata = fact
                self.conn.execute(
                    "INSERT INTO facts(id,project_id,kind,data,event_seq,updated_at) VALUES(?,?,?,?,?,?) "
                    "ON CONFLICT(id) DO UPDATE SET data=excluded.data, event_seq=excluded.event_seq, updated_at=excluded.updated_at",
                    (fid, project_id, fkind, json.dumps(fdata, ensure_ascii=False), seq, now()))
            self.conn.execute("COMMIT")
        except Exception:
            self.conn.execute("ROLLBACK")
            raise
        return seq

    def events(self, project_id, after_seq=0):
        rows = self.conn.execute(
            "SELECT * FROM events WHERE project_id=? AND seq>? ORDER BY seq", (project_id, after_seq)).fetchall()
        cols = ['seq','project_id','ts','actor','kind','entity_id','correlation_id','causation_id','payload','evidence_refs','schema_version']
        out = []
        for r in rows:
            d = dict(zip(cols, r))
            d['payload'] = json.loads(d['payload'])
            d['evidence_refs'] = json.loads(d['evidence_refs'])
            out.append(d)
        return out

    def close(self):
        self.conn.close()
