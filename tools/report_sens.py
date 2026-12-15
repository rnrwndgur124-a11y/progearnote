# 데이터 리포트용 마우스 무게·감도 집계: python3 tools/report_sens.py  (게임끼리 비교하려고 감도를 cm/360 으로 바꾼다)
import sys, os, re, statistics as st
from collections import Counter, defaultdict
sys.argv = ['x', '/tmp/_report']
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import build as B
import report_mouse as M

YAW = {'valorant': .07, 'counterstrike': .022, 'apexlegends': .022, 'overwatch': .0066, 'rainbowsix': .00572958}   # 게임 감도 1일 때 카운트당 회전(도)
def cm(p): return 360 * 2.54 / (p['set']['edpi'] * YAW[p['game']])
W = {B.norm(a): m for m in B.MSPEC.values() for a in [m['name']] + m.get('alias', [])}
# mouse_specs.json 에 없는 마우스: 제조사 표기(2026-12-16 확인). 뒤의 4종은 TechPowerUp 실측값
X = [(r'^zowieec1dw', 63), (r'^zowieec2dw', 60), (r'^zowieec3dw', 59), (r'^zowieec1cw', 79), (r'^zowieec2cw', 77), (r'^zowieec3cw', 76),
     (r'^razerdeathadderv3(pro)?hyperspeed', 55), (r'^razer(viperminisignatureedition|vmse)', 49), (r'^razerviperv2pro', 58), (r'^wl ?mousebeastxminipro', 34), (r'^wlmousebeastxpro', 39), (r'^wlmousebeastxmax', 42),
     (r'^pulsarx2crazylightmini', 36), (r'^pulsarx2crazylight$', 39),
     (r'^lamzuthorn', 54), (r'^lamzuatlantismini(4k|pro)?$', 49), (r'^lamzuatlantis(4k)?$', 55), (r'^endgame(gear)?op18k(gamingmouse)?$', 49)]
def weight(p):
    if not p['gear'].get('mouse', {}).get('model'): return None
    n = B.norm(p['gear']['mouse']['full'])
    for r, g in X:
        if re.search(r, n): return g
    return M.G.get(M.model(p)) or (W.get(B.norm(p['gear']['mouse']['full'])) or {}).get('g')
def q(L, f): L = sorted(L); return st.quantiles(L, n=100, method='inclusive')[f - 1]
def ok(p):
    if p['game'] not in YAW or not p['set'].get('edpi'): return False
    return 8 <= cm(p) <= 150   # 자릿수 오류로 보이는 값은 뺀다

YD = re.compile(r'20\d\d-(0?[1-9]|1[0-2])-')
def sy(p):   # 감도를 확인한 해(장비 날짜와 다를 수 있다). 없으면 장비 날짜
    d = p['set'].get('date') or ''
    d = d if YD.match(d) else p['date']
    return d[:4]

