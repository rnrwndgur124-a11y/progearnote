"""CS → 발로란트 두 게임 기록이 다 있는 프로의 감도·DPI·마우스 비교: python3 tools/report_cs_to_val.py
- 같은 사람 판단: 리퀴피디아 실명(name)과 아이디(id)가 둘 다 같은 CS·발로란트 페이지(사이트에 싣는 선수, build.load)
- 발로란트 출시(2020-04-07) 전 날짜 기록(build.prerel)은 뺌
- 감도 비교: cm/360(= 360×2.54 ÷ (eDPI × 회전값), 발로란트 0.07·CS 0.022). 두 게임 모두 15~150cm인 기록만
- 기록 오류로 보고 뺀 것: 발로란트 감도 칸이 10보다 큼(소수점 빠짐), 발로란트 감도 칸이 CS 감도와 같은 숫자(변환 안 하고 옮겨 적음)"""
import sys, os, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', '/tmp/_r']; sys.path[:0] = [os.path.join(HERE, '..')]
import build
Y = {'valorant': .07, 'counterstrike': .022}
by = collections.defaultdict(dict)
for p in build.load():
    if p['game'] not in Y or not p['name']: continue
    by[(re.sub(r'\s+', ' ', p['name'].strip().lower()), (p['id'] or p['title']).lower())][p['game']] = p
pairs = [(d['counterstrike'], d['valorant']) for d in by.values() if len(d) == 2 and not build.prerel(d['valorant'])]
print('두 게임 페이지가 다 있는 같은 사람', len(pairs), '한국', [c['title'] for c, v in pairs if c['kr']])
def sdate(p): return p['set'].get('date') or p['date']
def cm(p): return 360 * 2.54 / (p['set']['edpi'] * Y[p['game']])
S, bad = [], collections.Counter()
for c, v in pairs:
    if not (c['set'].get('edpi') and v['set'].get('edpi')): continue
    vs, cs = v['set'].get('sens'), c['set'].get('sens')
    if isinstance(vs, (int, float)) and vs > 10: bad['발로란트 감도 10 초과'] += 1; continue
    if vs == cs: bad['발로란트 감도 = CS 감도 숫자'] += 1; print('  같은 숫자', c['title'], cs, vs, c['date'], v['date']); continue
    a, b = cm(c), cm(v)
    if not (15 <= a <= 150 and 15 <= b <= 150): bad['범위 밖'] += 1; print('  범위 밖', c['title'], round(a, 1), round(b, 1)); continue
    S.append(dict(t=c['title'], kr=c['kr'], a=a, b=b, r=b / a, cd=c['date'], vd=v['date'], cdpi=c['set'].get('dpi'), vdpi=v['set'].get('dpi'), cs=cs, vs=vs,
                  gap=abs(int(c['date'][:4]) * 12 + int(c['date'][5:7]) - int(v['date'][:4]) * 12 - int(v['date'][5:7])), vfirst=v['date'] < c['date'], vst=v['status'], cst=c['status']))
print('뺀 것', dict(bad), '비교', len(S))
R = [x['r'] for x in S]
print('비율 중앙값', round(statistics.median(R), 3), '±10%', sum(.9 <= r <= 1.1 for r in R), '±5%', sum(.95 <= r <= 1.05 for r in R), '발로란트가 빠름(<0.9)', sum(r < .9 for r in R), '느림(>1.1)', sum(r > 1.1 for r in R))
print('cm 중앙값 CS', round(statistics.median(x['a'] for x in S), 1), '발로란트', round(statistics.median(x['b'] for x in S), 1))
from scipy.stats import wilcoxon
print('윌콕슨(짝지은 비교) p', round(wilcoxon([x['a'] for x in S], [x['b'] for x in S]).pvalue, 3))
for nm, L in (('같은 날', [x for x in S if x['cd'] == x['vd']]), ('1년 안', [x for x in S if x['gap'] <= 12]), ('1년 넘게', [x for x in S if x['gap'] > 12]), ('발로란트 기록이 먼저', [x for x in S if x['vfirst']])):
    if L: print(' ', nm, len(L), '±10%', sum(.9 <= x['r'] <= 1.1 for x in L), '빠름', sum(x['r'] < .9 for x in L), '느림', sum(x['r'] > 1.1 for x in L), '중앙 비율', round(statistics.median(x['r'] for x in L), 2))
print('같은 날 기록', [(x['t'], x['cd'], round(x['r'], 2)) for x in S if x['cd'] == x['vd']])
print('±5% 안(사실상 그대로)', sorted((x['t'], x['cdpi'], x['cs'], x['vdpi'], x['vs'], round(x['a'], 1)) for x in S if .95 <= x['r'] <= 1.05))
print('크게 느려짐(>1.3)', sorted(((x['t'], round(x['a'], 1), round(x['b'], 1), x['cd'], x['vd']) for x in S if x['r'] > 1.3), key=lambda z: z[0]))
print('크게 빨라짐(<0.8)', sorted(((x['t'], round(x['a'], 1), round(x['b'], 1), x['cd'], x['vd']) for x in S if x['r'] < .8), key=lambda z: z[0]))
D = [(c['set'].get('dpi'), v['set'].get('dpi'), c['date'], v['date']) for c, v in pairs if c['set'].get('dpi') and v['set'].get('dpi')]
print('DPI 둘 다', len(D), '같음', sum(a == b for a, b, *_ in D), '바뀜', collections.Counter((a, b) for a, b, *_ in D if a != b).most_common(10))
print(' CS 먼저인 쌍 DPI 오름', sum(1 for a, b, cd, vd in D if cd <= vd and b > a), '내림', sum(1 for a, b, cd, vd in D if cd <= vd and b < a))
print('CS DPI 분포', collections.Counter(a for a, *_ in D).most_common(5), '발로란트', collections.Counter(b for _, b, *_ in D).most_common(5))
M = [(c['gear']['mouse']['full'], v['gear']['mouse']['full'], c['date'], v['date'], c['title']) for c, v in pairs if c['gear'].get('mouse') and v['gear'].get('mouse')]
same = lambda a, b: build.norm(a) == build.norm(b)
print('마우스 둘 다', len(M), '같음', sum(same(a, b) for a, b, *_ in M), '같은 날 기록', sum(1 for *_, cd, vd, t in M if cd == vd), '같은 날 같은 마우스', sum(1 for a, b, cd, vd, t in M if cd == vd and same(a, b)))
G = [(a, b) for a, b, cd, vd, t in M if abs(int(cd[:4]) - int(vd[:4])) <= 1]
print(' 1년 안팎', len(G), '같음', sum(same(a, b) for a, b in G))
print('CS 마우스', collections.Counter(a for a, *_ in M).most_common(6))
print('발로란트 마우스', collections.Counter(b for _, b, *_ in M).most_common(6))
print('발로란트 쪽 현역', sum(1 for c, v in pairs if v['status'] == 'Active'), 'CS 쪽 현역', sum(1 for c, v in pairs if c['status'] == 'Active'))
print('나라', collections.Counter(c['country'] for c, v in pairs).most_common(8))
