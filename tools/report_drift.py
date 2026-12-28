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
