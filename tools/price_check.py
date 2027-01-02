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
import sys; sys.path.insert(0, ROOT)
from build import DISCONTINUED, norm   # 2026-12-29 12시: 단종·확인 보류로 이미 버튼이 없는 카드는 경고에서 뺀다(QC20·XL2411K·SP-004·GMMK PRO)
# 2026-12-29 12시 1회 전수 판정: 상품명은 같은 제품이고, 경고는 글의 달러 값이 다른 것(형제 모델·별매 부품·크기별 값·다른 나라 통화)이거나
# 국내 판매가가 원래 낮은 경우. 판정 때 쿠팡 값의 ±25% 밖으로 바뀌면 다시 경고한다(판매 글이 바뀌었을 수 있음).
JUDGED = {
    'HyperX Cloud III Wireless': (127900, '상품명 일치, 국내 할인가'),
    'Logitech G PRO 2 LIGHTSPEED': (102150, '상품명 일치(12/29 11시 복구 때 확인)'),
    'Logitech G304': (28070, '상품명 일치, 국내 판매가가 원래 낮음'),
    'Logitech G502 HERO': (42000, '상품명 일치, 79달러는 출시가'),
    'Logitech G440': (19420, '상품명 일치(2027-01-02), 국내 판매가가 원래 낮음'),
    'Logitech G840': (37980, '상품명 일치'),
    'Razer BlackShark V2 X': (74290, '99.99달러는 형제 모델 블랙샤크 V2 값'),
    'Razer DeathAdder Essential': (23390, '상품명 일치'),
    'Razer Hammerhead Pro V2': (36870, '상품명 일치, 2020년 출시 제품'),
    'Sennheiser HD 560S': (125040, '상품명 일치'),
    'Sennheiser IE 100 PRO': (188000, '50달러는 별매 블루투스 모듈 값'),
    'Sony INZONE H9': (199000, '상품명 일치, 국내 할인가'),
    'SteelSeries QcK': (20160, '글의 달러 값은 크기·판별(Heavy·XL·RGB) 값, 카드는 Large'),
}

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
        if norm(k) in DISCONTINUED:
            continue
        j = JUDGED.get(k)
        if j and 0.75 <= v['p'] / j[0] <= 1.25:
            continue
        r = v['p'] / (max(usd) * KRW)
        if r < 0.55 or r > 1.8:
            flag += 1
            print(f"{r:.2f}배  {k}  {int(v['p']):,}원 (글의 달러 값 {usd})  ← {v.get('n', '')[:70]}")
print(json.dumps({'price_flag': flag}, ensure_ascii=False))
