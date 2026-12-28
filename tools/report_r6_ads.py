"""레인보우 식스 시즈 프로 감도·ADS(조준 배율별) 집계: python3 tools/report_r6_ads.py
- 대상: 사이트에 싣는 레식 선수(build.load) 중 리퀴피디아 마우스 설정표가 있는 사람(설정 날짜 = 표 날짜, 없으면 장비 날짜)
- 같은 선수는 현재 기록 하나. 감도 칸은 숫자만(빈칸·문자 제외)"""
import sys, os, json, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', '/tmp/_r']; sys.path[:0] = [os.path.join(HERE, '..')]
import build
RAW = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
TAB = {}
for r in RAW['rainbowsix']:
    for tn, d in (r.get('set') or {}).items():
        if 'mouse' in tn.lower(): TAB[build.clean(r.get('id')) or r['t']] = {k.lower(): build.clean(v) if isinstance(v, str) else v for k, v in d.items()}
def num(v):
    try:
        x = float(str(v).strip().replace(',', '.'))
        return x if x > 0 else None
    except Exception: return None
R = []
for p in build.load():
    if p['game'] != 'rainbowsix': continue
    t = TAB.get(p['id'])
    if not t: continue
    d = build.norm_date(t.get('date') or '') or p['date']
    R.append(dict(t=p['title'], kr=p['kr'], st=p['status'], d=d, y=d[:4], dpi=num(t.get('dpi')), h=num(t.get('hsensitivity')), v=num(t.get('vsensitivity')),
                  mul=num(t.get('multiplier') or t.get('mutliplier')), ads={k: num(t.get(k)) for k in ('ads1x', 'ads1xhalf', 'ads2x', 'ads2xhalf', 'ads3x', 'ads4x', 'ads5x', 'ads12x')},
                  oldads=num(t.get('adssensitivity')), poll=num(t.get('polling')), mouse=build.norm(f"{t.get('brand','')} {t.get('model','')}".strip()), slug=p['slug']))
