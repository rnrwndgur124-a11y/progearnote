# 최근 2년에 확인된 기록만 따로 센 순위(전체 누적 순위는 단종된 옛 제품이 위에 남는 문제가 있어 나눠 보여 준다).
# 모든 숫자는 data/players.json 집계. B = build 모듈.
import collections, datetime, re

MONTHS = 24
MIN_N = 30          # 이보다 기록이 적으면 최근 순위를 보여 주지 않는다
RT = re.compile(r'wooting|\bhe\b|apex pro|huntsman v3|analog|tkl rapid|magnetic|60he|80he|mchose|\bhe\d', re.I)


def pdate(p):
    m = re.match(r'(\d{4})-(\d{1,2})(?:-(\d{1,2}))?', p.get('date') or '')
    if not m:
        return None
    try:
        return datetime.date(int(m[1]), max(1, int(m[2])), max(1, int(m[3] or 1)))
    except ValueError:
        return None


def cutoff(B):
    t = datetime.date.fromisoformat(B.TODAY)
    return datetime.date(t.year - MONTHS // 12, t.month, 1)


def split(B, ps):
    c = cutoff(B)
    new, old = [], []
    for p in ps:
        d = pdate(p)
        if d:
            (new if d >= c else old).append(p)
    return new, old


def shares(B, ps, k):
    """norm 이름 -> (표시 이름, 명, %) / 전체 명수"""
    c = B.gear_counts(ps, k)
    t = sum(c.values())
    return {B.norm(n): (n, v, v / t * 100) for n, v in c.most_common() if B.norm(n)}, t


def model_like(n):
    return ' ' in n.strip()


def since_txt(B):
    c = cutoff(B)
    return f'{c.year}년 {c.month}월'


def josa(w, a, b):
    """받침에 맞는 조사. 영문·숫자로 끝나면 읽는 소리 기준."""
    ch = re.sub(r'[^0-9A-Za-z가-힣]', '', w or '')[-1:]
    if '가' <= ch <= '힣':
        f = (ord(ch) - 0xAC00) % 28 > 0
    else:
        f = ch.lower() in '013678lmnr'
    return a if f else b


def table(B, new, old, k, n=10):
    r, t = shares(B, new, k)
    o, ot = shares(B, old, k)
    top = [x for x in r.values() if model_like(x[0]) and x[1] >= 3][:n]
    rows = []
    for i, (nm, v, s) in enumerate(top, 1):
        b = o.get(B.norm(nm), (nm, 0, 0))[2]
        d = s - b
        ch = '새로 등장' if b == 0 else (f'▲ {d:.1f}%p' if d >= .05 else f'▼ {-d:.1f}%p' if d <= -.05 else '변화 없음')
        rows.append(f"<tr><td class='n'>{i}</td><td><div class='rt'>{B.img_for(nm, k, 'rimg')}<div>{B.glink(nm)}<div class='mut' style='font-size:12.5px'>{v}명 · {b:.1f} → {s:.1f}%</div></div></div></td><td class='c'>{ch}</td><td>{B.buy(nm, True)}</td></tr>")
    return ("<div class='tw'><table class='tbl'><thead><tr><th>순위</th><th>제품</th><th>이전 대비</th><th></th></tr></thead><tbody>" + ''.join(rows) + '</tbody></table></div>'), top, t, ot


def gaps(B, new, old, k):
    """(오른 것, 내린 것) — (이름, 이전 %, 최근 %)"""
    r, t = shares(B, new, k)
    o, ot = shares(B, old, k)
    L = []
    for key in set(r) | set(o):
        nm = (r.get(key) or o.get(key))[0]
        if model_like(nm):
            L.append((nm, o.get(key, (0, 0, 0))[2], r.get(key, (0, 0, 0))[2]))
    L.sort(key=lambda x: x[2] - x[1])
    return L[::-1], L


def section(B, ps, k, label, n=10, game=''):
    """랭킹 페이지에 넣는 '최근 2년' 구역. 기록이 적으면 빈 문자열."""
    new, old = split(B, ps)
    tb, top, t, ot = table(B, new, old, k, n)
    top = [x for x in top if x[1] >= 3]
    if t < MIN_N or ot < MIN_N or len(top) < 5:
        return ''
    o, _ = shares(B, old, k)
    old1 = next((x for x in o.values() if model_like(x[0])), None)
    r, _ = shares(B, new, k)
    txt = f"{since_txt(B)} 이후 장비가 확인된 {game + ' ' if game else ''}프로 {t:,}명만 다시 세었습니다. " + (f"{B.esc(top[0][0])}{josa(top[0][0], '과', '와')} {B.esc(top[1][0])}{josa(top[1][0], '이', '가')} 공동 1위({top[0][2]:.1f}%)입니다." if top[0][1] == top[1][1] else f"1위는 {B.esc(top[0][0])}({top[0][2]:.1f}%)입니다.")
    if old1 and B.norm(old1[0]) != B.norm(top[0][0]):
        now = r.get(B.norm(old1[0]))
        txt += f" 그 전 기록에서 1위였던 {B.esc(old1[0])}{josa(old1[0], '은', '는')} {old1[2]:.1f}%에서 " + (f"{now[2]:.1f}%로 바뀌었습니다." if now else '최근 기록에는 보이지 않습니다.')
    elif old1:
        txt += f" 이전 기록에서도 1위였고, 비중은 {old1[2]:.1f}%에서 {top[0][2]:.1f}%로 바뀌었습니다."
    return (f"<section class='sec' id='recent'><div class='sec-h'><div><h2>최근 2년 기록만 본 {label} 순위</h2><p>{txt}</p></div><a class='more' href='{B.ROOT}now/'>세대교체 분석 →</a></div>{tb}"
            f"<p class='note' style='margin-top:10px'>지금 새로 산다면 이 표를 먼저 보세요. 아래 전체 순위에는 몇 년 전에 확인된 기록도 들어 있어, 새 제품이 실제보다 낮게 나옵니다.</p></section>")


def _pct(a, b):
    return round(a / b * 100) if b else 0


def now_page(B, ps):
    path = f'{B.ROOT}now/'
    new, old = split(B, ps)
    if len(new) < 300 or len(old) < 300:
        return None
    e, gl = B.esc, B.glink
    y = B.TODAY[:4]
    T = {k: table(B, new, old, k, 5) for k, _ in B.SLOTS}
    G = {k: gaps(B, new, old, k) for k, _ in B.SLOTS}

    def spec_avg(L):
        w = [x for p in L if 'mouse' in p['gear'] for x in [B.MSPEC.get(re.sub(r'[^a-z0-9]', '', p['gear']['mouse']['full'].lower()))] if x]
        return (round(sum(x['g'] for x in w) / len(w), 1), _pct(sum(x.get('conn', '').startswith('무선') for x in w), len(w)), len(w)) if w else (0, 0, 0)

    def hz(L, f):
        h = [int(p['refresh']) for p in L if p['refresh'].isdigit()]
        return _pct(sum(1 for x in h if f(x)), len(h)), len(h)

    def rt(L):
        kb = [p['gear']['keyboard']['full'] for p in L if 'keyboard' in p['gear']]
        return _pct(sum(1 for x in kb if RT.search(x)), len(kb))
    wn, wo = spec_avg(new), spec_avg(old)
    h360n, hn = hz(new, lambda x: x >= 360); h360o, ho = hz(old, lambda x: x >= 360)
    h240n, _ = hz(new, lambda x: x == 240); h144n, _ = hz(new, lambda x: x <= 165); h144o, _ = hz(old, lambda x: x <= 165)
    rn, ro = rt(new), rt(old)
    cards = [(f'{wo[0]}g → {wn[0]}g', '마우스 평균 무게', f'공식 무게를 아는 모델만 · 최근 {T['mouse'][2]}명 중 {wn[2]}명'),
             (f'{wo[1]}% → {wn[1]}%', '무선 마우스', '공식 사양을 아는 모델 기준'),
             (f'{ro}% → {rn}%', '자석·아날로그축 키보드', '모델 이름으로 센 값'),
             (f'{h360o}% → {h360n}%', '360Hz 이상 모니터', f'주사율 기록이 있는 최근 {hn}명')]
    ch = ''.join(f"<div class='gc'><div class='mut'>{a}</div><div class='m' style='font-size:26px'>{v}</div><p class='mut'>{d}</p></div>" for v, a, d in cards)

    def mv(k):
        up, dn = G[k]
        f = lambda L: ''.join(f"<div class='ri'><span class='n'>{i}</span><span class='t'>{gl(n)}</span><span class='c'>{a:.1f}% → {b:.1f}%</span></div>" for i, (n, a, b) in enumerate(L[:4], 1))
        return f"<div class='rank'><div class='panel'><h3>▲ 크게 는 {B.SLOT_KO[k]}</h3>{f(up)}</div><div class='panel'><h3>▼ 크게 준 {B.SLOT_KO[k]}</h3>{f(dn)}</div></div>"
    t1 = {k: T[k][1][0] for k in T}
    up1 = {k: G[k][0][0] for k in G}
    dn1 = {k: G[k][1][0] for k in G}
    pad_n = len({B.norm(p['gear']['pad']['full']) for p in new if 'pad' in p['gear']})
    top3 = lambda k: sum(x[2] for x in T[k][1][:3])
    _o1 = next(x for x in shares(B, old, 'headset')[0].values() if model_like(x[0]))
    hs_same = f'이전 기록에서도 1위였지만 그때는 {_o1[2]:.1f}%였습니다. ' if B.norm(_o1[0]) == B.norm(t1['headset'][0]) else ''
    txt = {
        'mouse': [f"최근 2년 1위는 {gl(t1['mouse'][0])}({t1['mouse'][2]:.1f}%)입니다. 가장 많이 줄어든 모델은 {gl(dn1['mouse'][0])}로, {dn1['mouse'][1]:.1f}%에서 {dn1['mouse'][2]:.1f}%가 됐습니다.",
                  f"전체 방향은 분명합니다. 공식 무게를 아는 모델만 놓고 보면 평균 무게가 {wo[0]}g에서 {wn[0]}g으로, 무선 비율은 {wo[1]}%에서 {wn[1]}%로 바뀌었습니다. 유명한 옛 모델을 중고로 사려는 분이라면, 프로들이 지금도 쓰는지부터 이 표에서 확인해 보세요. 무게가 가볍다고 모두에게 좋은 것은 아니므로 손 크기는 <a href='{B.ROOT}mouse-size/'>마우스 크기 비교</a>에서 따로 맞춰 보는 편이 안전합니다."],
        'keyboard': [f"키보드는 흐름이 뚜렷한 장비입니다. 자석축·아날로그축 계열 모델 비중이 {ro}%에서 {rn}%로 바뀌었고, 최근 1위는 {gl(t1['keyboard'][0])}({t1['keyboard'][2]:.1f}%)입니다.",
                     f"이런 키보드는 키가 눌리는 깊이를 조절하고, 손을 떼는 순간 바로 입력을 끊는 래피드 트리거를 주로 지원합니다. 멈춰서 쏘는 FPS에서 쓸모가 큰 기능이라, 문서 작업이나 느긋한 게임이 대부분이라면 꼭 필요하지는 않습니다. 원리는 <a href='{B.ROOT}guide/rapid-trigger-keyboard/'>래피드 트리거 설명</a>에 정리했습니다."],
        'pad': [f"마우스패드는 정답이 없는 장비입니다. 최근 기록 {T['pad'][2]}명이 서로 다른 이름의 패드 {pad_n}가지를 쓰고, 1위 {gl(t1['pad'][0])}도 {t1['pad'][2]:.1f}%뿐입니다. 상위 3개를 더해도 {top3('pad'):.1f}%입니다.",
                "그래서 패드는 순위보다 성격을 보고 고르는 것이 맞습니다. 천천히 정확하게 멈추고 싶으면 마찰이 큰 컨트롤 계열, 크게 빨리 움직이는 게임이면 잘 미끄러지는 스피드 계열부터 보세요. 같은 이름이라도 두께와 부드러움이 여러 가지인 제품이 있으니 옵션 표기를 꼭 확인해야 합니다."],
        'headset': [f"최근 2년 헤드셋 1위는 {gl(t1['headset'][0])}({t1['headset'][2]:.1f}%)입니다. {hs_same}비중이 가장 많이 는 모델은 {gl(up1['headset'][0])}로, {up1['headset'][1]:.1f}%에서 {up1['headset'][2]:.1f}%가 됐습니다.",
                    "대회장에서는 주최 측이 준비한 헤드셋을 쓰거나 이어폰 위에 차음 헤드셋을 겹쳐 쓰는 경우가 있습니다. 그래서 헤드셋 기록은 집에서 쓰는 장비와 다를 수 있다는 점을 감안하고 보는 것이 좋습니다."],
        'monitor': [f"모니터는 누적 순위와 최근 순위의 차이가 큰 장비입니다. {gl(dn1['monitor'][0])}{josa(dn1['monitor'][0], '은', '는')} {dn1['monitor'][1]:.1f}%에서 {dn1['monitor'][2]:.1f}%로 줄었고, 최근 1위는 {gl(t1['monitor'][0])}({t1['monitor'][2]:.1f}%)입니다.",
                    f"주사율 기록이 있는 최근 {hn}명 중 240Hz가 {h240n}%, 360Hz 이상이 {h360n}%입니다. 165Hz 이하는 {h144o}%에서 {h144n}%로 줄었습니다. 내 컴퓨터가 게임에서 240프레임을 꾸준히 내지 못한다면 360Hz 이상 모니터는 제 성능을 쓰지 못하므로, 프레임부터 확인하고 고르세요. 자세한 비교는 <a href='{B.ROOT}guide/240hz-vs-360hz/'>240Hz vs 360Hz</a>에 있습니다."]}
    secs = ''.join(
        f"<section class='sec' id='{k}' style='scroll-margin-top:120px'><div class='sec-h'><div><h2>{l}: 최근 2년 TOP 5</h2><p>최근 {T[k][2]:,}명 · 이전 {T[k][3]:,}명 비교</p></div><a class='more' href='{B.ROOT}best/{k}/'>{l} 전체 순위 →</a></div>"
        f"<div class='post'>{''.join(f'<p>{x}</p>' for x in txt[k])}</div>{T[k][0]}<div style='height:14px'></div>{mv(k)}</section>" for k, l in B.SLOTS)
    # 게임별 최근 1위(장비 칸마다 30명 이상일 때만)
    rows = []
    for g in B.GAMES:
        gp = [p for p in new if p['game'] == g]
        cells, ok = [], 0
        for k, _ in B.SLOTS:
            r, t = shares(B, gp, k)
            top = next((x for x in r.values() if model_like(x[0])), None)
            if t >= MIN_N and (not top or top[1] < 5):
                ok += 1; cells.append("<td class='mut'>뚜렷한 1위 없음</td>")
            elif t >= MIN_N:
                ok += 1; cells.append(f"<td>{gl(top[0])} <span class='mut'>{top[2]:.0f}%</span></td>")
            else:
                cells.append("<td class='mut'>기록 부족</td>")
        if ok >= 4:
            rows.append((len(gp), f"<tr><td><b>{e(B.GAMES[g])}</b><div class='mut' style='font-size:12.5px'>{len(gp)}명</div></td>{''.join(cells)}</tr>"))
    rows.sort(key=lambda x: -x[0])
    gt = ("<section class='sec' id='games' style='scroll-margin-top:120px'><div class='sec-h'><div><h2>게임별 최근 2년 1위</h2><p>최근 기록이 30명 이상이고 1위를 5명 이상이 쓰는 칸만 표시</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>게임</th>"
          + ''.join(f'<th>{l}</th>' for _, l in B.SLOTS) + '</tr></thead><tbody>' + ''.join(r for _, r in rows) + '</tbody></table></div></section>') if rows else ''
    dated = len(new) + len(old)
    qas = [('최근 2년은 어떻게 정했나요?', f'선수 장비 기록에 적힌 확인 날짜가 {since_txt(B)} 이후인 {len(new):,}명을 최근 기록으로 봤습니다. 그보다 앞선 {len(old):,}명은 이전 기록이고, 날짜가 없는 {len(ps) - dated:,}명은 두 쪽 모두에서 뺐습니다.'),
           ('비중이 줄면 나쁜 제품인가요?', '아닙니다. 새 모델이 나와 갈아탄 경우, 후원 계약이 바뀐 경우, 단종되어 구하기 어려운 경우가 모두 섞여 있습니다. 이미 잘 쓰고 있는 장비라면 이 표 때문에 바꿀 필요는 없습니다.'),
           ('이 숫자에서 조심할 점은요?', '최근 기록과 이전 기록은 게임 구성이 다릅니다. 특정 게임 선수가 최근에 많이 확인되면 그 게임에서 인기 있는 장비가 올라갑니다. 그래서 게임별 표를 함께 두었고, 1~2%p 차이는 큰 의미를 두지 않는 것이 좋습니다.')]
    fh, fld = B.faq(qas)
    nav = ''.join(f"<a href='#{k}'>{l}</a>" for k, l in B.SLOTS) + ("<a href='#games'>게임별</a>" if gt else '')
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{B.ROOT}">홈</a> / 최근 2년 순위</div><h1>{y} 프로게이머 장비 순위 <em>최근 2년 기록만</em></h1>
<p class="lead">오래된 기록까지 합친 순위에는 이제 구하기 어려운 제품이 위에 남습니다. 그래서 {since_txt(B)} 이후에 확인된 프로 {len(new):,}명만 따로 세고, 그 전 {len(old):,}명과 비교했습니다.</p><div class="chips">{nav}</div></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>숫자로 본 세대교체</h2><p>이전 기록 → 최근 2년</p></div></div><div class="gear" style="grid-template-columns:repeat(auto-fit,minmax(210px,1fr))">{ch}</div></section>
{secs}{gt}{B.report_sec()}{fh}<section class="sec"><div class="chips"><a href="{B.ROOT}trend/">연도별 장비 트렌드</a><a href="{B.ROOT}setup/">게임별 해상도·주사율</a><a href="{B.ROOT}match/">내 장비와 같은 프로 찾기</a><a href="{B.ROOT}guide/how-we-collect-pro-gear-data/">자료를 모으는 방법</a></div></section>
<p class="note">선수 장비 기록 출처: Liquipedia (CC BY-SA 3.0). 집계와 해설은 프로장비노트가 직접 했습니다.</p></main>"""
    B.write(path, B.shell(f"{y} 프로게이머 장비 순위 — 최근 2년 기록으로 본 마우스·키보드·모니터 ({B.SITE})",
                          f"최근 2년에 확인된 프로 {len(new):,}명 장비만 센 순위. 마우스 {t1['mouse'][0]}, 키보드 {t1['keyboard'][0]}, 모니터 {t1['monitor'][0]} 1위. 이전 기록과 비교해 뜬 제품과 진 제품 정리.",
                          path, body, ld=[fld, B.crumbs_ld([(B.SITE, B.ROOT), ('최근 2년 순위', path)])],
                          keywords=f'{y} 프로게이머 장비, 프로게이머 마우스 순위 {y}, 프로게이머 키보드 순위, 프로게이머 모니터 순위, 요즘 프로게이머 마우스, 게이밍 마우스 추천 {y}'))
    return path
