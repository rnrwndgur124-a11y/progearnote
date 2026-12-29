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

def _mod(name):   # tools/report_<name>.py 를 출력 없이 가져온다(셈법을 그대로 쓰기 위해)
    import io, contextlib, importlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    with contextlib.redirect_stdout(io.StringIO()):
        return importlib.import_module('report_' + name)

def _yr(M, ys): return [r for r in M.rows if r['y'] in ys]
def _share(rs, key, val): return sum(1 for r in rs if r[key] == val) / len(rs) * 100 if rs else 0

def brand_shift():   # 12-23 마우스 브랜드 변화: 빅3 밖 보정 비율 2020 < 20%, 2026 > 30%(제목 결론)
    M = _mod('brand_shift')
    o = lambda y: (1 - sum(M.adj(_yr(M, (y,)))[k] for k in M.BIG)) * 100
    return len(M.rows), o('2020') < 20 and o('2026') > 30

def brand_shift_cs():   # CS2 2025~2026 1위 브랜드
    M = _mod('brand_shift')
    return collections.Counter(r['b'] for r in _yr(M, ('2025', '2026')) if r['g'] == 'counterstrike').most_common(1)[0][0]

def brand_shift_apex():   # 에이펙스 2025~2026 빅3 밖이 과반
    M = _mod('brand_shift')
    rs = [r for r in _yr(M, ('2025', '2026')) if r['g'] == 'apexlegends']
    return sum(1 for r in rs if r['b'] not in M.BIG) / len(rs) > .5

def headset_shift():   # 12-23 헤드셋 변화: 무선 보정 2020 < 10% → 2026 > 30%, 하이퍼엑스 2026 1위(제목·설명 결론)
    M = _mod('headset_shift')
    k20, k26 = M.adj(_yr(M, ('2020',)), 'k'), M.adj(_yr(M, ('2026',)), 'k')
    b26 = M.adj(_yr(M, ('2026',)), 'b')
    return len(M.rows), k20['무선'] < .10 and k26['무선'] > .30 and b26.most_common(1)[0][0] == '하이퍼엑스'

def headset_iem():   # 레식·에이펙스 2025~2026 이어폰이 셋 중 한 명꼴(25% 이상)
    M = _mod('headset_shift')
    rs = _yr(M, ('2025', '2026'))
    return all(_share([r for r in rs if r['g'] == g], 'k', '이어폰') >= 25 for g in ('rainbowsix', 'apexlegends'))

def kb_size():   # 12-24 키보드 크기 변화: 미분류 뺀 비율로 60% 두 배 넘게 늘고 풀배열 10% 아래(제목 결론)
    M = _mod('kb_size')
    def sh(y, k):
        w = M.adj(_yr(M, (y,))); return w[k] / (1 - w['미분류'])
    return len(M.rows), sh('2026', '60%') > 2 * sh('2020', '60%') and sh('2026', '풀배열') < .10

def pad_shift():   # 12-24 패드 변화: 아티산 2026 보정 1위·30% 넘음, QcK 계열 2020의 절반 아래(제목 결론)
    M = _mod('pad_shift')
    f20, f26 = M.adj(_yr(M, ('2020',)), 'f'), M.adj(_yr(M, ('2026',)), 'f')
    return len(M.rows), f26['아티산'] > .30 and f26['QcK 계열'] < f20['QcK 계열'] / 2 and M.adj(_yr(M, ('2026',)), 'b').most_common(1)[0][0] == '아티산'

def pad_cs():   # CS2만 QcK 계열이 2025~2026 1위
    M = _mod('pad_shift')
    return collections.Counter(r['f'] for r in _yr(M, ('2025', '2026')) if r['g'] == 'counterstrike').most_common(1)[0][0]

def monitor_shift():   # 12-24 모니터 변화: 조위 2026 보정 50% 넘음(제목 결론)
    M = _mod('monitor_shift')
    return len(M.rows), M.adj(_yr(M, ('2026',)), 'b')['조위'] > .5

def monitor_oled():   # 2025~2026 OLED 기록 수, 그중 CS2 0건(설명·'OLED 36건' 단락)
    M = _mod('monitor_shift')
    o = [r for r in _yr(M, ('2025', '2026')) if r['o']]
    return len(o), sum(1 for r in o if r['g'] == 'counterstrike')

def kr_world():   # 12-24 한국 vs 해외: 기준 인원·한국 인원, 한국 레이저 마우스 비율이 해외의 2배 넘음·한국 헤드셋 하이퍼X 0명(제목·설명 결론)
    M = _mod('kr_vs_world')
    def rz(L):
        L = [p for p in L if (p['gear'].get('mouse') or {}).get('full')]
        return sum(1 for p in L if (p['gear']['mouse'].get('brand') or p['gear']['mouse']['full']).lower().startswith('razer')) / len(L)
    hx = sum(1 for p in M.kr if (p['gear'].get('headset') or {}).get('full', '').lower().startswith(('hyperx', 'hyper x')))
    return len(M.new), len(M.kr), rz(M.kr) > 2 * rz(M.ot) and hx == 0

