"""프로 모니터 브랜드·패널 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_monitor_shift.py
- 대상: 발로란트·CS2·에이펙스·오버워치·레인보우 식스 프로 중 모니터 브랜드가 적힌 리퀴피디아 기록
- 연도 = 그 선수 장비 기록의 확인 날짜(마지막으로 고쳐진 날) 연도
- '보정' = 해마다 게임별 인원이 달라서, 각 해 비율을 2026년 게임 구성(인원 비율)에 맞춰 다시 계산한 값
- 조위 안의 계열과 OLED 여부는 모델 이름으로만 나눔(OLED 목록은 아래 OLED 정규식)"""
import json, os, re, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G5 = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
# OLED 로 알려진 게이밍 모니터 모델(모델 이름에 OLED 가 적힌 것 포함)
OLED = r'OLED|M10S|PG27AQDM|PG27AQDP|XG27AQDM|XG27ACDNG|XG27AQWMG|XG259QWPG|PG32UCDM|PG27UCDM|PG27AQWP|PG34WCDM|AW2725DF?\b|AW3423|AW2725Q|27GR95|27GS95|27GX790|32GS95|G60SD|G80SD|G93SC|G95SC|271QRX|271QPX|272QP|321URX|FO27Q'
def nb(b, m):
    s = b.lower().strip(); mm = m.upper()
    if 'zowie' in s or 'ZOWIE' in mm or (s.startswith('benq') and (mm.startswith('XL') or re.match(r'\d{4}', mm))): return '조위'
    for k, v in (('alienware', '에일리언웨어'), ('dell alienware', '에일리언웨어'), ('dell', '델'), ('asus', '에이수스'), ('aoc', 'AOC'), ('agon', 'AOC'), ('acer', '에이서'),
                 ('samsung', '삼성'), ('lg', 'LG'), ('msi', 'MSI'), ('sony', '소니'), ('inzone', '소니'), ('viewsonic', '뷰소닉'), ('benq', '벤큐(조위 밖)'), ('hp', 'HP'), ('omen', 'HP'), ('gigabyte', '기가바이트')):
        if s.startswith(k): return v
    return '기타'
def zfam(m):
    m = m.upper().replace(' ', '')
    for pat, k in ((r'2586', 'XL2586(540Hz)'), (r'2566X', 'XL2566X·X+(400Hz)'), (r'2566', 'XL2566K(360Hz)'), (r'2546|2556', 'XL2546·2556(240Hz)'), (r'2540', 'XL2540(240Hz)'), (r'24\d\d', 'XL24(144Hz급)'), (r'27\d\d', 'XL27')):
        if re.search(pat, m): return k
    return '조위(모델 불명)'
rows = []
for g in G5:
    for p in D[g]:
        h = p.get('hw') or {}; d = h.get('date') or ''
        b = (h.get('monitor-brand') or '').strip(); m = (h.get('monitor-model') or '').strip()
        if len(d) < 10 or not d[:4].isdigit() or not b or d[:4] < '2020': continue
        br = nb(b, m)
        rows.append(dict(y=d[:4], g=g, b=br, z=zfam(m) if br == '조위' else '', o=bool(re.search(OLED, (b + ' ' + m).upper())), m=(b + ' ' + m).strip(),
                         kr=(p.get('country') or '') == 'South Korea', t=p['t'], id=p.get('id')))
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
if __name__ == '__main__':
    print('기록', len(rows), '2026 구성', dict(mix), T)
    FB = ('조위', '에이수스', '에일리언웨어', 'AOC', '소니', '삼성', 'LG', '에이서', 'MSI')
    print('연도 기록 |', *FB, '| OLED | 보정 전 조위 OLED')
    for y in sorted(set(r['y'] for r in rows)):
        rs = [r for r in rows if r['y'] == y]; w = adj(rs, 'b'); o = adj(rs, 'o')
        print(y, len(rs), '|', *[round(w[x] * 100, 1) for x in FB], '|', round(o[True] * 100, 1), '|', round(sum(r['b'] == '조위' for r in rs) * 100 / len(rs), 1), sum(r['o'] for r in rs))
    for y in ('2020', '2026'):
        rs = [r for r in rows if r['y'] == y]; k = sum(r['b'] == '조위' for r in rs); print(y, '조위', k, '/', len(rs), ci(k, len(rs)))
    print('\n조위 안 계열(보정 없음, 조위 기록 중 비율)')
    for y in sorted(set(r['y'] for r in rows)):
        rs = [r for r in rows if r['y'] == y and r['b'] == '조위']; c = collections.Counter(r['z'] for r in rs)
        print(y, len(rs), [(k, v, round(v * 100 / len(rs), 1)) for k, v in c.most_common(7)])
    print('\n게임별 조위 비율 2020~2021 → 2025~2026, OLED')
    for g in G5:
        for yy in (('2020', '2021'), ('2025', '2026')):
            rs = [r for r in rows if r['g'] == g and r['y'] in yy]; z = sum(r['b'] == '조위' for r in rs); o = sum(r['o'] for r in rs)
            print(g, yy, len(rs), '조위', z, round(z * 100 / len(rs), 1), 'OLED', o, collections.Counter(r['b'] for r in rs if r['b'] != '조위').most_common(4))
    R = [r for r in rows if r['y'] >= '2025']
    print('\n2025~2026', len(R), collections.Counter(r['b'] for r in R).most_common(14))
    print('OLED', sum(r['o'] for r in R), collections.Counter(r['m'] for r in R if r['o']).most_common(20), collections.Counter(r['g'] for r in R if r['o']))
    print('조위 밖 모델', collections.Counter(r['m'] for r in R if r['b'] != '조위').most_common(25))
    K = [r for r in R if r['kr']]
    print('\n한국 2025~2026', len(K), collections.Counter(r['b'] for r in K).most_common(6), collections.Counter(r['z'] for r in K if r['z']).most_common(6), [r['t'] for r in K if r['b'] != '조위'])
    print('이름 종류', {y: len(set(r['m'].lower() for r in rows if r['y'] == y)) for y in ('2020', '2026')})
