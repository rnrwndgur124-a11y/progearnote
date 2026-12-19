"""조위 XL2566X+ vs XL2586X+ 글 숫자 다시 세기: python3 tools/report_zowie_x.py"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))
def norm(b, m):
    s = (b + ' ' + m).upper().replace('BENQ', '').replace('ZOWIE', '').replace(' BY ', ' ').replace('ESPORTS', '').replace('400HZ', '')
    s = re.sub(r'\s+', '', s).replace('PLUS', '+')
    if '2586X+' in s: return 'XL2586X+'
    if '2586X' in s: return 'XL2586X(540Hz)'
    if '25466X+' in s or '2566X+' in s: return 'XL2566X+'
    if '2546X+' in s: return 'XL2546X+'
    if '2540X+' in s: return 'XL2540X+'
    if '2566X' in s: return 'XL2566X'
    if '2566K' in s: return 'XL2566K'
    if '2546X' in s: return 'XL2546X'
    if '2546K' in s: return 'XL2546K'
    if '2540K' in s: return 'XL2540K'
    if re.search(r'XL2546S?$', s) or s.endswith('XL2546'): return 'XL2546(구형)'
    return 'OTHER:' + b + ' ' + m
def hz(v):
    m = re.search(r'(\d{2,4})', v or ''); return int(m.group(1)) if m else 0
R = []
for g, ps in D.items():
    for p in ps:
        h = p.get('hw') or {}
        d = h.get('date') or ''
        if d < '2025-01-01' or not h.get('monitor-model'): continue
        R.append(dict(g=g, t=p['t'], d=d, m=norm(h.get('monitor-brand', ''), h.get('monitor-model', '')), hz=hz(h.get('refresh-rate')), kr=p.get('country') == 'South Korea', res=(h.get('w', '') + 'x' + h.get('h', ''))))
n = len(R); print('2025년 이후 모니터 기록', n)
zw = [r for r in R if not r['m'].startswith('OTHER')]; print('조위', len(zw), round(len(zw) * 100 / n, 1))
c = collections.Counter(r['m'] for r in R)
for m, k in c.most_common(14): print(' ', m, k, round(k * 100 / n, 1))
for m in ('XL2566X+', 'XL2586X+', 'XL2586X(540Hz)', 'XL2546X+', 'XL2540X+'):
    rs = [r for r in R if r['m'] == m]
    print(m, len(rs), dict(collections.Counter(r['g'] for r in rs).most_common()), '2025', sum(r['d'] < '2026' for r in rs), '2026', sum(r['d'] >= '2026' for r in rs), 'hz', dict(collections.Counter(r['hz'] for r in rs)), '한국', [r['t'] for r in rs if r['kr']])
    print('   선수', sorted(r['t'] for r in rs))
for y in ('2025', '2026'):
    rs = [r for r in R if r['d'][:4] == y]; cc = collections.Counter(r['m'] for r in rs)
    print(y, len(rs), {m: (cc[m], round(cc[m] * 100 / len(rs), 1)) for m in ('XL2566K', 'XL2566X+', 'XL2586X+', 'XL2586X(540Hz)', 'XL2546K')})
H = [r['hz'] for r in R if 60 <= r['hz'] <= 1000]
b = collections.Counter('540+' if x >= 540 else '400~539' if x >= 400 else '360~399' if x >= 360 else '240~359' if x >= 240 else '<240' for x in H)
print('주사율', len(H), {k: (v, round(v * 100 / len(H), 1)) for k, v in b.items()})
for g in ('counterstrike', 'valorant'):
    rs = [r for r in R if r['g'] == g]; cc = collections.Counter(r['m'] for r in rs)
    print(g, len(rs), cc.most_common(6))
K = [r for r in R if r['kr']]; print('한국', len(K), collections.Counter(r['m'] for r in K).most_common(8))
o = collections.Counter(r['m'] for r in R if r['m'].startswith('OTHER') and r['hz'] >= 360); print('조위 외 360Hz+', o.most_common(10))
