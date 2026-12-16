"""LCK 선수 헤드셋·마우스 리포트 숫자 다시 세기: python3 tools/report_lck.py"""
import json, os, statistics
from collections import Counter
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'lck_gear.json'), encoding='utf-8'))
P = D['players']; br = lambda s: s.split()[0]
NEW = ('SUPERSTRIKE', '지슈라2', '바이퍼 V3 프로', '세이버 V2')   # 2023년 9월 이후 나온 마우스 = 기록도 그 뒤
if __name__ == '__main__':
    for i, l in ((5, '마우스'), (6, '헤드셋')):
        U = [p[i] for p in P if p[i]]
        print(l, len(U), '브랜드', Counter(map(br, U)).most_common(), '\n ', Counter(U).most_common())
    d = sorted(p[3] for p in P if p[3]); print('DPI', len(d), d, '중앙값', statistics.median(d), '이하1200', sum(x <= 1200 for x in d))
    N = [p for p in P if any(k in (p[5] or '') for k in NEW) or p[2] == 'Faker']
    print('최근 확실', len(N), [p[1] for p in N], Counter(br(p[5]) for p in N))
    print('선수', len(P), Counter(p[0] for p in P))
