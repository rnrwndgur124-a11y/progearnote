# 애드센스 점검(매 실행): python3 tools/audit.py /tmp/pgsite
# ① 색인·noindex 수 ② 본문(메뉴·푸터 제외) 800자 미만 색인 페이지 ③ 제목 중복 ④ 깨진 내부 링크 ⑤ 쿠팡 링크 페이지 ⑥ 필수 페이지·ads.txt
# ⑦ raw: 화면 글에 코드 찌꺼기(소수 10자리 이상 — 감도 원값 0.865909·R6 회전값 0.00572958 같은 진짜 숫자는 제외·None·nan·[[표시]]·{변수}) — 2026-12-24 product_story 변수 겹침으로 147쪽에 '1.0766744281605258'이 찍힌 사고 뒤 추가. 0이 아니면 배포하지 않는다.
import os, re, sys, html, collections, json
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pgsite'

def body_chars(h):
    b = h[h.find('<body'):]
    for t in ('header', 'footer', 'script', 'style'):
        b = re.sub(rf'<{t}\b.*?</{t}>', '', b, flags=re.S)
    b = re.sub(r'<div class="subnav">.*?</nav></div></div>', '', b, flags=re.S)
    b = re.sub(r'<div class="disc">.*?</div></div>', '', b, flags=re.S)
    b = re.sub(r'<section class="sec"><div class="sec-h"><div><h2>더 둘러보기</h2>.*?</section>', '', b, flags=re.S)
    return len(re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', '', b))))

idx, noidx, thin, cp, bl, titles, files = 0, 0, [], 0, 0, collections.defaultdict(list), set()
links = collections.defaultdict(set)
raw = []
recerr = [0, 0]   # ⑨ 2026-12-25 21시: 기록 오류 가능 표시(주사율+부위)(전체 쪽, 색인 쪽)
slerr = [0, 0]   # ⑩ 2026-12-25 22시: 다른 부위 제품이 적힌 칸 표시(전체 쪽, 색인 쪽)
mism = []   # ⑧ 2026-12-25(ChatGPT 권고): 선수 페이지 제목의 DPI·감도·마우스 = 맨 위 카드 값. 다르면 제목과 본문이 어긋난 것.
def _card(h):
    m = re.search(r"<div class='qk'>(.*?)</div></div>", h, re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))) if m else ''
RAW = re.compile(r'\d\.\d{10,}|\bNone\b|\bnan\b|\[\[[^\]]{1,30}\]\]|\{[a-z_]{1,20}\}|<!--|&lt;!--|\{\{')   # 2026-12-24: 위키 주석·틀 찌꺼기도
def vis(h):
    b = re.sub(r'<(script|style)\b.*?</\1>', '', h[h.find('<body'):], flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', b))
for r, _, fs in os.walk(D):
    for f in fs:
        if f.endswith('.html'):
            p = os.path.join(r, f); rel = '/' + os.path.relpath(p, D).replace('\\', '/')
            files.add(rel)
for rel in sorted(files):
    h = open(D + rel, encoding='utf-8').read()
    hc = 'coupang.com' in h
    for u in re.findall(r'''href=["'](/[^"'#?]*)''', h): links[u].add(rel)
    m = RAW.search(vis(h))
    if m: raw.append((rel, m.group(0)))
    _re = "class='recerr'" in h
    recerr[0] += _re
    _se = '부위가 잘못 적혔을' in h or "'G PRO X'만으로" in h; slerr[0] += _se
    if re.search(r'name="robots"[^>]*noindex', h): noidx += 1; continue
    _t = re.search(r'<title>(.*?)</title>', h, re.S); _t = html.unescape(_t.group(1)) if _t else ''
    _tm = re.search(r'DPI (\d+) · ([\d.]+)(?:, (.+?))?(?: \(| \||$)', _t)
    if _tm and "<div class='qk'>" in h:
        _c = _card(h); _cs = re.search(r'DPI (\d+) · 감도 ([\d.]+)', _c)
        _bad = []
        if not _cs or _cs.group(1) != _tm.group(1) or float(_cs.group(2)) != float(_tm.group(2)): _bad.append('감도')
        if _tm.group(3):
            _mw = [w for w in re.findall(r'[A-Za-z0-9][A-Za-z0-9+\-]*', _tm.group(3)) if len(w) > 1]
            if _mw and not any(w.lower() in _c.lower() for w in _mw[-2:]): _bad.append('마우스')
        if _bad: mism.append((rel, '·'.join(_bad)))
    recerr[1] += _re; slerr[1] += _se
    idx += 1; cp += hc; bl += bool(re.search(r'''href=["']https?://link\.coupang\.com''', h))   # bl = 실제 구매 버튼(쿠팡 제휴 링크)이 있는 페이지. cp 는 글자 'coupang.com'만 있어도 셈
    t = re.search(r'<title>(.*?)</title>', h, re.S); titles[t.group(1).strip() if t else ''].append(rel)
    n = body_chars(h)
    if n < 800: thin.append((n, rel))
def ok(u):
    if u.startswith('//'): return True
    u2 = u.rstrip('/')
    return (u in files or (u.endswith('/') and u + 'index.html' in files) or u2 + '/index.html' in files
            or os.path.exists(D + u) or u == '/')
broken = {u: sorted(v)[:2] for u, v in links.items() if '${' not in u and not ok(u)}
dup = {t: v for t, v in titles.items() if len(v) > 1}
req = {k: os.path.exists(f'{D}/{k}/index.html') for k in ('about', 'editorial', 'privacy', 'terms', 'contact')}
req['ads.txt'] = os.path.exists(f'{D}/ads.txt')
res = dict(indexed=idx, noindex=noidx, thin800=len(thin), dup_titles=len(dup), broken=len(broken), raw=len(raw), title_card_mismatch=len(mism), record_flag=recerr, slot_err_flag=slerr, coupang_pages_indexed=cp, buy_link_pages_indexed=bl, required=req)
print(json.dumps(res, ensure_ascii=False))
for n, r in sorted(thin): print('  thin', n, r)
for t, v in list(dup.items())[:10]: print('  dup', t, v[:3])
for u, v in list(broken.items())[:15]: print('  broken', u, v)
for r, m in raw[:15]: print('  raw', r, m)
for r, m in mism[:15]: print('  mismatch', r, m)

# ⑨ 디자인 고정 규칙(회장님 지시 2026-12-26: 검정+빨강 테마, 구매 버튼 전부 빨강). '테마 문제'가 0이 아니면 배포하지 않는다.
import subprocess
sys.stdout.flush(); subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'theme_check.py')])
