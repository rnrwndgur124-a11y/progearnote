# 데이터 리포트용 세대교체 집계: python3 tools/report_shift.py [더보기 개수]
# 다섯 게임에서 2024년에 확인된 선수와 2026년에 확인된 선수의 장비 사용률을 부위별로 비교한다.
# 해마다 게임별 인원이 달라서, 2024·2025년 값은 2026년의 게임 비율에 맞춰 다시 계산한다(adj).
import sys, os, re, random
from collections import Counter
N = int(sys.argv[1]) if len(sys.argv) > 1 else 14
sys.argv = ['x', '/tmp/_report']
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import build as B
import report_mouse as M
import report_keyboard as K
GAMES = ['valorant', 'counterstrike', 'apexlegends', 'overwatch', 'rainbowsix']
SLOT = {'mouse': '마우스', 'keyboard': '키보드', 'headset': '헤드셋', 'pad': '마우스패드', 'monitor': '모니터'}

def full(p, k): return re.sub(r'[^a-z0-9+]', '', re.sub(r'<!--.*', '', p['gear'][k]['full'].lower()))
def rules(n, R):
    for r, v in R:
        if re.search(r, n): return v
    return n
HEAD = [(r'cloud(ii|2)(wireless)', 'HyperX 클라우드 II 무선'), (r'cloud(iii|3)s', 'HyperX 클라우드 III S'), (r'cloud(iii|3)wireless', 'HyperX 클라우드 III 무선'), (r'cloud(iii|3)', 'HyperX 클라우드 III'),
        (r'cloud(ii|2)core|cloudcore', 'HyperX 클라우드 코어'), (r'cloud(ii|2)(?!alpha)', 'HyperX 클라우드 II'), (r'cloud(ii)?alpha', 'HyperX 클라우드 알파 계열'),
        (r'blacks?harkv3pro', '레이저 블랙샤크 V3 프로'), (r'blacks?harkv3', '레이저 블랙샤크 V3'), (r'blacks?harkv2pro', '레이저 블랙샤크 V2 프로'), (r'blacks?harkv2', '레이저 블랙샤크 V2'), (r'blacks?harkv4', '레이저 블랙샤크 V4'),
        (r'logitech.*prox2', '로지텍 PRO X 2'), (r'logitech.*prox(wireless|lightspeed)', '로지텍 PRO X 무선'), (r'logitech.*prox', '로지텍 PRO X'), (r'logitechgpro', '로지텍 G PRO'),
        (r'novapro', '아크티스 노바 프로 계열'), (r'inzoneh9', '소니 인존 H9 계열'), (r'inzonebuds', '소니 인존 버즈'), (r'maxwell', '오디지 맥스웰 계열'), (r'se215', '슈어 SE215'), (r'aonic215', '슈어 SE215')]
MONI = [(r'xl2566x\+', 'XL2566X+'), (r'xl2586x', 'XL2586X 계열'), (r'xl2546x\+', 'XL2546X+'), (r'xl2546x', 'XL2546X'), (r'xl2540x\+', 'XL2540X+'), (r'xl2566k', 'XL2566K'), (r'xl2566x', 'XL2566X(+ 없이 적힘)'), (r'xl2546k', 'XL2546K'), (r'xl2546s', 'XL2546S'), (r'xl2546', 'XL2546'), (r'xl2540k', 'XL2540K'), (r'xl2540', 'XL2540'), (r'xl2411', 'XL2411 계열'), (r'xl2430', 'XL2430 계열')]
PADS = [(r'zero|99', None), (r'qckheavy', '스틸시리즈 QcK Heavy'), (r'qck', '스틸시리즈 QcK(기타)'), (r'g640', '로지텍 G640'), (r'g740', '로지텍 G740'), (r'g840', '로지텍 G840'), (r'powerplay', '로지텍 파워플레이'), (r'gigantus', '레이저 기간투스'),
        (r'saturnpro|saturn', '새턴 계열'), (r'gsr(se)?(ii|2|3)?', '조위 G-SR 계열')]
def padf(n):
    if re.search(r'art?isan|ninjafx|^fxzero|hayate|raiden|hien', n):
        for r, v in [(r'99', '아티산 TYPE-99'), (r'zero', '아티산 제로'), (r'hayate|otsu', '아티산 하야테 오츠'), (r'raiden', '아티산 라이덴'), (r'hien', '아티산 히엔'), (r'shidenkai', '아티산 시덴카이')]:
            if re.search(r, n): return v
    return rules(n, PADS[1:])
