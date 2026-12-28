"""가이드·리포트 '먼저 결론' 상자(구매 카드) 점검: python3 tools/pick_check.py /tmp/pgsite
(2026-12-29 03:30, ChatGPT 권고 '추천 문장·구매 카드·순위 일치 자동 검사'.)
- 같은 제품(대소문자·띄어쓰기만 다른 표기)이 한 상자에 두 번 나오면 ⚠
- '최다' 카드의 최근 2년 인원이 같은 상자 다른 카드보다 적으면 ⚠
- '최다' 라벨이 기준(최근 2년 또는 '전체 기간')을 밝히지 않으면 ⚠
걸린 것이 있으면 종료 코드 1."""
import sys, os, re, html, glob
root = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pgsite'
bad = n = 0
for f in sorted(glob.glob(os.path.join(root, '*', '*', 'index.html'))):
    s = open(f, encoding='utf-8').read()
    i = s.find("id='pick'")
    if i < 0: continue
    seg = s[i:s.find('</section>', i)]
    tags = [html.unescape(t) for t in re.findall(r"<div class='gc-ic'>(.*?)</div>", seg)]
    names = [html.unescape(re.sub('<[^>]+>', '', t)).replace('🔥 HOT', '').replace('인기', '').strip() for t in re.findall(r"<div class='m'>(.*?)</div>", seg)]
    n += 1; page = '/' + os.path.relpath(os.path.dirname(f), root) + '/'
    keys = [re.sub(r'[\s\-_]', '', x.lower()) for x in names]
    if len(set(keys)) != len(keys):
        bad += 1; print('⚠ 같은 제품 두 번', page, names)
    rec = []
    for t in tags:
        m = re.search(r'이후 (?:프로 사용 최다 · )?([\d,]+)명', t)
        rec.append(int(m.group(1).replace(',', '')) if m else None)
    for t, r in zip(tags, rec):
        if '최다' not in t: continue
        if '이후' not in t and '전체 기간' not in t:
            bad += 1; print('⚠ 기준 없는 최다', page, t)
        if r is not None and any(o is not None and o > r for o in rec):
            bad += 1; print('⚠ 최근 2년 더 많은 카드가 있음', page, list(zip(names, rec)))
print(f'상자 {n}개 · 걸림 {bad}')
sys.exit(1 if bad else 0)
