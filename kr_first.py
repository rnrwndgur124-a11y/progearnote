"""한국인 먼저(회장님 지시 2026-12-27 "국내인이 쓰는 거 위주로 해야 한국 사람들이 보지", "한국인 우선이지").
한국 국적 프로(최근 2년 안에 장비가 확인된 사람)와 국내 스트리머·유튜버(본인 영상·방송에서 밝힌 사람)를 함께 센다.
- 한 사람이 같은 부위를 여러 개 쓰면 제품마다 1명으로 센다(비율은 그 부위를 밝힌 사람 수 기준).
- 협업·협찬·받은 물건은 세지 않는다. 모델명이 없는 기록(브랜드만)은 세지 않는다.
- LCK 선수 마우스 기록은 확인 날짜가 없어 여기 섞지 않고 /lol/ 로 따로 보낸다."""
import collections, html, json, os, re
import recent as RC
E = html.escape
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
SLOT_RE = {'mouse': r'^마우스(?!패드)', 'keyboard': r'^키보드', 'pad': r'^마우스패드', 'headset': r'^(헤드셋|헤드폰|이어폰|유선 이어폰)', 'monitor': r'^(모니터(?!암)|게임용 모니터)'}
LBL = {'mouse': '마우스', 'keyboard': '키보드', 'pad': '마우스패드', 'headset': '헤드셋·이어폰', 'monitor': '모니터'}
GENERIC = {'자석축 키보드', 'Leobog 키보드'}
_C = {}

def _streamers():
    L = json.load(open(os.path.join(D, 'pros', 'streamer.json'), encoding='utf-8'))['people']
    return [p for p in L if p.get('region') == 'kr']

def subs(p):
    m = re.search(r'구독자 약 ([\d.]+)(만|천)', p['role'])
    return float(m.group(1)) * (10000 if m.group(2) == '만' else 1000) if m else 0

def people(B):
    """[(이름, 주소, 종류, 날짜, {부위: [제품]})]"""
    if 'p' in _C: return _C['p']
    out, lo = [], B._months_ago(24)
    have = {B.url(p) for p in B.PAGES_LIST}
    for p in B.ALL_PS:
        if not p['kr'] or p['date'] < lo: continue
        g = {k: [p['gear'][k]['full']] for k, _ in B.SLOTS if k in p['gear'] and p['gear'][k].get('full')}
        u = B.url(p)
        if g: out.append((B.nick(p) or p['id'], u if u in have else '', f"{B.GAME_SEARCH.get(p['game'], B.GAMES[p['game']])} 프로", p['date'], g, p['game']))
    for p in _streamers():
        if (p['src'].get('date') or '') < lo: continue
        g = collections.defaultdict(list)
        for it in p['items']:
            it = (list(it) + [''] * 4)[:4]
            if re.search('협업|협찬|받음|받은|다른 제품', ' '.join(map(str, it))): continue
            for k, r in SLOT_RE.items():
                if re.search(r, it[0]):
                    n = it[3] or re.sub(r'\s*\([^)]*\)', '', it[1]).strip()
                    if n not in GENERIC and n not in g[k]: g[k].append(n)
        if g: out.append((p['name'], f"{B.ROOT}pro/streamer/{p['slug']}/", '스트리머·유튜버', p['src']['date'], dict(g), ''))
    _C['p'] = out
    return out

def count(B, k, game=''):
    """([(제품, 인원, [(이름, 주소)])], 이 부위를 밝힌 사람 수)"""
    L = [x for x in people(B) if (not game or x[5] == game)]
    who, show, votes, tot = collections.defaultdict(list), {}, collections.Counter(), 0
    for nm, u, kind, d, g, _ in L:
        ns = [n for n in g.get(k, []) if RC.model_like(n)]
        if not ns: continue
        tot += 1; seen = set()
        for n in ns:
            sp = B.MSPEC.get(B.skey(n)) if k == 'mouse' else None
            key = B.norm(sp['name'] if sp else n)
            if key in seen: continue
            seen.add(key); show.setdefault(key, (B.PRODUCTS.get(key) or {}).get('name') or (sp['name'] if sp else n)); who[key].append((nm, u, d))
    rows = [(show[k_], len(v), [(a, b) for a, b, _ in sorted(v, key=lambda x: x[2], reverse=True)]) for k_, v in who.items()]
    return sorted(rows, key=lambda r: (-r[1], not B.cp(r[0]), r[0].lower())), tot

