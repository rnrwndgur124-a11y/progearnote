"""워크래프트 3 프로 장비 vs FPS 프로 리포트 숫자 다시 세기: python3 tools/report_wc3.py
- 대상: 장비 기록 날짜(hw.date)가 2024-12-01 이후인 기록(제품 페이지 '2024년 12월 이후 확인'과 같은 기준). 같은 선수는 현재 기록 하나
- 모델 묶기는 반드시 build.gear_counts()(대소문자·표기만 다른 같은 제품을 합침)
- '모델 가짓수(73명 기준)': 표본 크기가 다르면 가짓수를 바로 비교할 수 없어서, 각 게임에서 73명을 무작위로 4,000번 뽑아 나온 가짓수의 평균
  (73 = 비교하는 게임 중 가장 작은 에이펙스 표본). 시드 고정
- 무게: build.MSPEC(제조사 사양) + 아래 EXTRA(제품 페이지 손글 분석에 출처를 단 값). 세대가 안 적힌 'Logitech G502' 는 세대마다 89~139g 이라 '미확인'
"""
import sys, os, collections, random, statistics
sys.argv = ['x']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build as B

# 제품 페이지(data/product_facts.json)에 출처와 함께 적은 무게(케이블 제외). 출처끼리 다른 것은 둘 다 같은 구간이라 앞 값만 씀
EXTRA = {'Logitech G102': 85,            # 3DNews 2020-06-11 85g · 긱맨 사양표 87g (둘 다 66~89g)
         'Razer Deathadder V3': 59,      # 테크파워업 사양표
         'Logitech G304': 99,            # 톰스하드웨어 2020-09-23 (AA 건전지 포함)
         'SteelSeries Sensei Ten': 92,   # 제품 페이지 사양표
         'Razer DeathAdder Essential': 96,
         'Glorious Model D': 68,         # 테크파워업 무광 68g · 유광 69g
         'Razer Deathadder V2 Pro': 87}  # 테크파워업 87g · 톰스하드웨어 88g
UNKNOWN = {B.norm('Logitech G502')}
GAMES = ['warcraft', 'counterstrike', 'valorant', 'apexlegends', 'overwatch', 'rainbowsix']
P = [p for p in B.load() if (p['date'] or '') >= '2024-12-01']
def grp(g, slot='mouse'): return [p for p in P if p['game'] == g and p['gear'].get(slot)]
def weight(name):
    k = B.norm(name)
    if k in UNKNOWN: return None
    for e, w in EXTRA.items():
        if B.norm(e) == k: return w
    m = B.MSPEC.get(k)
    return m['g'] if m else None
def band(w): return '65g 이하' if w <= 65 else '66~89g' if w <= 89 else '90g 이상'
def rare(G, n=73, it=4000):
    rnd = random.Random(7); names = [B.norm(p['gear']['mouse']['full']) for p in G]
    if len(names) <= n: return float(len(set(names)))
    return statistics.mean(len(set(rnd.sample(names, n))) for _ in range(it))
def stats():
    out = {}
    for g in GAMES:
        G = grp(g); c = B.gear_counts(G, 'mouse'); n = len(G)
        ws = [weight(k) for k, v in c.items() for _ in range(v)]
        known = [w for w in ws if w is not None]
        bd = collections.Counter(band(w) for w in known)
        out[g] = dict(n=n, models=len(c), top=c.most_common(5), top1=c.most_common(1)[0][1] / n * 100,
                      top5=sum(v for _, v in c.most_common(5)) / n * 100, rare=rare(G), known=len(known), band=bd,
                      med=statistics.median(known) if known else None)
    return out
if __name__ == '__main__':
    S = stats()
    for g, s in S.items():
        print(f"\n== {g}: 마우스 {s['n']}명, 모델 {s['models']}가지, 73명 기준 {s['rare']:.1f}가지, 1위 {s['top1']:.1f}%, 상위5 {s['top5']:.1f}%")
        print('   상위', s['top'])
        print(f"   무게 확인 {s['known']}/{s['n']} ({s['known'] / s['n'] * 100:.0f}%) 중앙값 {s['med']}g", {k: f"{v} ({v / s['known'] * 100:.0f}%)" for k, v in s['band'].items()})
    W = [p for p in P if p['game'] == 'warcraft']
    print('\n워3 기록', len(W), '날짜 상위', collections.Counter(p['date'] for p in W).most_common(5))
    print('나라', collections.Counter(p['country'] for p in W).most_common(8))
    for slot in ['keyboard', 'headset', 'pad', 'monitor']:
        for g in ['warcraft', 'counterstrike', 'valorant']:
            G = grp(g, slot); n = len([p for p in P if p['game'] == g])
            c = B.gear_counts(G, slot)
            print(f'{slot} {g}: 기록 {len(G)}/{n} ({len(G) / n * 100:.0f}%) 모델 {len(c)} 상위 {c.most_common(3)}')
    print('\n브랜드(워3 마우스)', collections.Counter(p['gear']['mouse']['brand'].strip().title() for p in grp('warcraft')).most_common(8))
    print('한국', [(p['slug'], p['ko'], p['date'], p['gear']['mouse']['full']) for p in grp('warcraft') if p['country'] == 'South Korea'])
    hz = [p['refresh'] for p in W if p.get('refresh')]
    print('주사율 적힌 워3 기록', len(hz), hz)
