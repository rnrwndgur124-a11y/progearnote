"""쿠팡 검색 결과(progear_img.json)에서 브랜드·모델이 맞는 사진만 data/coupang_img.json 에 합친다."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from seo_ko import BRAND_KO
import build
EXTRA_ALIAS = {'zowie': ['zowie', '조위', '벤큐', 'benq'], 'benq': ['benq', '벤큐', 'zowie', '조위'], 'hyperx': ['hyperx', '하이퍼엑스', '하이퍼x'], 'asus': ['asus', '에이수스', 'rog', '아수스'],
               'lg': ['lg', '엘지'], 'samsung': ['samsung', '삼성'], 'aoc': ['aoc', '알파스캔'], 'artisan': ['artisan', '아티산', '아티잔'], 'x-raypad': ['x-raypad', 'xraypad', '엑스레이패드'],
               'lethal gaming gear': ['lethal', 'lgg'], 'endgame gear': ['endgame', '엔드게임'], 'wlmouse': ['wlmouse', 'wl마우스'], 'beyerdynamic': ['beyerdynamic', '베이어다이나믹'], 'audio-technica': ['audio-technica', '오디오테크니카', '철삼각']}
GENERIC = {'pro', 'wireless', 'gaming', 'mini', 'the', 'and', 'edition', 'rgb', 'white', 'black'}
def toks(s): return [t for t in re.split(r'[^a-z0-9]+', s.lower()) if t]
def main(src):
    R = json.load(open(src, encoding='utf-8'))
    ps = build.load(); build.build_products(ps)
    names = {k: v['name'] for k, v in build.PRODUCTS.items()}
    out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'coupang_img.json')
    try: out = json.load(open(out_path, encoding='utf-8'))
    except Exception: out = {}
    ok = bad = 0
    for k, v in R.items():
        if k.startswith('__') or not v or k not in names: continue
        title, img = v[0], v[1]
        nm = names[k]; tl = title.lower()
        b = next((x for x in sorted(BRAND_KO, key=len, reverse=True) if nm.lower().startswith(x)), None)
        al = EXTRA_ALIAS.get(b, [b, BRAND_KO.get(b, '')]) if b else []
        if b and not any(a and a.lower() in tl for a in al):
            bad += 1; print('BRAND X', nm, '|', title[:60]); continue
        model = [t for t in toks(nm[len(b):] if b else nm) if t not in GENERIC and len(t) > 1]
        if not img.startswith('https://thumbnail') : bad += 1; continue
        out[k] = img.replace('/657x657q90trim/', '/492x492ex/'); ok += 1
    json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('ok', ok, 'rejected', bad, 'total', len(out))
if __name__ == '__main__':
    main(sys.argv[1])
