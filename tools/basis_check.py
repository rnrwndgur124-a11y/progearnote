"""가이드와 순위 페이지가 같은 1위를 말하는지 점검: python3 tools/basis_check.py
(2026-12-29 01:30, 두 AI 공통 권고 '집계 기준 불일치 자동 검사'. 가이드 = build.guide_stats / 게임 가이드 GS 방식,
순위 페이지 = slot_pick.data(/best/·/게임/부위/ 첫 문단). 1위가 다르면 ⚠ 를 찍고 종료 코드 1.)"""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = sys.argv[:1]
import build, slot_pick
B = build
ps = B.load()
have = collections.Counter(p['game'] for p in ps if B.page_worthy(p))
for g in list(B.GAMES):
    if have[g] < 10: del B.GAMES[g]
ps = [p for p in ps if p['game'] in B.GAMES]

def rank_top(L, k):
    fresh, t, rows = slot_pick.data(B, L, k)
    rows = sorted(rows, key=lambda x: -x[1])
    return fresh, t, (rows[0][0], rows[0][1]) if rows else (None, 0)

def guide_top(L, k, need):
    gr = B.RECENT.split(B, [p for p in L if not B.prerel(p)])[0]
    c = B.gear_counts(gr, k); t = sum(c.values())
    return (c.most_common(1)[0] if c and t >= need else (None, 0)), t

bad = n = 0
S = B.guide_stats(ps)
for k, l in B.SLOTS:
    fresh, t, (rn, rv) = rank_top(ps, k)
    gn = S[k + '_r'][0][0] if S.get(k + '_r') else None
    n += 1
    ok = gn and rn and B.norm(gn) == B.norm(rn)
    bad += not ok
    print(('ok ' if ok else '⚠ ') + f'/best/{k}/ {rn}({rv}, {t}명) · 가이드 {gn}({S.get(k + "_rt")}명)')
for g in B.GAMES:
    gp = [p for p in ps if p['game'] == g]
    for k, l in B.SLOTS:
        fresh, t, (rn, rv) = rank_top(gp, k)
        (gn, gv), gt = guide_top(gp, k, 30)
        if not fresh or gn is None or t < 30: continue   # 순위 페이지가 전체 기록을 쓰거나 가이드가 '따로 순위 안 냄'인 경우
        n += 1
        ok = B.norm(gn) == B.norm(rn) or gv == rv   # 공동 1위는 같은 인원이면 통과
        bad += not ok
        if not ok: print(f'⚠ {g}/{k} 순위 페이지 {rn}({rv}/{t}) · 가이드 {gn}({gv}/{gt})')
print(f'점검 {n}개 · 어긋남 {bad}개')
sys.exit(1 if bad else 0)
