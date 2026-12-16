"""에이펙스 프로 컨트롤러 글의 숫자 다시 세기: python3 tools/report_apexpad.py"""
import json, os, re, collections
C = collections.Counter
A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'players.json')))['apexlegends']
def yr(d):
    m = re.match(r'20\d\d', str(d or '')); return int(m.group()) if m else 0
K = 'Controller settings table'; M = 'Mouse settings table'
def curve(v):
    v = (v or '').lower(); return '리니어' if v.startswith('linea') else '클래식' if v == 'classic' else '스테디' if v == 'steady' else None
def latest(p):
    """가장 최근 기록이 패드인지 마우스인지 (둘 다 있으면 날짜가 늦은 쪽)"""
    a, b = p['set'].get(K), p['set'].get(M)
    if a and b: return ('패드', a) if str(a.get('date')) >= str(b.get('date')) else ('마우스', b)
    return ('패드', a) if a else ('마우스', b) if b else (None, None)
P = [(p, p['set'][K]) for p in A if K in p['set']]
if __name__ == '__main__':
    print('에이펙스', len(A), '패드', len(P), '마우스', sum(M in p['set'] for p in A), '둘 다', [(p['id'], p['set'][K]['date'], p['set'][M]['date']) for p, v in P if M in p['set']])
    L = [latest(p) for p in A]
    for y in range(2020, 2027): print(y, C(k for k, v in L if k and yr(v.get('date')) == y))
    R = [(k, v) for k, v in L if k]
    for lab, f in (('전체', lambda y: True), ('2021~23', lambda y: y <= 2023), ('2024', lambda y: y == 2024), ('2025~26', lambda y: y >= 2025), ('2026', lambda y: y == 2026)):
        T = [(p, v) for p, v in P if f(yr(v['date']))]; n = len(T)
        print('\n##', lab, n, '/ 입력장치', C(k for k, v in R if f(yr(v.get('date')))))
        for k in ('sensitivity', 'sensitivityads', 'lookdeadzone', 'movementdeadzone', 'inverted'): print('  ', k, C(v.get(k) for p, v in T).most_common())
        print('   curve', C(curve(v.get('responsecurve')) for p, v in T).most_common())
        print('   조합', C((v['sensitivity'], v['sensitivityads'], curve(v['responsecurve'])) for p, v in T).most_common(10))
        print('   조합+보는데드존', C((v['sensitivity'], v['sensitivityads'], curve(v['responsecurve']), v.get('lookdeadzone')) for p, v in T).most_common(6))
        for c in ('리니어', '클래식'): print('  ', c, 'ADS', C(v['sensitivityads'] for p, v in T if curve(v['responsecurve']) == c).most_common(), '데드존', C(v.get('lookdeadzone') for p, v in T if curve(v['responsecurve']) == c).most_common())
        for s in ('monitor', 'headset'): print('  ', s, sum(bool(p['hw'].get(s + '-model')) for p, v in T), C((p['hw'].get(s + '-brand', '') + ' ' + p['hw'].get(s + '-model', '')).strip() for p, v in T if p['hw'].get(s + '-model')).most_common(9))
        print('   해상도', C((p['hw'].get('w'), p['hw'].get('h')) for p, v in T).most_common(5), '주사율', C(p['hw'].get('refresh-rate') for p, v in T if p['hw'].get('refresh-rate')))
    print('\n기종', [(p['id'], p['team'], p['status'], v['date'], v['controller']) for p, v in P if v.get('controller')])
    print('나라', C(p['country'] for p, v in P).most_common(10), C((p['country'], latest(p)[0]) for p in A if 'Korea' in p['country']))
    print('2026 명단', [(p['id'], p['team'], p['country'], v['date'], v['sensitivity'], v['sensitivityads'], v['responsecurve'], v.get('lookdeadzone')) for p, v in P if yr(v['date']) == 2026])
