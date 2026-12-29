"""어디꺼(eodikkeo) 사이트용: 쿠팡 공식 상품 검색 API로 후보 상품 5개씩 받아 data/eodi/api.json 에 저장한다.
어느 상품이 맞는지는 어디꺼 저장소에서 사람이 대조한다. 5초 간격, 오류가 나면 바로 멈춘다. coupang-cache 와 같은 줄(concurrency)에서 돈다."""
import json, os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coupang_api as C
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'eodi'); P = os.path.join(R, 'api.json')
K = json.load(open(os.path.join(R, 'keys.json'), encoding='utf-8'))
try: O = json.load(open(P, encoding='utf-8'))
except Exception: O = {}
T = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime('%Y-%m-%d'); n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
ORD = {k: i for i, (k, q) in enumerate(K)}
todo = sorted([k for k in K if O.get(k[0], {}).get('d', '') < T], key=lambda k: (O.get(k[0], {}).get('d', ''), ORD[k[0]]))[:n]
for k, q in todo:
    try: j = C.call('GET', '/products/search', {'keyword': q, 'limit': 5})
    except Exception as e: print('멈춤', str(e)[:120]); break
    if str(j.get('rCode')) != '0': print('멈춤 rCode', j.get('rCode'), str(j.get('rMessage'))[:150]); break
    L = (j.get('data') or {}).get('productData') or []
    O[k] = {'d': T, 'q': q, 'l': [{'n': x.get('productName'), 'p': x.get('productPrice'), 'i': x.get('productImage'), 'u': x.get('productUrl'), 'r': bool(x.get('isRocket'))} for x in L]}
    print(k, len(L)); time.sleep(5)
json.dump(O, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('전체', len(O))
