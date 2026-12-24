"""한 브랜드로 마우스·키보드·헤드셋을 맞춘 프로 비율 다시 세기: python3 tools/report_brand_set.py
사이트 기준(recent.split, 10명 미만 게임 제외). 브랜드 = 장비 이름 첫 단어(소문자). 세 부위가 모두 적힌 기록만 센다."""
import sys, os, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facts_env import B, ps
import recent as R
ALIAS = {'steelseries': 'steelseries', 'hyperx': 'hyperx', 'zowie': 'zowie', 'benq': 'zowie', 'logitech': 'logitech', 'logi': 'logitech'}
def br(p, s):
    f = (p['gear'].get(s) or {}).get('full') or ''
    if not f: return None
    b = f.split()[0].lower(); return ALIAS.get(b, b)
S3 = ('mouse', 'keyboard', 'headset')
def full3(L): return [p for p in L if all(br(p, s) for s in S3)]
new, old = R.split(B, ps)
N = full3(new)
same = [p for p in N if len({br(p, s) for s in S3}) == 1]
print('기준', R.since_txt(B), '세 부위 다 있는 기록', len(N), '한 브랜드', len(same), round(len(same) / len(N) * 100, 1))
print('브랜드별', collections.Counter(br(p, 'mouse') for p in same).most_common())
two = [p for p in N if len({br(p, s) for s in S3}) == 2]; print('두 부위만 같은 브랜드', len(two), round(len(two) / len(N) * 100, 1))
pair = collections.Counter()
for p in N:
    for a, b in (('mouse', 'keyboard'), ('mouse', 'headset'), ('keyboard', 'headset')):
        if br(p, a) == br(p, b): pair[(a, b)] += 1
print('부위 짝 같은 브랜드', {k: (v, round(v / len(N) * 100, 1)) for k, v in pair.items()})
# 브랜드별: 그 브랜드 마우스를 쓰는 사람 중 키보드·헤드셋도 같은 브랜드인 비율
mc = collections.Counter(br(p, 'mouse') for p in N)
for b, v in mc.most_common(6):
    L = [p for p in N if br(p, 'mouse') == b]
    k = sum(br(p, 'keyboard') == b for p in L); h = sum(br(p, 'headset') == b for p in L); a = sum(br(p, 'keyboard') == b and br(p, 'headset') == b for p in L)
    print(f'  {b} 마우스 {v}명 → 키보드 같은 {k} ({k/v*100:.1f}%) 헤드셋 같은 {h} ({h/v*100:.1f}%) 셋 다 {a} ({a/v*100:.1f}%)')
print('게임별')
for g, v in collections.Counter(p['game'] for p in N).most_common(8):
    L = [p for p in N if p['game'] == g]; s = [p for p in L if p in same]
    print(f'  {g} {len(L)} 한 브랜드 {len(s)} ({len(s)/len(L)*100:.1f}%)', collections.Counter(br(p, "mouse") for p in s).most_common(3))
# 같은 날짜·같은 세 제품 묶음(한꺼번에 정리됐을 수 있는 기록)
grp = collections.defaultdict(list)
for p in same:
    grp[(p['date'], tuple(B.norm(p['gear'][s]['full']) for s in S3))].append(p)
big = {k: v for k, v in grp.items() if len(v) >= 3}
print('같은 날 같은 세 제품 3명 이상 묶음', [(k[0], [p['gear'][s]['full'] for s in S3 for p in v[:1]], [(p['game'], p['id']) for p in v]) for k, v in big.items()])
inb = sum(len(v) for v in big.values()); rest = [p for p in same if not any(p in v for v in big.values())]
print('묶음 인원', inb, '묶음 뺀 한 브랜드', len(rest), round(len(rest) / (len(N) - inb) * 100, 1), collections.Counter(br(p, 'mouse') for p in rest).most_common(5))
print('가장 흔한 한 브랜드 세트(제품까지 같은 것)', collections.Counter(tuple(p['gear'][s]['full'] for s in S3) for p in same).most_common(6))
# 연도별(전체 기록, 기록 날짜의 연도)
print('연도별')
A = full3([p for p in ps if re.match(r'20\d\d', p.get('date') or '')])
for y in range(2019, 2027):
    L = [p for p in A if p['date'][:4] == str(y)]
    if not L: continue
    s = [p for p in L if len({br(p, x) for x in S3}) == 1]
    print(f'  {y} {len(L)} 한 브랜드 {len(s)} ({len(s)/len(L)*100:.1f}%)', collections.Counter(br(p, "mouse") for p in s).most_common(3))
print('브랜드 조합 상위', [(k, v, round(v / len(N) * 100, 1)) for k, v in collections.Counter(tuple(br(p, s) for s in S3) for p in N).most_common(8)])
print('키보드 브랜드', collections.Counter(br(p, 'keyboard') for p in N).most_common(5), '헤드셋 브랜드', collections.Counter(br(p, 'headset') for p in N).most_common(5))
C = [p for p in same if p['game'] == 'counterstrike']
print('CS 한 브랜드 세트', collections.Counter(tuple(p['gear'][s]['full'] for s in S3) for p in C).most_common(5))
print('CS 로지텍 한 브랜드 키보드', collections.Counter(p['gear']['keyboard']['full'] for p in C if br(p,'mouse')=='logitech').most_common(5), '헤드셋', collections.Counter(p['gear']['headset']['full'] for p in C if br(p,'mouse')=='logitech').most_common(4))
print('팀별 CS 로지텍 한 브랜드', collections.Counter(p['team'] or '-' for p in C).most_common(8))
for s, n in (('mouse', 'Logitech G PRO X SUPERLIGHT 2'), ('keyboard', 'Wooting 60HE+'), ('keyboard', 'Wooting 60HE'), ('headset', 'HyperX Cloud II')):
    c = B.gear_counts(N, s); print('세 부위 기록 중', s, n, sum(v for k, v in c.items() if B.norm(k) == B.norm(n)), sum(c.values()))
