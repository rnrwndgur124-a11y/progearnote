"""마우스패드 가격대 글 숫자 다시 세기: python3 tools/report_padprice.py
가격대는 2026-12-16에 확인한 국내 판매가(유리 중 월핵은 공식 119달러) 기준. 값을 확인하지 못한 제품은 '가격 미확인'."""
import sys, os, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
with contextlib.redirect_stdout(io.StringIO()):
    import report_pad as P
import collections
C = collections.Counter
TIER = {'3만 원 이하': ['SteelSeries QcK Heavy', 'SteelSeries QcK', 'Razer Gigantus'],
        '4~5만 원대': ['Logitech G640', 'Razer Strider', 'Artisan Hien'],
        '6~7만 원대': ['Artisan Zero', 'ZOWIE G-SR-SE', 'ZOWIE G-SR', 'SteelSeries QcK Performance']}
def tier(p):
    if P.speed(p) == '유리': return '10만 원대(유리)'
    n = P.fam(p); return next((k for k, v in TIER.items() if n in v), '가격 미확인')
if __name__ == '__main__':
    R = P.R; F = [p for p in P.PS if p['game'] in P.FG]
    S = [('2025+ 전체', R), ('다섯 게임 2025~26', [p for p in F if P.yr(p) >= 2025]), ('다섯 게임 2020~21', [p for p in F if P.yr(p) in (2020, 2021)])] + [(g, [p for p in R if p['game'] == g]) for g in P.FG]
    for lab, U in S:
        c = C(map(tier, U)); k = len(U) - c['가격 미확인']
        print(lab, len(U), '값 확인', k, [(t, c[t], round(c[t] * 100 / max(1, k), 1)) for t in list(TIER) + ['10만 원대(유리)']])
    print('미확인', C(P.fam(p) for p in R if tier(p) == '가격 미확인').most_common(8))
    print('유리', C(p['gear']['pad']['full'] for p in R if tier(p) == '10만 원대(유리)').most_common(30))
    print('넓이당 원/㎠')
    for n, w, d, pr in [('기간투스 V2 L', 45, 40, 22410), ('QcK Heavy M', 32, 27, 21860), ('QcK Heavy L', 45, 40, 29780), ('QcK S', 25, 21, 10810), ('스트라이더 L', 45, 40, 46800), ('G640', 46, 40, 40400), ('G-SR-SE 오렌지', 47, 39, 58500), ('아틀라스', 45, 40, 119000), ('슈퍼글라이드3 L', 42, 33, 109000), ('슈퍼글라이드3 XL', 49, 42, 119000), ('제로 L?', 42, 33, 64900), ('제로 XL?', 49, 42, 64900)]: print(n, w * d, round(pr / (w * d), 1))
