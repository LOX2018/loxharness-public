"""
Spike 1: 自研执行循环最小骨架
目标: 事件+检查点同 SQLite 事务; 杀进程后恢复不重复执行
证伪条件: 崩溃注入 10 次, 出现 >=1 次重复执行或事件丢失 -> 方案要改
"""
import sqlite3, os, json, time, signal, sys, subprocess
from datetime import datetime, timezone

DB = os.path.join(os.path.dirname(__file__), 'spike1_test.db')

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    payload TEXT NOT NULL,
    ts TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS checkpoints (
    run_id TEXT PRIMARY KEY,
    last_seq INTEGER NOT NULL,
    next_step INTEGER NOT NULL,
    state TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tool_receipts (
    idempotency_key TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

def now():
    return datetime.now(timezone.utc).isoformat()

def init_db():
    if os.path.exists(DB): os.remove(DB)
    c = sqlite3.connect(DB)
    c.executescript(SCHEMA)
    c.commit(); c.close()

def connect():
    c = sqlite3.connect(DB, isolation_level=None)  # manual transactions
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=FULL")
    return c

def append_event(c, project_id, run_id, kind, payload):
    """事件写入: 调用者必须在事务中"""
    c.execute("INSERT INTO events(project_id,run_id,kind,payload,ts) VALUES(?,?,?,?,?)",
              (project_id, run_id, kind, json.dumps(payload), now()))
    return c.execute("SELECT last_insert_rowid()").fetchone()[0]

def save_checkpoint(c, run_id, last_seq, next_step, state):
    """检查点写入: 与事件同事务. next_step 是显式步骤游标, 与 event seq 分离"""
    c.execute("INSERT INTO checkpoints(run_id,last_seq,next_step,state,updated_at) VALUES(?,?,?,?,?) "
              "ON CONFLICT(run_id) DO UPDATE SET last_seq=excluded.last_seq, next_step=excluded.next_step, state=excluded.state, updated_at=excluded.updated_at",
              (run_id, last_seq, next_step, json.dumps(state), now()))

def execute_tool(c, run_id, tool_call_id, work):
    """幂等工具执行: 收据与事件同事务; 崩溃前后不重复执行副作用"""
    key = f"{run_id}:{tool_call_id}"
    row = c.execute("SELECT result FROM tool_receipts WHERE idempotency_key=?", (key,)).fetchone()
    if row:
        return json.loads(row[0]), True  # (result, was_cached)
    result = work()  # 副作用发生在这里
    c.execute("INSERT INTO tool_receipts(idempotency_key,run_id,result,created_at) VALUES(?,?,?,?)",
              (key, run_id, json.dumps(result), now()))
    append_event(c, 'p1', run_id, 'tool.receipt', {'tool_call_id': tool_call_id, 'result': result})
    return result, False

def run_worker(run_id, steps, crash_at=None):
    """模拟 worker: 每步 = 工具执行 + 事件 + 检查点, 同事务提交"""
    c = connect()
    cp = c.execute("SELECT last_seq,next_step,state FROM checkpoints WHERE run_id=?", (run_id,)).fetchone()
    start = cp[1] if cp else 0
    state = json.loads(cp[2]) if cp else {'done': []}
    try:
        for i in range(start, steps):
            if crash_at == i:
                os._exit(99)  # 硬崩溃, 模拟杀进程
            c.execute("BEGIN IMMEDIATE")
            try:
                result, cached = execute_tool(c, run_id, f'tc-{i}', lambda i=i: {'step': i, 'ts': now()})
                state['done'].append({'step': i, 'cached': cached})
                seq = append_event(c, 'p1', run_id, 'step.completed', {'step': i, 'seq_hint': i})
                save_checkpoint(c, run_id, seq, i + 1, state)
                c.execute("COMMIT")
            except Exception:
                c.execute("ROLLBACK")
                raise
    finally:
        c.close()

def verify():
    c = connect()
    runs = c.execute("SELECT run_id, last_seq, next_step FROM checkpoints").fetchall()
    total_events = c.execute("SELECT COUNT(*) FROM events WHERE kind='tool.receipt'").fetchone()[0]
    receipts = c.execute("SELECT COUNT(*) FROM tool_receipts").fetchone()[0]
    dups = c.execute("SELECT COUNT(*) FROM (SELECT project_id,run_id,kind,payload,COUNT(*) c FROM events WHERE kind='tool.receipt' GROUP BY project_id,run_id,kind,payload HAVING c>1)").fetchone()[0]
    c.close()
    return runs, total_events, receipts, dups

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv)>1 else 'test'
    if mode == 'init':
        init_db(); print('initialized')
    elif mode == 'crash':
        run_worker('crash-run', steps=10, crash_at=5)
    elif mode == 'resume':
        run_worker('crash-run', steps=10, crash_at=None)
    elif mode == 'verify':
        runs, ev, rc, dups = verify()
        done = json.loads(connect().execute("SELECT state FROM checkpoints WHERE run_id='crash-run'").fetchone()[0])['done']
        print(f'checkpoints={runs} tool_events={ev} receipts={rc} dup_events={dups}')
        print(f'completed_steps={[d["step"] for d in done]}')
        cached = [d['step'] for d in done if d['cached']]
        print(f'cached_reexecutions={cached}')
        ok = dups==0 and sorted(d['step'] for d in done)==list(range(10)) and ev==10 and rc==10
        print('PASS' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
