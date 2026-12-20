"""바이퍼 V3 프로 vs V4 프로 글 숫자 다시 세기: python3 tools/report_viper_v4.py"""
import json, os, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))
def kind(b, m):
    s = (b + ' ' + m).lower().replace('razer', '').strip()
    if 'viper' not in s: return None
    if re.search(r'v4 pro|pro v4', s): return 'V4'
    if re.search(r'v3 pro|pro v3', s): return 'V3'
    return None
def num(v):
    try: return float(str(v).replace(',', ''))
    except Exception: return None
SENS_GAMES = ('valorant', 'counterstrike', 'overwatch', 'apexlegends', 'pubg', 'rainbowsix', 'fortnite')
R = []
for g, ps in D.items():
    for p in ps:
        h = p.get('hw') or {}
        d = h.get('date') or ''
        k = kind(h.get('mouse-brand', ''), h.get('mouse-model', ''))
        if not k or d < '2025-01-01': continue
        st = {}
        for s in (p.get('set') or {}).values():
            if kind(s.get('brand', ''), s.get('model', '')) == k: st = s
        dpi, sens, poll = num(st.get('dpi')), num(st.get('sensitivity')), (st.get('polling') or st.get('hz') or '').lower().replace('hz', '')
        R.append(dict(g=g, t=p['t'], id=p.get('id'), d=d, k=k, kr=(p.get('country') or '').lower() in ('south korea', 'kr', 'korea'), team=p.get('team', ''),
                      dpi=dpi, sens=sens, poll={'8k': '8000', '4k': '4000'}.get(poll, poll), pad=(h.get('pad-brand', '') + ' ' + h.get('pad-model', '')).strip()))
for k in ('V3', 'V4'):
    rs = [r for r in R if r['k'] == k]
    print(k, len(rs), '게임', collections.Counter(r['g'] for r in rs).most_common(), '최초', min(r['d'] for r in rs))
    print('   폴링', collections.Counter(r['poll'] for r in rs if r['poll']).most_common())
    ds = [r['dpi'] for r in rs if r['dpi']]; print('   DPI', len(ds), collections.Counter(int(x) for x in ds).most_common(5), '중앙', statistics.median(ds) if ds else '-')
    for g in ('valorant', 'counterstrike'):
        e = [r['dpi'] * r['sens'] for r in rs if r['g'] == g and r['dpi'] and r['sens']]
        if e: print('   eDPI', g, len(e), round(statistics.median(e), 1))
    print('   패드', collections.Counter(r['pad'] for r in rs if r['pad']).most_common(6))
    print('   한국', [(r['t'], r['g'], r['d']) for r in rs if r['kr']])
L = [r for r in R if r['d'] >= '2026-03-24']
print('V4 프로 발표(2026-03-24) 이후 기록', len(L), collections.Counter(r['k'] for r in L))
for q in ('2026-04', '2026-07', '2026-10'):
    e = {'2026-04': '2026-07', '2026-07': '2026-10', '2026-10': '2027-01'}[q]
    rs = [r for r in R if q <= r['d'][:7] < e]; c = collections.Counter(r['k'] for r in rs)
    print(' ', q, '분기', len(rs), dict(c), round(c['V4'] * 100 / len(rs), 1) if rs else '-')
for g in ('valorant', 'counterstrike', 'overwatch', 'apexlegends'):
    rs = [r for r in L if r['g'] == g]; c = collections.Counter(r['k'] for r in rs); print(' ', g, dict(c))
print('V4 선수', sorted((r['t'], r['g'], r['d'], r['poll'], r['dpi']) for r in R if r['k'] == 'V4'))
# 전체 마우스 기록 대비 비율(2026-04 이후)
T = 0
for g, ps in D.items():
    for p in ps:
        h = p.get('hw') or {}
        if (h.get('date') or '') >= '2026-04-01' and h.get('mouse-model'): T += 1
c = collections.Counter(r['k'] for r in R if r['d'] >= '2026-04-01')
print('2026-04 이후 마우스 기록', T, dict(c), {k: round(v * 100 / T, 1) for k, v in c.items()})
