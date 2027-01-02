"""제품 페이지 고유 분석(2026-12-23): 우리 선수 기록만으로 계산한 연도별 비중 · 자리를 이어받은 제품 · 유독 많이 쓰는 게임 · 남다른 조합.
- 연도별 비중 = 그해에 장비가 확인된 프로 가운데 이 제품을 쓴 사람 비율(선수마다 마지막 기록 1건만 있어 '그해에 확인된 사람' 기준).
- 표본이 작으면 결론을 내지 않는다. 이유(왜 바뀌었나)는 추측하지 않는다."""
import collections, html
E = html.escape
_C = {}
def J(w, a, b):   # 한글 받침에 맞는 조사
    c = ord(w[-1]) - 0xAC00
    return w + (a if 0 <= c < 11172 and c % 28 else b)

def _tot(B, ps, k):
    if k in _C: return _C[k]
    T = collections.Counter(); N = collections.defaultdict(collections.Counter); G = collections.Counter(); NG = collections.defaultdict(collections.Counter); nm = {}
    for p in ps:
        f = p['gear'].get(k, {}).get('full')
        if not f: continue
        y = p['date'][:4]; n = B.norm(f); nm.setdefault(n, f); G[p['game']] += 1; NG[p['game']][n] += 1
        if y.isdigit(): T[y] += 1; N[y][n] += 1
    _C[k] = (T, N, G, NG, nm); return _C[k]

