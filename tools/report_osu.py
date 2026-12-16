"""osu! 태블릿·키보드 글의 숫자 다시 세기: python3 tools/report_osu.py"""
import json, os, re, collections, statistics as S
HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))['osu']
C = collections.Counter
KR = 'Korea'
def yr(d):
    m = re.match(r'20\d\d', str(d or '')); return int(m.group()) if m else 0
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def tab(v):
    b = (v.get('brand', '') + ' ' + v.get('model', '')).upper().replace('STAR ', '')
    if 'INTUOS PRO 2025' in b: return 'WACOM PTK-470'
    if 'INTUOS SMALL' in b: return 'WACOM 기타(Intuos Small)'
    return b.strip()
GROUP = [('원 바이 와콤 소형 CTL-472', ('CTL-472', 'CTL-471')), ('구형 인튜오스 소형 CTL-480·CTH-480', ('CTL-480', 'CTH-480')), ('원 바이 와콤 중형 CTL-672·671', ('CTL-672', 'CTL-671', 'CTH-672')),
         ('인튜오스 프로 2025 PTK-470·870', ('PTK-470', 'PTK-870')), ('인튜오스 프로 2017 PTH-460', ('PTH-460',))]
def grp(m):
    for n, ks in GROUP:
        if any(k in m for k in ks): return n
    return '그 밖의 와콤' if 'WACOM' in m else '와콤이 아닌 것'
def kb(h):
    s = (h.get('keyboard-brand', '') + ' ' + h.get('keyboard-model', '')).lower().replace(' ', '')
    if not s: return None
    if 'wooting' in s: return 'Wooting ' + ('UwU' if 'uwu' in s else '60HE' if '60he' in s else '80HE' if '80he' in s else 'Two HE' if 'two' in s else '모델 미상')
    if 'sayo' in s: return 'SayoDevice O3C'
    if 'ferrous' in s or 'bfkb' in s: return 'bit Ferrous BFKB113PBK'
    if 'drunkdeer' in s: return 'DrunkDeer'
    if 'corsair' in s: return 'Corsair'
    if 'hyperx' in s: return 'HyperX'
    return '그 밖'
