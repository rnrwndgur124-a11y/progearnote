"""빌드의 main() 과 같은 사이트 기준(10명 미만 게임 제외)으로 build 모듈을 준비한다. facts_check·facts_dump 공용."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build as B
ps = B.load()
have = collections.Counter(p['game'] for p in ps if B.page_worthy(p))
for g in list(B.GAMES):
    if have[g] < 10: del B.GAMES[g]
ps = [p for p in ps if p['game'] in B.GAMES]
B.build_products(ps)
B.ALL_PS = ps
BY_SLUG = {v['slug']: v for v in B.PRODUCTS.values()}