if __name__ == '__main__':
    P = [p for p in B.load() if p['game'] in YAW and YD.match(p['date'] or '')]
    NEW = [p for p in P if sy(p) >= '2025' and p['set'].get('edpi')]; GN = [p for p in P if p['date'][:4] >= '2025' and p['gear'].get('mouse', {}).get('model')]
    print('감도 기록', len(NEW), '쓴 것', sum(map(ok, NEW)), '| 마우스 기록', len(GN), '무게 확인', sum(1 for p in GN if weight(p)))
    both = []
    for g in YAW:
        K = [p for p in NEW if p['game'] == g and ok(p)]; w = [p for p in GN if p['game'] == g]; ww = [weight(p) for p in w if weight(p)]
        c = [cm(p) for p in K]; e = [p['set']['edpi'] for p in K]; d = Counter(p['set'].get('dpi') for p in K)
        print(f"\n{g}: 감도 {len(K)}명(뺀 기록 {[(p['id'], p['set']['edpi']) for p in NEW if p['game'] == g and not ok(p)]}) eDPI 평균 {st.mean(e):.0f} 중앙 {st.median(e):g} | cm/360 중앙 {st.median(c):.1f} 가운데 절반 {q(c,25):.1f}~{q(c,75):.1f} | 20~80cm {sum(20<=x<=80 for x in c)} <20 {sum(x<20 for x in c)} >80 {sum(x>80 for x in c)} | 40cm 이상 {sum(x>=40 for x in c)}")
        print('   DPI', sum(v for k, v in d.items() if k), d.most_common(4))
        print(f"   무게 {len(ww)}/{len(w)}명 평균 {st.mean(ww):.1f} 중앙 {st.median(ww):g} <50 {sum(x<50 for x in ww)} 50~59 {sum(50<=x<60 for x in ww)} 60~69 {sum(60<=x<70 for x in ww)} ≥70 {sum(x>=70 for x in ww)} | 모델 {Counter(M.model(p) for p in w).most_common(3)}")
        both += [(cm(p), weight(p), g) for p in K if p['date'][:4] >= '2025' and weight(p)]
        for y in range(2020, 2027):
            S = [p for p in P if p['game'] == g and sy(p) == str(y) and ok(p)]; W_ = [weight(p) for p in P if p['game'] == g and p['date'][:4] == str(y) and weight(p)]
            if len(S) >= 10 and len(W_) >= 10: dd = Counter(p['set'].get('dpi') for p in S); print(f"   {y}: 감도 {len(S)}명 중앙 {st.median(cm(p) for p in S):.1f}cm eDPI {st.median(p['set']['edpi'] for p in S):g} 1600DPI {dd[1600]/len(S)*100:.0f}% 400DPI {dd[400]/len(S)*100:.0f}% | 무게 {len(W_)}명 평균 {st.mean(W_):.1f} 중앙 {st.median(W_):g} 70g이상 {sum(x>=70 for x in W_)}")
    print('\n4게임 감도', sum(1 for p in NEW if ok(p) and p['game'] != 'rainbowsix'), '20~80cm', sum(20 <= cm(p) <= 80 for p in NEW if ok(p) and p['game'] != 'rainbowsix'))
    for g in ('valorant', 'counterstrike'):
        T = sorted(a for a in both if a[2] == g); n = len(T) // 3
        print(g, '감도와 무게', len(T), '명, 순위상관', round(st.correlation([a[0] for a in T], [a[1] for a in T], method='ranked'), 2), *[f"{nm} {len(S)}명 {S[0][0]:.0f}~{S[-1][0]:.0f}cm 평균 {st.mean(a[1] for a in S):.1f}g 중앙 {st.median(a[1] for a in S):g}g" for nm, S in (('빠른', T[:n]), ('중간', T[n:-n]), ('느린', T[-n:]))], sep=' | ')
    for g in ('valorant', 'counterstrike'):   # DPI 를 올린 선수가 더 느린가
        for y in ('2021', '2023', '2024', '2025', '2026', '2025+'):
            S = [p for p in P if p['game'] == g and ok(p) and (sy(p) >= '2025' if y == '2025+' else sy(p) == y)]
            print(g, y, *[f"{d}DPI {len(L)}명 {st.median(L):.1f}cm" for d in (400, 800, 1600) for L in [[cm(p) for p in S if p['set'].get('dpi') == d]] if len(L) >= 5], sep=' | ')
    for g in ('valorant', 'counterstrike', 'apexlegends', 'overwatch'):
        print(g, [round(q([cm(p) for p in NEW if p['game'] == g and ok(p)], f), 1) for f in (5, 10, 25, 50, 75, 90, 95)], Counter(p['set']['edpi'] for p in NEW if p['game'] == g and ok(p)).most_common(3), '은퇴 등', Counter(p['status'] for p in NEW if p['game'] == g and ok(p)), min(p['set'].get('date') or p['date'] for p in NEW if p['game'] == g and sy(p) >= '2025'), max((p['set'].get('date') or p['date']) for p in NEW if p['game'] == g))
    import random; random.seed(1)
    for y in ('2021', '2026'):   # 표본이 바뀌어도 차이가 남는지(2,000번 다시 뽑기)
        S = [cm(p) for p in P if p['game'] == 'valorant' and ok(p) and sy(p) == y]
        b = sorted(st.median(random.choices(S, k=len(S))) for _ in range(2000)); print('발로란트', y, len(S), f"중앙값 95% 범위 {b[50]:.1f}~{b[1949]:.1f}cm")
