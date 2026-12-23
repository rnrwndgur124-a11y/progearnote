"""색인 페이지마다 '홍보가 본문보다 많은지' 잰다 (구글 게시자 정책: 화면에 본문보다 광고·홍보물이 많으면 안 됨).
구매 링크 1개당 본문 글자 수(공백 제외, 구매 링크 안 글자는 뺌). 낮을수록 홍보 비중이 크다. 공식 숫자 기준은 없고 우리끼리 비교하는 값이다."""
import os, re, sys, html, collections
R = sys.argv[1]; L = []
for d, _, fs in os.walk(R):
    if 'index.html' not in fs: continue
    h = open(d + '/index.html', encoding='utf-8').read()
    if re.search('name="robots"[^>]*noindex', h): continue
    b = re.sub(r'<(script|style|header|footer|nav)\b.*?</\1>', '', h, flags=re.S)
    A = re.findall(r'<a\b[^>]*coupang\.com[^>]*>.*?</a>', b, flags=re.S)
    if not A: continue
    t = lambda s: len(re.sub(r'\s', '', html.unescape(re.sub(r'<[^>]+>', '', s))))
    c = sum(map(t, A)); own = t(b) - c
    L.append((own // len(A), len(A), own, c, d[len(R):] + '/'))
L.sort(); print('구매 링크 있는 색인', len(L), '| 링크당 본문 150자 미만', sum(x[0] < 150 for x in L), '| 300자 미만', sum(x[0] < 300 for x in L))
print(collections.Counter(x[4].split('/')[1] for x in L if x[0] < 300).most_common(12))
for x in L[:30]: print('링크당', x[0], '링크', x[1], '본문', x[2], '홍보글자', x[3], x[4])
