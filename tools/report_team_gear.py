"""같은 팀 선수는 같은 장비를 쓸까(팀 안 일치율) 숫자 다시 세기: python3 tools/report_team_gear.py
- 대상: 사이트에 싣는 선수 중 장비 기록 날짜가 2024-12-01 이후이고 팀 이름이 적힌 선수(팀 = 리퀴피디아 현재 소속, 기록 날짜와 다를 수 있음)
- 같은 게임·같은 팀에 그 부위 기록이 3명 이상인 팀만. '일치율' = 그 팀에서 가장 많이 쓰는 브랜드를 쓰는 선수 비율
- 비교 기준: 같은 게임 전체 선수를 팀과 관계없이 같은 인원으로 무작위로 묶었을 때의 일치율(2,000번 평균)
- 제품 집계는 build.gear_counts 와 같은 이름 정리(norm)"""
import sys, os, random, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', '/tmp/_r']; sys.path[:0] = [os.path.join(HERE, '..')]
import build
random.seed(7)
ps = [p for p in build.load() if (p.get('date') or '') >= '2024-12-01' and (p.get('team') or '').strip()]
print('대상', len(ps), collections.Counter(p['game'] for p in ps).most_common(10))
def brand(g):
    b = (g.get('brand') or g['full'].split()[0]).strip().lower()
    return {'benq': 'zowie'}.get(b, b)
SL = ('mouse', 'keyboard', 'headset', 'mousepad', 'monitor')
OUT = {}
for slot in SL:
    for key, f in (('브랜드', lambda g: brand(g)), ('제품', lambda g: build.norm(g['full']))):
        tot = [0, 0]; base = [0.0, 0]; teams = []
        bygame = collections.defaultdict(list)
        for p in ps:
            g = dict(p['gear']).get(slot)
            if g and g.get('full'): bygame[p['game']].append((p['team'].strip(), f(g), p['title']))
        for gm, rs in bygame.items():
            tm = collections.defaultdict(list)
            for t, v, nm in rs: tm[t].append((v, nm))
            pool = [v for _, v, _ in rs]
            for t, vs in tm.items():
                if len(vs) < 3: continue
                c = collections.Counter(v for v, _ in vs); top, k = c.most_common(1)[0]
                tot[0] += k; tot[1] += len(vs); teams.append((gm, t, len(vs), top, k))
                s = 0
                for _ in range(2000):
                    smp = random.sample(pool, len(vs)); s += collections.Counter(smp).most_common(1)[0][1]
                base[0] += s / 2000; base[1] += len(vs)
        if tot[1]:
            full = sum(1 for x in teams if x[4] == x[2])
            print(f'{slot} {key}: 팀 {len(teams)} 선수 {tot[1]} 일치 {tot[0]} ({tot[0]*100/tot[1]:.1f}%) | 무작위 {base[0]*100/base[1]:.1f}% | 전원 같은 팀 {full}')
            OUT[(slot, key)] = teams
print('\n마우스 브랜드 전원 일치 팀(4명 이상)')
for gm, t, n, top, k in sorted(OUT[('mouse', '브랜드')], key=lambda x: -x[2]):
    if n >= 4 and k == n: print(' ', gm, t, n, top)
print('\n마우스 브랜드 4명 이상 팀 일치 분포', collections.Counter(f'{k}/{n}' for gm, t, n, top, k in OUT[('mouse', '브랜드')] if n >= 4).most_common(12))
print('\n헤드셋 브랜드 전원 일치 팀(4명 이상)', [(gm, t, n, top) for gm, t, n, top, k in OUT[('headset', '브랜드')] if n >= 4 and k == n])
print('\n게임별 마우스 브랜드 팀 수·일치율')
for gm in sorted(set(x[0] for x in OUT[('mouse', '브랜드')])):
    T = [x for x in OUT[('mouse', '브랜드')] if x[0] == gm]; a = sum(x[4] for x in T); b = sum(x[2] for x in T)
    print(' ', gm, len(T), b, f'{a*100/b:.0f}%')
