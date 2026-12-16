"""마우스 피트 글의 '유리 패드 쓰는 프로' 숫자 다시 세기: python3 tools/report_feet.py"""
import sys, os, io, contextlib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
with contextlib.redirect_stdout(io.StringIO()):
    import report_padprice as X
R = X.P.R; n = collections.Counter(p['game'] for p in R)
g = collections.Counter(p['game'] for p in R if X.tier(p) == '10만 원대(유리)')
print('전체', len(R), '유리', sum(g.values()), [(k, v, n[k], round(v * 100 / n[k], 1)) for k, v in g.most_common()])
