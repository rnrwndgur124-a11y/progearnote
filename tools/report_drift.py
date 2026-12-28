# 리포트 본문 숫자 ↔ 지금 데이터 어긋남 점검 (2026-12-28 20:30, ChatGPT·Gemini 공통 권고 1순위)
# 쓰는 법: python3 tools/report_drift.py   (빌드 없이 build.load() 로 다시 셈)
# 리포트 본문은 발표 당시 스냅숏을 보존한다. 이 도구는 '결론(1위·순서)이 바뀌었는지'와 '인원이 10% 넘게 달라졌는지'만 알린다.
# 새 리포트를 검증하면 CHECKS 에 (slug, 설명, 본문에 적은 값, 계산 함수)를 한 줄씩 더한다.
import os, sys, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = sys.argv[:1]
import build

ps = build.load()
FPS = {'valorant', 'counterstrike', 'rainbowsix', 'overwatch', 'apexlegends'}

def sel(g, slot, y0='2025-01-01'):
    return [p for p in ps if p['game'] == g and (p.get('date') or '') >= y0 and p['gear'].get(slot, {}).get('full')]

def top(c, n=1):
    return [build.norm(k) for k, _ in c.most_common(n)]

def brand_order(xs, slot, n=2):
    return [b for b, _ in collections.Counter(p['gear'][slot]['brand'].lower() for p in xs).most_common(n)]

def ow_kr():
    kr = [p for p in ps if p['game'] == 'overwatch' and p['kr'] and (p.get('set') or {}).get('edpi')]
    return len(kr), statistics.median(p['set']['edpi'] for p in kr)

def hz26():
    r = [p for p in ps if p['game'] in FPS and (p.get('date') or '').startswith('2026') and p['refresh'].isdigit()]
    return len(r), sum(int(p['refresh']) >= 360 for p in r) / len(r) * 100 > 50

def _rs():   # tools/report_sens.py · report_pad.py 셈법 그대로(가져올 때 출력은 버림)
    import io, contextlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    with contextlib.redirect_stdout(io.StringIO()):
        import report_sens as S, report_pad as PD
    return S, PD

def sens_val_cs():
    S, _ = _rs()
    P = [p for p in build.load() if p['game'] in S.YAW and S.YD.match(p['date'] or '')]
    new = [p for p in P if S.sy(p) >= '2025' and p['set'].get('edpi')]
    med = lambda g, y: statistics.median(S.cm(p) for p in P if p['game'] == g and S.sy(p) == y and S.ok(p))
    return (sum(1 for p in new if p['game'] == 'valorant' and S.ok(p)),
            med('valorant', '2026') > med('valorant', '2021') + 5 and abs(med('counterstrike', '2026') - med('counterstrike', '2021')) < 3)

def polling():   # tools/report_polling.py 와 같은 셈: 2025년 이후 날짜, 1000·2000·4000·8000Hz, 선수당 최근 하나
    import json, re
    D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'players.json')))
    def hz(v):
        v = (v or '').lower().replace('hz', '').replace(',', '').strip()
        return {'4k': 4000, '8k': 8000}.get(v, int(v) if v.isdigit() else None)
    R = []
    for g, L in D.items():
        for p in L:
            ss = [s for s in (p.get('set') or {}).values() if re.match(r'^20\d\d-\d\d-\d\d$', s.get('date', '')) and s['date'] >= '2025-01-01' and hz(s.get('polling')) in (1000, 2000, 4000, 8000)]
            if ss: R.append(hz(max(ss, key=lambda s: s['date'])['polling']))
    return len(R), R.count(1000) * 2 > len(R)

def valpad():
    _, PD = _rs()
    R = [p for p in PD.PS if p['game'] == 'valorant' and PD.yr(p) >= 2025]
    return len(R), collections.Counter(map(PD.fam, R)).most_common(1)[0][0]

def since_all(slot, y0='2025-01-01'):
    return [p for p in ps if (p.get('date') or '') >= y0 and p['gear'].get(slot, {}).get('full')]

