"""배그 프로 장비 리포트 숫자 다시 세기: python3 tools/report_pubg.py"""
import sys, os, re, collections, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build as B
C = collections.Counter
PS = [p for p in B.load() if p['game'] == 'pubg']
yr = lambda p: (re.findall(r'20\d\d', p['date'] or '') or ['?'])[0]
print('전체', len(PS), '연도', sorted(C(map(yr, PS)).items()))
print('국가', C(p['country'] for p in PS).most_common(10), '상태', C(p['status'] for p in PS))
for k in ('mouse', 'keyboard', 'pad', 'headset', 'monitor'):
    U = [p for p in PS if k in p['gear']]
    print(f'\n== {k} {len(U)}명'); print(' 브랜드', C(p['gear'][k]['brand'].lower() for p in U).most_common(9))
    print(' 모델', C(re.sub(r'[^a-z0-9]', '', p['gear'][k]['full'].lower()) for p in U if p['gear'][k]['model']).most_common(14))
print('\n주사율', C(p['refresh'] for p in PS if p['refresh']).most_common())
print('\n최근·한국')
for p in sorted(PS, key=lambda p: p['date'], reverse=True):
    if p['kr'] or yr(p) >= '2022':
        print(p['date'], B.disp(p), p['slug'], p['country'], p['team'], p['status'], {k: v['full'] for k, v in p['gear'].items()}, p['refresh'], p['set'])
