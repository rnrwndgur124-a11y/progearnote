"""오버워치 역할군(탱커·딜러·지원)별 프로 장비·감도 집계 확인: python3 tools/report_ow_role.py"""
import sys, os, re, json, collections, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build, recent as RECENT
raw = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'players.json'), encoding='utf-8'))['overwatch']
RO = {}
for r in raw:
    toks = [t.strip().lower() for t in (r.get('role') or '').split(',') if t.strip()]
    pl = [t for t in toks if t in ('dps', 'tank', 'support', 'flex', 'flex support', 'flex dps', 'main support', 'main tank', 'hitscan', 'projectile', 'off tank', 'flex tank')]
    RO[r['id']] = (toks, pl)
def role(p):
    toks, pl = RO.get(p['id'], ([], []))
    m = {'dps': 'DPS', 'hitscan': 'DPS', 'projectile': 'DPS', 'flex dps': 'DPS', 'tank': 'Tank', 'main tank': 'Tank', 'off tank': 'Tank', 'flex tank': 'Tank', 'support': 'Support', 'flex support': 'Support', 'main support': 'Support'}
    s = {m[t] for t in pl if t in m}
    return s.pop() if len(s) == 1 else ('multi' if s else 'none')
ps = [p for p in build.load() if p['game'] == 'overwatch']
print('ow', len(ps), collections.Counter(role(p) for p in ps))
print('role tokens', collections.Counter(t for v in RO.values() for t in v[0]).most_common(30))
coach = lambda p: any(t in ('coach', 'head coach', 'analyst', 'manager', 'caster') for t in RO.get(p['id'], ([], []))[0])
new, old = RECENT.split(build, ps)
print('recent2y', len(new), collections.Counter(role(p) for p in new), 'coach-tagged', sum(coach(p) for p in new))
print('since', RECENT.since_txt(build))
R = ['Tank', 'DPS', 'Support']
for slot in ('mouse', 'keyboard', 'headset', 'pad', 'monitor'):
    for r in R:
        L = [p for p in new if role(p) == r]
        c = build.gear_counts(L, slot); t = sum(c.values())
        print(slot, r, t, c.most_common(5))
