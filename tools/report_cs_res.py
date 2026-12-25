"""CS 프로 해상도 변화(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_cs_res.py
- 대상: counterstrike 위키 선수 중 장비 기록 날짜(hw.date)가 2020년 이후이고 해상도(w·h)가 적힌 기록
- 연도 = 장비 기록 확인 날짜 연도. 같은 선수는 한 번만(현재 판 기록 하나)
- 비율 구분: 4:3(w/h=1.333), 5:4(1.25), 16:10(1.6), 16:9(1.777), 그 밖"""
import json, os, collections, statistics, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
def num(x):
    m = re.search(r'\d+(\.\d+)?', str(x or '').replace(',', '.'));  return float(m.group()) if m else None
def asp(w, h):
    r = w / h
    for k, v in (('4:3', 4 / 3), ('5:4', 1.25), ('16:10', 1.6), ('16:9', 16 / 9)):
        if abs(r - v) < 0.02: return k
    return '기타'
rows = []
for p in D['counterstrike']:
    h = p.get('hw') or {}; d = h.get('date') or ''
    w, hh = num(h.get('w')), num(h.get('h'))
    if len(d) < 10 or not d[:4].isdigit() or d[:4] < '2020' or not w or not hh: continue
    st = next(iter((p.get('set') or {}).values()), {})
    dpi, sens = num(st.get('dpi')), num(st.get('sensitivity'))
    hz = num(h.get('refresh-rate'))
    mon = ((h.get('monitor-brand') or '') + ' ' + (h.get('monitor-model') or '')).strip()
    rows.append(dict(y=d[:4], d=d, t=p['t'], res=f'{int(w)}x{int(hh)}', a=asp(w, hh), edpi=dpi * sens if dpi and sens and dpi * sens < 5000 else None,
                     hz=hz, mon=mon, kr=(p.get('country') or '') == 'South Korea', st=(p.get('status') or '').lower()))
print('전체', len(rows))
print('\n연도 기록 4:3 16:9 16:10 5:4 기타 | 1280x960 1024x768 1440x1080 1920x1080 1280x1024 (명)')
Y = sorted(set(r['y'] for r in rows))
for y in Y:
    rs = [r for r in rows if r['y'] == y]; a = collections.Counter(r['a'] for r in rs); c = collections.Counter(r['res'] for r in rs); n = len(rs)
    print(y, n, *[f"{a[k]}({a[k]*100/n:.1f}%)" for k in ('4:3', '16:9', '16:10', '5:4', '기타')], '|', *[c[k] for k in ('1280x960', '1024x768', '1440x1080', '1920x1080', '1280x1024')])
R = [r for r in rows if r['d'] >= '2024-12-01']
print('\n2024-12 이후', len(R), collections.Counter(r['a'] for r in R), collections.Counter(r['res'] for r in R).most_common(12))
for a in ('4:3', '16:9', '16:10'):
    e = [r['edpi'] for r in R if r['a'] == a and r['edpi']]
    hz = [r['hz'] for r in R if r['a'] == a and r['hz']]
    print(a, 'eDPI n', len(e), 'med', statistics.median(e) if e else None, '| Hz n', len(hz), collections.Counter(int(x) for x in hz).most_common(5))
E = [r for r in rows if r['y'] in ('2020', '2021') and r['edpi']]
for a in ('4:3', '16:9'):
    e = [r['edpi'] for r in E if r['a'] == a]; print('2020~21', a, len(e), statistics.median(e) if e else None)
print('\n2024-12 이후 16:9 사용자', [(r['t'], r['res'], r['d']) for r in R if r['a'] == '16:9'][:40])
print('\n2024-12 이후 한국', [(r['t'], r['res']) for r in R if r['kr']])
# 같은 날 묶음
dd = collections.Counter(r['d'] for r in R); print('\n같은 날 많은 날', dd.most_common(5))
# 4:3 내 1280x960 vs 1024x768 vs 1440x1080 by year
print('\n4:3 안 구성')
for y in Y:
    rs = [r for r in rows if r['y'] == y and r['a'] == '4:3']; c = collections.Counter(r['res'] for r in rs)
    print(y, len(rs), c.most_common(5))
print('\n주사율 연도별(4:3 기록 중)')
for y in Y:
    hz = [int(r['hz']) for r in rows if r['y'] == y and r['hz']]; c = collections.Counter(hz); n = len(hz)
    print(y, n, {k: f'{v*100/n:.0f}%' for k, v in sorted(c.items()) if v * 100 / n >= 3})