def mus(names):
    ks = {build.norm(x) for x in names}
    return [p for p in ps if build.norm(p['gear'].get('mouse', {}).get('full', '')) in ks]

def cmp_gv():
    sl2 = {build.norm(x) for x in ('Logitech G Pro X Superlight 2', 'Logitech G Pro Superlight 2', 'Logitech G Pro X Superlight 2 Wireless', 'Logitech G Pro X Superlight 2 Black', 'Logitech G Pro X Superlight 2 White')}
    v3 = {build.norm('Razer Viper V3 Pro')}
    c = lambda g, K: sum(1 for p in sel(g, 'mouse') if build.norm(p['gear']['mouse']['full']) in K)
    return c('valorant', v3) > c('valorant', sl2) and c('counterstrike', sl2) > c('counterstrike', v3)

# (slug, 무엇, 본문 값, 지금 값을 내는 함수, 종류: 'n' 인원(10% 넘게 다르면 알림) / 'eq' 결론(다르면 알림))
def r6_ads():   # tools/report_r6_ads.py 셈법(배율별 ADS 1배율 칸이 있는 레식 선수, 50 미만이 과반인지)
    import json
    raw = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'players.json'), encoding='utf-8'))
    tab = {}
    for r in raw['rainbowsix']:
        for tn, d in (r.get('set') or {}).items():
            if 'mouse' in tn.lower(): tab[build.clean(r.get('id')) or r['t']] = {k.lower(): v for k, v in d.items()}
    v = []
    for p in ps:
        if p['game'] != 'rainbowsix' or p['id'] not in tab: continue
        try: x = float(str(tab[p['id']].get('ads1x')).strip())
        except Exception: continue
        if x > 0: v.append(x)
    return len(v), sum(x < 50 for x in v) / len(v) > .5

def zero_xs():   # 12-29 06:30 gear/artisan-zero-xsoft 손글: 발로란트 제로 XSOFT·SOFT 계열 한 바퀴 거리 중앙값(전체 기간)
    import re as _re
    S, PD = _rs()
    def hard(p):
        n = build.norm(p['gear'].get('pad', {}).get('full', '')).lower()
        if not _re.search(r'artisan.*zero', n): return None
        return 'XSOFT' if 'xsoft' in n else 'SOFT' if 'soft' in n else None
    D = {h: [S.cm(p) for p in PD.PS if p['game'] == 'valorant' and hard(p) == h and S.ok(p)] for h in ('XSOFT', 'SOFT')}
    return len(D['XSOFT']), statistics.median(D['XSOFT']) > statistics.median(D['SOFT'])