# 감도: 작년 이후 + 8~150cm
y = int(build.TODAY[:4]) - 1
for lab, cond in (('y>=%d' % y, lambda p: build.sens_year(p) >= y), ('y>=2024', lambda p: build.sens_year(p) >= 2024), ('all', lambda p: True)):
    for r in R:
        L = [p for p in ps if role(p) == r and p['set'].get('edpi') and cond(p) and 8 <= build.sens_cm(p) <= 150]
        if not L: continue
        e = sorted(p['set']['edpi'] for p in L); cm = sorted(build.sens_cm(p) for p in L)
        print('sens', lab, r, len(L), 'med', statistics.median(e), 'q1', e[len(e)//4], 'q3', e[len(e)*3//4], 'cm', round(statistics.median(cm),1),
              'dpi', collections.Counter(p['set'].get('dpi') for p in L).most_common(3), 'kr', sum(p['kr'] for p in L))
from scipy.stats import mannwhitneyu
def E(r, cond=lambda p: True):
    return [p for p in ps if role(p) == r and p['set'].get('edpi') and cond(p) and 8 <= build.sens_cm(p) <= 150]
print('--- 전체 기간 검정')
for a, b in (('Tank', 'DPS'), ('Tank', 'Support'), ('DPS', 'Support')):
    x = [p['set']['edpi'] for p in E(a)]; z = [p['set']['edpi'] for p in E(b)]
    print(a, b, mannwhitneyu(x, z).pvalue)
print('--- 코치 표시 뺀 경우')
for r in R:
    L = E(r, lambda p: not coach(p)); e = sorted(p['set']['edpi'] for p in L)
    print(r, len(L), statistics.median(e))
print('--- 확인 연도 구간')
for lo, hi in ((2016, 2019), (2020, 2022), (2023, 2026)):
    for r in R:
        L = E(r, lambda p: lo <= build.sens_year(p) <= hi); e = sorted(p['set']['edpi'] for p in L)
        if e: print(lo, hi, r, len(L), statistics.median(e), round(statistics.median(sorted(build.sens_cm(p) for p in L)), 1))
print('--- 한국/해외')
for r in R:
    for k in (True, False):
        L = E(r, lambda p: p['kr'] == k); e = sorted(p['set']['edpi'] for p in L)
        if e: print(r, 'kr' if k else 'world', len(L), statistics.median(e))
print('--- 한 바퀴 구간 분포')
for r in R:
    c = [build.sens_cm(p) for p in E(r)]
    print(r, len(c), 'under25', sum(x < 25 for x in c), '25-40', sum(25 <= x < 40 for x in c), '40+', sum(x >= 40 for x in c))
print('--- 줌 감도')
import sens_ow
for r in R:
    Z = [sens_ow.zoom(p) for p in ps if role(p) == r]; Z = [z for z in Z if z]
    print(r, len(Z), collections.Counter(round(z) for z in Z).most_common(5))
print('--- 마우스 무게·무선 (공식 사양 확인된 마우스, 전체 기간)')
for r in R:
    W = []; wl = 0
    for p in ps:
        if role(p) != r: continue
        g = p['gear'].get('mouse')
        x = build.MSPEC.get(build.skey(g['full'])) if g and g['full'] else None
        if x: W.append(x['g']); wl += x.get('conn', '').startswith('무선')
    print(r, len(W), round(statistics.mean(W), 1) if W else None, round(statistics.median(W), 1) if W else None, wl)
print('--- 마우스 사용 기록 수(전체 기간)')
for r in R:
    L = [p for p in ps if role(p) == r]; c = build.gear_counts(L, 'mouse'); t = sum(c.values())
    print(r, len(L), t, c.most_common(6))
    b = collections.Counter(build.norm(p['gear']['mouse']['brand']) for p in L if p['gear'].get('mouse') and p['gear']['mouse'].get('brand'))
    print('  brand', t, b.most_common(5))
print('--- 모니터 주사율')
for r in R:
    L = [p for p in ps if role(p) == r]
    hz = collections.Counter(re.sub(r'\D', '', str(p['set'].get('hz') or (p.get('hw') or {}).get('refresh-rate') or '')) for p in L)
    print(r, hz.most_common(6))
print('--- 기록 날짜 분포')
for r in R:
    L = [p for p in ps if role(p) == r]
    print(r, collections.Counter((p['date'] or '')[:4] for p in L).most_common(10))
print('--- 무게·무선 연도 구간별')
for lo, hi in ((2016, 2019), (2020, 2022), (2023, 2026)):
    for r in R:
        W = []; wl = 0
        for p in ps:
            if role(p) != r or not (p['date'][:4].isdigit() and lo <= int(p['date'][:4]) <= hi): continue
            g = p['gear'].get('mouse'); x = build.MSPEC.get(build.skey(g['full'])) if g and g['full'] else None
            if x: W.append(x['g']); wl += x.get('conn', '').startswith('무선')
        if W: print(lo, hi, r, len(W), round(statistics.mean(W), 1), wl)
x = [p['set']['edpi'] for p in E('Tank', lambda p: build.sens_year(p) >= 2023)]; z = [p['set']['edpi'] for p in E('DPS', lambda p: build.sens_year(p) >= 2023) + E('Support', lambda p: build.sens_year(p) >= 2023)]
print('2023+ tank vs others', len(x), len(z), mannwhitneyu(x, z).pvalue)
x = [p['set']['edpi'] for p in E('Tank', lambda p: not coach(p))]; z = [p['set']['edpi'] for p in E('DPS', lambda p: not coach(p)) + E('Support', lambda p: not coach(p))]
print('nocoach tank vs others', mannwhitneyu(x, z).pvalue)
print('multi/none', [(p['id'], RO[p['id']][0]) for p in ps if role(p) == 'multi'][:8])
# 탱커 2023+ 이름
for p in sorted(E('Tank', lambda p: build.sens_year(p) >= 2023), key=lambda p: p['set']['edpi']):
    print(' T', p['id'], p['team'], p['kr'], p['set'].get('dpi'), p['set'].get('sens'), p['set']['edpi'], p['set'].get('date'), round(build.sens_cm(p), 1))
print('--- 최근 2년 브랜드')
for slot in ('mouse', 'keyboard'):
    for r in R:
        L = [p for p in new if role(p) == r and p['gear'].get(slot, {}).get('full')]
        b = collections.Counter(build.norm(p['gear'][slot]['brand']) for p in L)
        print(slot, r, len(L), b.most_common(4))
print('--- 줌 기록 비율', [(r, sum(1 for p in ps if role(p) == r and sens_ow.zoom(p)), sum(1 for p in ps if role(p) == r)) for r in R])
print('--- DPI 비율 전체기간', [(r, len(E(r)), collections.Counter(p['set'].get('dpi') for p in E(r)).most_common(3)) for r in R])
x = [p['set']['edpi'] for p in E('DPS', lambda p: p['kr'])]; z = [p['set']['edpi'] for p in E('DPS', lambda p: not p['kr'])]
print('DPS kr vs world p', mannwhitneyu(x, z).pvalue)
print('quartiles', [(r, sorted(p['set']['edpi'] for p in E(r))[len(E(r))//4], sorted(p['set']['edpi'] for p in E(r))[len(E(r))*3//4]) for r in R])
print('cm q', [(r, round(statistics.median(build.sens_cm(p) for p in E(r)),1)) for r in R])
