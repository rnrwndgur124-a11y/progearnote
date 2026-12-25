"""구매 카드 상품 = 그 줄의 제품인지 검사(2026-12-25 ChatGPT 권고).
build.py 를 그대로 돌리면서 cp() 로 카드를 찾은 모든 제품 이름을 모으고, 붙은 쿠팡 상품명이
tools/coupang_cache.match() 를 그 이름으로도 통과하는지 본다. (캐시는 원래 키로만 확인했는데,
build.norm() 이 표기를 하나로 합치기 때문에 다른 표기 — 세대·무선/유선이 다른 이름 — 가 같은 카드를 받을 수 있다.)
쓰는 법: python3 tools/card_check.py /tmp/pgsite_cc   → 걸린 목록과 개수. 0이 아니면 build.py 의 CARD_NO 또는 별칭을 고친다."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pgsite_cc'
sys.argv = ['build.py', out]
import build as B
import coupang_cache as CC
KEYS = {}
for k, v in json.load(open(os.path.join(ROOT, 'data', 'coupang_api.json'), encoding='utf-8')).items():
    KEYS.setdefault(B.norm(k), []).append(k)
USED = {}
_cp = B.cp
def cp(full):
    c = _cp(full)
    if c and full: USED.setdefault(full, c)
    return c
B.cp = cp
B.main()
bad = []
for full, c in sorted(USED.items()):
    if c.get('via'):   # 사람이 확인한 별칭(ALIAS)로 붙은 카드는 원래 키 기준
        continue
    n = c.get('n', '')
    if B.norm(full) in B.DISCONTINUED:   # 단종품은 카드를 달지 않으므로 검사에서 뺀다
        continue
    # 그 이름으로, 또는 같은 표기(norm)의 캐시 키로 지금 규칙(세대·변형 단어·부품·브랜드)을 다시 통과해야 한다
    if CC.match(full, n) or any(CC.match(k, n) and CC.fair(k, c.get('p')) for k in KEYS.get(B.norm(full), [])):
        continue
    bad.append((full, KEYS.get(B.norm(full), []), n))
for full, ks, n in bad:
    print('불일치', repr(full), '← 키', ks, '→', n[:70])
print(json.dumps({'cards_names': len(USED), 'card_name_mismatch': len(bad)}, ensure_ascii=False))
