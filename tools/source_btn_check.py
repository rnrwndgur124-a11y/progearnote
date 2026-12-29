"""출처 우선순위와 구매 버튼 일관성 검사(2026-12-29).
색인 선수 페이지에 본인 발표(self_gear)나 날짜 있는 최근 출처(now) 목록(#latest)이 있으면,
아래 '과거 장비 기록'(#gear, Liquipedia) 칸 중 최근 목록이 같은 부위를 적은 칸에는 구매 버튼이 없어야 한다
(다른 제품 = 옛 장비 구매 유도, 같은 제품 = 위 버튼과 중복). 첫 화면 큰 카드 마우스는 최근 목록 마우스와 같아야 한다.
사용: python3 tools/source_btn_check.py <빌드 폴더> [-v]"""
import re, glob, sys
root = sys.argv[1]
def cards(sec):
    out = {}
    for c in re.split(r"<div class='gc'>", sec)[1:]:
        lab = re.search(r"</span>([^<]+)</div>", c)
        m = re.search(r"<div class='m'>(?:<a [^>]*>)?([^<]+)", c)
        if lab and m: out[lab.group(1)] = (m.group(1).strip(), 'rel="sponsored' in c)
    return out
bad = []; pages = 0; left = 0
for f in sorted(glob.glob(root + '/*/*/index.html')):
    s = open(f, encoding='utf-8').read()
    if 'noindex' in s[:3000]: continue
    # 2026-12-29 10시: 은퇴·활동 중단·작고 선수(본인 발표 목록 없음)는 '사용 장비' 표와 첫 화면 큰 카드에 구매 버튼이 없어야 한다
    if re.search(r"<span class='tag'>(은퇴|활동 중단|작고)</span>", s) and "id='latest'" not in s:   # 최근 목록(본인 발표·now)이 있으면 위의 칸별 규칙을 따른다
        left += 1
        g = re.search(r'<section class="sec" id="gear">(.*?)</section>', s, re.S)
        if g and 'link.coupang.com' in g.group(1): bad.append((f[len(root):], '은퇴·활동 중단 선수 장비 표에 구매 버튼'))
        if re.search(r"<div class='bigm'>.*?link\.coupang\.com", s[:s.find('id="gear"')] if 'id="gear"' in s else '', re.S): bad.append((f[len(root):], '은퇴·활동 중단 선수 첫 화면 구매 카드'))
    if "id='latest'" not in s: continue
    pages += 1
    lat = cards(re.search(r"<section class='sec' id='latest'>(.*?)</section>", s, re.S).group(1))
    g = re.search(r'<section class="sec" id="gear">(.*?)</section>', s, re.S)
    for lab, (nm, b) in (cards(g.group(1)) if g else {}).items():
        if b and lab in lat: bad.append((f[len(root):], lab, nm, lat[lab][0]))
    bm = re.search(r"<div class='bigm'><div class='mut'[^>]*>.*? · ([^<]+)</div>", s)
    if bm and '마우스' in lat:
        q = re.search(r"<div class='qk'>.*?<b>(?:<a [^>]*>)?([^<]+)", s, re.S)
        if q and q.group(1).strip() != lat['마우스'][0]: bad.append((f[len(root):], '첫 화면 마우스', q.group(1), lat['마우스'][0]))
for x in bad: print('  ', *x)
print(f'source_btn_check: 최근 목록 있는 색인 선수 {pages}쪽 · 은퇴·활동 중단 색인 선수 {left}쪽 · 어긋남 {len(bad)}')
sys.exit(1 if bad else 0)
