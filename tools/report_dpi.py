"""프로 DPI 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_dpi.py
- 대상: FPS 다섯 게임(CS·발로란트·오버워치·에이펙스·레인보우식스) 선수 중 마우스 설정표 날짜가 2020년 이후이고 DPI가 적힌 기록
- 연도 = 설정표 확인 날짜 연도. 같은 선수는 한 번만(현재 판 기록 하나). 게임 안 같은 선수가 두 표를 가지면 첫 표
- 400·800·1600 과 그 밖 값으로 나눈다"""
import json, os, collections, statistics, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G = ('counterstrike', 'valorant', 'overwatch', 'apexlegends', 'rainbowsix')
def num(x):
    m = re.search(r'\d+(\.\d+)?', str(x or '').replace(',', ''));  return float(m.group()) if m else None
rows = []
for g in G:
    for p in D[g]:
        st = next((v for k, v in (p.get('set') or {}).items() if k.lower() == 'mouse settings table'), None)
        if not st: continue
        d = st.get('date') or ''; dpi = num(st.get('dpi'))
        if len(d) < 10 or not d[:4].isdigit() or d[:4] < '2020' or not dpi or dpi < 100 or dpi > 30000: continue
        rows.append(dict(g=g, y=d[:4], d=d, t=p['t'], dpi=int(dpi), kr=(p.get('country') or '') == 'South Korea',
                         hz=num(st.get('polling')), sens=num(st.get('sensitivity'))))
print('전체', len(rows), collections.Counter(r['g'] for r in rows))
def b(x): return x if x in (400, 800, 1600) else ('400미만' if x < 400 else ('401~799' if x < 800 else ('801~1599' if x < 1600 else '1601이상')))
K = ('400미만', 400, '401~799', 800, '801~1599', 1600, '1601이상')
def ci(k, n):
    p = k / n; e = 1.96 * math.sqrt(p * (1 - p) / n); return f'{p*100:.1f}%(±{e*100:.1f})'
Y = sorted(set(r['y'] for r in rows))
print('\n[전체] 연도 n', K)
for y in Y:
    rs = [r for r in rows if r['y'] == y]; c = collections.Counter(b(r['dpi']) for r in rs); n = len(rs)
    print(y, n, *[ci(c[k], n) for k in K], '중앙', statistics.median(r['dpi'] for r in rs), '| 게임', dict(collections.Counter(r['g'] for r in rs)))
for g in G:
    print('\n[%s]' % g)
    for y in Y:
        rs = [r for r in rows if r['y'] == y and r['g'] == g]; n = len(rs)
        if n < 15: print(y, n, '(적음)'); continue
        c = collections.Counter(b(r['dpi']) for r in rs)
        print(y, n, *[f'{k}:{c[k]*100/n:.0f}%' for k in K if c[k]])
R = [r for r in rows if r['d'] >= '2024-12-01']
print('\n2024-12 이후', len(R), collections.Counter(r['g'] for r in R))
c = collections.Counter(r['dpi'] for r in R); print('값 상위', c.most_common(12))
for g in G:
    rs = [r for r in R if r['g'] == g]; c = collections.Counter(r['dpi'] for r in rs); n = len(rs)
    print(g, n, [(k, v, f'{v*100/n:.0f}%') for k, v in c.most_common(5)])
print('한국 2024-12 이후', [(r['g'], r['t'], r['dpi']) for r in R if r['kr']])
# 1600 이상 2024-12 이후 폴링
hi = [r for r in R if r['dpi'] >= 1600]; lo = [r for r in R if r['dpi'] <= 800]
for nm, rs in (('1600이상', hi), ('800이하', lo)):
    hz = [r['hz'] for r in rs if r['hz']]; print(nm, len(rs), '폴링 기록', len(hz), '4000Hz+', sum(1 for h in hz if h >= 4000))
dd = collections.Counter((r['g'], r['d']) for r in R); print('같은 날 많은', dd.most_common(5))
print('\n[게임 같은 무게로 평균(5게임 각 20%)] 연도 400 800 1600 1601이상')
for y in Y:
    v = collections.defaultdict(float)
    for g in G:
        rs = [r for r in rows if r['y'] == y and r['g'] == g]; n = len(rs)
        for k in (400, 800, 1600, '1601이상'): v[k] += sum(1 for r in rs if b(r['dpi']) == k) / n / len(G)
    print(y, *[f'{v[k]*100:.1f}%' for k in (400, 800, 1600, '1601이상')])
print('\n2024-12 이후 DPI 무리별 감도(eDPI) 중앙값 — 발로란트·CS (위 rows 와 같은 기록)')
for g in ('valorant', 'counterstrike'):
    for x in (400, 800, 1600):
        e = [r['dpi'] * r['sens'] for r in R if r['g'] == g and r['dpi'] == x and r['sens']]
        print(g, x, len(e), round(statistics.median(e), 1) if e else None)
# 제품 집계는 build.gear_counts(대소문자만 다른 같은 제품을 합친다)
import sys
sys.argv = ['x', '/tmp/_r']; sys.path[:0] = [os.path.join(HERE, '..')]
import build
BP = [p for p in build.load() if p['game'] in G and (p['set'].get('date') or '') >= '2024-12-01' and p['set'].get('dpi')]
print('\n[build] 2024-12 이후 설정 기록', len(BP))
for g in ('valorant', 'counterstrike'):
    for x in (400, 800, 1600):
        ps = [p for p in BP if p['game'] == g and p['set']['dpi'] == x]
        print(g, x, len(ps), build.gear_counts(ps, 'mouse').most_common(4))
