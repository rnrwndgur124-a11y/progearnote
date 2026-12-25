"""판매(2026-12-25): 12월 주문 8건 중 4건이 마우스패드였는데 수수료는 마우스·이어폰이 컸다.
그 제품을 실제로 쓰는 프로들이 같이 쓰는 장비를 최근 2년 기록으로 세어, 쿠팡에서 같은 상품(또는 확인된 후속)이 있는 것만 부위별 1개 보여 준다.
숫자는 전부 자료에서 계산. 5명 미만이면 만들지 않는다. 애드센스: 제품 페이지에 이미 있던 '같이 쓰는 장비' 표 안에 넣어 새 틀 문장을 늘리지 않는다."""
import html
import recent as RC
E = html.escape
PARTNER = {'pad': ('mouse', 'headset'), 'mouse': ('pad', 'headset'), 'keyboard': ('pad', 'mouse'), 'headset': ('mouse', 'pad'), 'monitor': ('mouse', 'pad')}

def _pick(B, users, sl, skip=()):
    """부위 sl에서 살 수 있는 것 중 가장 많이 쓰는 제품 → (이름, 카드 제품, 순위, 인원, 전체)"""
    c = B.gear_counts(users, sl); t = sum(c.values())
    for rocket in ((True,) if sl == 'headset' else (True, False)):   # 헤드셋은 로켓배송만(개인 판매 값이 부풀려진 경우가 있어). 로켓배송으로 바로 받을 수 있는 것 먼저. 순위는 실제 순위를 그대로 적는다(값이 부풀려진 개인 판매 상품을 1순위로 내세우지 않기 위해)
        for n, v in c.most_common(8):
            if v < 3: break
            if B.norm(n) in B.DISCONTINUED or n in skip: continue
            s = n if B.cp(n) else B.SUCC_OF.get(B.norm(n))
            if not s or not B.cp(s) or B.norm(s) in B.DISCONTINUED or (rocket and not B.cp(s).get('r')): continue
            rk = 1 + sum(w > v for w in c.values())
            return n, s, ('공동 ' if list(c.values()).count(v) > 1 else '') + str(rk), v, t
    return None

def cards(B, users, k):
    new = [p for p in users if p['date'] >= B._months_ago(24)]
    if len(new) < 5: return ''
    out = ''
    for sl in PARTNER[k]:
        r = _pick(B, new, sl)
        if not r: continue
        n, s, rk, v, t = r
        nm = B.glink(n) if B.gear_url(n) else E(B.prod_ko(n))
        note = '' if s == n else f"<p class='mut' style='font-size:13px;margin:6px 0'>같은 판은 쿠팡에서 확인하지 못해 후속 {E(B.prod_ko(s))}로 연결합니다.</p>"
        out += f"<div class='gc'><div class='gc-ic'>{B.SLOT_KO[sl]} {rk}위 · {t}명 중 {v}명</div><div class='m'>{nm}</div>{note}{B.buy_card(s)}</div>"
    return f"<div class='gear' style='margin-bottom:16px'>{out}</div>" if out else ''

def pad_section(B, ps, g=''):
    """마우스패드 순위 페이지용: 많이 쓰는 패드마다 같이 쓰는 마우스 표 + 카드 2개"""
    new = [p for p in ps if p['date'] >= B._months_ago(24) and 'pad' in p['gear']]
    if len(new) < 30: return ''
    rows = ''
    for n, v in B.gear_counts(new, 'pad').most_common(14):
        if not RC.model_like(n): continue
        c = B.gear_counts([p for p in new if B.norm(p['gear']['pad']['full']) == B.norm(n)], 'mouse'); t = sum(c.values())
        if t < 8 or not c: continue
        m, w = c.most_common(1)[0]
        if w < 3 or list(c.values()).count(w) > 1: continue
        rows += f"<tr><td>{B.glink(n) if B.gear_url(n) else E(B.prod_ko(n))}</td><td>{B.glink(m) if B.gear_url(m) else E(B.prod_ko(m))}</td><td>{t}명 중 {w}명</td></tr>"
        if rows.count('<tr>') == 5: break
    cs = cards(B, new, 'pad')
    if not cs: return ''
    tb = f"<div class='tw'><table class='tbl'><thead><tr><th>마우스패드</th><th>가장 많이 같이 쓰는 마우스</th><th>인원</th></tr></thead><tbody>{rows}</tbody></table></div>" if rows else ''
    return (f"<section class='sec' id='padpair'><div class='sec-h'><div><h2>이 패드 위에 올리는 마우스는</h2><p>{RC.since_txt(B)} 이후 마우스패드가 확인된 {E(g) + ' ' if g else ''}프로 {len(new):,}명의 마우스와 헤드셋을 같이 셌습니다.</p></div></div>{cs}{tb}</section>")