T = [(p, p['set']['Tablet settings table']) for p in O if 'Tablet settings table' in p['set']]
M = [p for p in O if 'Mouse settings table' in p['set']]
K = [p for p in O if 'Taiko controls settings table' in p['set']]
if __name__ == '__main__':
    print('전체', len(O), '태블릿', len(T), '마우스', len(M), '둘 다', len([p for p, v in T if 'Mouse settings table' in p['set']]), '태고', len(K))
    for lab, f in (('전체', lambda y: True), ('2023~24', lambda y: 0 < y <= 2024), ('2025~26', lambda y: y >= 2025), ('2026', lambda y: y == 2026)):
        R = [v for p, v in T if f(yr(v['date']))]
        print('\n태블릿', lab, len(R)); print('  ', C(grp(tab(v)) for v in R).most_common()); print('  ', C(tab(v) for v in R).most_common(12)); print('   브랜드', C(tab(v).split()[0] for v in R))
        A = [(num(v.get('width')), num(v.get('height')), v, p['id']) for p, v in T if f(yr(v['date']))]
        A = [a for a in A if a[0] and a[1] and 10 < a[0] < 350 and 10 < a[1] < 250]
        w = [a[0] for a in A]; h = [a[1] for a in A]
        print('   영역', len(A), '폭 중앙', S.median(w), '높이 중앙', S.median(h), '폭 사분위', S.quantiles(w, n=4), '높이 사분위', S.quantiles(h, n=4), '비율 중앙', round(S.median(x / y for x, y in zip(w, h)), 3))
        print('   폭 구간', C('<=50' if x <= 50 else '<=70' if x <= 70 else '<=90' if x <= 90 else '<=110' if x <= 110 else '<=130' if x <= 130 else '<=152' if x <= 152 else '>152' for x in w))
        fit = [a for a in A if a[0] <= 152 and a[1] <= 95]; print('   소형(152x95)에 들어감', len(fit), '안들어감', [(a[0], a[1], a[3], tab(a[2])) for a in A if a not in fit])
        r = [x / y for x, y in zip(w, h)]; print('   비율 4:3(1.30~1.37)', sum(1.30 <= x <= 1.37 for x in r), '16:9(1.74~1.82)', sum(1.74 <= x <= 1.82 for x in r), '1.37~1.74', sum(1.37 < x < 1.74 for x in r), '<1.3', sum(x < 1.3 for x in r), '>1.82', sum(x > 1.82 for x in r))
    print('OTD', sum('opentablet' in (v.get('desc', '') or '').lower() for p, v in T), 'desc', C(v.get('desc') for p, v in T if v.get('desc')).most_common(15))
    print('회전', C(v.get('rotation') for p, v in T if v.get('rotation')).most_common(12))
    for lab, f in (('전체', lambda y: True), ('2023~24', lambda y: 0 < y <= 2024), ('2025~26', lambda y: y >= 2025), ('2026', lambda y: y == 2026)):
        R = [kb(p['hw']) for p in O if f(yr(p['hw'].get('date')))]; R = [x for x in R if x]
        print('\n키보드', lab, len(R), C(R).most_common())
    TP = [kb(p['hw']) for p, v in T]; print('태블릿 선수 키보드', C(x for x in TP if x).most_common())
    print('태고 키보드', C(kb(p['hw']) for p in K).most_common(), C(v for p in K for v in [p['set']['Taiko controls settings table'].get('playstyle')]))
    print('주사율', C(p['hw'].get('refresh-rate') for p in O if yr(p['hw'].get('date')) >= 2025 and p['hw'].get('refresh-rate')).most_common(10))
    print('한국', len([p for p in O if KR in p['country']]))
    print('둘다', [p['id'] for p, v in T if 'Mouse settings table' in p['set']]); 
    print('마우스 기록', C(yr(p['set']['Mouse settings table']['date']) for p in M))
    print('\n--- 글에 쓴 추가 숫자')
    for lab, f in (('전체', lambda y: True), ('2025~26', lambda y: y >= 2025)):
        A = [(num(v.get('width')), num(v.get('height')), grp(tab(v)), p['id'], p['country'], v.get('date')) for p, v in T if f(yr(v['date']))]; A = [a for a in A if a[0] and a[1]]
        print(lab, len(A), '신용카드(85.6x54)보다 폭·높이 모두 작음', sum(a[0] <= 85.6 and a[1] <= 54 for a in A), '넓이가 작음', sum(a[0] * a[1] <= 85.6 * 54 for a in A))
        big = [a for a in A if '중형' in a[2]]; print('  중형 사용자', len(big), '중 소형에 들어가는 사람', sum(a[0] <= 152 and a[1] <= 95 for a in big), [(a[0], a[1], a[3]) for a in big])
        sm = [a for a in A if '소형 CTL-472' in a[2]]; print('  472 사용자 영역 중앙', S.median(a[0] for a in sm), S.median(a[1] for a in sm), len(sm), '전체 면적 다 씀', sum(a[0] >= 150 for a in sm))
    for y in (2023, 2024, 2025, 2026): print(y, '태블릿', sum(yr(v['date']) == y for p, v in T), '마우스', sum(yr(p['set']['Mouse settings table']['date']) == y for p in M))
    RT = ('Wooting', 'Sayo', 'DrunkDeer')
    for p, v in T:
        if KR in p['country']: print(p['id'], v['date'], tab(v), v.get('width'), v.get('height'), kb(p['hw']), p['hw'].get('keyboard-brand'), p['hw'].get('keyboard-model'))
    nt = [p for p in O if yr(p['hw'].get('date')) >= 2025 and 'Taiko controls settings table' not in p['set'] and kb(p['hw'])]
    print('2025~26 태고 제외 키보드', len(nt), C(kb(p['hw']) for p in nt).most_common()); print([(p['hw'].get('keyboard-brand'), p['hw'].get('keyboard-model')) for p in nt if kb(p['hw']) == '그 밖'])
    W = [p for p, v in T if yr(v['date']) >= 2025 and kb(p['hw'])]; print('2025~26 태블릿 선수 키보드', len(W), C(kb(p['hw']) for p in W).most_common())
    print('2025~26 마우스', [(p['id'], p['set']['Mouse settings table']['brand'], p['set']['Mouse settings table']['model'], p['set']['Mouse settings table'].get('dpi'), p['set']['Mouse settings table'].get('sensitivity')) for p in M if yr(p['set']['Mouse settings table']['date']) >= 2025])
