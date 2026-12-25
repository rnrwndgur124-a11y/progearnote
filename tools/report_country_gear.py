"""나라별 프로 장비 브랜드 차이 다시 세기: python3 tools/report_country_gear.py
사이트 기준(recent.split = 2024년 12월 이후 기록, 10명 미만 게임 제외). 국적 = 리퀴피디아 표기. 브랜드 = 장비 이름 첫 단어(소문자, BenQ·조위는 조위로 합침).
그 부위가 적힌 선수가 15명 이상인 나라만 표에 싣는다. 게임 구성이 나라마다 달라 CS2 한 게임 안에서도 따로 센다."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facts_env import B, ps
import recent as R
ALIAS = {'benq': 'zowie', 'logi': 'logitech'}
def br(p, s):
    f = (p['gear'].get(s) or {}).get('full') or ''
    if not f: return None
    b = f.split()[0].lower(); return ALIAS.get(b, b)
# 리퀴피디아 국적 칸에 나라 코드로 적힌 기록(cn·us 등)은 나라 이름으로 합친다
CODE = {'us': 'United States', 'usa': 'United States', 'uk': 'United Kingdom', 'gb': 'United Kingdom', 'cn': 'China', 'ca': 'Canada', 'fr': 'France', 'de': 'Germany', 'th': 'Thailand', 'ph': 'Philippines', 'kz': 'Kazakhstan', 'it': 'Italy', 'hu': 'Hungary', 'rs': 'Serbia', 'eg': 'Egypt'}
new, _ = R.split(B, ps)
for p in new:
    p['country'] = CODE.get((p['country'] or '').lower(), p['country']) if p['country'] != 'xx' else ''
print('기준', R.since_txt(B), '기록', len(new), '국적 적힌', sum(1 for p in new if p['country']))
CT = [c for c, n in collections.Counter(p['country'] for p in new if p['country']).most_common() if n >= 15]
print('15명 이상 나라', [(c, sum(1 for p in new if p['country'] == c)) for c in CT])
for c in CT[:8]:
    print('  게임 구성', c, collections.Counter(p['game'] for p in new if p['country'] == c).most_common(4))
def table(pool, s, tag, mn=15):
    L = [p for p in pool if br(p, s)]
    a = collections.Counter(br(p, s) for p in L)
    print(f'\n== {tag} {s} 전체 {len(L)}', [(b, n, round(n / len(L) * 100, 1)) for b, n in a.most_common(6)])
    for c in CT:
        M = [p for p in L if p['country'] == c]
        if len(M) < mn: continue
        cc = collections.Counter(br(p, s) for p in M)
        print(f'  {c} {len(M)}', [(b, n, round(n / len(M) * 100, 1)) for b, n in cc.most_common(5)], '1위 제품', collections.Counter(B.norm(p['gear'][s]['full']) for p in M).most_common(2))
for s in ('mouse', 'keyboard', 'headset', 'pad', 'monitor'):
    table(new, s, '모든 게임')
cs = [p for p in new if p['game'] == 'counterstrike']
for s in ('mouse', 'keyboard', 'headset', 'monitor'):
    table(cs, s, 'CS2', 12)
# 같은 날짜 묶음(한꺼번에 정리됐을 수 있는 기록): 나라·날짜·마우스 같은 3명 이상
grp = collections.Counter((p['country'], p['date'], B.norm((p['gear'].get('mouse') or {}).get('full') or '')) for p in new if p['country'])
print('\n같은 나라·날짜·마우스 3명 이상 묶음', [(k, v) for k, v in grp.items() if v >= 3 and k[2]])

# 중국: 2025-03-27 같은 날 적힌 크로스파이어 묶음을 빼고
CN = [p for p in new if p['country'] == 'China']
cb = [p for p in CN if p['game'] == 'crossfire' and p['date'] == '2025-03-27']
print('\n중국', len(CN), '그중 2025-03-27 크로스파이어', len(cb))
for s in ('mouse', 'keyboard', 'headset', 'pad'):
    L = [p for p in CN if p not in cb and br(p, s)]; c = collections.Counter(br(p, s) for p in L)
    M = [p for p in cb if br(p, s)]; d = collections.Counter(br(p, s) for p in M)
    print(f'  {s} 묶음 뺀 {len(L)}', c.most_common(4), '| 묶음', len(M), d.most_common(3))
# 한국: 2025-03-04 같은 날 적힌 발로 3명(레이저) 빼고
KR = [p for p in new if p['country'] == 'South Korea' and br(p, 'mouse')]
kb = [p for p in KR if p['date'] == '2025-03-04']
c = collections.Counter(br(p, 'mouse') for p in KR if p not in kb); print('한국 마우스 묶음 뺀', len(KR) - len(kb), c.most_common(3))
# 우팅 키보드 비율 요약(모든 게임 / CS2)
for c_ in ('United States', 'Germany', 'United Kingdom', 'Poland', 'Canada', 'Australia', 'Russia', 'Brazil', 'China', 'South Korea', 'France', 'Ukraine'):
    L = [p for p in new if p['country'] == c_ and br(p, 'keyboard')]; w = sum(br(p, 'keyboard') == 'wooting' for p in L)
    print(f'  우팅 {c_} {w}/{len(L)} {w/len(L)*100:.0f}%')
