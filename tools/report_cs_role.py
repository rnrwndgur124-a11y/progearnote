"""CS 프로 역할(AWP·라이플·IGL·엔트리) 감도·장비 집계 확인: python3 tools/report_cs_role.py"""
import sys, os, re, json, collections, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build, recent as RECENT
raw = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'players.json'), encoding='utf-8'))['counterstrike']
TOK = {r['id']: [t.strip().lower() for t in (r.get('role') or '').split(',') if t.strip()] for r in raw}
print('tokens', collections.Counter(t for v in TOK.values() for t in v).most_common(25))
STAFF = {'coach', 'head coach', 'analyst', 'manager', 'caster', 'streamer', 'content creator', 'assistant coach'}
def role(p):
    t = set(TOK.get(p['id'], []))
    awp = 'awp' in t or 'awper' in t
    rif = bool(t & {'rifle', 'rifler'})
    if awp and not rif: return 'AWP'
    if rif and not awp: return 'Rifle'
    if awp and rif: return 'both'
    return 'none'
igl = lambda p: bool(set(TOK.get(p['id'], [])) & {'igl', 'in-game leader'})
staff = lambda p: bool(set(TOK.get(p['id'], [])) & STAFF)
ps = [p for p in build.load() if p['game'] == 'counterstrike']
print('cs', len(ps), collections.Counter(role(p) for p in ps), 'igl', sum(igl(p) for p in ps))
R = ['AWP', 'Rifle']
def E(r, cond=lambda p: True):
    return [p for p in ps if role(p) == r and p['set'].get('edpi') and cond(p) and 8 <= build.sens_cm(p) <= 150]