def brand_set():   # 12-25 한 브랜드 세트: 세 부위 기록 인원·한 브랜드 인원, 로지텍이 가장 많음
    M = _mod('brand_set')
    return len(M.N), len(M.same), collections.Counter(M.br(p, 'mouse') for p in M.same).most_common(1)[0][0]

def iem():   # 12-25 이어폰 순위: 헤드셋 칸 인원·이어폰 인원, 1위 계열, 레식 3명 중 1명꼴(25% 이상)
    M = _mod('iem')
    top1 = collections.Counter(M.fam(p['gear']['headset']['full']) for p in M.I).most_common(1)[0][0]
    r6 = [p for p in M.H if p['game'] == 'rainbowsix']
    return len(M.H), len(M.I), top1, sum(1 for p in r6 if p in M.I) / len(r6) >= .25

def pubg_recent():   # 12-16 배그 프로 장비 모음: 2024년 이후 장비 기록 선수, 240Hz 이상, 지슈라2 계열(표기 6가지), 아티산 패드
    import re as _re
    R = [p for p in ps if p['game'] == 'pubg' and (p.get('date') or '') >= '2024' and p['gear']]
    hz = lambda p: int(_re.match(r'\d+', p['refresh']).group()) if _re.match(r'\d+', p['refresh'] or '') else 0
    sl2 = lambda p: bool(_re.search(r'superlight.*2|superlight gpro2', (p['gear'].get('mouse') or {}).get('full', '').lower()))
    art = lambda p: 'artisan' in (p['gear'].get('pad') or {}).get('full', '').lower()
    return len(R), sum(hz(p) >= 240 for p in R), sum(map(sl2, R)), sum(map(art, R))

def osu_tab():   # 12-17 osu! 태블릿: 태블릿 칸 인원, 1위 묶음, 2025~26 인원·영역 폭 중앙값, 2025~26 신용카드보다 폭·높이 모두 작은 비율 과반
    M = _mod('osu')
    T = M.T
    R = [v for p, v in T if M.yr(v['date']) >= 2025]
    A = [(M.num(v.get('width')), M.num(v.get('height'))) for v in R]; A = [a for a in A if a[0] and a[1]]
    W = [a[0] for a in A if 10 < a[0] < 350 and 10 < a[1] < 250]
    return (len(T), collections.Counter(M.grp(M.tab(v)) for p, v in T).most_common(1)[0][0], len(R),
            statistics.median(W), sum(a[0] <= 85.6 and a[1] <= 54 for a in A) / len(A) > .5)

def mmo_mouse():   # 12-17 MMO 마우스: 마우스 모델이 적힌 기록, 12버튼 계열(G604 뺀 것)
    import json
    P = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'players.json'), encoding='utf-8'))
    n = hit = 0
    for v in P.values():
        for x in (v if isinstance(v, list) else v.values()):
            h = x.get('hw', {})
            if not h.get('mouse-model'): continue
            n += 1; s = h.get('mouse-brand', '') + ' ' + h['mouse-model']
            hit += any(k in s for k in ('Naga', 'G600', 'Scimitar', 'Aerox 9'))
    return n, hit

def shure_iem():   # 12-17 배그 모바일 글: 헤드셋·이어폰 기록, 슈어 이어폰, 그중 215 계열(tools/report_mobile.py 셈법)
    import json
    A = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'players.json'), encoding='utf-8'))
    n = sh = s215 = 0
    for L in A.values():
        for p in L:
            h = p.get('hw') or {}
            b, s = (h.get('headset-brand') or '').strip().lower(), (h.get('headset-model') or '').strip().lower()
            if not s: continue
            n += 1
            if 'shure' in b and 'srh' not in s:
                sh += 1; s215 += '215' in s
    return n, sh, s215

def streamer():   # 12-29 17:30 한국 스트리머 vs 프로: 2025년 이후 프로 헤드셋 칸·이어폰 비율 15% 미만(본문 '몇 배'), 한국 프로 마우스 레이저+로지텍 비율, 조위 모니터 비율
    M = _mod('streamer'); o = M.pro_side()
    a, k = o['all'], o['kr']
    return a['hs'], a['iem_pct'] < 15, a['kb'], k['people'], a['zowie_pct'] < 55

