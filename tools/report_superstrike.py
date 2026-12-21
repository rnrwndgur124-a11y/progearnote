"""슈퍼스트라이크 X2 vs X3 vs 지슈라2 글 숫자 다시 세기: python3 tools/report_superstrike.py"""
import json, os, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json')))
REL = {'X2': '2026-02-01', 'X3': '2026-09-23'}  # 공개일(이보다 앞선 날짜 기록은 날짜 오류로 뺌)
def kind(b, m):
    s = re.sub(r'[^a-z0-9]', '', (b + m).lower()).replace('logitech', '')
    if 'superstrike' in s:
        if 'x3' in s: return 'X3'
        if 'x2' in s: return 'X2'
        return '?'
    if re.search(r'superlight2(?!c)|x2superlight', s) and 'dex' not in s: return 'SL2'
    return None
def num(v):
    try: return float(str(v).replace(',', ''))
    except Exception: return None
R = []; bad = collections.Counter(); T26 = 0; Tq = collections.Counter()
for g, ps in D.items():
    for p in ps:
        h = p.get('hw') or {}
        d = h.get('date') or ''
        if d >= '2026-01-01' and h.get('mouse-model'):
            T26 += 1
            if d >= '2026-09-23': Tq['x3']+= 1
        k = kind(h.get('mouse-brand', ''), h.get('mouse-model', ''))
        if not k or d < '2025-01-01': continue
        if k in REL and d < REL[k]: bad[k] += 1; continue
        st = {}
        for s in (p.get('set') or {}).values():
            if kind(s.get('brand', ''), s.get('model', '')) == k: st = s
        poll = (st.get('polling') or st.get('hz') or '').lower().replace('hz', '').replace(',', '')
        R.append(dict(g=g, t=p['t'], d=d, k=k, kr=(p.get('country') or '').lower() in ('south korea', 'kr', 'korea'),
                      st=(p.get('status') or ''), dpi=num(st.get('dpi')), sens=num(st.get('sensitivity')),
                      poll={'8k': '8000', '4k': '4000', '2k': '2000', '1k': '1000'}.get(poll, poll),
                      pad=(h.get('pad-brand', '') + ' ' + h.get('pad-model', '')).strip()))
print('날짜 오류로 뺀 기록', dict(bad))
print('2026년 마우스 기록 전체', T26, '/ X3 공개(9/23) 이후 마우스 기록', Tq['x3'])
for k in ('X2', 'X3', '?', 'SL2'):
    rs = [r for r in R if r['k'] == k]
    if not rs: continue
    r26 = [r for r in rs if r['d'] >= '2026-01-01']
    print(k, '2025+', len(rs), '2026', len(r26), '게임(2026)', collections.Counter(r['g'] for r in r26).most_common(8))
    print('   폴링', collections.Counter(r['poll'] for r in r26 if r['poll']).most_common())
    ds = [r['dpi'] for r in r26 if r['dpi']]
    if ds: print('   DPI', len(ds), collections.Counter(int(x) for x in ds).most_common(5), '중앙', statistics.median(ds))
    print('   한국', [(r['t'], r['g'], r['d']) for r in rs if r['kr']])
    print('   비활동', sum(1 for r in r26 if r['st'] and r['st'].lower() != 'active'))
L = [r for r in R if r['d'] >= '2026-09-23']
print('X3 공개 뒤 기록', len(L), collections.Counter(r['k'] for r in L))
for q, e in (('2026-02', '2026-05'), ('2026-05', '2026-08'), ('2026-08', '2026-11'), ('2026-11', '2027-01')):
    rs = [r for r in R if q <= r['d'][:7] < e]; c = collections.Counter(r['k'] for r in rs)
    print(' 구간', q, e, dict(c))
print('X3 선수', sorted((r['t'], r['g'], r['d'], r['poll'], r['dpi']) for r in R if r['k'] == 'X3'))
