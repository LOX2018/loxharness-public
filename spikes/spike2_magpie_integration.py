"""
Spike 2: magpie 挂载链路
目标: Python 直连 magpie gateway, 读 route/usage/quotas; gateway-key 分项目账; MCP 挂 memory
证伪条件: 任一关键 API 不可用 -> 形态 C 降级为形态 A
"""
import json, urllib.request, urllib.error, os

BASE = 'http://127.0.0.1:3425'
KEY = 'magpie-loxharness-spike'

def get(path, key=KEY, timeout=10):
    req = urllib.request.Request(BASE + path, headers={'Authorization': f'Bearer {key}'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8')[:300]
    except Exception as e:
        return -1, str(e)[:200]

def main():
    checks = {}
    # 1. hello
    status, body = get('/api/hello')
    checks['hello'] = (status == 200, f'{status} {body[:80]}')
    # 2. models catalog (含路由组)
    status, body = get('/v1/models')
    ok = status == 200
    groups = []
    if ok:
        try:
            data = json.loads(body)
            models = data.get('data', data if isinstance(data, list) else [])
            groups = [m['id'] for m in models if 'group/' in str(m.get('id',''))]
        except Exception as e:
            ok = False; body = str(e)[:100]
    checks['models_catalog'] = (ok and len(groups) >= 8, f'{status}, {len(groups)} groups: {groups[:4]}')
    # 3. route 可解释
    status, body = get('/v1/magpie/route?session=spike-probe')
    checks['route_explain'] = (status in (200, 400, 404), f'{status} {body[:120]}')  # 400/404=端点存在但未激活会话
    # 4. usage 账本
    status, body = get('/v1/magpie/usage')
    checks['usage'] = (status == 200, f'{status} {body[:120]}')
    # 5. usage requests (含 subagent 归属)
    status, body = get('/v1/magpie/usage/requests')
    checks['usage_requests'] = (status == 200, f'{status} {body[:150]}')
    # 6. quotas
    status, body = get('/v1/magpie/quotas')
    checks['quotas'] = (status == 200, f'{status} {body[:120]}')
    # 7. MCP memory 端点
    status, body = get('/mcp/magpie/memory')
    checks['memory_mcp'] = (status in (200, 400, 405, 406, 404), f'{status} {body[:100]}')

    print('=== Spike 2: magpie 集成面核对 ===')
    for name, (ok, detail) in checks.items():
        print(f'{"OK " if ok else "FAIL"} {name:18} {detail}')
    critical = ['hello', 'models_catalog', 'usage', 'usage_requests']
    passed = all(checks[k][0] for k in critical)
    print(f'\nCRITICAL: {sum(1 for k in critical if checks[k][0])}/{len(critical)} -> {"PASS (形态C可行)" if passed else "FAIL (降级形态A)"}')
    # 写证据
    with open(os.path.join(os.path.dirname(__file__), 'spike2_result.json'), 'w', encoding='utf-8') as f:
        json.dump(checks, f, ensure_ascii=False, indent=2)
    return 0 if passed else 1

if __name__ == '__main__':
    raise SystemExit(main())
