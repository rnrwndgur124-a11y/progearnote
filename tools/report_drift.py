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

# (slug, 무엇, 본문 값, 지금 값을 내는 함수, 종류: 'n' 인원(10% 넘게 다르면 알림) / 'eq' 결론(다르면 알림))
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
