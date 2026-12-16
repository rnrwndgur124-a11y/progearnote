"""아티산 제로 vs 조위 G-SR-SE vs QcK Heavy 비교 글 숫자 다시 세기: python3 tools/report_pad3.py"""
import sys, os, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
with contextlib.redirect_stdout(io.StringIO()):
    import report_pad as P, report_sens as S
import statistics as st, build as B
T = ['Artisan Zero', 'ZOWIE G-SR-SE', 'SteelSeries QcK Heavy']
def row(U): return len(U), {t: (n := sum(P.fam(p) == t for p in U), round(n * 100 / max(1, len(U)), 1)) for t in T}
F = [p for p in P.PS if p['game'] in P.FG]
print('2025년 이후 전체', row(P.R))
for y in (2023, 2024, 2025, 2026): print('다섯 게임', y, row([p for p in F if P.yr(p) == y]))
for g in P.FG:
    for lab, ys in (('2020~21', (2020, 2021)), ('2025~26', (2025, 2026)), ('2026', (2026,))): print(g, lab, row([p for p in F if p['game'] == g and P.yr(p) in ys]))
for g in ('valorant', 'counterstrike'):
    for t in T:
        c = [S.cm(p) for p in F if p['game'] == g and P.yr(p) >= 2024 and P.fam(p) == t and S.ok(p)]
        print('한 바퀴 cm(2024+)', g, t, len(c), round(st.median(c), 1))
for p in sorted([p for p in P.R if p['kr'] and P.fam(p) in T], key=lambda p: p['date'], reverse=True): print(p['date'], B.disp(p), B.GAME_SHORT[p['game']], p['slug'], p['gear']['pad']['full'])
