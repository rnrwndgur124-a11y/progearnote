"""손글 분석(data/product_facts.json) record 점검(2026-12-24 다시 씀). 사용: python3 tools/facts_check.py
1) [[...]] 표시마다 이름이 우리 기록에 실제로 있는지(없으면 0으로 찍혀 틀린 문장이 됨) 2) 표시 없이 손으로 적은 큰 숫자(분모처럼 보이는 'N명 중')가 남았는지.
숫자는 facts_stats.py 가 빌드 때 사이트 기준(build.gear_counts · recent.split · 10명 미만 게임 제외)으로 채운다."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts_env import B, BY_SLUG
import facts_stats as F
d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'product_facts.json'), encoding='utf-8'))
bad = 0
allnames = {}
for p in B.ALL_PS:
    for k, g in p['gear'].items():
        if g.get('full'): allnames.setdefault(k, set()).add(B.norm(g['full']))
for s, v in d.items():
    if not isinstance(v, dict): continue
    x = BY_SLUG.get(s)
    if not x:
        print('제품 페이지 없음:', s); bad += 1; continue
    for r in v.get('record', []):
        for tok in re.findall(r'\[\[([^\]]+)\]\]', r):
            a = tok.split(':'); op = a[0]
            if op in ('since', 'today', 'N'): continue
            rest = a[2:] if op in ('GN', 'GC', 'GR', 'GP', 'AGN', 'AGC', 'AGR', 'AGP', 'Y', 'YN', 'YC') else a[1:]
            if not rest: continue
            nm = ':'.join(rest); S = allnames.get(x['slot'], set())
            if nm.startswith('~'):
                ok = any(re.search(nm[1:], k) for k in S)
            else:
                ok = all(B.norm(n) in S for n in nm.split('|'))
            if not ok:
                print(f'{s}: 기록에 없는 이름 [[{tok}]]'); bad += 1
            try: F.value(B, x, tok)
            except Exception as e: print(f'{s}: 계산 오류 [[{tok}]] {e!r}'); bad += 1
        t = re.sub(r'\[\[[^\]]+\]\]', '#', re.sub('<[^>]+>', '', r))
        for m in re.finditer(r'(\d[\d,]{2,})(명|건) (중|가운데)', t):
            if '확인)' in t[m.end():m.end() + 30]: continue   # 조합 집계처럼 표시로 못 쓰는 숫자는 확인 날짜를 붙여 둔다
            print(f'{s}: 손으로 적은 분모 {m.group(0)} — 표시로 바꿀 것'); bad += 1
print('문제', bad)
sys.exit(1 if bad else 0)
