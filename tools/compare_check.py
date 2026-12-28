"""비교 글 숫자 다시 세기: python3 tools/compare_check.py  (2026-12-28 22:30, 검색 유입 상위 비교 글 3편 검증용)"""
import os, sys, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = sys.argv[:1]
import build
ps = build.load()
def n(x): return build.norm(x)
def since(y0, slot): return [p for p in ps if (p.get('date') or '') >= y0 and p['gear'].get(slot, {}).get('full')]
def cnt(L, slot, keys):
    ks = {n(k) for k in keys}
    return sum(1 for p in L if n(p['gear'][slot]['full']) in ks)
def show(title, slot, A, B, y0='2025-01-01'):
    L = since(y0, slot)
    print(f'== {title} ({y0}~) 전체 {len(L)}: A {cnt(L, slot, A)} B {cnt(L, slot, B)}')
    for g, m in collections.Counter(p['game'] for p in L).most_common(12):
        G = [p for p in L if p['game'] == g]
        a, b = cnt(G, slot, A), cnt(G, slot, B)
        if a or b: print(f'  {g} {m}: A {a} ({a*100/m:.1f}%) B {b} ({b*100/m:.1f}%)')
    return L
