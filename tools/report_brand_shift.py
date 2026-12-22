"""프로 마우스 브랜드 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_brand_shift.py
- 대상: 발로란트·CS2·에이펙스·오버워치·레인보우 식스 프로 중 마우스 브랜드가 적힌 기록
- 연도 = 그 선수 장비 기록의 확인 날짜(마지막으로 고쳐진 날) 연도
- '보정' = 해마다 게임별 인원이 달라서, 각 해 비율을 2026년 게임 구성(인원 비율)에 맞춰 다시 계산한 값"""
import json, os, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G5 = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
BR = (('logitech', '로지텍'), ('razer', '레이저'), ('zowie', '조위'), ('benq', '조위'), ('lamzu', '램주'), ('pulsar', '펄사'),
      ('finalmouse', '파이널마우스'), ('endgame', '엔드게임 기어'), ('wlmouse', 'WLMOUSE'), ('atk', 'ATK'), ('vaxee', '박시'),
      ('vxe', 'VXE'), ('g-wolves', '지울브스'), ('steelseries', '스틸시리즈'), ('glorious', '글로리어스'), ('hyperx', '하이퍼엑스'),
      ('ninjutso', '닌주츠'), ('corsair', '커세어'))
BIG = {'로지텍', '레이저', '조위'}
def nb(b):
    b = b.lower().strip()
    for k, v in BR:
        if b.startswith(k): return v
    return '기타'
rows = []
for g in G5:
    for p in D[g]:
        h = p.get('hw') or {}; d = h.get('date') or ''
        b = (h.get('mouse-brand') or '').strip(); m = (h.get('mouse-model') or '').strip()
        if len(d) < 10 or not d[:4].isdigit() or not b or d[:4] < '2020': continue
        rows.append(dict(y=d[:4], g=g, b=nb(b), m=(b + ' ' + m).strip(), kr=(p.get('country') or '') == 'South Korea', t=p['t']))
mix = collections.Counter(r['g'] for r in rows if r['y'] == '2026'); T = sum(mix.values())
print('2026년 게임 구성', dict(mix), T)
def adj(rs):
    w = collections.Counter()
    for g in G5:
        rg = [r for r in rs if r['g'] == g]
        if not rg: continue
        for k, v in collections.Counter(r['b'] for r in rg).items(): w[k] += v / len(rg) * mix[g] / T
    return w
print('\n연도  기록  로지텍  레이저  조위  빅3밖 | 램주 펄사 WLMOUSE ATK 엔드게임 파이널  (보정 %)')
for y in sorted(set(r['y'] for r in rows)):
    rs = [r for r in rows if r['y'] == y]; w = adj(rs)
    raw_o = sum(1 for r in rs if r['b'] not in BIG) / len(rs)
    print(y, len(rs), *[round(w[k] * 100, 1) for k in ('로지텍', '레이저', '조위')], round((1 - sum(w[k] for k in BIG)) * 100, 1), '(보정 전', round(raw_o * 100, 1), ') |',
          *[round(w[k] * 100, 1) for k in ('램주', '펄사', 'WLMOUSE', 'ATK', '엔드게임 기어', '파이널마우스')])
def ci(k, n):
    p = k / n; e = 1.96 * math.sqrt(p * (1 - p) / n); return round((p - e) * 100, 1), round((p + e) * 100, 1)
for y in ('2020', '2026'):
    rs = [r for r in rows if r['y'] == y]; k = sum(1 for r in rs if r['b'] not in BIG); print(y, '빅3 밖', k, '/', len(rs), '95% 범위(보정 전)', ci(k, len(rs)))
print('\n게임별 (2020~2021 → 2025~2026)')
for g in G5:
    a = [r for r in rows if r['g'] == g and r['y'] in ('2020', '2021')]; b = [r for r in rows if r['g'] == g and r['y'] in ('2025', '2026')]
    ca, cb = collections.Counter(r['b'] for r in a), collections.Counter(r['b'] for r in b)
    print(g, len(a), '빅3밖', round(sum(v for k, v in ca.items() if k not in BIG) * 100 / len(a), 1), '조위', ca['조위'], '→', len(b), '빅3밖', round(sum(v for k, v in cb.items() if k not in BIG) * 100 / len(b), 1), cb.most_common(6))
R = [r for r in rows if r['y'] >= '2025']
print('\n2025~2026 전체', len(R), collections.Counter(r['b'] for r in R).most_common(14))
fam = collections.Counter()
for r in R:
    if r['b'] in BIG: continue
    s = r['m'].lower().replace(' ', '')
    key = ('램주 마야 X' if 'mayax' in s else '램주 마야(X 외)' if 'maya' in s else '램주 아틀란티스' if 'atlantis' in s else '램주 쏜' if 'thorn' in s
           else '펄사 X2 계열' if 'x2' in s and 'pulsar' in s else '펄사 Xlite 계열' if 'xlite' in s else '엔드게임 OP1 계열' if 'op1' in s
           else '엔드게임 XM 계열' if 'xm' in s and 'endgame' in s else 'WLMOUSE 비스트 X 계열' if 'beastx' in s else 'ATK A9' if 'a9' in s and 'atk' in s
           else '파이널마우스 ULX 계열' if 'finalmouse' in s and ('ulx' in s or 'ultralightx' in s) else r['b'] + ' 기타')
    fam[key] += 1
print('빅3 밖 모델 계열', sum(fam.values()), fam.most_common(14))
K = [r for r in R if r['kr']]
print('\n한국 선수 2025~2026', len(K), collections.Counter(r['b'] for r in K), sorted(r['t'] + ':' + r['m'] for r in K if r['b'] not in BIG))
