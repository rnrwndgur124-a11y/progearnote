"""발로란트 마우스패드 글 숫자 다시 세기: python3 tools/report_valpad.py"""
import sys, os, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
with contextlib.redirect_stdout(io.StringIO()):
    import report_pad as P, report_sens as S
import statistics as st, collections, build as B
C = collections.Counter
V = [p for p in P.PS if p['game'] == 'valorant']
R = [p for p in V if P.yr(p) >= 2025]
print('2025+', len(R), '해마다', sorted(C(map(P.yr, V)).items()))
for lab, U in (('2025+', R), ('2026', [p for p in R if P.yr(p) == 2026]), ('2025', [p for p in R if P.yr(p) == 2025])):
    print(lab, len(U), [(k, v, round(v*100/len(U), 1)) for k, v in C(map(P.fam, U)).most_common(14)])
print('단단함', C(P.firm(p) for p in R if P.fam(p).startswith('Artisan')), '제로', C(P.firm(p) for p in R if P.fam(p) == 'Artisan Zero'))
D = [p for p in R if S.ok(p)]
need = lambda p: S.cm(p)/2 + 6.5
print('감도 있는 사람', len(D), '중앙값 cm', round(st.median(map(S.cm, D)), 1), 'eDPI 중앙값', st.median(p['set']['edpi'] for p in D), '25/75%', [round(S.q([p['set']['edpi'] for p in D], f)) for f in (10, 25, 75, 90)])
print('DPI', C(p['set'].get('dpi') for p in D).most_common(6))
for w in (32, 36, 42, 45, 47, 49, 50, 94): print(' 폭', w, sum(need(p) <= w for p in D), round(sum(need(p) <= w for p in D)*100/len(D)))
BANDS = [(0, 180), (180, 220), (220, 260), (260, 300), (300, 400), (400, 9999)]
for a, b in BANDS:
    U = [p for p in D if a <= p['set']['edpi'] < b]; n = len(U)
    print('eDPI', a, b, n, round(n*100/len(D)), [(k, v) for k, v in C(map(P.speed, U)).most_common()], C(map(P.fam, U)).most_common(5), '큰 크기 표기', C(P.size(p) for p in U))
for w in (32, 36, 42, 45, 47, 49, 50, 94): print("폭", w, "cm 로 되는 가장 낮은 eDPI", round(360*2.54/.07/(2*(w-6.5)), 1))
print('크기 표기', C(P.size(p) for p in R))
print('키', sorted(R[0].keys()), R[0]['set'])
for d, s in [(800, x/100) for x in (15, 20, 25, 30, 35, 40, 50, 60)]:
    c = 360*2.54/(d*s*.07); print(s, d*s, round(c, 1), '180도', round(c/2+6.5, 1), '90도', round(c/4, 1), '360', round(c+6.5, 1))
print('역할', C(str(p.get('role') or p.get('roles')) for p in R).most_common(8))
for p in sorted([p for p in V if p['kr'] and P.yr(p) >= 2024], key=lambda p: p['date'], reverse=True): print(p['date'], B.disp(p), p['slug'], p['gear']['pad']['full'], '|', p['set'].get('dpi'), p['set'].get('sens'), p['set'].get('date'), round(S.cm(p), 1) if S.ok(p) else '-')
