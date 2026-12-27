"""프로 윈도우 포인터 속도·원본 입력(raw input)·가속 집계: python3 tools/report_win_sens.py
- 대상: 사이트에 싣는 선수(build.load) 중 마우스 설정 표에 윈도우 포인터 속도가 적힌 사람(설정 날짜 = 표 날짜, 없으면 장비 날짜)
- 윈도우 값은 1~11 칸 숫자만(6/11 처럼 적힌 것은 앞 숫자). raw input·가속은 원본 표 값(On/1/Yes = 켬, Off/0/None = 끔)"""
import sys, os, json, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', '/tmp/_r']; sys.path[:0] = [os.path.join(HERE, '..')]
import build
RAW = json.load(open(os.path.join(HERE, '..', 'data', 'players.json'), encoding='utf-8'))
TAB = {}
for g, rows in RAW.items():
    for r in rows:
        for tn, d in (r.get('set') or {}).items():
            if 'mouse' in tn.lower(): TAB[(g, build.clean(r.get('id')) or r['t'])] = {k.lower(): build.clean(v) if isinstance(v, str) else v for k, v in d.items()}
def win(v):
    m = re.match(r'\s*(\d+)(?:\s*/\s*11)?\s*$', str(v or ''))
    return int(m.group(1)) if m and 1 <= int(m.group(1)) <= 11 else None
def onoff(v):
    v = str(v or '').strip().lower()
    return True if v in ('on', '1', 'yes', 'true') else (False if v in ('off', '0', 'no', 'none', 'false') else None)
R = []
for p in build.load():
    t = TAB.get((p['game'], p['id']))
    if not t or not p['set']: continue
    d = build.norm_date(t.get('date') or '') or p['date']
    R.append(dict(g=p['game'], t=p['title'], kr=p['kr'], st=p['status'], y=d[:4], d=d, w=win(t.get('windows')), wraw=t.get('windows'),
                  ri=onoff(t.get('rawinput')), ac=t.get('acceleration'), edpi=p['set'].get('edpi'), dpi=p['set'].get('dpi'), slug=p['slug']))
W = [r for r in R if r['w']]
print('설정 표 있는 선수', len(R), '윈도우 값', len(W), '6', sum(r['w'] == 6 for r in W), round(sum(r['w'] == 6 for r in W) * 100 / len(W), 1))
print('값 분포', collections.Counter(r['w'] for r in W).most_common())
print('이상한 원값', collections.Counter(r['wraw'] for r in R if r['wraw'] and not r['w']).most_common(10))
for g, n in collections.Counter(r['g'] for r in W).most_common(12):
    L = [r for r in W if r['g'] == g]; c6 = sum(r['w'] == 6 for r in L)
    print(' 게임', g, n, '6:', c6, round(c6 * 100 / n, 1), '아닌 값', collections.Counter(r['w'] for r in L if r['w'] != 6).most_common(5))
for y in sorted(set(r['y'] for r in W)):
    L = [r for r in W if r['y'] == y]
    if len(L) >= 20: print(' 연도', y, len(L), '6 비율', round(sum(r['w'] == 6 for r in L) * 100 / len(L), 1))
print('한국', sum(1 for r in W if r['kr']), '6', sum(1 for r in W if r['kr'] and r['w'] == 6), [(r['t'], r['g'], r['w'], r['d']) for r in W if r['kr'] and r['w'] != 6])
RI = [r for r in R if r['ri'] is not None]
print('raw input 값', len(RI), '켬', sum(r['ri'] for r in RI))
for g, n in collections.Counter(r['g'] for r in RI).most_common(12):
    L = [r for r in RI if r['g'] == g]; print(' RI', g, n, '켬', sum(r['ri'] for r in L), '끔', sum(not r['ri'] for r in L), '끔 연도', collections.Counter(r['y'] for r in L if not r['ri']).most_common(6))
