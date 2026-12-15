# 데이터 리포트용 키보드 집계: python3 tools/report_keyboard.py counterstrike  (표기 차이를 합친 실제 숫자만 리포트 글에 쓴다)
import sys, os, re
from collections import Counter
game = sys.argv[1] if len(sys.argv) > 1 else 'counterstrike'
sys.argv = ['x', '/tmp/_report']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build as B

def full(p): return re.sub(r'[^a-z0-9+]', '', p['gear']['keyboard']['full'].lower())
def brand(p):
    b = re.sub(r'[^a-z0-9]', '', p['gear']['keyboard']['brand'].lower())
    if 'falchion' in full(p): return 'asusrog'   # 로지텍으로 잘못 적힌 기록 1건(Falchion Ace 75 HE)
    return {'logitechg': 'logitech', 'asus': 'asusrog', 'coolermaster': 'coolermaster', 'cmstorm': 'coolermaster'}.get(b, b)

# 키가 눌린 깊이를 재는(자석·아날로그 광축) 키보드. 확인 못 한 모델은 None
DEEP = r'wooting|nzxtfunctionelite|huntsmanv2analog|huntsmanv3|rapid$|rapidtkl|huntsmanv3(pro|tkl|mini|hemagnetic)|apexpro|falchionace(75)?h|pcmk2he|drunkdeer|atkrs|atk68|wlmouse|x82prohe|rainy75rt|mchose|polar75|kb65he|magnetic|aulahero68he|mad60he'
UNKNOWN = r'raven68|nape|vgna75'
def deep(p):
    n = full(p)
    return None if re.search(UNKNOWN, n) else bool(re.search(DEEP, n))
def family(p):
    n = full(p)
    for r, k in [(r'wooting80he', '우팅 80HE'), (r'wooting60he', '우팅 60HE 계열'), (r'wootingtwo', '우팅 Two HE'), (r'logitech.*rapid', '로지텍 PRO X TKL RAPID'), (r'huntsmanv3pro(tkl|tenkeyless|rgbtkl)', '헌츠맨 V3 프로 TKL'),
                 (r'huntsmanv3promini', '헌츠맨 V3 프로 미니'), (r'huntsmanv3pro$', '헌츠맨 V3 프로(풀)'), (r'apexpro(tkl)', 'Apex Pro TKL'), (r'apexpro', 'Apex Pro'), (r'(gprox|prox)tkl(lightspeed)?$', '로지텍 G PRO X TKL(일반)'),
                 (r'logitechgprox$', '로지텍 G PRO X'), (r'logitechgpro(tkl)?$', '로지텍 G PRO'), (r'g91[35]', '로지텍 G913·G915'), (r'g71[35]', '로지텍 G713·G715'), (r'alloyfps', '하이퍼엑스 얼로이 FPS'), (r'alloyorigins', '하이퍼엑스 얼로이 오리진')]:
        if re.search(r, n): return k
    return n

if __name__ == '__main__':
    V = [p for p in B.load() if p['game'] == game and p['gear'].get('keyboard', {}).get('model') and re.match(r'20\d\d-', p['date'])]
    print(len(V), max(p['date'] for p in V), min(p['date'] for p in V if p['date'] >= '2025'))
    for a, b in [('2017', '2021'), ('2021', '2023'), ('2023', '2024'), ('2024', '2025'), ('2023', '2025'), ('2025', '2026'), ('2026', '2099'), ('2025', '2099')]:
        R = [p for p in V if a <= p['date'][:4] < b]; n = len(R)
        if not n: continue
        c = Counter(map(brand, R)); d = Counter(map(deep, R))
        print(f'\n== {a}~{b} 미만: {n}명, 브랜드 {len(c)}개'); print(*[f'{k} {v}({v / n * 100:.1f}%)' for k, v in c.most_common(20)], sep=', ')
        print('  깊이 측정식', d[True], f'{d[True] / n * 100:.1f}%', '아님', d[False], '미확인', d[None])
        print('  ', Counter(map(family, R)).most_common(16))
    for br in ('logitech', 'razer', 'steelseries', 'wooting', 'hyperx'):
        S = [p for p in R if brand(p) == br]; print(br, len(S), Counter(map(deep, S)), Counter(map(family, S)).most_common(8))
    print('아님', sorted({p['gear']['keyboard']['full'] for p in R if deep(p) is False}))
    print('맞음', sorted({p['gear']['keyboard']['full'] for p in R if deep(p)}))
    EU = set('Austria,Belgium,Bulgaria,Croatia,Cyprus,Czech Republic,Czechia,Denmark,Estonia,Finland,France,Germany,Greece,Hungary,Ireland,Italy,Latvia,Lithuania,Luxembourg,Malta,Netherlands,Poland,Portugal,Romania,Slovakia,Slovenia,Spain,Sweden,United Kingdom,Norway,Switzerland,Iceland'.split(','))
    for nm, S in (('EU+영국·노르웨이·스위스·아이슬란드', [p for p in R if p['country'] in EU]), ('러시아·브라질', [p for p in R if p['country'] in ('Russia', 'Brazil')]), ('그 밖', [p for p in R if p['country'] not in EU | {'Russia', 'Brazil'}])):
        print(nm, len(S), Counter(map(brand, S)).most_common(4), '깊이', sum(deep(p) is True for p in S))
    print('나라', Counter(p['country'] for p in R).most_common(8))
    print('상태', Counter(p['status'].lower() for p in R), '한국', [(p['slug'], p['gear']['keyboard']['full'], p['date']) for p in R if p['kr']])
    for t in ('FaZe', 'Vitality', 'NAVI', 'Natus', 'G2', 'Falcons', 'Spirit', 'MOUZ', 'FURIA', 'Liquid', 'Astralis', 'Heroic', 'M80', 'BBL', 'Lynn', 'Aurora'):
        s = [(p['slug'], p['gear']['keyboard']['full'], p['date']) for p in R if p['team'].startswith(t)]
        if s: print(t, s)
