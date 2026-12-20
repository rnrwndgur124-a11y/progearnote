"""우팅 60HE vs 80HE 글 숫자 다시 세기: python3 tools/report_wooting.py"""
import json, os, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))
def fam(b, m):
    s = (b + ' ' + m).lower().replace(' ', '')
    if 'wooting' not in s: return None
    if '80he' in s: return '80HE'
    if '60he' in s: return '60HEv2' if 'v2' in s else ('60HE+' if '+' in s else '60HE')
    return '기타 우팅'
def num(v):
    try: return float(str(v).replace(',', ''))
    except Exception: return None
R = []
for g, ps in D.items():
    for p in ps:
        h = p.get('hw') or {}; d = h.get('date') or ''
        kb = (h.get('keyboard-brand', '') + ' ' + h.get('keyboard-model', '')).strip()
        if d < '2025-01-01' or not kb: continue
        st = {}
        for s in (p.get('set') or {}).values(): st = s
        R.append(dict(g=g, f=fam(h.get('keyboard-brand', ''), h.get('keyboard-model', '')), d=d, t=p['t'], id=p.get('id'),
                      kr=(p.get('country') or '').lower() in ('south korea', 'kr', 'korea'), dpi=num(st.get('dpi')), sens=num(st.get('sensitivity'))))
grp = lambda f: '80' if f == '80HE' else ('60' if f and f.startswith('60') else ('w' if f else 'x'))
print('2025년 이후 키보드 기록', len(R), '우팅', sum(1 for r in R if r['f']), collections.Counter(r['f'] for r in R if r['f']))
for y in ('2025', '2026'):
    c = collections.Counter(grp(r['f']) for r in R if r['d'][:4] == y); n = c['60'] + c['80']
    print(y, sum(c.values()), dict(c), '80HE 비율(60+80 중)', round(c['80'] * 100 / n, 1))
for q, e in (('2025-01', '2025-07'), ('2025-07', '2026-01'), ('2026-01', '2026-04'), ('2026-04', '2026-07'), ('2026-07', '2026-10'), ('2026-10', '2027-01')):
    c = collections.Counter(grp(r['f']) for r in R if q <= r['d'][:7] < e); print(' ', q, dict(c))
for g in ('valorant', 'counterstrike', 'osu', 'rainbowsix', 'overwatch', 'apexlegends', 'thefinals'):
    c = collections.Counter(grp(r['f']) for r in R if r['g'] == g); print(' 게임', g, '60계열', c['60'], '80HE', c['80'], '전체', sum(c.values()))
for g in ('valorant', 'counterstrike', 'overwatch'):
    for k in ('60', '80'):
        e = [r['dpi'] * r['sens'] for r in R if r['g'] == g and grp(r['f']) == k and r['dpi'] and r['sens']]
        if e: print(' eDPI', g, k, len(e), round(statistics.median(e)))
print('60HE v2 기록 중 V2 예약(2025-11-06) 전 날짜', [(r['t'], r['d']) for r in R if r['f'] == '60HEv2' and r['d'] < '2025-11-06'])
print('한국', sorted((r['f'], r['g'], r['t'], r['d']) for r in R if r['kr'] and r['f']))
