"""프로 헤드셋 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_headset_shift.py
- 대상: 발로란트·CS2·에이펙스·오버워치·레인보우 식스 프로 중 헤드셋(이어폰 포함) 브랜드가 적힌 기록
- 연도 = 그 선수 장비 기록의 확인 날짜(마지막으로 고쳐진 날) 연도
- '보정' = 해마다 게임별 인원이 달라서, 각 해 비율을 2026년 게임 구성(인원 비율)에 맞춰 다시 계산한 값
- 종류: 이어폰(인이어) / 무선 헤드셋 / 유선 헤드셋. 모델 이름으로만 나눔(이름으로 못 가르면 '미확인')"""
import json, os, re, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G5 = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
BR = (('hyperx', '하이퍼엑스'), ('hyper x', '하이퍼엑스'), ('logitech', '로지텍'), ('sennheiser', '젠하이저'), ('epos', '젠하이저'), ('razer', '레이저'),
      ('steelseries', '스틸시리즈'), ('beyerdynamic', '베이어다이나믹'), ('bose', '보스'), ('corsair', '커세어'), ('astro', '아스트로'), ('sony', '소니'), ('inzone', '소니'),
      ('acezone', '에이스존'), ('shure', '슈어'), ('apple', '애플'), ('jbl', 'JBL'), ('audio-technica', '오디오테크니카'), ('audio technica', '오디오테크니카'), ('asus', '에이수스'))
BIG = {'하이퍼엑스', '로지텍'}
# 이어폰 전문 브랜드(이 브랜드 기록은 모두 이어폰) / 섞인 브랜드는 모델 이름으로
IEM_BRAND = ('kz', 'linsoul', 'moondrop', 'truthear', 'simgot', 'tangzu', '7hz', 'hörluchs', 'azla', 'final', 'fiio', 'ziigaat', 'thieaudio', 'xenns', 'acoustune', 'fanmusic', 'kiwi', 'letshuoer', 'etymotic', 'shure')
IEM_MODEL = r'(^|\s)ie\s?\d|buds|earpods|airpods|earbud|endurance|quietcomfort 20|qc20|ergofit|se\d{3}|ier-|wf-|gaming earbuds|cx\s?\d|in-ear|iem'
WL_MODEL = r'wireless|lightspeed|a50|arctis (nova )?7|arctis 9|nova pro wireless|virtuoso|inzone h[79]|cloud flight|g535|g73[35]|g935|barracuda|blackshark v[23] pro|a-spire|a-rise|pro x ?2|g pro 2|delta ii|hs80|game one wireless|game zero wireless|h9|stealth'
def nb(b):
    b = b.lower().strip()
    for k, v in BR:
        if b.startswith(k): return v
    return '기타'
def kind(b, m):
    bl, ml = b.lower().strip(), m.lower()
    if bl.startswith(IEM_BRAND) or re.search(IEM_MODEL, ml): return '이어폰'
    if re.search(WL_MODEL, ml): return '무선'
    if re.search(r'pelta', ml): return '무선'
    # 이름만으로 유선·무선을 못 가르는 모델(같은 이름에 두 판이 있음)
    if not ml.strip() or re.fullmatch(r'\s*(blackshark v3|arctis nova pro|void pro)\s*', ml): return '미확인'
    return '유선'
rows = []
for g in G5:
    for p in D[g]:
        h = p.get('hw') or {}; d = h.get('date') or ''
        b = (h.get('headset-brand') or '').strip(); m = (h.get('headset-model') or '').strip()
        if len(d) < 10 or not d[:4].isdigit() or not b or d[:4] < '2020': continue
        if re.search(r'g713|tkl', m.lower()): continue   # 헤드셋 칸에 키보드가 적힌 기록
        rows.append(dict(y=d[:4], g=g, b=nb(b), k=kind(b, m), m=(b + ' ' + m).strip(), kr=(p.get('country') or '') == 'South Korea', t=p['t']))
mix = collections.Counter(r['g'] for r in rows if r['y'] == '2026'); T = sum(mix.values())
def adj(rs, key):
    w = collections.Counter()
    for g in G5:
        rg = [r for r in rs if r['g'] == g]
        if not rg: continue
        for k, v in collections.Counter(r[key] for r in rg).items(): w[k] += v / len(rg) * mix[g] / T
    return w
