"""제품 발표일보다 앞선 날짜의 장비 기록 찾기(2026-12-28 02시, ChatGPT 권고 '출시일 불일치 자동 감지'). 사용: python3 tools/prerel_gear.py [-v]
발표일은 손글 분석(data/product_facts.json)에 단 출처 기사 날짜로만 적는다(원문을 연 것). 지어내지 않는다.
자동으로 지우거나 고치지 않는다: 제조사들이 발표 몇 달 전부터 선수에게 시제품을 줬다고 밝힌 경우가 있어서(로지텍 G PRO Wireless 발표문,
레이저 바이퍼 V3 프로 발표문 '프로 45명+ 시제품') '검증 대상'으로만 센다. 90일 넘게 앞선 기록은 날짜나 모델명이 나중에 고쳐졌을 가능성이 크다."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts_env import B
ANNOUNCED = B.ANNOUNCED   # 표는 build.py 에 하나만 둔다(선수 페이지 안내와 같은 기준)
KEY = {B.norm(k): k for k in ANNOUNCED}
def d(s):
    try: return datetime.date.fromisoformat(B.norm_date(s) if hasattr(B, 'norm_date') else s)
    except Exception: return None
rows = []
for p in B.ALL_PS:
    g = p['gear'].get('mouse', {}).get('full')
    if not g: continue
    k = KEY.get(B.norm(g))
    if not k: continue
    pd, ad = d(p.get('date') or ''), datetime.date.fromisoformat(ANNOUNCED[k][0])
    if pd and pd < ad:
        rows.append(((ad - pd).days, k, p['game'], p['slug'], str(pd)))
rows.sort(reverse=True)
far = [r for r in rows if r[0] > 90]
print(f'발표일보다 앞선 장비 기록 {len(rows)}건(검증 대상) · 그중 90일 넘게 앞선 것 {len(far)}건')
for k in ANNOUNCED:
    n = sum(1 for r in rows if r[1] == k); f = sum(1 for r in far if r[1] == k)
    if n: print(f'  {k}: {n}건(90일 초과 {f}) — 발표일 {ANNOUNCED[k][0]}')
if '-v' in sys.argv:
    for r in rows: print('   ', r)