def names(L, n=3):
    t = '·'.join(f"<a href='{u}'>{E(a)}</a>" if u else E(a) for a, u in L[:n])
    return t + (f" 외 {len(L) - n}명" if len(L) > n else '')

def stat(B):
    P = people(B)
    return len(P), sum(1 for x in P if x[2].endswith('프로')), sum(1 for x in P if x[2].startswith('스트'))

def name(B, n): return B.home_name(n)

def hero(B):
    L, tot = count(B, 'mouse'); L = [x for x in L if B.norm(x[0]) not in B.DISCONTINUED][:3]
    if len(L) < 3: return ''
    a = L[0]; sp = B.MSPEC.get(B.skey(a[0]))
    spec = ' · '.join(t for t in [f"{sp['g']:g}g" if sp.get('g') else '', sp.get('conn', ''), sp.get('shape', '')] if t) if sp else ''
    rows = ''.join(f"<a href='{B.gear_url(n) or B.ROOT + 'kr/'}'><i>{r}</i>{B.home_pic(n, 'mouse', True)}<b>{E(name(B, n))}</b><span>{v}명</span></a>" for r, (n, v, w) in enumerate(L[1:], 2))
    return (f"<aside class='hx-top'><div class='hx-k'>국내 마우스 1위 <em>한국 프로·스트리머 {tot}명 집계</em></div><a class='hx-main' href='{B.gear_url(a[0]) or B.ROOT + 'kr/'}'>{B.home_pic(a[0], 'mouse', True)}<div><b>{E(name(B, a[0]))}</b>"
            f"<span><strong>{a[1]}명</strong>이 사용</span><span>{E('·'.join(x for x, _ in a[2][:3]))} 등</span>{f'<span>{E(spec)}</span>' if spec else ''}</div></a><div class='hx-rows'>{rows}</div></aside>")

def tabs(B):
    tb, pn = [], []
    for i, (k, _) in enumerate(B.SLOTS):
        L, tot = count(B, k); cards = []; l = LBL[k]; prev, rk, seen, has_buy = None, 0, 0, False
        for n, v, w in L:
            seen += 1
            if v != prev: rk, prev = seen, v
            # 사진·구매 링크가 없는 제품도 순위에서 빼지 않는다(빼면 1위 다음이 4위로 보임, 2026-12-29 21:30). 단종품은 표시만 하고 버튼 없음
            dc = B.norm(n) in B.DISCONTINUED
            bt = '' if (has_buy or dc) else B.buy(n, True)   # 첫 화면 구매 버튼은 부위마다 1개(2026-12-29, 되돌리지 않음). 나머지는 제품 페이지에서 산다
            has_buy = has_buy or bool(bt)
            cards.append(f"<div class='hx-card'><a href='{B.gear_url(n) or w[0][1] or B.ROOT + 'kr/'}'><i>{rk}</i>{B.home_pic(n, k)}<b>{E(name(B, n))}{' <small>단종</small>' if dc else ''}</b></a><span class='hx-who'><strong>{v}명</strong> · {names(w, 2)}</span>{bt}</div>")
            if len(cards) == 5: break
        if len(cards) < 3: continue
        tb.append(f"<button type='button' role='tab' aria-selected='{'true' if not tb else 'false'}' data-t='{k}'>{l}</button>")
        pn.append(f"<div class='hx-pan' id='hx-{k}'{'' if not pn else ' hidden'}><div class='hx-grid'>{''.join(cards)}</div><p class='hx-note'>{l}{RC.josa(l, '을', '를')} 밝힌 한국 프로·스트리머 {tot}명을 직접 센 숫자입니다. 인원이 적어 한두 명 차이는 순위로 보기 어렵습니다. <a href='{B.ROOT}best/{k}/'>해외 프로까지 합친 순위 →</a></p></div>")
    return f"<div class='hx-tabs' role='tablist'>{''.join(tb)}</div>{''.join(pn)}"

def banners(B):
    b = []
    for t, d, u, n, k in (('LCK 선수 장비', '페이커·쵸비·제우스 마우스와 팀 기어', 'lol/', 'Razer DeathAdder V3 Pro', 'mouse'), ('국내 스트리머 장비', '본인이 영상에서 밝힌 것만', 'pro/streamer/', 'ZOWIE XL2586X+', 'monitor'), ('한국 프로 장비·감도', '오버워치·발로란트 한국 선수', 'kr/', 'Wooting 80HE', 'keyboard')):
        b.append(f"<a class='hx-ban' href='{B.ROOT}{u}'><div><b>{E(t)}</b><span>{E(d)}</span></div>{B.home_pic(n, k) if B.home_img(n) else ''}</a>")
    return "<div class='hx-bans'>" + ''.join(b) + "</div>"

