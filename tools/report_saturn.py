"""LGG(펄사) 새턴 프로 vs 아티산 제로 글 숫자 다시 세기: python3 tools/report_saturn.py"""
import sys, os, io, contextlib, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
with contextlib.redirect_stdout(io.StringIO()):
    import report_pad as P, report_sens as S
import build as B
C = collections.Counter
T = ['LGG Saturn Pro', 'Artisan Zero']
G = [p for p in P.PS if P.fam(p) == T[0]]; Z = [p for p in P.PS if P.fam(p) == T[1]]
R = [p for p in P.PS if P.yr(p) >= 2025]
print('새턴 프로 전체', len(G), sorted(C(map(P.yr, G)).items()), '/ 일반 새턴', sum(P.fam(p) == 'LGG Saturn' for p in P.PS))
print('제로 전체', len(Z), sorted(C(map(P.yr, Z)).items()))
for lab, f in (('2023', lambda y: y == 2023), ('2024', lambda y: y == 2024), ('2025', lambda y: y == 2025), ('2026', lambda y: y == 2026), ('2025+', lambda y: y >= 2025)):
    U = [p for p in P.PS if f(P.yr(p))]; print(lab, '전체', len(U), [(t, n := sum(P.fam(p) == t for p in U), round(n*100/len(U), 1)) for t in T])
    for g in P.FG:
        V = [p for p in U if p['game'] == g]; print('   ', g, len(V), [(t, n := sum(P.fam(p) == t for p in V), round(n*100/max(1, len(V)), 1)) for t in T])
for t, U in zip(T, (G, Z)):
    U = [p for p in U if P.yr(p) >= 2025]; D = [p for p in U if S.ok(p)]
    print(t, '2025+', len(U), '단단함', C(map(P.firm, U)), '이름', C(p['gear']['pad']['full'] for p in U).most_common(12))
    for g in ('valorant', 'counterstrike'):
        c = [S.cm(p) for p in D if p['game'] == g]
        if c: print('   한 바퀴 cm', g, len(c), round(st.median(c), 1), round(min(c), 1), round(max(c), 1))
    print('   마우스', C(p['gear']['mouse']['full'] for p in U if 'mouse' in p['gear']).most_common(8))
for p in sorted(G, key=lambda p: p['date'] or '', reverse=True)[:34]:
    print(p['date'], p['id'], B.disp(p), p['game'], p['country'] if 'country' in p else '', p['team'], p['slug'], p['gear']['pad']['full'], '|', round(S.cm(p), 1) if S.ok(p) else '-', 'KR' if p['kr'] else '')