def fam(p, k):
    if k == 'mouse': return M.model(p)
    if k == 'keyboard': return K.family(p)
    n = full(p, k)
    return rules(n, HEAD) if k == 'headset' else rules(n, MONI) if k == 'monitor' else padf(n)
def brand(p, k):
    b = re.sub(r'[^a-z0-9]', '', p['gear'][k]['brand'].lower())
    return {'logitechg': 'logitech', 'benq': 'zowie', 'benqzowie': 'zowie', 'zowiegear': 'zowie', 'zowiebybenq': 'zowie', 'arisan': 'artisan', 'asusrog': 'asus'}.get(b, b)

ALL = [p for p in B.load() if p['game'] in GAMES and re.match(r'20\d\d-', p['date'])]
def early(p, k):
    """제품이 나오기 전 날짜로 적힌 기록(날짜 오기)은 뺀다: 슈퍼스트라이크(2026-02)·바이퍼 V4 프로(2026)"""
    return k == 'mouse' and p['date'][:4] < '2026' and ('스트라이크' in fam(p, k) or 'superstrike' in fam(p, k) or fam(p, k) == '바이퍼 V4 프로')
def rows(k, y): return [p for p in ALL if p['date'][:4] == y and p['gear'].get(k, {}).get('model') and not early(p, k)]
def mix(R): c = Counter(p['game'] for p in R); return {g: c[g] / len(R) for g in GAMES}
def adj(R, w, f):
    """게임 비율 w 에 맞춘 사용률(%)"""
    out = Counter(); n = Counter(p['game'] for p in R)
    for p in R: out[f(p)] += w[p['game']] / n[p['game']] * 100
    return out
def boot(A, Z, f, names, t=2000):
    """무작위로 다시 뽑아 본 차이의 95% 범위(게임별로 따로 뽑는다)"""
    random.seed(7); D = {n: [] for n in names}; w = mix(Z)
    ga = {g: [f(p) for p in A if p['game'] == g] for g in GAMES}; gz = {g: [f(p) for p in Z if p['game'] == g] for g in GAMES}
    for _ in range(t):
        ca, cz = Counter(), Counter()
        for g in GAMES:
            for x in random.choices(ga[g], k=len(ga[g])): ca[x] += w[g] / len(ga[g]) * 100
            for x in random.choices(gz[g], k=len(gz[g])): cz[x] += w[g] / len(gz[g]) * 100
        for n in names: D[n].append(cz[n] - ca[n])
    return {n: (sorted(v)[int(t * .025)], sorted(v)[int(t * .975)]) for n, v in D.items()}

if __name__ == '__main__':
    print('전체', {y: sum(p['date'][:4] == y for p in ALL) for y in ('2024', '2025', '2026')}, '마지막 확인', max(p['date'] for p in ALL))
    for k in SLOT:
        A, Y, Z = (rows(k, y) for y in ('2024', '2025', '2026')); w = mix(Z)
        for nm, f in (('제품', lambda p: fam(p, k)), ('브랜드', lambda p: brand(p, k))):
            a, y, z = adj(A, w, f), adj(Y, w, f), adj(Z, w, f); ca, cz = Counter(map(f, A)), Counter(map(f, Z))
            L = sorted(set(a) | set(z), key=lambda n: -abs(z[n] - a[n]))[:N]; b = boot(A, Z, f, L)
            print(f'\n## {SLOT[k]} {nm}: 2024 {len(A)}명 / 2025 {len(Y)}명 / 2026 {len(Z)}명, 종류 {len(ca)}→{len(cz)}')
            for n in sorted(L, key=lambda n: a[n] - z[n]):
                print(f'  {n:28} 2024 {ca[n]:3}명 {ca[n] / len(A) * 100:5.1f}% (맞춤 {a[n]:5.1f}) → 2025 {y[n]:5.1f} → 2026 {cz[n]:3}명 {z[n]:5.1f}%  {z[n] - a[n]:+5.1f}p [{b[n][0]:+.1f}~{b[n][1]:+.1f}]  게임 {dict(Counter(p["game"][:3] for p in Z if f(p) == n))}')
            if nm == '제품': print('  2026 상위', cz.most_common(16))
