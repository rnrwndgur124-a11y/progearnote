"""FAQ 구조화 데이터(FAQPage)의 질문·답이 화면 글에도 그대로 있는지 점검: python3 tools/faq_check.py /tmp/pgsite
(2026-12-29 02:30, ChatGPT 권고 'FAQ·구조화 데이터와 실제 본문 일치 검사'. 구글 규칙상 FAQ 마크업은 화면에 보이는 글과 같아야 한다.
검색에 열린 페이지만. 공백·따옴표 차이는 무시.)"""
import os, re, sys, json, html, glob
root = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pgsite'
def flat(s): return re.sub(r'[\s"\'“”‘’]+', '', html.unescape(s))
def text(h):
    h = re.sub(r'(?s)<(script|style|head)[^>]*>.*?</\1>', ' ', h)
    return flat(re.sub(r'<[^>]+>', ' ', h))
bad = n = q = 0; out = []
for f in sorted(glob.glob(os.path.join(root, '**/index.html'), recursive=True)):
    h = open(f, encoding='utf-8').read()
    if re.search(r'<meta name="robots" content="noindex', h): continue
    lds = re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', h)
    faqs = []
    for s in lds:
        try: d = json.loads(s)
        except Exception: continue
        for x in (d if isinstance(d, list) else d.get('@graph', [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict) and x.get('@type') == 'FAQPage': faqs += x.get('mainEntity', [])
    if not faqs: continue
    n += 1; body = text(h); miss = []
    for e in faqs:
        q += 1
        qq, aa = e.get('name', ''), (e.get('acceptedAnswer') or {}).get('text', '')
        aa = re.sub(r'<[^>]+>', '', aa)
        if flat(qq) not in body: miss.append('질문:' + qq[:30])
        elif flat(aa) not in body: miss.append('답:' + qq[:30])
    if miss: bad += 1; out.append(f"⚠ /{os.path.relpath(os.path.dirname(f), root)}/ " + ' · '.join(miss[:3]))
print('\n'.join(out[:60]))
print(f'FAQ 있는 색인 {n}쪽 · 질문 {q}개 · 어긋난 쪽 {bad}')
sys.exit(1 if bad else 0)
