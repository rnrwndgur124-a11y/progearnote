"""제목·메타 설명의 숫자가 본문에도 있는지 점검: python3 tools/meta_check.py /tmp/pgsite
(2026-12-29 02:30, ChatGPT 권고 '통계 갱신에 따른 제목·본문·메타 설명 불일치 검사'. 검색에 열린 페이지만.
제목·설명에 나온 'N%'·'N명'·'N건'·'N개'·'Ng'·'Ncm' 이 화면 글(본문)에 한 번도 없으면 ⚠ — 본문 숫자가 갱신됐는데 제목만 옛 숫자로 남은 경우를 잡는다.)"""
import os, re, sys, html, glob
root = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pgsite'
NUM = re.compile(r'(\d[\d,]*(?:\.\d+)?)\s*(%|명|건|개|g|cm|Hz|배)')
def text(h):
    h = re.sub(r'(?s)<(script|style|head)[^>]*>.*?</\1>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))
# 확인해 보니 맞는 것(본문에는 합계·한글 숫자로만 나옴). 새로 넣을 때는 이유를 적는다.
ALLOW = {
    ('report/pro-mouse-weight-sensitivity', '547명'): '게임별 감도 표 인원 174+189+58+65+61 합계',
    ('pro/desk/monitor-light-bar-guide', '7개'): '제품별 공개 사양 비교 표 7줄',
    ('report/racing-wheel-guide', '3명'): '장비를 확인한 유튜버 형독·사는이유·방구석레이싱(링크 3개)',
}
KO = {'2': '두', '3': '세', '4': '네', '5': '다섯', '6': '여섯', '7': '일곱'}
bad = n = 0; out = []
for f in sorted(glob.glob(os.path.join(root, '**/index.html'), recursive=True)):
    h = open(f, encoding='utf-8').read()
    if re.search(r'<meta name="robots" content="noindex', h): continue
    t = re.search(r'<title>(.*?)</title>', h, re.S); d = re.search(r'<meta name="description" content="([^"]*)"', h)
    meta = html.unescape((t.group(1) if t else '') + ' ' + (d.group(1) if d else ''))
    body = text(h); bnums = {(a.replace(',', ''), u) for a, u in NUM.findall(body)}
    n += 1; miss = []
    for a, u in NUM.findall(meta):
        k = (a.replace(',', ''), u)
        if k in bnums: continue
        rel = os.path.relpath(os.path.dirname(f), root)
        if (rel, a + u) in ALLOW: continue
        if u == '개' and KO.get(k[0], '@') + ' ' in body: continue          # '5개 FPS' ↔ 본문 '다섯 게임'
        if u in ('건', '명') and re.search(r'(?<![\d,.])' + re.escape(a) + r'(?![\d,.])', body) and len(k[0]) >= 2: continue   # 표 칸처럼 단위 없이 같은 숫자
        if u in ('%', 'cm', 'g', '배') and any(u2 == u and abs(float(b) - float(k[0])) < 0.5 + 1e-9 and ('.' in b or '.' in k[0]) for b, u2 in bnums): continue   # 반올림 차이만
        miss.append(a + u)
    if miss:
        bad += 1; out.append(f"⚠ /{os.path.relpath(os.path.dirname(f), root)}/ 제목·설명에만 있는 숫자: {', '.join(sorted(set(miss)))}")
print('\n'.join(out[:80]))
print(f'점검 {n}쪽 · 어긋남 {bad}쪽')
sys.exit(1 if bad else 0)
