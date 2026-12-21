"""아티산 마우스패드 종류 글 숫자 다시 세기: python3 tools/report_artisan.py"""
import sys, os, io, contextlib, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
with contextlib.redirect_stdout(io.StringIO()):
    import report_pad as P, report_sens as S
C = collections.Counter; R = P.R; yr = P.yr
A = [p for p in R if P.fam(p).startswith('Artisan')]
print('2025+ 패드', len(R), '아티산', len(A), round(len(A) * 100 / len(R), 1))
print('모델', C(map(P.fam, A)).most_common())
print('단단함', C(map(P.firm, A)).most_common())
for f in ('Artisan Zero', 'Artisan Hayate Otsu', 'Artisan Raiden', 'Artisan Type-99', 'Artisan Hien', 'Artisan Key-83'):
    U = [p for p in A if P.fam(p) == f]
    print('\n==', f, len(U), '게임', C(p['game'] for p in U).most_common(6), '단단함', C(map(P.firm, U)).most_common())
    cm = [S.cm(p) for p in U if S.ok(p)]
    if cm: print('  cm/360 중앙값', len(cm), round(st.median(cm), 1))
    v2 = [p['gear']['pad']['full'] for p in U if 'v2' in p['gear']['pad']['full'].lower()]
    if v2: print('  V2 표기', len(v2))
    print('  한국', [(P.B.disp(p), p['game'], p['slug'], p['date'], p['gear']['pad']['full']) for p in U if p['kr']])
print('\n게임별 아티산 비율·모델')
for g in P.FG + ['fortnite', 'deadlock', 'marvelrivals', 'pubg']:
    U = [p for p in R if p['game'] == g]; a = [p for p in U if P.fam(p).startswith('Artisan')]
    if U: print(g, len(U), len(a), round(len(a) * 100 / len(U), 1), C(map(P.fam, a)).most_common(5))
print('\n연도별 모델(전체 기록)')
for y in range(2021, 2027):
    U = [p for p in P.PS if yr(p) == y and P.fam(p).startswith('Artisan')]
    print(y, len(U), C(map(P.fam, U)).most_common(6))
print('\n발로란트 2025+ cm/360 모델별')
for f in ('Artisan Zero', 'Artisan Hayate Otsu', 'Artisan Raiden', 'Artisan Type-99', 'Artisan Hien'):
    cm = [S.cm(p) for p in A if P.fam(p) == f and p['game'] == 'valorant' and S.ok(p)]
    if cm: print(f, len(cm), round(st.median(cm), 1))
cm = [S.cm(p) for p in R if p['game'] == 'valorant' and S.ok(p)]; print('발로란트 전체', len(cm), round(st.median(cm), 1))
print('\n단단함별 cm/360(아티산, 다섯 게임, 감도 있는 것)')
for f in ('XSoft', 'Soft', 'Mid'):
    cm = [S.cm(p) for p in A if P.firm(p) == f and p['game'] in P.FG and S.ok(p)]
    if cm: print(f, len(cm), round(st.median(cm), 1))