def story(B, x, ps, l):
    k, me, users = x['slot'], B.norm(x['name']), x['users']
    T, N, G, NG, nm = _tot(B, ps, k)
    Y = int(B.TODAY[:4]); ys = [str(y) for y in range(Y - 5, Y + 1) if T[str(y)] >= 60]
    if len(ys) < 3: return '', ''
    sh = {y: N[y][me] / T[y] * 100 for y in ys}; c = {y: N[y][me] for y in ys}
    if sum(c.values()) < 5: return '', ''
    pk = max(ys, key=lambda y: sh[y]); last = ys[-1]; prev = ys[-2]
    recent = c[last] + c[prev]; rs = recent / (T[last] + T[prev]) * 100
    name = E(B.prod_ko(x['name'])); out = []
    yr2 = f"{prev}~{last}년"   # 2026-12-24: '최근 2년'은 손글 분석의 24개월(예: 2024년 12월 이후)과 셈이 달라 같은 페이지에서 숫자가 어긋났다 → 연도를 그대로 적는다 (12-24 10시: 63행 r2 변수와 이름이 겹쳐 147쪽에 소수가 찍히던 것 → yr2)
    first = next(y for y in ys if c[y])
    if recent < 5: tag = 'few'; head = f"{yr2}에 확인된 사용자가 {recent}명뿐이라 지금 추세는 말하기 어렵습니다" if recent else f"{yr2}에 확인된 사용자가 없어 지금 추세는 말하기 어렵습니다"
    elif first >= str(Y - 2) and rs >= sh[first]: tag = 'new'; head = f"{first}년부터 우리 기록에 나타났고, 비중이 늘고 있습니다"
    elif sh[pk] >= 1.5 and rs <= sh[pk] * .5: tag = 'down'; head = f"{pk}년에 {sh[pk]:.0f}%까지 갔다가 지금은 절반 아래로 줄었습니다" if pk != ys[0] else f"{pk}년 {sh[pk]:.0f}%에서 지금은 절반 아래로 줄었습니다"   # 2027-01-02 22시: 표 첫해가 가장 높으면 '까지 갔다가'(올랐다가)가 틀린 말(G640은 그 전부터 줄던 제품) — 연도 창이 2022년부터로 바뀌며 15쪽
    elif pk in (last, prev) and rs > 1.3 * (sum(c[y] for y in ys[:-2]) / max(1, sum(T[y] for y in ys[:-2])) * 100): tag = 'up'; head = f"{yr2} 비중이 그 전보다 높습니다"
    else: tag = 'flat'; head = "비중이 크게 튀지 않고 꾸준히 쓰입니다"
    # 2026-12-30 16시: 두 해를 묶은 비중은 높아도 올해만 크게 떨어진 제품(예: 지슈라2 2025 20.0% → 2026 11.1%)에 '늘어나는 중'이라 쓰던 것 → 올해 숫자를 같이 적는다.
    dip = tag in ('up', 'new') and c[prev] >= 5 and sh[last] < sh[prev] * .75
    if dip and tag == 'new': head = f"{first}년부터 우리 기록에 나타났고, {prev}년 {sh[prev]:.1f}%까지 늘었다가 {last}년에는 {sh[last]:.1f}%입니다"
    elif dip: head += f". 다만 {prev}년 {sh[prev]:.1f}%에서 {last}년 {sh[last]:.1f}%로 낮아졌습니다"
    mx = max(sh.values()) or 1
    # 2026-12-23 12시: 제품이 기록에 나타나기 전 해(0.0%, 0/N명) 줄은 정보가 없어 표에서 뺀다(240쪽에 같은 줄이 반복되던 것). 남는 해가 2개 미만이면 그대로 둔다.
    show = [y for y in ys if y >= first] if len([y for y in ys if y >= first]) >= 2 else ys
    bars = ''.join(f"<div style='display:grid;grid-template-columns:46px 1fr 118px;gap:10px;align-items:center;margin:7px 0'><span class='mut'>{y}</span><span style='background:var(--ln);border-radius:6px;height:14px;overflow:hidden'><i style='display:block;height:14px;border-radius:6px;background:var(--tx);width:{max(sh[y] / mx * 100, 1 if c[y] else 0):.0f}%'></i></span><span style='font-size:14px'><b>{sh[y]:.1f}%</b> <span class='mut'>({c[y]}/{T[y]}명)</span></span></div>" for y in show)
    out.append(f"<p>{l} 기록이 있는 프로를 확인된 해별로 나눠, 그해 사람들 가운데 {name}{B.jn(name, '을', '제품')} 쓴 비율을 구했습니다. <b>{E(head)}.</b></p>{bars}")
    # 자리를 이어받은 제품
    older = [y for y in ys if y <= pk][-1:]
    gain = []
    for n in set(N[last]) | set(N[prev]):
        if n == me or not B.RECENT.model_like(nm[n]): continue
        a = (N[last][n] + N[prev][n]) / (T[last] + T[prev]) * 100; b = N[older[0]][n] / T[older[0]] * 100
        if N[last][n] + N[prev][n] >= 10: gain.append((a - b, a, b, n))
    gain.sort(reverse=True)
    if tag == 'down' and gain and gain[0][0] > 1:
        out.append(f"<p>같은 기간에 비중이 가장 많이 늘어난 {J(l, '은', '는')} " + ', '.join(f"{B.glink(nm[n])}({b:.1f}% → {a:.1f}%)" for d, a, b, n in gain[:3] if d > 1) + f"입니다. {name}{B.jn(name, '을', '제품')} 새로 사려는 분은 이 제품들과 값을 비교해 보세요. 다만 같은 사람이 옮겨 갔다는 뜻은 아니고, 해마다 확인된 사람이 다릅니다.</p>")
    elif tag in ('new', 'up'):
        los = sorted((((N[last][n] + N[prev][n]) / (T[last] + T[prev]) * 100 - N[ys[0]][n] / T[ys[0]] * 100), n) for n in N[ys[0]] if n != me and N[ys[0]][n] >= 20)[:2]
        if los and los[0][0] < -2: out.append(f"<p>반대로 {ys[0]}년과 비교해 비중이 가장 줄어든 {J(l, '은', '는')} " + ', '.join(f"{B.glink(nm[n])}({d:+.1f}%p)" for d, n in los if d < -2) + "입니다.</p>")
    # 유독 많이 쓰는 게임
    allr = len(users) / max(1, sum(G.values())); L = []
    for g, n in G.items():
        v = NG[g][me]
        if n >= 60 and v >= 5: L.append((v / n / allr, v, n, g))
    L.sort(reverse=True)
    if len(L) >= 2 and L[0][0] >= 1.4:
        r, v, n, g = L[0]; r2, v2, n2, g2 = L[-1]
        out.append(f"<p>게임마다 인기가 다릅니다. {E(B.GAMES[g])} 프로는 {n:,}명 중 {v}명({v / n * 100:.1f}%)이 써서 전체 평균({allr * 100:.1f}%)의 {r:.1f}배이고, {E(B.GAMES[g2])}는 {n2:,}명 중 {v2}명({v2 / n2 * 100:.1f}%)입니다.</p>")
    # 남다른 조합: 이 제품 사용자가 전체보다 유독 같이 쓰는 장비
    best = None
    for k2, l2 in B.SLOTS:
        if k2 == k: continue
        T2, N2, G2, NG2, nm2 = _tot(B, ps, k2); tot = sum(G2.values())
        us = [p for p in users if p['gear'].get(k2, {}).get('full') and T2[p['date'][:4]] >= 60]; m = len(us)
        cu = collections.Counter(B.norm(p['gear'][k2]['full']) for p in us); yu = collections.Counter(p['date'][:4] for p in us)
        if m < 20: continue
        for n, v in cu.items():
            base = sum(w * N2[y][n] / T2[y] for y, w in yu.items()) / m   # 사용자와 같은 해 구성으로 맞춘 전체 평균(같은 시기에 유행한 것끼리 묶이는 착시 방지)
            if v >= 8 and v / m >= .08 and base > 0 and (best is None or v / m / base > best[0]): best = (v / m / base, v, m, base, k2, nm2[n])
    if best and best[0] >= 1.5:
        r, v, m, base, k2, n = best; same = nm[me].split()[0].lower() == n.split()[0].lower()
        out.append(f"<p>같이 쓰는 {B.SLOT_KO[k2]} 가운데 눈에 띄는 것은 {B.glink(n)}입니다. 이 제품 사용자 {m}명 중 {v}명({v / m * 100:.0f}%)이 함께 써서, 같은 해에 확인된 프로 평균({base * 100:.0f}%)보다 {r:.1f}배 많습니다.{' 같은 브랜드로 맞춘 사람이 많은 조합입니다.' if same else ''}</p>")
    # 2026-12-23 13시: 240쪽에 똑같이 붙던 계산 방법 3문장(자체 집계·마지막 기록 1건·판매량 순위 아님·올해는 N월까지)은 편집 원칙 8번에 한 번만 적고, 여기엔 이 제품만의 사실과 링크만 둔다(두 AI 공통 '틀 구조적 축소').
    out.append(f"<p class='note'>{f'{show[0]}년 전 확인 기록에는 이 제품이 없습니다. ' if show[0] != ys[0] else ''}<a href='{B.ROOT}editorial/#method'>자체 집계 · 계산 방법과 한계</a></p>")
    short = {'down': f"{pk}년 {sh[pk]:.0f}% → {yr2} {rs:.0f}%로 줄어드는 중", 'up': (f"{yr2} {rs:.1f}%로 그 전보다 높고, {last}년만 보면 {sh[last]:.1f}%" if dip else f"{yr2} {rs:.1f}%로 늘어나는 중"), 'new': (f"{first}년부터 나타나 {yr2} {rs:.1f}%, {last}년만 보면 {sh[last]:.1f}%" if dip else f"{first}년부터 나타나 {yr2} {rs:.1f}%"), 'flat': f"{yr2} {rs:.1f}%로 꾸준한 편", 'few': (f"{yr2} 확인된 사용자 {recent}명" if recent else f"{yr2} 확인된 사용자 없음")}[tag]
    STAT[tag] += 1; STAT['dip'] += dip
    return f"<section class='sec' id='story'><div class='sec-h'><div><h2>{E(x['name'])}, 지금도 많이 쓸까 — 연도별 사용 비율</h2><p>{E(short)}</p></div></div>" + ''.join(out) + "</section>", short
STAT = collections.Counter()
