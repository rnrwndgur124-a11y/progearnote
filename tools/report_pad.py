"""마우스패드 리포트 숫자 다시 세기: python3 tools/report_pad.py"""
import sys, os, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import build as B
C = collections.Counter
PS = [p for p in B.load() if 'pad' in p['gear']]
yr = lambda p: int((re.findall(r'20\d\d', p['date'] or '') or ['0'])[0])
print('전체', len(PS), sorted(C(map(yr, PS)).items()))
R = [p for p in PS if yr(p) >= 2025]
def show(t, U, n=15):
    print(f'\n== {t} {len(U)}명')
    b = C(p['gear']['pad']['brand'].lower() for p in U)
    print(' 브랜드', [(k, v, round(v*100/len(U), 1)) for k, v in b.most_common(9)])
    print(' 모델', [(k, v) for k, v in C(p['gear']['pad']['full'] for p in U).most_common(n)])
show('전체', PS); show('2025년 이후', R, 70); show('2026년', [p for p in PS if yr(p) >= 2026], 70)
for g, c in C(p['game'] for p in R).most_common(12): show(g, [p for p in R if p['game'] == g], 12)
show('한국 2024+', [p for p in PS if p['kr'] and yr(p) >= 2024], 40)

# ---- 제품군으로 묶기(단단함·크기·색 표기는 떼고 센다) ----
FAM = [('Artisan Zero', r'zero'), ('Artisan Raiden', r'raiden|rai-?den'), ('Artisan Hien', r'hien'), ('Artisan Hayate Otsu', r'otsu|hayate'),
       ('Artisan Type-99', r'type-?\s?99'), ('Artisan Key-83', r'key?-?\s?83|k83'), ('Artisan Shidenkai', r'shiden')]
OTH = [('SteelSeries QcK Heavy', r'qck\W*heavy'), ('SteelSeries QcK Performance', r'q[cq]k performance'), ('SteelSeries QcK+', r'qck\s?\+(?!\s*heavy)'), ('SteelSeries QcK', r'qck'),
       ('ZOWIE G-SR-SE', r'g[- ]?sr-?\s?se'), ('ZOWIE G-SR', r'g[- ]?sr'), ('ZOWIE H-SR', r'h-?sr'), ('LGG Saturn Pro', r'saturn ?pro'), ('LGG Saturn', r'saturn'), ('LGG Jupiter', r'jupiter'),
       ('Logitech G640', r'g\s?640'), ('Logitech G740', r'g\s?740'), ('VAXEE PA', r'vaxee pa|^pa$'), ('X-Raypad Aqua Control', r'aqua ?control'),
       ('Wallhack SP-004/005(유리)', r'sp-?00\d|wallhack 00\d'), ('SkyPAD(유리)', r'sky ?pad'), ('Razer Atlas(유리)', r'atlas'), ('Razer Gigantus', r'gigantus'), ('Razer Strider', r'strider'), ('Pulsar ES', r'es2|es1'), ('Pulsar Superglide(유리)', r'superglide')]
def fam(p):
    g = p['gear']['pad']; f = g['full'].lower()
    isA = 'artisan' in f or 'arisan' in f or 'artisan' in g['brand'].lower() or 'ninja' in f
    for n, r in (FAM if isA else OTH):
        if re.search(r, f): return n
    return 'Artisan(모델 미기재)' if isA else '기타: ' + g['full']
def firm(p):
    f = p['gear']['pad']['full'].lower()
    return 'XSoft' if re.search(r'x-?\s?soft|extra soft', f) else 'Soft' if 'soft' in f else 'Mid' if re.search(r'\bmid\b', f) else '미기재'
FG = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
print('\n\n######## 제품군')
for t, U in [('전체 2025+', R), ('2026', [p for p in R if yr(p) >= 2026]), ('2020-21', [p for p in PS if yr(p) in (2020, 2021)])] + [(g, [p for p in R if p['game'] == g]) for g in FG]:
    c = C(map(fam, U)); print('\n', t, len(U), [(k, v, round(v*100/len(U), 1)) for k, v in c.most_common(16) ])
