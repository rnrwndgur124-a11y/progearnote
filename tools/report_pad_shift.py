"""프로 마우스패드 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_pad_shift.py
- 대상: 발로란트·CS2·에이펙스·오버워치·레인보우 식스 프로 중 패드 브랜드가 적힌 리퀴피디아 기록
- 연도 = 그 선수 장비 기록의 확인 날짜(마지막으로 고쳐진 날) 연도
- '보정' = 해마다 게임별 인원이 달라서, 각 해 비율을 2026년 게임 구성(인원 비율)에 맞춰 다시 계산한 값
- 계열: 모델 이름으로만 나눔(QcK 계열·G-SR 계열·아티산·새턴(LGG·펄사)·유리 패드 등)"""
import json, os, re, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
G5 = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
BR = (('steelseries', '스틸시리즈'), ('steel series', '스틸시리즈'), ('zowie', '조위'), ('benq', '조위'), ('artisan', '아티산'), ('logitech', '로지텍'), ('razer', '레이저'),
      ('lethal gaming gear', 'LGG'), ('lgg', 'LGG'), ('pulsar', '펄사'), ('vaxee', '박시'), ('hyperx', '하이퍼엑스'), ('x-raypad', '엑스레이패드'), ('xraypad', '엑스레이패드'),
      ('corsair', '커세어'), ('glorious', '글로리어스'), ('skypad', '스카이패드'), ('wallhack', '월핵'), ('esptiger', 'e스포츠 타이거'), ('esports tiger', 'e스포츠 타이거'),
      ('lamzu', '라무'), ('xtrfy', '엑스트리파이'), ('hator', '하토르'), ('fnatic', '프나틱'), ('endgame', '엔드게임기어'), ('yuki', '유키 에임'), ('aqua', '엑스레이패드'))
def nb(b):
    b = b.lower().strip()
    for k, v in BR:
        if b.startswith(k): return v
    return '기타'
def fam(b, m):
    s = (b + ' ' + m).lower()
    for pat, k in ((r'skypad|glass|superglide|atlas|wallhack|sp-004|sp-0\d', '유리 패드'), (r'qck', 'QcK 계열'), (r'g-?sr|gtf|g-?tr|p-?sr|ptf|h-?tr|h-?sr', '조위 G-SR 계열'),
                   (r'artisan|hayate|hien|zero|raiden|shidenkai', '아티산'), (r'saturn', '새턴(LGG·펄사)'), (r'g640|g740|g840|g440|g240', '로지텍 G640 계열'),
                   (r'goliathus|gigantus|strider|sphex', '레이저 천 패드'), (r'aqua control', '엑스레이패드 아쿠아 컨트롤')):
        if re.search(pat, s): return k
    return '그 밖'
rows = []
for g in G5:
    for p in D[g]:
        h = p.get('hw') or {}; d = h.get('date') or ''
        b = (h.get('pad-brand') or '').strip(); m = (h.get('pad-model') or '').strip()
        if len(d) < 10 or not d[:4].isdigit() or not b or d[:4] < '2020': continue
        rows.append(dict(y=d[:4], g=g, b=nb(b), f=fam(b, m), m=(b + ' ' + m).strip(), kr=(p.get('country') or '') == 'South Korea', t=p['t']))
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
    FB = ('스틸시리즈', '조위', '아티산', '로지텍', 'LGG', '펄사', '레이저')
    FF = ('QcK 계열', '조위 G-SR 계열', '아티산', '새턴(LGG·펄사)', '로지텍 G640 계열', '유리 패드', '레이저 천 패드')
    print('연도 기록 |', *FB, '| ', *FF, '| 보정 전 스틸 아티산')
    for y in sorted(set(r['y'] for r in rows)):
        rs = [r for r in rows if r['y'] == y]; w = adj(rs, 'b'); f = adj(rs, 'f')
        print(y, len(rs), '|', *[round(w[x] * 100, 1) for x in FB], '|', *[round(f[x] * 100, 1) for x in FF], '|', round(sum(r['b'] == '스틸시리즈' for r in rs) * 100 / len(rs), 1), round(sum(r['b'] == '아티산' for r in rs) * 100 / len(rs), 1))
    for y in ('2020', '2026'):
        rs = [r for r in rows if r['y'] == y]
        for lab, fn in (('QcK', lambda r: r['f'] == 'QcK 계열'), ('아티산', lambda r: r['b'] == '아티산'), ('유리', lambda r: r['f'] == '유리 패드')):
            k = sum(map(fn, rs)); print(y, lab, k, '/', len(rs), ci(k, len(rs)) if k else '')
    print('\n게임별 2020~2021 → 2025~2026')
    for g in G5:
        for yy in (('2020', '2021'), ('2025', '2026')):
            rs = [r for r in rows if r['g'] == g and r['y'] in yy]
            c = collections.Counter(r['f'] for r in rs)
            print(g, yy, len(rs), [(k, v, round(v * 100 / len(rs), 1)) for k, v in c.most_common(6)])
    R = [r for r in rows if r['y'] >= '2025']
    print('\n2025~2026', len(R), collections.Counter(r['b'] for r in R).most_common(12))
    print('계열', collections.Counter(r['f'] for r in R).most_common(10))
    print('모델', collections.Counter(r['m'] for r in R).most_common(20))
    print('유리', collections.Counter(r['m'] for r in R if r['f'] == '유리 패드').most_common(20), collections.Counter(r['g'] for r in R if r['f'] == '유리 패드'))
    print('그 밖', collections.Counter(r['m'] for r in R if r['f'] == '그 밖').most_common(25))
    K = [r for r in R if r['kr']]
    print('\n한국 2025~2026', len(K), collections.Counter(r['f'] for r in K).most_common(8), collections.Counter(r['b'] for r in K).most_common(6))