def fps_res():   # 12-30 발로란트·에이펙스·레식·오버워치 해상도: 기록 수, 발로란트·에이펙스 16:9 밖 비율이 2020~21보다 2025~26에 높음, 레식 1440p 2025~26 20% 넘음(제목 결론)
    M = _mod('fps_res')
    def non(g, pr):
        x = [r for r in M.ALL[g] if M.period(r['y']) == pr]; return sum(r['a'] != '16:9' for r in x) / len(x)
    r6 = [r for r in M.ALL['rainbowsix'] if M.period(r['y']) == '2025~26']
    return (sum(len(v) for v in M.ALL.values()),
            non('valorant', '2025~26') > non('valorant', '2020~21') and non('apexlegends', '2025~26') > non('apexlegends', '2020~21'),
            sum(r['res'].endswith('x1440') for r in r6) / len(r6) > 0.2)

def wc3():   # 12-30 워3 vs FPS: 워3 마우스 기록 수, 무게 중앙값이 FPS 다섯 게임 모두보다 무거움(제목 결론), 워3 조위 모니터 0명(제목 결론)
    M = _mod('wc3'); S = M.stats()
    zw = sum(1 for p in M.grp('warcraft', 'monitor') if 'zowie' in M.B.norm(p['gear']['monitor']['full']))
    return (S['warcraft']['n'], all(S['warcraft']['med'] > S[g]['med'] + 15 for g in M.GAMES[1:]), zw == 0)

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
    # 12-29 14:30 확대(ChatGPT 1번): 2020→2026 변화 리포트 5편, 각 리포트 스크립트 셈법 그대로
    ('pro-mouse-brand-shift-2020-2026', '마우스 기록 수', 3926, lambda: brand_shift()[0], 'n'),
    ('pro-mouse-brand-shift-2020-2026', '빅3 밖 2020 20% 미만 → 2026 30% 넘음(제목 결론)', True, lambda: brand_shift()[1], 'eq'),
    ('pro-mouse-brand-shift-2020-2026', 'CS2 2025~2026 1위 브랜드', '로지텍', brand_shift_cs, 'eq'),
    ('pro-mouse-brand-shift-2020-2026', '에이펙스 2025~2026 빅3 밖 과반', True, brand_shift_apex, 'eq'),
    ('pro-headset-shift-2020-2026', '헤드셋 기록 수', 3767, lambda: headset_shift()[0], 'n'),
    ('pro-headset-shift-2020-2026', '무선 10% 미만 → 30% 넘음·하이퍼엑스 2026 1위(제목 결론)', True, lambda: headset_shift()[1], 'eq'),
    ('pro-headset-shift-2020-2026', '레식·에이펙스 2025~2026 이어폰 25% 이상', True, headset_iem, 'eq'),
    ('pro-keyboard-size-shift-2020-2026', '키보드 기록 수', 3810, lambda: kb_size()[0], 'n'),
    ('pro-keyboard-size-shift-2020-2026', '60% 두 배 넘게·풀배열 10% 미만(제목 결론)', True, lambda: kb_size()[1], 'eq'),
    ('pro-mousepad-shift-2020-2026', '패드 기록 수', 3671, lambda: pad_shift()[0], 'n'),
    ('pro-mousepad-shift-2020-2026', '아티산 2026 1위·30% 넘음, QcK 절반 아래(제목 결론)', True, lambda: pad_shift()[1], 'eq'),
    ('pro-mousepad-shift-2020-2026', 'CS2 2025~2026 1위 계열', 'QcK 계열', pad_cs, 'eq'),
    ('pro-monitor-brand-shift-2020-2026', '모니터 기록 수', 3740, lambda: monitor_shift()[0], 'n'),
    ('pro-monitor-brand-shift-2020-2026', '조위 2026 절반 넘음(제목 결론)', True, lambda: monitor_shift()[1], 'eq'),
    ('pro-monitor-brand-shift-2020-2026', '2025~2026 OLED 기록 수', 36, lambda: monitor_oled()[0], 'n'),
    ('pro-monitor-brand-shift-2020-2026', '2025~2026 CS2 OLED 0건(설명 문장)', 0, lambda: monitor_oled()[1], 'eq'),
    ('korean-pro-gear-vs-world', '2024-12 이후 기준 인원', 1032, lambda: kr_world()[0], 'n'),
    ('korean-pro-gear-vs-world', '한국 선수 인원', 32, lambda: kr_world()[1], 'n'),
    ('korean-pro-gear-vs-world', '한국 레이저 마우스 해외의 2배 넘음·한국 하이퍼X 헤드셋 0명(제목·설명 결론)', True, lambda: kr_world()[2], 'eq'),
    ('pro-same-brand-gear-set', '세 부위 모두 기록 인원', 761, lambda: brand_set()[0], 'n'),
    ('pro-same-brand-gear-set', '한 브랜드로 맞춘 인원', 74, lambda: brand_set()[1], 'n'),
    ('pro-same-brand-gear-set', '한 브랜드 세트 1위 브랜드', 'logitech', lambda: brand_set()[2], 'eq'),
    ('pro-gamer-earphone-iem-share', '헤드셋 칸 기록 인원', 840, lambda: iem()[0], 'n'),
    ('pro-gamer-earphone-iem-share', '이어폰 인원', 118, lambda: iem()[1], 'n'),
    ('pro-gamer-earphone-iem-share', '1위 이어폰 계열', 'Truthear x Crinacle Zero 계열', lambda: iem()[2], 'eq'),
    ('pro-gamer-earphone-iem-share', '레식 이어폰 25% 이상(설명 문장)', True, lambda: iem()[3], 'eq'),
    # 12-29 15:30 확대(14:30 '다음' ②): 데이터가 매일 바뀌는 players.json 기반 리포트 4편. lck-pro-headset-mouse(lck_gear.json 고정 표)·sf6 레버 글(GameWith 고정 표)은 데이터가 바뀌지 않아 뺌
    ('pubg-pro-gear-list', '2024년 이후 장비 기록 선수', 19, lambda: pubg_recent()[0], 'n'),
    ('pubg-pro-gear-list', '그중 240Hz 이상', 18, lambda: pubg_recent()[1], 'n'),
    ('pubg-pro-gear-list', '지슈라2 계열(표기 합침)', 6, lambda: pubg_recent()[2], 'n'),
    ('pubg-pro-gear-list', '아티산 패드', 8, lambda: pubg_recent()[3], 'n'),
    ('osu-tablet-area-keyboard', '태블릿 칸 인원', 123, lambda: osu_tab()[0], 'n'),
    ('osu-tablet-area-keyboard', '1위 묶음(제목·설명 결론)', '원 바이 와콤 소형 CTL-472', lambda: osu_tab()[1], 'eq'),
    ('osu-tablet-area-keyboard', '2025~26 태블릿 인원', 51, lambda: osu_tab()[2], 'n'),
    ('osu-tablet-area-keyboard', '2025~26 영역 폭 중앙값(mm)', 73.75, lambda: osu_tab()[3], 'n'),
    ('osu-tablet-area-keyboard', '2025~26 절반 넘게 신용카드보다 작음(설명 결론)', True, lambda: osu_tab()[4], 'eq'),
    ('mmo-mouse-guide', '마우스 모델 기록', 5670, lambda: mmo_mouse()[0], 'n'),
    ('mmo-mouse-guide', '12버튼 계열', 6, lambda: mmo_mouse()[1], 'n'),
    ('pubg-mobile-pro-phone-earphone-settings', '헤드셋·이어폰 기록', 6025, lambda: shure_iem()[0], 'n'),
    ('pubg-mobile-pro-phone-earphone-settings', '슈어 이어폰', 56, lambda: shure_iem()[1], 'n'),
    ('pubg-mobile-pro-phone-earphone-settings', '그중 215 계열', 45, lambda: shure_iem()[2], 'n'),
    ('korean-streamer-gear-vs-pro', '2025년 이후 프로 헤드셋 칸', 802, lambda: streamer()[0], 'n'),
    ('korean-streamer-gear-vs-pro', '프로 이어폰 15% 미만(스트리머 77%의 몇 분의 1)', True, lambda: streamer()[1], 'eq'),
    ('korean-streamer-gear-vs-pro', '2025년 이후 프로 키보드 기록', 889, lambda: streamer()[2], 'n'),
    ('korean-streamer-gear-vs-pro', '2025년 이후 한국 프로', 32, lambda: streamer()[3], 'n'),
    ('korean-streamer-gear-vs-pro', '프로 조위 모니터 스트리머(62%)보다 낮음', True, lambda: streamer()[4], 'eq'),
    ('fps-pro-resolution-valorant-apex-r6-ow', '해상도 기록 수', 1822, lambda: fps_res()[0], 'n'),
    ('fps-pro-resolution-valorant-apex-r6-ow', '발로란트·에이펙스 16:9 밖 비율 증가(제목 결론)', True, lambda: fps_res()[1], 'eq'),
    ('fps-pro-resolution-valorant-apex-r6-ow', '레식 2025~26 1440p 20% 넘음(제목 결론)', True, lambda: fps_res()[2], 'eq'),
    ('warcraft3-pro-gear-vs-fps-pro', '워3 마우스 기록 수', 87, lambda: wc3()[0], 'n'),
    ('warcraft3-pro-gear-vs-fps-pro', '워3 무게 중앙값이 FPS 다섯 게임보다 15g 넘게 무거움(제목 결론)', True, lambda: wc3()[1], 'eq'),
    ('warcraft3-pro-gear-vs-fps-pro', '워3 조위 모니터 0명(제목 결론)', True, lambda: wc3()[2], 'eq'),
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
