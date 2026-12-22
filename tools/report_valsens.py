"""발로란트 프로 감도 본문(sens_val.py) 숫자 확인: python3 tools/report_valsens.py"""
import sys, os, re, collections, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build
ps = [p for p in build.load() if p['game'] == 'valorant']
rc = build.sens_recent(ps, 'valorant')
print('recent', rc)
y = rc['y']
R = [p for p in ps if p['set'].get('edpi') and build.sens_year(p) >= y and 8 <= build.sens_cm(p) <= 150]
print('R', len(R), 'kr', sum(p['kr'] for p in R))
kr = sorted(p['set']['edpi'] for p in R if p['kr']); w = sorted(p['set']['edpi'] for p in R if not p['kr'])
print('kr med', statistics.median(kr) if kr else None, len(kr), 'world med', statistics.median(w), len(w))
print('dpi', collections.Counter(p['set'].get('dpi') for p in R).most_common(6))
print('hz', collections.Counter(re.sub(r'\D','',p['set'].get('hz','')) for p in R).most_common(6))
Z = collections.Counter(p['set'].get('zoom','').strip() for p in R if p['set'].get('zoom'))
print('zoom', len([p for p in R if p['set'].get('zoom')]), Z.most_common(10))
yr = collections.defaultdict(list)
for p in ps:
    if p['set'].get('edpi') and 8 <= build.sens_cm(p) <= 150: yr[build.sens_year(p)].append(p['set']['edpi'])
for k in sorted(yr):
    if k and len(yr[k]) >= 20: print('year', k, len(yr[k]), statistics.median(yr[k]))
for p in sorted([p for p in R if p['kr']], key=lambda p: p['set']['edpi']):
    print(p['id'], p['team'], p['set'].get('dpi'), p['set'].get('sens'), p['set']['edpi'], p['set'].get('date'), p['status'])
