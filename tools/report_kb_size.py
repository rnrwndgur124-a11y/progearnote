"""프로 키보드 크기(배열) 변화 리포트 숫자 다시 세기: python3 tools/report_kb_size.py
- 대상: 발로란트·CS2·에이펙스·오버워치·레인보우 식스 프로 중 키보드 모델이 적힌 기록(확인 날짜 2020-01-01 이후)
- 연도 = 그 선수 장비 기록의 확인 날짜(마지막으로 고쳐진 날) 연도
- 크기는 모델 이름으로만 나눈다. 이름에 크기가 드러나거나(TKL·Mini·60·65·75 등) 제조사 페이지로 크기를 확인한 모델만 넣고,
  같은 이름에 여러 크기가 있는 모델(덕키 One 2, 커세어 K65, GMMK 2, 헌츠맨 V3 등)과 'Custom' 은 '미분류'
- '보정' = 해마다 게임별 인원이 달라서, 각 해 비율을 2026년 게임 구성에 맞춰 다시 계산한 값"""
import json, os, re, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G5 = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
SIZES = ['풀배열', 'TKL', '75~80%', '65%', '60%', '미분류']
# 이름에 크기가 없는 모델은 제조사·매체 페이지로 확인: 로지텍 G PRO·PRO X(텐키리스), 하이퍼엑스 얼로이 FPS(풀배열)·FPS 프로(TKL, 톰스하드웨어),
# 우팅 80HE(제조사 '80% 배열'), 헌츠맨 토너먼트 에디션(숫자판 뺀 소형, PC게이머), G513(풀배열, RTINGS)·G512(가로 445mm, 로지텍 지원 페이지)
# (정규식, 크기). 위에서부터 먼저 맞는 것을 쓴다. s = 브랜드+모델을 소문자로, 영숫자만 남긴 것
RULES = [
    (r'custom|^wooting$|duckyone2$|duckyone3$|k65$|gmmk2$|huntsmanv3$|blackwidowv3$|blackwidowv4$|rs7', '미분류'),
    (r'minitkl', '75~80%'),                       # NZXT Function Elite MiniTKL: 제조사 표기 '미니 TKL'(방향키·F열 있음)
    (r'tkl|tenkeyless|alloyoriginscore|alloyfpspro|kumara|g91[35]tkl|g71[35]|logitechg?pro(x)?(lightspeed)?$|gprotkl|tournament|huntsmante$|tkl$', 'TKL'),
    (r'80he|a75|ace75|75he|gmmkpro|kd83|75$', '75~80%'),
    (r'65|68he|made68|68v2|atk68|falchionacehfx|falchionace$', '65%'),
    (r'60|mini|g60|annepro', '60%'),
    (r'twohe|apexpro(gen3)?$|apexprowireless$|huntsmanv3pro$|huntsmanelite|alloyorigins$|alloyfps$|alloyfpsrgb|fpsalloy|g51[23]|alloyelite|g91[035]$|blackwidowv3pro$|k70|k95', '풀배열'),
]
def norm(b, m): return re.sub(r'[^a-z0-9]', '', (b + ' ' + m).lower())
def size(b, m):
    s = norm(b, m)
    for r, k in RULES:
        if re.search(r, s): return k
    return '미분류'
rows = []
for g in G5:
    for p in D[g]:
        h = p.get('hw') or {}; d = h.get('date') or ''
        b = (h.get('keyboard-brand') or '').strip(); m = (h.get('keyboard-model') or '').strip()
        if len(d) < 10 or not d[:4].isdigit() or d[:4] < '2020' or not (b or m): continue
        rows.append(dict(y=d[:4], g=g, s=size(b, m), m=(b + ' ' + m).strip(), kr=(p.get('country') or '') == 'South Korea', t=p['t'], id=p.get('id')))
mix = collections.Counter(r['g'] for r in rows if r['y'] == '2026'); T = sum(mix.values())
def adj(rs):
    w = collections.Counter()
    for g in G5:
        rg = [r for r in rs if r['g'] == g]
        if not rg: continue
        for k, v in collections.Counter(r['s'] for r in rg).items(): w[k] += v / len(rg) * mix[g] / T
    return w
def ci(k, n):
    p = k / n; e = 1.96 * math.sqrt(p * (1 - p) / n); return round(max(0, p - e) * 100, 1), round((p + e) * 100, 1)
if __name__ == '__main__':
    print('기록', len(rows), '2026 게임 구성', dict(mix))
    print('\n연도 기록 |', ' '.join(SIZES), '| (보정 %) || 보정 전 %')
    for y in sorted(set(r['y'] for r in rows)):
        rs = [r for r in rows if r['y'] == y]; w = adj(rs); c = collections.Counter(r['s'] for r in rs); n = len(rs)
        print(y, n, '|', ' '.join(f'{w[k] * 100:.1f}' for k in SIZES), '||', ' '.join(f'{c[k] / n * 100:.1f}' for k in SIZES))
    print('\n60% 신뢰구간 2020', ci(sum(r['s'] == '60%' for r in rows if r['y'] == '2020'), sum(r['y'] == '2020' for r in rows)),
          '2026', ci(sum(r['s'] == '60%' for r in rows if r['y'] == '2026'), sum(r['y'] == '2026' for r in rows)))
    print('풀배열 신뢰구간 2020', ci(sum(r['s'] == '풀배열' for r in rows if r['y'] == '2020'), sum(r['y'] == '2020' for r in rows)),
          '2026', ci(sum(r['s'] == '풀배열' for r in rows if r['y'] == '2026'), sum(r['y'] == '2026' for r in rows)))
    print('\n게임별 (2020~21 → 2025~26)')
    for g in G5:
        a = [r for r in rows if r['g'] == g and r['y'] in ('2020', '2021')]; b = [r for r in rows if r['g'] == g and r['y'] in ('2025', '2026')]
        ca, cb = collections.Counter(r['s'] for r in a), collections.Counter(r['s'] for r in b)
        print(g, len(a), len(b), ' | '.join(f'{k} {ca[k] / len(a) * 100:.1f}→{cb[k] / len(b) * 100:.1f}({cb[k]})' for k in SIZES))
    R = [r for r in rows if r['y'] in ('2025', '2026')]
    print('\n2025~26', len(R), collections.Counter(r['s'] for r in R).most_common())
    for k in SIZES:
        print(k, collections.Counter(r['m'] for r in R if r['s'] == k).most_common(12 if k != '미분류' else 40))
    print('\n한국 2025~26', [(r['t'], r['m'], r['s'], r['g']) for r in R if r['kr']])
    print('한국 크기', collections.Counter(r['s'] for r in R if r['kr']))
    print('\n2020~21 상위', collections.Counter(r['m'] for r in rows if r['y'] in ('2020', '2021')).most_common(15))
