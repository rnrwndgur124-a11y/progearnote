# 손글(player_facts·product_facts)에 손으로 적은 'DPI × 감도 = eDPI' 숫자가 서로 맞는지 검사한다.
# 2026-12-29 ChatGPT 08:30 답 2번: 출처(프로세팅스 shu)의 eDPI가 DPI×감도와 안 맞던 사례 → 우리 글에 같은 실수가 들어가지 않게.
# 사이트 표의 eDPI는 build.py 가 DPI×감도로 계산하므로, 사람이 쓴 문장만 본다. 출처의 틀린 값을 '맞지 않는다'고 소개한 문장은 제외(‘맞지 않’·‘안 맞’ 포함).
import json, os, re, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
num = lambda s: float(s.replace(',', ''))
PATS = [
    re.compile(r'(\d[\d,]*)\s*DPI\s*[×x]\s*(\d+(?:\.\d+)?)[^.。]*?eDPI\s*<?b?>?\s*(\d[\d,]*(?:\.\d+)?)'),
    re.compile(r'DPI\s*(\d[\d,]*)\s*[·×x]\s*(\d+(?:\.\d+)?)[^.。]*?eDPI\s*<?b?>?\s*(\d[\d,]*(?:\.\d+)?)'),
]
def texts(o, path=''):
    if isinstance(o, str): yield path, o
    elif isinstance(o, list):
        for i, x in enumerate(o): yield from texts(x, f'{path}[{i}]')
    elif isinstance(o, dict):
        for k, x in o.items(): yield from texts(x, f'{path}.{k}')
bad = n = 0
for fn in ('player_facts.json', 'product_facts.json'):
    js = json.load(open(os.path.join(D, fn)))
    for key, v in js.items():
        if key.startswith('_'): continue
        for p, t in texts(v):
            t2 = re.sub(r'<[^>]+>', '', t)
            for s in re.split(r'(?<=[다요]\.)\s', t2):
                if '맞지 않' in s or '안 맞' in s: continue
                for P in PATS:
                    for m in P.finditer(s):
                        d, se, e = num(m.group(1)), num(m.group(2)), num(m.group(3))
                        n += 1
                        if abs(d * se - e) > max(1, e * 0.01):
                            bad += 1; print('어긋남', fn, key, p, f'{d:g}×{se:g}={d*se:g} vs eDPI {e:g}', '|', s[:120])
        st = (v.get('now') or {}).get('set') if isinstance(v, dict) else None
        if st and st.get('dpi') and st.get('sens'):
            try: num(st['dpi']) * num(st['sens'])
            except ValueError: bad += 1; print('now.set 숫자 아님', key, st)
print(f'eDPI 문장 {n}개 · 어긋남 {bad}개')
sys.exit(1 if bad else 0)
