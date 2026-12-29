"""발로란트·에이펙스·레식·오버워치 프로 해상도(2020~2026) 리포트 숫자 다시 세기: python3 tools/report_fps_res.py
- 대상: 네 게임 위키 선수 중 장비 기록 날짜(hw.date)가 2020년 이후이고 해상도(w·h)가 적힌 기록. 같은 선수는 한 번만(현재 판 기록 하나)
- 연도 = 장비 기록 확인 날짜 연도(같은 사람을 해마다 따라간 값이 아님)
- 비율 구분: 4:3(w/h=1.333), 5:4(1.25), 16:10(1.6), 16:9(1.777), 그 밖(report_cs_res.py 와 같은 기준)
- 95% 범위는 정규 근사"""
import json, os, collections, statistics, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
GAMES = ['valorant', 'apexlegends', 'rainbowsix', 'overwatch']
def num(x):
    m = re.search(r'\d+(\.\d+)?', str(x or '').replace(',', '.'));  return float(m.group()) if m else None
def asp(w, h):
    r = w / h
    for k, v in (('4:3', 4 / 3), ('5:4', 1.25), ('16:10', 1.6), ('16:9', 16 / 9)):
        if abs(r - v) < 0.02: return k
    return '기타'
def ci(k, n):
    p = k / n; e = 1.96 * math.sqrt(p * (1 - p) / n); return max(0, p - e) * 100, min(1, p + e) * 100
def rows_of(g):
    out = []
    for p in D.get(g, []):
        h = p.get('hw') or {}; d = h.get('date') or ''
        w, hh = num(h.get('w')), num(h.get('h'))
        if len(d) < 10 or not d[:4].isdigit() or d[:4] < '2020' or not w or not hh or w < 600 or hh < 400: continue
        st = next(iter((p.get('set') or {}).values()), {})
        dpi, sens = num(st.get('dpi')), num(st.get('sensitivity'))
        out.append(dict(g=g, y=d[:4], d=d, t=p['t'], res=f'{int(w)}x{int(hh)}', a=asp(w, hh), dpi=dpi, sens=sens,
                        hz=num(h.get('refresh-rate')), kr=(p.get('country') or '') == 'South Korea', country=p.get('country') or ''))
    return out
ALL = {g: rows_of(g) for g in GAMES}
def period(y):
    return '2020~21' if y in ('2020', '2021') else '2022~23' if y in ('2022', '2023') else '2024' if y == '2024' else '2025~26'
if __name__ == '__main__':
    for g in GAMES:
        rs = ALL[g]; print(f'\n=== {g} 전체 {len(rs)}')
        for pr in ('2020~21', '2022~23', '2024', '2025~26'):
            x = [r for r in rs if period(r['y']) == pr]; n = len(x)
            if not n: continue
            a = collections.Counter(r['a'] for r in x)
            nn = n - 0
            print(pr, n, ' '.join(f"{k}:{a[k]}({a[k]*100/n:.1f}%)" for k in ('16:9', '4:3', '5:4', '16:10', '기타')),
                  '| 16:9 아닌 쪽 95%', '%.0f~%.0f' % ci(n - a['16:9'], n), '|', collections.Counter(r['res'] for r in x).most_common(5))
        R = [r for r in rs if r['d'] >= '2024-12-01']
        print('2024-12 이후', len(R), collections.Counter(r['a'] for r in R).most_common(), collections.Counter(r['res'] for r in R).most_common(8))
        for a in ('16:9', '4:3', '16:10', '5:4'):
            hz = [int(r['hz']) for r in R if r['a'] == a and r['hz']]
            print('  ', a, '주사율', len(hz), collections.Counter(hz).most_common(4))
        print('  한국(2024-12 이후)', [(r['t'], r['res']) for r in R if r['kr']])
        print('  나라 상위', collections.Counter(r['country'] for r in R).most_common(5))
        non = [r for r in R if r['a'] != '16:9']
        print('  16:9 아닌 나라', collections.Counter(r['country'] for r in non).most_common(5))
    # 발로란트: 감도(eDPI)와 비율
    print('\n발로란트 eDPI(2024-12 이후)')
    R = [r for r in ALL['valorant'] if r['d'] >= '2024-12-01' and r['dpi'] and r['sens'] and r['dpi'] * r['sens'] < 2000]
    for a in ('16:9', '4:3', '5:4', '16:10'):
        e = [r['dpi'] * r['sens'] for r in R if r['a'] == a]
        print(a, len(e), statistics.median(e) if e else None)
    # 같은 날 몰린 기록
    for g in GAMES:
        R = [r for r in ALL[g] if r['d'] >= '2024-12-01']
        print(g, '같은 날 많은 날', collections.Counter(r['d'] for r in R).most_common(3))
    # 해마다(연도별) 발로란트
    print('\n발로란트 연도별')
    for y in sorted(set(r['y'] for r in ALL['valorant'])):
        x = [r for r in ALL['valorant'] if r['y'] == y]; n = len(x); a = collections.Counter(r['a'] for r in x)
        print(y, n, ' '.join(f"{k}:{a[k]}({a[k]*100/n:.1f}%)" for k in ('16:9', '4:3', '5:4', '16:10', '기타')))
    print('\n에이펙스 연도별')
    for y in sorted(set(r['y'] for r in ALL['apexlegends'])):
        x = [r for r in ALL['apexlegends'] if r['y'] == y]; n = len(x); a = collections.Counter(r['a'] for r in x)
        print(y, n, ' '.join(f"{k}:{a[k]}({a[k]*100/n:.1f}%)" for k in ('16:9', '4:3', '5:4', '16:10', '기타')), collections.Counter(r['res'] for r in x).most_common(4))