def streamer_sec(B, n=8):
    L = sorted((p for p in _streamers() if (p['src'].get('date') or '') >= B._months_ago(24)), key=lambda p: -subs(p))[:n]
    c = ''
    for p in L:
        main = []
        for k in ('mouse', 'keyboard', 'monitor', 'headset'):
            it = next((i for i in p['items'] if re.search(SLOT_RE[k], i[0]) and not re.search('협업|협찬|받음|받은', ' '.join(map(str, i)))), None)
            if it: main.append(re.sub(r'\s*\(.*?\)', '', it[1]))
        if not main: main = [re.sub(r'\s*\(.*?\)', '', i[1]) for i in p['items'][:2]]
        c += f"<a class='pc' href='{B.ROOT}pro/streamer/{p['slug']}/'><span class='av' aria-hidden='true'>{E(p['name'][0])}</span><div><b>{E(p['name'])}</b><span>{E(' · '.join(main[:2]))}</span></div></a>"
    return (f"<section class='sec' id='krstreamers'><div class='sec-h'><div><h2>국내 스트리머·유튜버 장비</h2><p>본인 영상·방송 설명란에서 확인한 것만</p></div><a class='more' href='{B.ROOT}pro/streamer/'>{len(_streamers())}명 전체 →</a></div><div class='grid'>{c}</div></section>") if c else ''

def rank_sec(B, k, game='', skip=()):
    """순위 페이지 맨 위: 한국 프로·스트리머가 쓰는 것"""
    L, tot = count(B, k, game); l = LBL[k]
    if tot < (8 if game else 10): return ''
    rows, prev, rk = '', None, 0
    top = [x for x in L if x[1] >= 2][:6]
    if len(top) < 2: return ''
    for i, (n, v, w) in enumerate(top, 1):
        if v != prev: rk, prev = i, v
        nm = B.glink(n) if B.gear_url(n) else E(B.prod_ko(n))
        rows += f"<tr><td class='c'>{rk}</td><td>{nm}</td><td class='c'><b>{v}명</b></td><td>{names(w, 3)}</td></tr>"
    who = f"{B.GAME_SEARCH.get(game, B.GAMES[game])} 한국 선수" if game else '한국 프로·스트리머'
    return (f"<section class='sec' id='krrank'><div class='sec-h'><div><h2>{who}가 쓰는 {l}</h2><p>{l}{RC.josa(l, '을', '를')} 밝힌 {tot}명 가운데 2명 이상 쓰는 것 · 이름을 누르면 출처와 날짜가 나옵니다</p></div></div>"
            f"<div class='tw'><table class='tbl'><thead><tr><th>순위</th><th>제품</th><th>인원</th><th>쓰는 사람</th></tr></thead><tbody>{rows}</tbody></table></div></section>")

def gear_line(B, nm, k):
    """제품 페이지: 국내에서 누가 쓰나(스트리머 포함)"""
    for n, v, w in count(B, k)[0]:
        if B.norm(n) == B.norm(nm):
            return f"<p class='krline' id='krline'><b>국내 사용자 {v}명</b> {names(w, 5)}</p>"
    return ''

def top_table(B):
    """최근 2년 순위(/now/) 맨 위: 부위별로 국내에서 많이 쓰는 것 2개"""
    rows = ''
    for k, _ in B.SLOTS:
        L, tot = count(B, k); L = [x for x in L if x[1] >= 2 and B.norm(x[0]) not in B.DISCONTINUED][:2]
        if not L: continue
        c = '<br>'.join(f"{B.glink(n) if B.gear_url(n) else E(B.prod_ko(n))} <b>{v}명</b>" for n, v, w in L)
        rows += f"<tr><td><a href='{B.ROOT}best/{k}/#krrank'>{LBL[k]}</a></td><td>{c}</td><td class='c'>{tot}명</td></tr>"
    return (f"<section class='sec' id='krnow'><div class='sec-h'><div><h2>국내에서 많이 쓰는 장비</h2><p>한국 프로·스트리머의 최근 2년 기록 · 인원이 적어 한두 명 차이는 순위로 보기 어렵습니다</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>장비</th><th>많이 쓰는 것</th><th>밝힌 사람</th></tr></thead><tbody>{rows}</tbody></table></div></section>") if rows else ''