def ci(k, n):
    p = k / n; e = 1.96 * math.sqrt(p * (1 - p) / n); return round((p - e) * 100, 1), round((p + e) * 100, 1)
def fam(r):
    s = r['m'].lower().replace(' ', '')
    for pat, k in ((r'cloud(ii|2)wireless', '클라우드 II 무선'), (r'cloud(ii|2)(?!i)', '클라우드 II'), (r'cloud(iii|3)wireless', '클라우드 III 무선'), (r'cloud(iii|3)', '클라우드 III'),
                   (r'cloudalpha', '클라우드 알파 계열'), (r'(g?prox2|gpro2)', 'G PRO X 2'), (r'g?prox(wireless)?$|g?proxwireless|gprox$', 'G PRO X(첫 판)'),
                   (r'blacksharkv2pro', '블랙샤크 V2 프로'), (r'blacksharkv3', '블랙샤크 V3 계열'), (r'mmx300', 'MMX 300'), (r'a-spire', '에이스존 A-Spire'), (r'arctisnova7', '아크티스 노바 7')):
        if re.search(pat, s): return k
    return r['m']
if __name__ == '__main__':
    print('기록', len(rows), '2026년 게임 구성', dict(mix), T)
    print('\n연도  기록 | 하이퍼엑스 로지텍 레이저 젠하이저 스틸 둘 밖 | 이어폰 무선 유선 미확인 (보정 %) | 보정 전 하이퍼엑스 이어폰')
    for y in sorted(set(r['y'] for r in rows)):
        rs = [r for r in rows if r['y'] == y]; w = adj(rs, 'b'); k = adj(rs, 'k')
        print(y, len(rs), '|', *[round(w[x] * 100, 1) for x in ('하이퍼엑스', '로지텍', '레이저', '젠하이저', '스틸시리즈')], round((1 - w['하이퍼엑스'] - w['로지텍']) * 100, 1), '|',
              *[round(k[x] * 100, 1) for x in ('이어폰', '무선', '유선', '미확인')], '|', round(sum(r['b'] == '하이퍼엑스' for r in rs) * 100 / len(rs), 1), round(sum(r['k'] == '이어폰' for r in rs) * 100 / len(rs), 1))
    for y in ('2020', '2026'):
        rs = [r for r in rows if r['y'] == y]
        for lab, f in (('하이퍼엑스', lambda r: r['b'] == '하이퍼엑스'), ('이어폰', lambda r: r['k'] == '이어폰'), ('무선', lambda r: r['k'] == '무선')):
            k = sum(map(f, rs)); print(y, lab, k, '/', len(rs), '95% 범위(보정 전)', ci(k, len(rs)))
    print('\n게임별 (2020~2021 → 2025~2026)')
    for g in G5:
        a = [r for r in rows if r['g'] == g and r['y'] in ('2020', '2021')]; b = [r for r in rows if r['g'] == g and r['y'] in ('2025', '2026')]
        def s(rs): c = collections.Counter(r['b'] for r in rs); kk = collections.Counter(r['k'] for r in rs); return len(rs), 'HX', round(c['하이퍼엑스'] * 100 / len(rs), 1), '이어폰', round(kk['이어폰'] * 100 / len(rs), 1), '무선', round(kk['무선'] * 100 / len(rs), 1), c.most_common(5)
        print(g, *s(a), '\n   →', *s(b))
    R = [r for r in rows if r['y'] >= '2025']
    print('\n2025~2026 전체', len(R), collections.Counter(r['b'] for r in R).most_common(14))
    print('종류', collections.Counter(r['k'] for r in R))
    print('모델 계열', collections.Counter(map(fam, R)).most_common(16))
    print('이어폰 모델', collections.Counter(r['m'] for r in R if r['k'] == '이어폰').most_common(40))
    print('미확인', [r['m'] for r in R if r['k'] == '미확인'])
    print('유선(점검용)', collections.Counter(r['m'] for r in R if r['k'] == '유선').most_common(60))
    K = [r for r in R if r['kr']]
    print('\n한국 선수 2025~2026', len(K), collections.Counter(r['b'] for r in K), collections.Counter(r['k'] for r in K), sorted(r['t'] + ':' + r['m'] for r in K))
