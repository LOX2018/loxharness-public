"""
P1 事实层: 成长树投影器 (只读投影, 不是事实源)
节点类型: seed/root/trunk/branch/bud/leaf/fruit
硬规则: 叶片只给 accepted 且通过 review 的 delivery; 内部活动不长叶; 假设证伪使下游失效
节点详情9问: 做什么/为什么/谁负责/验收条件/阻碍/产物/结论/下一步/原始记录入口
"""
from event_store import EVENT_KINDS

NINE_FIELDS = ['做什么','为什么','谁负责','验收条件','阻碍','产物','结论','下一步','原始记录入口']

class GrowthTreeProjector:
    def __init__(self, store, project_id):
        self.store = store
        self.project_id = project_id
        self.nodes = {}   # entity_id -> node
        self.invalidated = set()
        self._invalid_cascade()

    def _invalid_cascade(self):
        """假设证伪 -> 反查 premise refs -> 下游 premise_invalidated (走查 GB-4)
        关键: 失效带 seq 边界——证伪之后的新版本(rework)必须解除失效。
        """
        evs = self.store.events(self.project_id)
        self.invalid_after = {}   # entity_id -> falsified_seq
        for e in evs:
            p = e['payload']
            if e['kind']=='premise_invalidated':
                for ref in p.get('refs', []):
                    self.invalid_after[ref] = min(self.invalid_after.get(ref, 10**9), e['seq'])
            if e['kind']=='assumption_falsified' and p.get('refs'):
                for ref in p['refs']:
                    self.invalid_after[ref] = min(self.invalid_after.get(ref, 10**9), e['seq'])

    def project(self):
        evs = self.store.events(self.project_id)
        for e in evs:
            kind = e['kind']
            spec = EVENT_KINDS.get(kind)
            if not spec: continue
            node_type = spec[2]
            p = e['payload']
            eid = e['entity_id']
            if not eid: continue
            if eid not in self.nodes:
                if not node_type:
                    continue   # 不创建新节点: 该 kind 无节点类型且实体还不存在
                self.nodes[eid] = {
                    'id': eid, 'type': node_type, 'events': [],
                    'status': 'active', 'fields': {f: None for f in NINE_FIELDS},
                    'leaf_eligible': False,
                }
            n = self.nodes[eid]
            n['events'].append(e['seq'])
            # 字段映射
            if kind == 'goal_received':
                n['fields']['做什么'] = p['text']; n['fields']['为什么'] = '用户目标'
            elif kind == 'assumption_created':
                n['fields']['做什么'] = p['statement']; n['fields']['为什么'] = p.get('basis'); n['fields']['状态'] = '假设'
            elif kind == 'assumption_falsified':
                n['fields']['结论'] = '已证伪'; n['status'] = 'invalidated'; n['fields']['阻碍'] = p.get('evidence')
            elif kind == 'work_item_created':
                n['fields']['做什么'] = p['title']; n['fields']['谁负责'] = p.get('assignee')
            elif kind == 'run_started':
                n['fields']['谁负责'] = p.get('role')
            elif kind == 'artifact_version_created':
                n['fields']['产物'] = f"v{p['version']}@{p['hash'][:8]}"
            elif kind == 'review.verdict':
                n['fields']['验收条件'] = p['verdict']
                if p['verdict'] in ('approved','approved_with_risks'): n['leaf_eligible'] = True
            elif kind == 'accepted':
                n['status'] = 'accepted'
                if n['leaf_eligible']:
                    # 返工版本在证伪之后 -> 解除失效, 才能长叶
                    inv_seq = self.invalid_after.get(eid, -1)
                    if inv_seq >= 0 and e['seq'] < inv_seq:
                        n['fields']['阻碍'] = f'前提证伪于seq{inv_seq}, 该版本已失效'
                    else:
                        n['type'] = 'leaf'
                        n['invalidated_by'] = None
            elif kind == 'released':
                n['type'] = 'fruit'
            elif kind == 'experience_registered':
                n['fields']['下一步'] = f"体验入口:{p['template']}"
            elif kind == 'user_feedback':
                n['fields']['结论'] = p['verdict']
            n['fields']['原始记录入口'] = f"events:{','.join(map(str,n['events'][:5]))}"
        # 级联失效: 仅当节点没有在失效点之后 re-accept 才置失效
        for eid, inv_seq in self.invalid_after.items():
            if eid not in self.nodes: continue
            n = self.nodes[eid]
            later_accepted = any(
                e['kind']=='accepted' and e['entity_id']==eid and e['seq']>inv_seq
                for e in evs)
            if later_accepted and n['type']=='leaf':
                n['status'] = 'accepted'   # 返工解除失效
            elif n['type'] != 'leaf':
                n['status'] = 'premise_invalidated'
        return self.nodes

    def summary(self):
        out = {}
        for eid, n in self.nodes.items():
            out[eid] = {'type': n['type'], 'status': n['status'],
                        'label': n['fields']['做什么'] or n['fields']['产物'] or eid}
        return out

    def node_detail(self, eid):
        n = self.nodes.get(eid)
        if not n: return None
        return {k: n['fields'].get(k) for k in NINE_FIELDS} | {'状态': n['status'], '节点类型': n['type']}
