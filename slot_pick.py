"""게임별 장비 순위(/val/mouse/ 등)의 첫 화면 결론: 살 사람이 바로 고를 수 있게 용도별 최대 3개(2026-12-23 판매 전략).
최근 2년 기록이 적은 게임은 전체 기록을 쓰되 그렇다고 밝힌다. 숫자·가격은 전부 자료에서 계산."""
import html, json, os, re
import recent as RC
E = html.escape
try: PF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'product_facts.json'), encoding='utf-8'))
except OSError: PF = {}

def kname(B, n):
    a = B.PRODUCT_KO.get(B.norm(n), '')
    t = a.split(',')[0].strip() if a else B.prod_ko(n)
    for x, y in (('큐씨케이', 'QcK'), ('Hayate Otsu', '하야테 오츠'), (' Soft', ' 소프트'), (' SOFT', ' 소프트'), (' XSOFT', ' 엑스소프트'), (' MID', ' 미드'), ('Raiden', '라이덴'), ('Hien', '히엔')): t = t.replace(x, y)
    return t

def data(B, ps, k):
    new, old = RC.split(B, ps)
    r, t = RC.shares(B, new, k); fresh = t >= 15
    if not fresh: r, t = RC.shares(B, ps, k)
    o, _ = RC.shares(B, old, k)
    rows = [(n, v, s, s - o.get(B.norm(n), (0, 0, 0))[2]) for n, v, s in r.values() if RC.model_like(n)]
    return fresh, t, rows

def picks(B, ps, k):
    fresh, t, rows = data(B, ps, k)
    can = [x for x in rows if x[1] >= 2 and B.norm(x[0]) not in B.DISCONTINUED and B.buy(x[0])]
    out, used = [], set()
    def add(label, x, why):
        if x and x[0] not in used: used.add(x[0]); out.append((label, x, why))
    price = lambda n: int(float(B.cp(n)['p'])) if B.cp(n) and '일본어' not in B.cp(n)['n'] else 0
    if can: add('가장 많이 쓰는 것', can[0], 'top')
    ch = [x for x in can if price(x[0]) and x[1] >= max(2, t * .01)]
    if can and not price(can[0][0]) and ch and not B.cp(B.SUCC_OF.get(B.norm(can[0][0]), '')): add('쿠팡에서 바로 살 수 있는 것', ch[0], 'now')
    if len(ch) >= 2:
        m = min(ch, key=lambda x: price(x[0]))
        add('가장 부담이 적은 것', m, 'cheap')
    if fresh:
        up = [x for x in can if x[1] >= 3 and x[3] >= 1 and x[0] not in used]
        if up: add('요즘 늘고 있는 것', max(up, key=lambda x: x[3]), 'up')
    return fresh, t, rows, out, price

def shop(B, n, sl): return re.sub(r"\(차이는 아래[^)]*\)", '', B.succ_card(n, dict(slug=sl)))

def section(B, ps, k, g, l):
    fresh, t, rows, out, price = picks(B, ps, k)
    if not out: return ''
    since = RC.since_txt(B); base = f'{since} 이후 확인된' if fresh else '지금까지 모은'
    top = out[0][1]; cards = ''
    if sum(x[1] == rows[0][1] for x in rows) > 1: out[0] = ('가장 많이 쓰는 것(공동 1위)',) + out[0][1:]
    for label, (n, v, s, d), why in out:
        if why == 'top': txt = f'{base} {"" if g == "전체" else g + " "}프로 {t:,}명 중 {v}명({s:.1f}%)이 씁니다.'
        elif why == 'now': txt = f'{v}명({s:.1f}%)이 씁니다. 1위 제품은 쿠팡에서 같은 모델을 확인하지 못해, 값이 확인된 제품 중 가장 많이 쓰는 것을 골랐습니다.'
        elif why == 'cheap':
            gap = price(top[0]) - price(n)
            txt = f'{v}명이 씁니다.' + (f' 1위 제품보다 {gap:,}원 쌉니다.' if gap > 0 and price(top[0]) else ' 많이 쓰는 편이면서 값을 확인한 제품 가운데 가장 쌉니다.')
        else: txt = f'{v}명이 씁니다. 그 전 기록보다 비율이 {d:.1f}%p 올랐습니다.'
        sl = (B.PRODUCTS.get(B.norm(n)) or {}).get('slug', '')
        more = f" <a href='{B.ROOT}gear/{sl}/' style='text-decoration:underline'>장단점 보기</a>" if sl in PF else ''
        cards += f"<div class='gc'><div class='gc-ic'>{label}</div><div class='m'>{B.glink(n)}</div><p style='margin:6px 0 8px;font-size:14px'>{E(txt)}{more}</p>{shop(B, n, sl)}</div>"
    tip = {'mouse': f"손에 안 맞으면 순위가 소용없습니다. <a href='{B.ROOT}mouse-size/'>내 마우스와 크기 비교</a>를 먼저 해 보세요.",
           'pad': f"필요한 크기는 감도에 따라 다릅니다. <a href='{B.ROOT}pad-finder/'>내 감도에 맞는 마우스패드 찾기</a>에서 폭을 먼저 확인하세요.",
           'keyboard': f"자석축이 꼭 필요한지는 게임마다 다릅니다. <a href='{B.ROOT}guide/rapid-trigger-keyboard/'>래피드 트리거 정리</a>를 보고 고르세요.",
           'monitor': f"그래픽카드가 주사율만큼 화면을 못 뽑으면 비싼 모니터가 아깝습니다. <a href='{B.ROOT}guide/240hz-vs-360hz/'>240Hz와 360Hz 차이</a>를 먼저 보세요.",
           'headset': f"대회장에서는 주최 측 헤드셋을 쓰기도 합니다. <a href='{B.ROOT}guide/fps-headset-guide/'>FPS 헤드셋 고르는 법</a>도 같이 보세요."}.get(k, '')
    old = '' if fresh else f' {g}는 최근 2년 기록이 적어 오래된 기록까지 함께 셌습니다.'
    return (f"<section class='sec' id='pick3'><div class='sec-h'><div><h2>{E("프로" if g == "전체" else g)} {l}, 뭘 사면 될까</h2><p>실제로 쓰는 프로 수와 쿠팡 조회가로 골랐습니다. 후원으로 쓰는 경우도 섞여 있습니다.{E(old)}</p></div></div>"
            f"<div class='gear'>{cards}</div><p style='margin-top:12px'>{tip}</p></section>")