print('설정표', len(R), '연도', sorted(collections.Counter(r['y'] for r in R).items()))
H = [r for r in R if r['h'] and r['dpi']]
print('h+dpi', len(H), 'h==v', sum(r['h'] == r['v'] for r in H), 'v 다름', [(r['t'], r['h'], r['v']) for r in H if r['v'] and r['v'] != r['h']][:20])
print('DPI', collections.Counter(int(r['dpi']) for r in H).most_common(8))
print('H', collections.Counter(r['h'] for r in H).most_common(10), 'med', statistics.median(r['h'] for r in H))
print('mul', collections.Counter(r['mul'] for r in R if r['mul']).most_common(8))
def edpi(r): return r['dpi'] * r['h'] * ((r['mul'] or 0.02) / 0.02)
E_ = sorted(edpi(r) for r in H); print('eDPI(배율 보정)', len(E_), statistics.median(E_), E_[len(E_)//4], E_[len(E_)*3//4])
def cm(r): return 2.54 * 360 / (r['dpi'] * r['h'] * (r['mul'] or 0.02) / 0.02 * 0.00572958)
C = sorted(cm(r) for r in H); print('cm/360', round(statistics.median(C), 1), round(C[len(C)//4], 1), round(C[len(C)*3//4], 1))
for a, b in (('2017', '2019'), ('2020', '2021'), ('2022', '2023'), ('2024', '2026')):
    L = [r for r in H if a <= r['y'] <= b]
    if L: print(' 연도', a, b, len(L), 'cm', round(statistics.median(cm(r) for r in L), 1), 'DPI', collections.Counter(int(r['dpi']) for r in L).most_common(3), 'H med', statistics.median(r['h'] for r in L))
A = [r for r in R if any(r['ads'].values())]
print('ADS 배율 칸 있는 사람', len(A), '연도', sorted(collections.Counter(r['y'] for r in A).items()), '옛 adssensitivity', sum(1 for r in R if r['oldads']))
for k in ('ads1x', 'ads1xhalf', 'ads2x', 'ads2xhalf', 'ads3x', 'ads4x', 'ads5x', 'ads12x'):
    L = [r['ads'][k] for r in A if r['ads'][k]]
    if L: print(' ', k, len(L), 'med', statistics.median(L), 'q', sorted(L)[len(L)//4], sorted(L)[len(L)*3//4], collections.Counter(L).most_common(5))
# 모든 배율이 같은 값인 사람
S = [r for r in A if len([v for v in r['ads'].values() if v]) >= 4]
same = [r for r in S if len(set(v for v in r['ads'].values() if v)) == 1]
print('4칸 이상', len(S), '모두 같은 값', len(same), collections.Counter(list(set(v for v in r['ads'].values() if v))[0] for r in same).most_common(5))
# 1x 대비 높은 배율 비율
rat = [(r['ads']['ads12x'] or r['ads']['ads5x']) / r['ads']['ads1x'] for r in S if r['ads']['ads1x'] and (r['ads']['ads12x'] or r['ads']['ads5x'])]
print('고배율/1x', len(rat), statistics.median(rat), sum(x > 1.05 for x in rat), sum(x < .95 for x in rat))
print('ads1x vs 2.5x', collections.Counter((r['ads']['ads1x'], r['ads']['ads2xhalf']) for r in A if r['ads']['ads1x']).most_common(8))
print('옛 ADS', collections.Counter(r['oldads'] for r in R if r['oldads']).most_common(8), sorted(collections.Counter(r['y'] for r in R if r['oldads']).items()))
print('한국', [(r['t'], r['dpi'], r['h'], r['ads']['ads1x'], r['d']) for r in R if r['kr']])
print('poll', collections.Counter(r['poll'] for r in R if r['poll']).most_common(6))
print('mouse 24+', collections.Counter(r['mouse'] for r in R if r['y'] >= '2024').most_common(6), len([r for r in R if r['y'] >= '2024']))
print('==== 정리')
print('배율 없음+H>30', [(r['t'], r['dpi'], r['h'], r['d']) for r in H if not r['mul'] and r['h'] > 30])
print('배율 있음 분포 H', [(r['mul'], r['h']) for r in H if r['mul'] and r['mul'] != 0.02][:30])
OK = [r for r in H if 10 <= cm(r) <= 150]
print('cm 10~150 안', len(OK), '밖', [(r['t'], round(cm(r), 1), r['dpi'], r['h'], r['mul']) for r in H if not 10 <= cm(r) <= 150])
C = sorted(cm(r) for r in OK); print('cm/360', len(C), round(statistics.median(C), 1), round(C[len(C)//4], 1), round(C[len(C)*3//4], 1))
for lo, hi in ((10, 25), (25, 35), (35, 45), (45, 60), (60, 151)): print('  구간', lo, hi, sum(lo <= x < hi for x in C))
for a, b in (('2017', '2019'), ('2020', '2021'), ('2022', '2023'), ('2024', '2026')):
    L = [r for r in OK if a <= r['y'] <= b]
    if L: print(' 연도', a, b, len(L), 'cm', round(statistics.median(cm(r) for r in L), 1), 'DPI400', sum(r['dpi'] == 400 for r in L), '800', sum(r['dpi'] == 800 for r in L), '1600', sum(r['dpi'] == 1600 for r in L))
print('DPI 전체', len(OK), collections.Counter(int(r['dpi']) for r in OK).most_common(5))
print('배율 0.02 아님', sum(1 for r in OK if r['mul'] and abs(r['mul'] - 0.02) > 1e-9), '배율 적힘', sum(1 for r in OK if r['mul']))
print('H 기본 50', sum(r['h'] == 50 for r in OK), 'H<=15', sum(r['h'] <= 15 for r in OK))
print('수직 다름', sum(1 for r in OK if r['v'] and r['v'] != r['h']), '수직 큼', sum(1 for r in OK if r['v'] and r['v'] > r['h']))
A1 = [r for r in A if r['ads']['ads1x']]
print('1x <50', sum(r['ads']['ads1x'] < 50 for r in A1), '=50', sum(r['ads']['ads1x'] == 50 for r in A1), '>50', sum(r['ads']['ads1x'] > 50 for r in A1), len(A1))
for k in ('ads1x', 'ads2xhalf', 'ads12x'):
    for a, b in (('2020', '2021'), ('2022', '2023'), ('2024', '2026')):
        L = [r['ads'][k] for r in A if r['ads'][k] and a <= r['y'] <= b]
        if L: print('  ', k, a, b, len(L), 'med', statistics.median(L), '<50', sum(x < 50 for x in L), '>50', sum(x > 50 for x in L))
K = ('ads1x', 'ads1xhalf', 'ads2x', 'ads2xhalf', 'ads3x', 'ads4x', 'ads5x', 'ads12x')
mono = [r for r in S if all(a <= b for a, b in zip([r['ads'][k] for k in K if r['ads'][k]], [r['ads'][k] for k in K if r['ads'][k]][1:]))]
print('4칸 이상', len(S), '배율 따라 같거나 커짐', len(mono), '모두 50', sum(1 for r in S if set(v for v in r['ads'].values() if v) == {50.0}))
print('2.5x/1x 비', statistics.median(r['ads']['ads2xhalf'] / r['ads']['ads1x'] for r in A if r['ads']['ads1x'] and r['ads']['ads2xhalf']))
print('12x/1x 24+', statistics.median(r['ads']['ads12x'] / r['ads']['ads1x'] for r in A if r['ads']['ads1x'] and r['ads']['ads12x'] and r['y'] >= '2024'), sum(1 for r in A if r['ads']['ads1x'] and r['ads']['ads12x'] and r['y'] >= '2024'))
print('옛+새 둘 다', sum(1 for r in R if r['oldads'] and r['ads']['ads1x']))
RC = [p for p in build.load() if p['game'] == 'rainbowsix' and (p.get('date') or '') >= '2024-12-01']
print('최근 R6 장비', len(RC))
for s in ('mouse', 'mousepad', 'keyboard', 'headset', 'monitor'): print(' ', s, sum(1 for p in RC if p['gear'].get(s) and p['gear'][s]['full']), build.gear_counts(RC, s).most_common(4))
print('한국 최근', [(p['title'], p['date']) for p in build.load() if p['game']=='rainbowsix' and p['kr']][:20])
print('==== 기본 배율(0.02 또는 빈칸)만')
B = [r for r in H if (not r['mul'] or abs(r['mul'] - 0.02) < 1e-9)]
BO = [r for r in B if 10 <= cm(r) <= 150]
print('기본 배율', len(B), '10~150cm', len(BO), '밖', [(r['t'], round(cm(r), 1)) for r in B if not 10 <= cm(r) <= 150])
C = sorted(cm(r) for r in BO); print('cm', round(statistics.median(C), 1), round(C[len(C)//4], 1), round(C[len(C)*3//4], 1))
E2 = sorted(r['dpi'] * r['h'] for r in BO); print('eDPI', statistics.median(E2), E2[len(E2)//4], E2[len(E2)*3//4], collections.Counter(E2).most_common(5))
for lo, hi in ((10, 25), (25, 35), (35, 45), (45, 60), (60, 151)): print('  구간', lo, hi, sum(lo <= x < hi for x in C))
for a, b in (('2017', '2019'), ('2020', '2021'), ('2022', '2023'), ('2024', '2026')):
    L = [r for r in BO if a <= r['y'] <= b]
    if L: print(' 연도', a, b, len(L), 'cm', round(statistics.median(cm(r) for r in L), 1), 'DPI400', sum(r['dpi'] == 400 for r in L), '800', sum(r['dpi'] == 800 for r in L), '1600', sum(r['dpi'] == 1600 for r in L), 'H med', statistics.median(r['h'] for r in L))
print('DPI', len(BO), collections.Counter(int(r['dpi']) for r in BO).most_common(5))
print('H', collections.Counter(r['h'] for r in BO).most_common(6), 'H<=15', sum(r['h'] <= 15 for r in BO), 'H=50', sum(r['h'] == 50 for r in BO))
print('수직 다름', [(r['t'], r['h'], r['v']) for r in BO if r['v'] and r['v'] != r['h']])
N = [r for r in H if r['mul'] and abs(r['mul'] - 0.02) > 1e-9]
print('바꾼 배율', len(N), collections.Counter(r['mul'] for r in N).most_common(8), '0.002~0.0025 H med', statistics.median(r['h'] for r in N if .0019 < r['mul'] < .0026))
KR = [r for r in BO if r['kr']]; print('한국', [(r['t'], int(r['dpi']), r['h'], round(cm(r), 1), r['ads']['ads1x'], r['ads']['ads2xhalf'], r['ads']['ads12x'], r['d']) for r in R if r['kr']])
print('한국 cm med', len(KR), statistics.median(cm(r) for r in KR) if KR else None)
print('2020-09-01 몰림', collections.Counter(r['d'] for r in R).most_common(6))
print('==== 기타')
O = [r['oldads'] for r in R if r['oldads']]; print('옛 ADS', len(O), statistics.median(O), sum(x < 50 for x in O), sum(x > 50 for x in O), sum(x == 50 for x in O))
print('사이트 레식 선수', sum(1 for p in build.load() if p['game'] == 'rainbowsix'))
print('ADS 2024+ 1x', [r['ads']['ads1x'] for r in A if r['y'] >= '2024' and r['ads']['ads1x']].__len__())
S24 = [r for r in S if r['y'] >= '2024']; print('2024+ 4칸', len(S24), '커짐', sum(1 for r in S24 if r in mono))
print('1x 구간', [(lo, hi, sum(lo <= r['ads']['ads1x'] < hi for r in A1)) for lo, hi in ((0, 30), (30, 40), (40, 50), (50, 51), (51, 70), (70, 999))])
print('12x 구간', [(lo, hi, sum(lo <= r['ads']['ads12x'] < hi for r in A if r['ads']['ads12x'])) for lo, hi in ((0, 50), (50, 51), (51, 80), (80, 100), (100, 130), (130, 999))])
print('==== 검증')
r12 = [r['ads']['ads12x'] / r['ads']['ads1x'] for r in A if r['ads']['ads1x'] and r['ads']['ads12x']]; print('12x/1x', len(r12), statistics.median(r12))
print('배수 적힘(H)', sum(1 for r in H if r['mul']), '0.02', sum(1 for r in H if r['mul'] and abs(r['mul'] - .02) < 1e-9))
Y = {'valorant': .07, 'counterstrike': .022}
for g in Y:
    L = sorted(2.54 * 360 / (p['set']['edpi'] * Y[g]) for p in build.load() if p['game'] == g and (p.get('set') or {}).get('edpi'))
    L = [x for x in L if 10 <= x <= 150]; print(g, len(L), round(statistics.median(L), 1))
print('0.0019~0.0026 인원', sum(1 for r in N if .0019 < r['mul'] < .0026))