CHECKS = [
    ('overwatch-korean-pro-sensitivity', '한국 OW 감도 인원', 98, lambda: ow_kr()[0], 'n'),
    ('overwatch-korean-pro-sensitivity', '한국 OW eDPI 중앙값', 4160, lambda: ow_kr()[1], 'eq'),
    ('valorant-pro-mouse-top10', '2025년 이후 발로란트 마우스 인원', 217, lambda: len(sel('valorant', 'mouse')), 'n'),
    ('valorant-pro-mouse-top10', '1위 모델', [build.norm('Razer Viper V3 Pro')], lambda: top(build.gear_counts(sel('valorant', 'mouse'), 'mouse')), 'eq'),
    ('valorant-pro-mouse-top10', '2026년 1위 모델', [build.norm('Logitech PRO X2 SUPERSTRIKE')], lambda: top(build.gear_counts(sel('valorant', 'mouse', '2026-01-01'), 'mouse')), 'eq'),
    ('cs2-pro-keyboard-brand-share', '2025년 이후 CS2 키보드 인원', 199, lambda: len(sel('counterstrike', 'keyboard')), 'n'),
    ('cs2-pro-keyboard-brand-share', '브랜드 1·2위', ['logitech', 'wooting'], lambda: brand_order(sel('counterstrike', 'keyboard'), 'keyboard'), 'eq'),
    ('pro-monitor-refresh-rate-size', '2026년 주사율 인원', 189, lambda: hz26()[0], 'n'),
    ('pro-monitor-refresh-rate-size', '2026년 360Hz 이상이 절반 넘음(제목 결론)', True, lambda: hz26()[1], 'eq'),
    # 12-28 21:30 검증 추가
    ('pro-mouse-weight-sensitivity', '2025년 이후 발로란트 감도 인원', 174, lambda: sens_val_cs()[0], 'n'),
    ('pro-mouse-weight-sensitivity', '발로란트 2021→2026 느려짐·CS 그대로(제목 결론)', True, lambda: sens_val_cs()[1], 'eq'),
    ('pro-mouse-polling-rate', '2025년 이후 폴링 인원', 457, lambda: polling()[0], 'n'),
    ('pro-mouse-polling-rate', '1,000Hz가 절반 넘음(결론)', True, lambda: polling()[1], 'eq'),
    ('valorant-mousepad-by-sensitivity', '2025년 이후 발로란트 패드 인원', 203, lambda: valpad()[0], 'n'),
    ('valorant-mousepad-by-sensitivity', '1위 패드', 'Artisan Zero', lambda: valpad()[1], 'eq'),
    # 12-28 22:30 비교 글(검색 유입 상위 gsc_keep) 검증 추가 — compare/ 주소도 같은 방식
    ('compare/logitech-g-pro-x-superlight-2-vs-razer-viper-v3-pro', '발로란트 2025년 이후 마우스 인원', 217, lambda: len(sel('valorant', 'mouse')), 'n'),
    ('compare/logitech-g-pro-x-superlight-2-vs-razer-viper-v3-pro', '발로란트는 바이퍼, CS2는 지슈라2(제목 결론)', True, lambda: cmp_gv(), 'eq'),
    ('compare/razer-deathadder-v3-pro-vs-razer-deathadder-v4-pro', 'V4 프로 사용 선수', 6, lambda: len(mus(['Razer DeathAdder V4 Pro'])), 'n'),
    ('compare/razer-deathadder-v3-pro-vs-razer-deathadder-v4-pro', 'V4 프로 선수 중 4,000Hz 이상 0명', 0, lambda: sum(1 for p in mus(['Razer DeathAdder V4 Pro']) if str((p.get('set') or {}).get('hz') or '').isdigit() and int(p['set']['hz']) >= 4000), 'eq'),
    ('compare/zowie-xl2566k-vs-zowie-xl2546x', '2025년 이후 모니터 기록', 794, lambda: len(since_all('monitor')), 'n'),
    ('compare/zowie-xl2566k-vs-zowie-xl2546x', '2025년 이후 모니터 1위 XL2566K', [build.norm('ZOWIE XL2566K')], lambda: top(build.gear_counts(since_all('monitor'), 'monitor')), 'eq'),
    # 12-29 04:30 레식 감도·ADS 리포트
    ('rainbow-six-siege-pro-sensitivity-ads', '1배율 ADS 칸 인원', 234, lambda: r6_ads()[0], 'n'),
    ('rainbow-six-siege-pro-sensitivity-ads', '1배율 50 미만이 과반(제목 결론)', True, lambda: r6_ads()[1], 'eq'),
    # 12-29 06:30 제품 손글 artisan-zero-xsoft 의 감도 비교 문장(손 숫자 20명·61명)
    ('gear/artisan-zero-xsoft', '발로란트 제로 XSOFT 계열 감도 인원', 20, lambda: zero_xs()[0], 'n'),
    ('gear/artisan-zero-xsoft', 'XSOFT 쪽이 SOFT보다 느린 감도(본문 결론)', True, lambda: zero_xs()[1], 'eq'),
]

bad = 0
for slug, what, stated, f, kind in CHECKS:
    now = f()
    if kind == 'n':
        warn = abs(now - stated) / stated > 0.10
    else:
        warn = now != stated
    bad += warn
    print(('⚠ ' if warn else 'ok ') + f"{slug} · {what}: 본문 {stated} / 지금 {now}")
print(f"점검 {len(CHECKS)}개 · 알림 {bad}개")