def summ(L):
    e = sorted(p['set']['edpi'] for p in L); cm = sorted(build.sens_cm(p) for p in L)
    return len(L), statistics.median(e), e[len(e)//4], e[len(e)*3//4], round(statistics.median(cm), 1)
from scipy.stats import mannwhitneyu
for lab, cond in (('all', lambda p: True), ('>=2023', lambda p: build.sens_year(p) >= 2023), ('>=2025', lambda p: build.sens_year(p) >= 2025), ('nostaff', lambda p: not staff(p))):
    for r in R: print('sens', lab, r, summ(E(r, cond)), collections.Counter(p['set'].get('dpi') for p in E(r, cond)).most_common(3))
    print('  p', mannwhitneyu([p['set']['edpi'] for p in E('AWP', cond)], [p['set']['edpi'] for p in E('Rifle', cond)]).pvalue)
print('both', summ(E('both')))
for lo, hi in ((2015, 2019), (2020, 2022), (2023, 2026)):
    for r in R:
        L = E(r, lambda p: lo <= build.sens_year(p) <= hi)
        if L: print('yr', lo, hi, r, summ(L))
    print('  p', mannwhitneyu([p['set']['edpi'] for p in E('AWP', lambda p: lo <= build.sens_year(p) <= hi)], [p['set']['edpi'] for p in E('Rifle', lambda p: lo <= build.sens_year(p) <= hi)]).pvalue)
# IGL 여부 (라이플만)
for k in (True, False):
    print('rifle igl', k, summ(E('Rifle', lambda p: igl(p) == k)))
print('p igl', mannwhitneyu([p['set']['edpi'] for p in E('Rifle', igl)], [p['set']['edpi'] for p in E('Rifle', lambda p: not igl(p))]).pvalue)
for r in R:
    c = [build.sens_cm(p) for p in E(r)]
    print('cm bins', r, len(c), '<30', sum(x < 30 for x in c), '30-50', sum(30 <= x < 50 for x in c), '50+', sum(x >= 50 for x in c))
# 줌 감도(zoom_sensitivity_ratio) 
for r in R:
    Z = [p['set'].get('zoom') or (p.get('setraw') or {}).get('zoom') for p in ps if role(p) == r]
    print('zoomfield', r, sum(1 for z in Z if z))
new, old = RECENT.split(build, ps)
print('since', RECENT.since_txt(build), 'recent', len(new), collections.Counter(role(p) for p in new))
for slot in ('mouse', 'pad', 'monitor', 'keyboard', 'headset'):
    for r in R:
        L = [p for p in new if role(p) == r]
        c = build.gear_counts(L, slot); t = sum(c.values())
        print(slot, r, t, c.most_common(5))
print('--- 마우스 무게 공식사양')
for lab, cond in (('all', lambda p: True), ('recent', lambda p: p in new)):
    for r in R:
        W = []; wl = 0
        for p in ps:
            if role(p) != r or not cond(p): continue
            g = p['gear'].get('mouse'); x = build.MSPEC.get(build.skey(g['full'])) if g and g['full'] else None
            if x: W.append(x['g']); wl += x.get('conn', '').startswith('무선')
        print(lab, r, len(W), round(statistics.mean(W), 1), statistics.median(W), wl)
    Wa = [build.MSPEC[build.skey(p['gear']['mouse']['full'])]['g'] for p in ps if role(p) == 'AWP' and cond(p) and p['gear'].get('mouse') and p['gear']['mouse']['full'] and build.skey(p['gear']['mouse']['full']) in build.MSPEC]
    Wr = [build.MSPEC[build.skey(p['gear']['mouse']['full'])]['g'] for p in ps if role(p) == 'Rifle' and cond(p) and p['gear'].get('mouse') and p['gear']['mouse']['full'] and build.skey(p['gear']['mouse']['full']) in build.MSPEC]
    print('  p w', mannwhitneyu(Wa, Wr).pvalue)
print('--- 해상도/비율')
for r in R:
    L = [p for p in new if role(p) == r]
    print(r, collections.Counter(str(p['set'].get('res') or (p.get('setraw') or {}).get('resolution') or '') for p in L).most_common(6))
print('set keys sample', list(ps[0]['set'])[:30])
print('--- 줌 감도 비율(zoom)')
for r in R:
    Z = [p['set'].get('zoom') for p in ps if role(p) == r and p['set'].get('zoom')]
    Zf = []
    for z in Z:
        try: Zf.append(round(float(str(z).replace(',', '.')), 2))
        except Exception: pass
    print(r, len(Zf), collections.Counter(Zf).most_common(6), 'eq1', sum(z == 1 for z in Zf), '<1', sum(z < 1 for z in Zf), '>1', sum(z > 1 for z in Zf), 'med', statistics.median(Zf))
print('--- 해상도 비율(장비 기록 2023+)')
RAW = {r['id']: r for r in raw}
def asp(p):
    h = RAW[p['id']].get('hw') or {}
    try: w, hh = float(re.sub(r'[^\d.]', '', str(h.get('w')))), float(re.sub(r'[^\d.]', '', str(h.get('h'))))
    except Exception: return None
    if (h.get('date') or '')[:4] < '2023': return None
    x = w / hh
    for k, v in (('4:3', 4 / 3), ('5:4', 1.25), ('16:10', 1.6), ('16:9', 16 / 9)):
        if abs(x - v) < 0.02: return k
    return 'etc'
for r in R:
    c = collections.Counter(asp(p) for p in ps if role(p) == r); c.pop(None, None)
    print(r, sum(c.values()), c.most_common())
print('--- 최근 2년 브랜드(마우스)')
for r in R:
    L = [p for p in new if role(p) == r and p['gear'].get('mouse', {}).get('full')]
    print(r, len(L), collections.Counter(build.norm(p['gear']['mouse']['brand']) for p in L).most_common(5))
    sl = sum(1 for p in L if 'superlight' in build.norm(p['gear']['mouse']['full']))
    print('  superlight family', sl)
print('--- 주사율(hz, 최근)')
for r in R:
    print(r, collections.Counter(str(p['set'].get('hz')) for p in new if role(p) == r).most_common(5))
print('--- AWP 최근 2년 이름 + eDPI')
for p in sorted([p for p in new if role(p) == 'AWP'], key=lambda p: p['id'].lower()):
    print(' ', p['id'], p['team'], p['set'].get('edpi'), p['set'].get('zoom'), (p['gear'].get('mouse') or {}).get('full'))
