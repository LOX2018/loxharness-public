"""
P1 Project Registry: 五维隔离 + 四层权限交集
维度: 身份(project_id) / 数据(强制过滤) / 工作区(独立目录) / 执行(允许集) / 资源(模型组+预算)
配置继承: 系统 -> 项目 -> 角色 -> 任务, 交集, 默认拒绝
"""
import os, json, sqlite3
from datetime import datetime, timezone

def now(): return datetime.now(timezone.utc).isoformat()

class IsolationError(Exception): pass

class ProjectRegistry:
    def __init__(self, db_path, workspace_root):
        self.db = sqlite3.connect(db_path, isolation_level=None, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.root = os.path.abspath(workspace_root)
        os.makedirs(self.root, exist_ok=True)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY, name TEXT, domain TEXT, kind TEXT DEFAULT 'real',
            status TEXT DEFAULT 'active', created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS policies (
            scope TEXT NOT NULL, scope_id TEXT NOT NULL, layer TEXT NOT NULL,
            allow_tools TEXT, allow_models TEXT, budget_cap INTEGER NOT NULL,
            PRIMARY KEY(scope,scope_id,layer)
        );
        """)
        # 系统层 = 可用资源目录(上限), 不写死空集; 未配置层不参与交集, 全未配置才默认拒绝
        # 若要显式收紧系统上限, 用 configure_system_limits()

    def _set_policy(self, scope, sid, layer, tools, models, budget):
        self.db.execute("INSERT INTO policies VALUES(?,?,?,?,?,?) "
                        "ON CONFLICT(scope,scope_id,layer) DO UPDATE SET allow_tools=excluded.allow_tools, "
                        "allow_models=excluded.allow_models, budget_cap=excluded.budget_cap",
                        (scope,sid,layer,
                         json.dumps(sorted(tools)) if tools is not None else None,
                         json.dumps(sorted(models)) if models is not None else None,
                         budget))

    def create_project(self, pid, name, domain, kind='real'):
        self.db.execute("INSERT INTO projects VALUES(?,?,?,?,?,?)",(pid,name,domain,kind,'active',now()))
        ws = self.workspace_path(pid)
        os.makedirs(ws, exist_ok=True)
        # 项目层策略: 继承系统默认(空), 可后续授权
        self._set_policy('project',pid,'project',None,{'group/wd','group/zl'},1_000_000)
        return ws

    def workspace_path(self, pid):
        return os.path.join(self.root, pid)

    def resolve_path(self, pid, rel_path):
        """工作区隔离: 拒绝路径穿越和符号链接逃逸"""
        if not self.project_exists(pid):
            raise IsolationError(f'project not found: {pid}')
        base = self.workspace_path(pid)
        target = os.path.realpath(os.path.join(base, rel_path))
        if not (target == os.path.realpath(base) or target.startswith(os.path.realpath(base) + os.sep)):
            raise IsolationError(f'path traversal blocked: {rel_path}')
        return target

    def project_exists(self, pid):
        return self.db.execute("SELECT 1 FROM projects WHERE id=?", (pid,)).fetchone() is not None

    def set_role_policy(self, pid, role, tools, models, budget):
        if not self.project_exists(pid): raise IsolationError('project not found')
        self._set_policy('role', f'{pid}:{role}', 'role', set(tools), set(models), budget)

    def set_task_policy(self, pid, role, task, tools, models, budget):
        self._set_policy('task', f'{pid}:{role}:{task}', 'task', set(tools), set(models), budget)

    def effective_policy(self, pid, role=None, task=None):
        """四层交集, 默认拒绝"""
        layers = [('system','*')]
        if pid: layers.append(('project',pid))
        if role: layers.append(('role',f'{pid}:{role}'))
        if task: layers.append(('task',f'{pid}:{role}:{task}'))
        rows = []
        for scope, sid in layers:
            r = self.db.execute("SELECT allow_tools,allow_models,budget_cap FROM policies "
                                "WHERE scope=? AND scope_id=?",(scope,sid)).fetchone()
            if not r:
                # system 层无记录=未设上限,跳过; 其余被显式指定但未配置 -> 默认拒绝
                if scope != 'system': rows.append((set(),set(),0))
                continue
            tools = set(json.loads(r[0])) if r[0] is not None else None
            models = set(json.loads(r[1])) if r[1] is not None else None
            # 空集 = 该层未配置, 不参与交集 (不是否决)
            if r[0] is None and r[1] is None and r[2]==0: continue
            if r[0] is not None: rows.append((tools,None,r[2]))
            if r[1] is not None: rows.append((None,models,r[2]))
            if r[0] is None and r[1] is None and r[2]>0: rows.append((None,None,r[2]))
        if not rows: return {'tools':set(),'models':set(),'budget':0}
        tool_sets = [r[0] for r in rows if r[0] is not None]
        model_sets = [r[1] for r in rows if r[1] is not None]
        tools = set.intersection(*tool_sets) if tool_sets else set()
        models = set.intersection(*model_sets) if model_sets else set()
        budget = min(r[2] for r in rows if r[2] > 0) if any(r[2]>0 for r in rows) else 0
        # 拒绝态: 任一维度空集(显式拒绝或未配置角色) => 无预算可用
        if not tools or not models: budget = 0
        return {'tools':tools,'models':models,'budget':budget}

    def check_access(self, pid, role, tool, model, task=None):
        eff = self.effective_policy(pid, role, task)
        violations = []
        if tool not in eff['tools']: violations.append('TOOL_NOT_ALLOWED')
        if model not in eff['models']: violations.append('MODEL_NOT_ALLOWED')
        if violations: raise IsolationError(','.join(violations))
        return eff

    def assert_project_scope(self, event_project_id, queried_project_id):
        """数据隔离: 任何查询必须带 project_id 且匹配"""
        if event_project_id != queried_project_id:
            raise IsolationError(f'CROSS_PROJECT: {event_project_id} != {queried_project_id}')

    def close(self): self.db.close()
