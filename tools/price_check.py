"""구매 카드 값 대조(2026-12-26): 쿠팡 API 상품 값을 손글 분석(product_facts.json)에 적힌 공식·리뷰 달러 값과 견준다.
왜: 카드 상품명은 맞아 보여도 액세서리(손목 받침대)·다른 판이 붙으면 값이 공식가와 크게 어긋난다.
처음 돌렸을 때 'CORSAIR STRAFE'(110달러 키보드)에 46,680원 '손목 받침대'가 붙어 있던 것을 찾았다.
쓰는 법: python3 tools/price_check.py  → 공식가의 0.55배 미만 또는 1.8배 초과인 카드 목록. 하나씩 상품명을 읽고
          다른 물건이면 tools/coupang_cache.py 의 BAD·SKIP 에 넣고 data/coupang_api.json 의 그 키를 ok 0 으로.
          (값이 낮다고 다 틀린 것은 아니다: 할인·국내 판매가가 원래 싼 제품도 있으니 상품명으로 판단한다.)
환율은 대략 1달러 = 1,450원으로 잡는다(판정용 어림값, 화면에는 쓰지 않음)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPI = json.load(open(os.path.join(ROOT, 'data', 'coupang_api.json'), encoding='utf-8'))
PF = json.load(open(os.path.join(ROOT, 'data', 'product_facts.json'), encoding='utf-8'))
KRW = 1450

def slug(s):
    return re.sub(r'[^0-9A-Za-z]+', '-', s).strip('-').lower()

by = {}
for k, v in CAPI.items():
    if v.get('ok') and v.get('p'):
        by.setdefault(slug(k), []).append((k, v))
flag = 0
for s, f in sorted(PF.items()):
    if s.startswith('_'):
        continue
    txt = json.dumps(f.get('facts', ''), ensure_ascii=False)
    usd = [float(x.replace(',', '')) for x in re.findall(r'([\d,]+(?:\.\d+)?)\s*달러', txt)]
    usd = [u for u in usd if 15 <= u <= 3000]
    if not usd:
        continue
    for k, v in by.get(s, []):
        r = v['p'] / (max(usd) * KRW)
        if r < 0.55 or r > 1.8:
            flag += 1
            print(f"{r:.2f}배  {k}  {int(v['p']):,}원 (글의 달러 값 {usd})  ← {v.get('n', '')[:70]}")
print(json.dumps({'price_flag': flag}, ensure_ascii=False))
