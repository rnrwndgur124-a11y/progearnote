# 데이터 리포트용 마우스 집계: python3 tools/report_mouse.py valorant  (표기 차이를 합친 실제 숫자만 리포트 글에 쓴다)
import sys, os, re, statistics as st
from collections import Counter
game = sys.argv[1] if len(sys.argv) > 1 else 'valorant'
sys.argv = ['x', '/tmp/_report']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build as B

def model(p):
    n = re.sub(r'^(logitech)(gpro|pro|g)+', r'logitechgpro', B.norm(p['gear']['mouse']['full']))
    if re.search(r'x2superstrike', n): return '슈퍼스트라이크'
    if 'x3superstrike' in n: return 'PRO X3 SUPERSTRIKE(미확인)'
    if 'superlight' in n and n.startswith('logitech'):
        if 'dex' in n: return '지슈라2 DEX'
        if '2c' in n: return '지슈라 2c'
        return '지슈라2' if re.search(r'superlight(x)?2', n) else '지슈라'
    if n.startswith('razer'):
        if re.search(r'viper(prov3|v3pro)', n): return '바이퍼 V3 프로 SE' if n.endswith('prose') else '바이퍼 V3 프로'
        if 'viperv4pro' in n: return '바이퍼 V4 프로'
        if 'deathadderv3' in n and 'hyperspeed' in n: return '데스애더 V3 하이퍼스피드'
        if 'deathadderv3pro' in n: return '데스애더 V3 프로'
        if 'deathadderv4pro' in n: return '데스애더 V4 프로'
    if n.startswith('lamzu'):
        if 'mayax' in n: return '램주 마야 X'
        if 'maya' in n: return '램주 마야'
        if 'thorn' in n: return '램주 쏜'
        if 'atlantismini' in n: return '램주 아틀란티스 미니'
        if 'atlantis' in n: return '램주 아틀란티스'
    return re.sub(r'(4k|8k)?(wireless)?$', '', n)

G = {'바이퍼 V4 프로': 49, '슈퍼스트라이크': 61, '램주 마야 X': 47, '지슈라2': 60, '지슈라': 63, '바이퍼 V3 프로': 54, '데스애더 V3 프로': 63, '데스애더 V4 프로': 56}
if __name__ == '__main__':
    V = [p for p in B.load() if p['game'] == game and p['gear'].get('mouse', {}).get('model')]
    W = {B.norm(a): m['g'] for m in B.MSPEC.values() for a in [m['name']] + m.get('alias', [])}
    for a, b in [('2023', '2025'), ('2025', '2026'), ('2026', '2099'), ('2025', '2099')]:
        R = [p for p in V if a <= p['date'][:4] < b]; c = Counter(map(model, R)); n = len(R)
        if not n: continue
        print(f'\n== {a}~{b} 미만: {n}명, 모델 {len(c)}가지, 한 명만 쓰는 모델 {sum(v == 1 for v in c.values())}')
        for k, v in c.most_common(15): print(f'  {k} {v}명 {v / n * 100:.1f}%')
    print('브랜드', Counter(re.sub(r' g$', '', p['gear']['mouse']['brand'].lower()) for p in R).most_common(6))
    g = [x for x in (G.get(model(p)) or W.get(B.norm(p['gear']['mouse']['full'])) for p in R) if x]
    print('무게', len(g), st.median(g), sum(x <= 63 for x in g))
    e = [p['set']['edpi'] for p in R if p['set'].get('edpi') and p['set']['edpi'] < 1500]; print('eDPI', len(e), st.median(e))
    for k in ('dpi', 'hz'):
        c = Counter(str(p['set'][k]) for p in R if p['set'].get(k)); print(k, sum(c.values()), c.most_common(5))
    e = [p['set']['edpi'] for p in R if model(p) == '바이퍼 V4 프로' and p['set'].get('edpi')]; print('V4P eDPI', len(e), st.median(e) if e else '')
    print('한국', Counter(model(p) for p in R if p['kr']), '상태', Counter(p['status'] for p in R))
