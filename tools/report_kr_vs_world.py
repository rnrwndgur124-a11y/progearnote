"""한국 프로 vs 해외 프로 장비 차이 글 숫자 다시 세기: python3 tools/report_kr_vs_world.py
사이트 기준(build.gear_counts·recent.split, 10명 미만 게임 제외)으로 최근 2년(recent.cutoff 이후) 기록만 센다. 같은 제품의 대소문자 차이는 norm 으로 합친다."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facts_env import B, ps
import recent as R
new, _ = R.split(B, ps)
kr = [p for p in new if p['country'] == 'South Korea']; ot = [p for p in new if p['country'] != 'South Korea']
print('기준', R.since_txt(B), '전체', len(new), '한국', len(kr), '해외', len(ot))
print('한국 게임별', collections.Counter(p['game'] for p in kr).most_common())
def cnt(L, slot):
    c = B.gear_counts(L, slot); return {B.norm(n): (n, v) for n, v in c.items()}, sum(c.values())
def brand(L, slot):
    c = collections.Counter(); t = 0
    for p in L:
        f = p['gear'].get(slot, {}).get('full')
        if f: c[f.split()[0].lower()] += 1; t += 1
    return c, t
for slot in ('mouse', 'keyboard', 'pad', 'headset', 'monitor'):
    K, tk = cnt(kr, slot); O, to = cnt(ot, slot)
    print(f'\n[{slot}] 한국 {tk}명 · 해외 {to}명')
    for k, (n, v) in sorted(K.items(), key=lambda x: -x[1][1])[:6]:
        print(f'   {n:42s} 한국 {v:2d} ({v/tk*100:4.1f}%) | 해외 {O.get(k, ("", 0))[1]:3d} ({O.get(k, ("", 0))[1]/to*100:4.1f}%)')
    for k, (n, v) in sorted(O.items(), key=lambda x: -x[1][1])[:4]:
        print(f'   해외 상위 {n:36s} {v:3d} ({v/to*100:4.1f}%) | 한국 {K.get(k, ("", 0))[1]}')
    bk, _ = brand(kr, slot); bo, _ = brand(ot, slot)
    print('   브랜드 한국', [(b, v, round(v / tk * 100, 1)) for b, v in bk.most_common(4)])
    print('   브랜드 해외', [(b, v, round(v / to * 100, 1)) for b, v in bo.most_common(4)])
print('\n한국 선수', sorted((p['game'], p['id'], p['team'], p['date'], p['gear'].get('mouse', {}).get('full'), p['gear'].get('keyboard', {}).get('full'), p['gear'].get('headset', {}).get('full')) for p in kr))
# 같은 날짜에 같은 레이저 3종(바이퍼 V3 프로·헌츠맨 V3 프로 미니·블랙샤크 V2 프로)으로 기록된 발로란트 6명을 뺀 비교
SET = {B.norm(x) for x in ('Razer Viper V3 Pro', 'Razer DeathAdder V3 Pro', 'Razer Huntsman V3 Pro Mini', 'Razer Blackshark V2 Pro')}
six = [p for p in kr if p['game'] == 'valorant' and B.norm(p['gear'].get('keyboard', {}).get('full', '')) in SET and B.norm(p['gear'].get('headset', {}).get('full', '')) in SET]
print('\n같은 세트 6명', [(p['id'], p['date']) for p in six])
rest = [p for p in kr if p not in six]
for slot in ('mouse', 'keyboard', 'headset'):
    bk, tk = brand(rest, slot); bo, to = brand(ot, slot)
    print(f'  6명 뺀 한국 {slot} {tk}명', [(b, v, round(v / tk * 100, 1)) for b, v in bk.most_common(4)], '| 레이저 해외', round(bo['razer'] / to * 100, 1))
vk = [p for p in new if p['game'] == 'valorant']
bk, tk = brand([p for p in vk if p['country'] != 'South Korea'], 'mouse'); print('  발로 해외 마우스 레이저', bk['razer'], tk, round(bk['razer'] / tk * 100, 1))
ow = [p for p in new if p['game'] == 'overwatch']
for nm, L in (('오버워치 한국', [p for p in ow if p['country'] == 'South Korea']), ('오버워치 해외', [p for p in ow if p['country'] != 'South Korea'])):
    for slot in ('mouse', 'keyboard'):
        b, t = brand(L, slot); print('  ', nm, slot, t, [(x, v, round(v / t * 100, 1)) for x, v in b.most_common(3)])
