# 데이터 리포트용 래피드 트리거(깊이를 재는) 키보드 집계: python3 tools/report_rt.py [names]
import sys, os, re
from collections import Counter
NAMES = 'names' in sys.argv
sys.argv = ['x']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_keyboard as K
from report_keyboard import B, full, deep, brand, family
V = [p for p in B.load() if p['gear'].get('keyboard', {}).get('model') and re.match(r'20\d\d-', p['date'])]
def share(R):
    d = Counter(map(deep, R)); n = len(R)
    return f"{n}명 중 {d[True]} ({d[True]/n*100:.1f}%) 미확인 {d[None]}" if n else '0명'
if __name__ == '__main__':
    print(len(V), max(p['date'] for p in V))
    R = [p for p in V if p['date'] >= '2025']
    for g, n in Counter(p['game'] for p in R).most_common(30):
        print('\n##', g, '25~26:', share([p for p in R if p['game'] == g]))
        for y in ('2021', '2022', '2023', '2024', '2025', '2026'):
            print('  ', y, share([p for p in V if p['game'] == g and p['date'][:4] == y]))
        print('   브랜드', Counter(brand(p) for p in R if p['game'] == g and deep(p)).most_common(6))
    if NAMES:
        print('아님'); print(Counter(p['gear']['keyboard']['full'] for p in R if deep(p) is False).most_common(500))
        print('맞음'); print(Counter(p['gear']['keyboard']['full'] for p in R if deep(p)).most_common(500))
        print('미확인', Counter(p['gear']['keyboard']['full'] for p in R if deep(p) is None))
