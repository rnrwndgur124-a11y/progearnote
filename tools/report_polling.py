"""폴링레이트 글 숫자 다시 세기: python3 tools/report_polling.py"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))
def hz(v):
    v = (v or '').lower().replace('hz', '').replace(',', '').strip()
    if v == '4k': return 4000
    if v == '8k': return 8000
    return int(v) if v.isdigit() else None
R = []
for g, ps in D.items():
    for p in ps:
        best = None
        for k, s in (p.get('set') or {}).items():
            d = s.get('date', '')
            if not re.match(r'^20\d\d-\d\d-\d\d$', d) or d < '2025-01-01': continue
            h = hz(s.get('polling'))
            if h not in (1000, 2000, 4000, 8000): continue
            if best is None or d > best['date']:
                try: dpi = int(float(s.get('dpi', '') or 0))
                except ValueError: dpi = 0
                best = dict(game=g, t=p['t'], date=d, hz=h, dpi=dpi, mouse=(s.get('brand', '') + ' ' + s.get('model', '')).strip(), kr=p.get('country') == 'South Korea')
        if best: R.append(best)
B = [1000, 2000, 4000, 8000]
def row(rs):
    c = collections.Counter(r['hz'] for r in rs); n = len(rs)
    return n, [(h, c[h], round(c[h] * 100 / n, 1) if n else 0) for h in B]
print('전체', row(R))
for y in ('2025', '2026'): print(y, row([r for r in R if r['date'][:4] == y]))
for g, n in collections.Counter(r['game'] for r in R).most_common(): print(g, row([r for r in R if r['game'] == g]))
print('한국', row([r for r in R if r['kr']]), [(r['t'], r['game'], r['hz'], r['dpi']) for r in R if r['kr']])
print('DPI별')
for lo, hi in ((1, 799), (800, 800), (801, 1599), (1600, 99999)):
    print(lo, hi, row([r for r in R if lo <= r['dpi'] <= hi]))
for h in B:
    ds = sorted(r['dpi'] for r in R if r['hz'] == h and r['dpi'])
    print(h, '중앙 DPI', ds[len(ds)//2] if ds else '-', len(ds), '1600이상', sum(1 for x in ds if x >= 1600))
def norm(m):
    m = m.lower().replace('logitech ', '').replace('razer ', '').replace('lamzu ', '')
    m = re.sub(r'^g ', '', m).replace('pro x2 superstrike', 'superstrike').replace('g pro x2 superstrike', 'superstrike')
    m = m.replace('g pro x superlight', 'pro x superlight').replace('pro superlight', 'pro x superlight')
    return m.strip()
for r in R: r['m'] = norm(r['mouse'])
print('8000 사용자 중 DPI 800 이하', sum(1 for r in R if r['hz'] == 8000 and 0 < r['dpi'] <= 800), sum(1 for r in R if r['hz'] == 8000 and r['dpi']))
print('마우스별(묶음)')
for m, n in collections.Counter(r['m'] for r in R).most_common(10): print(m, row([r for r in R if r['m'] == m]))
print('마우스별')
for m, n in collections.Counter(r['mouse'] for r in R).most_common(12): print(m, row([r for r in R if r['mouse'] == m]))
print('게임·연도')
for g in ('counterstrike', 'valorant'):
    for y in ('2025', '2026'): print(g, y, row([r for r in R if r['game'] == g and r['date'][:4] == y]))
SL = [r for r in R if r['m'] in ('pro x superlight 2', 'viper v3 pro')]
print('지슈라2+바이퍼V3프로', row(SL))