print('가속', collections.Counter(str(r['ac']) for r in R if r['ac']).most_common(10), [(r['t'], r['g'], r['ac'], r['d']) for r in R if r['ac'] and onoff(r['ac']) is None or (r['ac'] and str(r['ac']).strip().lower() in ('on', 'yes'))][:15])
# 윈도우 6 아닌 + raw input 끔 → 실제 감도가 달라지는 사람
X = [r for r in W if r['w'] != 6 and r['ri'] is False]
print('6 아님 + raw input 끔', len(X), collections.Counter(r['g'] for r in X), [(r['t'], r['g'], r['w'], r['d']) for r in X][:20])
# 6 아닌 사람 eDPI 비교(같은 게임)
from scipy.stats import mannwhitneyu
for g in ('counterstrike', 'valorant', 'overwatch', 'apexlegends', 'rainbowsix'):
    a = [r['edpi'] for r in W if r['g'] == g and r['w'] == 6 and r['edpi']]; b = [r['edpi'] for r in W if r['g'] == g and r['w'] != 6 and r['edpi']]
    if len(b) >= 5: print(' eDPI', g, '6:', len(a), statistics.median(a), '아님:', len(b), statistics.median(b), 'p', round(mannwhitneyu(a, b).pvalue, 3), '아님 낮은쪽', sum(r['w'] < 6 for r in W if r['g'] == g and r['w'] != 6), '높은쪽', sum(r['w'] > 6 for r in W if r['g'] == g and r['w'] != 6))
print('--- DPI별 윈도우 6 아닌 비율(높음/낮음)')
for lo, hi in ((0, 499), (500, 999), (1000, 1999), (2000, 99999)):
    L = [r for r in W if r['dpi'] and lo <= r['dpi'] <= hi]
    if L: print(' DPI', lo, hi, len(L), '6', sum(r['w'] == 6 for r in L), '높임', sum(r['w'] > 6 for r in L), '낮춤', sum(r['w'] < 6 for r in L))
for g in ('counterstrike', 'valorant'):
    for a, b in (('2017', '2019'), ('2020', '2021'), ('2022', '2023'), ('2024', '2026')):
        L = [r for r in W if r['g'] == g and a <= r['y'] <= b]
        if L: print(' 연도', g, a, b, len(L), round(sum(r['w'] == 6 for r in L) * 100 / len(L), 1))
L = [r for r in W if r['y'] >= '2024']; print('2024+', len(L), round(sum(r['w'] == 6 for r in L)*100/len(L),1), collections.Counter(r['w'] for r in L if r['w']!=6).most_common(5))
L = [r for r in W if r['y'] == '2020']; print('2020 날짜 몰림', collections.Counter(r['d'] for r in L).most_common(5))
print('활동 중', len([r for r in W if r['st'].lower()=='active']), round(sum(r['w']==6 for r in W if r['st'].lower()=='active')*100/len([r for r in W if r['st'].lower()=='active']),1))
Q = [r for r in R if r['g'] == 'quake' and r['ac'] not in (None, '')]
print('퀘이크 가속 칸', len(Q), sum(1 for r in Q if str(r['ac']).strip().lower() not in ('0', 'off', 'none', '0.000', '0.0')), '퀘이크 전체 설정표', sum(1 for r in R if r['g']=='quake'))
print('가속 켬 비퀘이크', [(r['t'], r['g'], r['ac'], r['d']) for r in R if r['g'] != 'quake' and r['ac'] and str(r['ac']).strip().lower() not in ('0', 'off', 'none', '0.000', '0.0')])
print('val RI 끔 연도 전체', sorted(collections.Counter(r['y'] for r in RI if r['g']=='valorant' and not r['ri']).items()), 'val RI 켬', sorted(collections.Counter(r['y'] for r in RI if r['g']=='valorant' and r['ri']).items()))
L = [r for r in W if r['g'] == 'valorant' and r['y'] >= '2024']
print('VAL 2024+', len(L), collections.Counter(r['w'] for r in L).most_common(), 'RI', collections.Counter(r['ri'] for r in L), '6아님 RI', collections.Counter(r['ri'] for r in L if r['w'] != 6))
print('VAL 2024+ 6아님 DPI', collections.Counter(r['dpi'] for r in L if r['w'] != 6).most_common(), '6 DPI', collections.Counter(r['dpi'] for r in L if r['w'] == 6).most_common(4))
print('VAL RI 2024+ all', collections.Counter(r['ri'] for r in RI if r['g']=='valorant' and r['y']>='2024'))
print('DPI 구간 구성', collections.Counter(r['dpi'] for r in W if r['dpi'] and 1000 <= r['dpi'] <= 1999).most_common(3), collections.Counter(r['dpi'] for r in W if r['dpi'] and 500 <= r['dpi'] <= 999).most_common(3))