print('기타', [k for k in C(map(fam, R)) if k.startswith('기타')])
A = [p for p in R if fam(p).startswith('Artisan')]
print('\n아티산', len(A), '단단함', C(map(firm, A)))
for f in ('Artisan Zero', 'Artisan Raiden', 'Artisan Hien', 'Artisan Hayate Otsu', 'Artisan Type-99'): print(f, C(firm(p) for p in A if fam(p) == f))
print('\n한 해씩 아티산', [(y, sum(fam(p).startswith('Artisan') for p in PS if yr(p) == y), sum(yr(p) == y for p in PS)) for y in range(2017, 2027)])

# ---- 속도 묶음: 제조사 설명(아티산·스틸시리즈)과 ProSettings 분류(2026-12-16 확인)가 있는 제품만 ----
SPEED = {'컨트롤': ['Artisan Type-99', 'SteelSeries QcK Heavy', 'ZOWIE G-SR', 'ZOWIE G-SR-SE', 'LGG Saturn Pro', 'VAXEE PA'],
         '중간': ['Artisan Zero', 'Artisan Hien', 'Artisan Hayate Otsu', 'Artisan Key-83', 'Logitech G640', 'Razer Gigantus'],
         '빠름(천)': ['Artisan Raiden'], '유리': []}
def speed(p):
    n = fam(p); f = p['gear']['pad']['full'].lower()
    if '유리' in n or re.search(r'glass|glsswrks|skypad', f): return '유리'
    return next((k for k, v in SPEED.items() if n in v), '분류 안 함')
print('\n######## 속도 묶음(2025+)')
for g in FG + [None]:
    U = [p for p in R if p['game'] in ([g] if g else FG)]; c = C(map(speed, U)); k = len(U) - c['분류 안 함']
    print(g or '다섯 게임', len(U), '분류됨', k, [(a, c[a], round(c[a]*100/k, 1)) for a in ('컨트롤', '중간', '빠름(천)', '유리')])
import report_sens as S, statistics as st
print('\n######## 패드 속도와 감도(2024+, 중앙값 cm/360)')
for g in FG:
    U = [p for p in PS if yr(p) >= 2024 and p['game'] == g and S.ok(p)]
    print(g, len(U), round(st.median(map(S.cm, U)), 1), [(a, len(v), round(st.median(v), 1)) for a in ('컨트롤', '중간', '빠름(천)', '유리') if (v := [S.cm(p) for p in U if speed(p) == a])])

print('\n######## 2025+ 다섯 게임 유리 기록', C((p['game'], p['gear']['pad']['full']) for p in R if speed(p) == '유리').most_common())
def size(p):
    m = re.search(r'\b(xxxl|xxl|xl|l|large|m|medium)\b', p['gear']['pad']['full'].lower()); return m.group(1) if m else None
print('크기 표기', C(size(p) for p in R))
print('QcK 게임', C(p['game'] for p in R if fam(p) == 'SteelSeries QcK'))
print('\n######## 한국 선수 2024+')
for p in sorted([p for p in PS if p['kr'] and yr(p) >= 2024], key=lambda p: p['date'], reverse=True):
    print(p['date'], p['game'], B.disp(p), '/'+B.GAME_SHORT[p['game']]+'/'+p['slug'], p['team'], '|', p['gear']['pad']['full'], '|', speed(p), round(S.cm(p), 1) if S.ok(p) else '-')
print('\n######## 같은 게임 안에서 2020~21 → 2025~26')
for g in FG:
    a = [p for p in PS if p['game'] == g and yr(p) in (2020, 2021)]; b = [p for p in R if p['game'] == g]
    sh = lambda U, f: f'{sum(map(f, U))}/{len(U)}={sum(map(f, U))*100/max(1,len(U)):.1f}%'
    print(g, '아티산', sh(a, lambda p: fam(p).startswith('Artisan')), '→', sh(b, lambda p: fam(p).startswith('Artisan')), '| G640', sh(a, lambda p: fam(p) == 'Logitech G640'), '→', sh(b, lambda p: fam(p) == 'Logitech G640'), '| QcK계열', sh(a, lambda p: 'QcK' in fam(p)), '→', sh(b, lambda p: 'QcK' in fam(p)))
print('\n######## 180도 도는 데 필요한 폭(cm/360÷2 + 마우스 폭 6.5)이 42cm / 49cm 안에 드는 비율, 2025+')
for g in FG:
    U = [S.cm(p)/2+6.5 for p in R if p['game'] == g and S.ok(p)]; print(g, len(U), round(st.median(U), 1), [(w, sum(x <= w for x in U), round(sum(x <= w for x in U)*100/len(U))) for w in (42, 49)])
