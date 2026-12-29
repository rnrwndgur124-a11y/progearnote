# 프로가 쓰는 것: 유튜버 장비·데스크 셋업·AI·VR 기기 인물 → 물건 → 출처 → 쿠팡 (게임 장비는 build.py)
import json, os, glob, html, re
try:
    from pro_guides import GUIDES
except Exception:
    GUIDES = []

HERE = os.path.dirname(os.path.abspath(__file__))
import datetime as _dt
TODAY_G = (_dt.datetime.utcnow() + _dt.timedelta(hours=9)).strftime('%Y-%m-%d')
FIELD_ORDER = ['streamer', 'creator', 'desk', 'tech']
ARCHIVED = ['golf', 'books', 'sports', 'beauty', 'fashion', 'study', 'work', 'music']  # 2026-12-15 사이트에서 내림, data/pros_archive/
FIELD_COLOR = {'streamer': '#9146ff', 'desk': '#2b59c3', 'tech': '#6b3fd6', 'golf': '#1f8a4c', 'books': '#7a4ce0', 'sports': '#e05a1f', 'beauty': '#e0467a', 'fashion': '#222', 'study': '#1f6fe0', 'creator': '#e0a21f', 'work': '#0f8f9a', 'music': '#b8325a'}


def esc(s):
    return html.escape(str(s or ''), quote=True)


def _load(name):
    try:
        return json.load(open(os.path.join(HERE, 'data', name), encoding='utf-8'))
    except Exception:
        return {}


def load_fields():
    F = {}
    for f in glob.glob(os.path.join(HERE, 'data', 'pros', '*.json')):
        d = json.load(open(f, encoding='utf-8'))
        F[d['field']] = d
    return [F[k] for k in sorted(F, key=lambda k: FIELD_ORDER.index(k) if k in FIELD_ORDER else 99)]


LINKS = {**{k: v for k, v in _load('coupang.json').items() if v}, **_load('pros_links.json')}   # 검색어 -> link.coupang.com (게임 장비 영문 키는 coupang.json)
IMGS = _load('pros_img.json')      # 검색어 -> 상품 이미지
try:   # 쿠팡 공식 API로 확인한 상품(사진·가격), 7일 넘은 건 안 씀
    _cut = (_dt.date.today() - _dt.timedelta(days=7)).isoformat()
    CAPI = {k: v for k, v in json.load(open(os.path.join(HERE, 'data', 'coupang_api.json'), encoding='utf-8')).items() if v.get('ok') and v.get('p') and v.get('u') and v.get('d', '') >= _cut}
except Exception:
    CAPI = {}


def ga(name):
    c = name.rstrip(' )')[-1:] if name else ''
    if '가' <= c <= '힣':
        return '이' if (ord(c) - 0xAC00) % 28 else '가'
    try:
        import sys as _sys
        _B = _sys.modules.get('build') or _sys.modules['__main__']
        return _B.jn(name, '이', '님')   # 2026-12-28: 읽는 법을 모르면 'X 님이' (병기 '이(가)' 대신)
    except Exception:
        return '이(가)'


def initial(p):
    return esc((p['name'] or '?')[0])


# 쿠팡 상품이 같은 정품인지 확인 안 된 것: 확인될 때까지 버튼·쿠팡 사진을 달지 않는다(build.py UNVERIFIED 와 같은 목록, 2026-12-23 20시)
NOBUY = {'Wallhack SP-004'}
BUYMARK = 'class="buy"'   # 구매 버튼이 있는 카드에만 '버튼을 누르면' 안내


def buy_btn(q):
    if q in NOBUY:
        return ''
    c = CAPI.get(q)
    if c:
        try: pr = f"{int(float(c['p'])):,}원"
        except Exception: pr = ''
        return (f"<div class='cpp'><b>{pr}</b>{'<span class=rk>🚀 로켓배송</span>' if c.get('r') else ''}<small>{c['d'][5:].replace('-', '/')} 쿠팡 조회가 · 바뀔 수 있음</small></div>"
                f'<a class="buy" href="{html.escape(c["u"])}" target="_blank" rel="sponsored nofollow noopener">🛒 쿠팡에서 가격·재고 확인<span aria-hidden="true">↗</span></a>')
    u = LINKS.get(q)
    if not u:
        return ''
    return f'<a class="buy" href="{esc(u)}" target="_blank" rel="sponsored nofollow noopener">🛒 쿠팡 가격 보기<span aria-hidden="true">↗</span></a>'


def item_card(it, root, person=None, field=None):
    cat, name, note, q, fit = (it + ['', '', '', '', ''])[:5]
    img = None if q in NOBUY else ((CAPI.get(q) or {}).get('i') or IMGS.get(q))
    pic = f"<img class='pi' src='{esc(img)}' alt='{esc(name)}' loading='lazy' referrerpolicy='no-referrer'>" if img else f"<div class='pi ph'>{esc(cat)}</div>"
    who = (f"<a class='pw' href='{root}pro/{field}/{person['slug']}/'>{esc(person['name'])}</a><span class='vb'>✔ 실사용 출처 · {esc(person['src']['date'][:7])}</span>") if person else ''
    return f"<div class='pcard'>{pic}<div class='pb'>{who}<span class='pcat'>{esc(cat)}</span><b>{esc(name)}</b>{f'<span class=pn2>{esc(note)}</span>' if note else ''}{f'<span class=fit>👤 {esc(fit)}</span>' if fit else ''}{buy_btn(q)}</div></div>"


def src_badge(s):
    return (f"<div class='srcb'><span class='st'>출처 · {esc(s['type'])}</span><a href='{esc(s['url'])}' target='_blank' rel='noopener nofollow'>{esc(s['outlet'])} ↗</a>"
            f"<span class='sd'>{esc(s['date'])}</span></div>")


# 국내 먼저(회장님 지시 2026-12-27 "모든 장르에서"): 유튜버 장비·데스크·전자기기 분야도 국내 사람이 쓰는 것을 먼저 보인다.
# 국내 스트리머 자료(streamer.json)에 이미 확인된 마이크·의자·도킹 허브 등을 종류로 골라 각 분야로 가져온다.
KR_CAT = {'creator': r'마이크|^카메라|웹캠|^조명|오디오 인터페이스|캡처보드|스위처|방송 컨트롤러|단축키 패드|흡음|^스피커|앰프|사운드 ?카드|^렌즈',
          'desk': r'^의자|책상|모니터암|^작업용 모니터',
          'tech': r'도킹 허브|^어댑터|태블릿(?! 거치)|노트북(?! 스탠드)|VR|전자책|^스마트폰'}
KR_BAD = r'협업|협찬|받음|받은|다른 제품|버킷시트'
KR_LEAD = {'creator': r'마이크|웹캠|^카메라|^조명|인터페이스', 'desk': r'^의자|책상|모니터|^조명', 'tech': r'도킹|어댑터|태블릿'}   # 앞쪽에 놓을 물건
KR_NAME = {'creator': '마이크·웹캠·카메라', 'desk': '의자·책상·모니터', 'tech': '전자기기'}
GUIDE_CAT = {'youtube-mic-guide': r'마이크', 'shure-mv7-plus-vs-rode-podmic-usb': r'마이크', 'video-lighting-guide': r'^조명', 'youtube-camera-guide': r'^카메라', 'sony-zv-e10-ii-vs-canon-eos-r50': r'^카메라',
             'audio-interface-guide': r'오디오 인터페이스|사운드 ?카드', 'streaming-webcam-guide': r'웹캠', 'wireless-mic-guide': r'무선 마이크', 'capture-card-guide': r'캡처보드', 'youtube-gear-budget-guide': r'^마이크|웹캠|^조명',
             'monitor-arm-guide': r'모니터암', 'desk-size-guide': r'책상', 'standing-desk-guide': r'책상', 'office-chair-guide': r'^의자', 'herman-miller-aeron-vs-sidiz-t50': r'^의자', 'gaming-desk-1m-won-set': r'^의자|책상',
             'usb-c-hub-vs-dock-guide': r'도킹 허브', 'tablet-buying-guide': r'태블릿', 'editing-headphones-vs-monitor-speakers': r'^스피커'}


def _q(it): return (list(it) + [''] * 4)[3]
def _price(it): return float((CAPI.get(_q(it)) or {}).get('p') or 0)
def _pic(it): return bool(_q(it) not in NOBUY and ((CAPI.get(_q(it)) or {}).get('i') or IMGS.get(_q(it))))


def kr_pairs(fields, fd=None, pat=None):
    """국내 사람이 쓰는 물건 [(사람, 그 사람 페이지 분야, 물건)] — 받은 물건·협업은 뺀다. fd: 그 분야 사람의 물건 전부 + 다른 분야 국내 사람의 같은 종류 물건"""
    out, lo = [], (_dt.date.today() - _dt.timedelta(days=730)).isoformat()
    for f in sorted(fields, key=lambda f: f['field'] != fd):
        for p in f['people']:
            if p.get('region') != 'kr' or '협업' in p['src'].get('type', ''): continue
            if f['field'] == 'streamer' and p['src']['date'] < lo: continue
            for it in p['items']:
                if re.search(KR_BAD, ' '.join(map(str, it))): continue
                if pat and not re.search(pat, it[0]): continue
                if fd == 'desk' and re.search('^태블릿|^노트북(?! 스탠드)|^컴퓨터|보조배터리|트레드밀', it[0]): continue   # 책상 물건이 아닌 것은 전자기기 쪽에
                if not pat and f['field'] != fd and not re.search(KR_CAT[fd], it[0]): continue
                out.append((p, f['field'], it))
    return out


def _model(it):
    n = _q(it) or re.sub(r'\s*\(.*?\)', '', it[1]).strip()
    n = re.sub(r'(?i)\s*\d+\s?(gb|tb)\b', '', n)   # 저장 용량만 다른 폰은 같은 모델
    if re.search(r'(?i)mk ?(ii|2)\b', it[1]) and not re.search(r'(?i)mk ?(ii|2)\b', n): n += ' mk2'   # iD14 와 iD14 MKII 는 따로 센다
    return re.sub(r'[^0-9a-z가-힣+]', '', n.lower())


def kr_table(pairs, root):
    """국내에서 2명 이상 쓰는 모델 — 직접 센 인원"""
    G = {}
    for p, fd, it in pairs:
        g = G.setdefault(_model(it), {'n': re.sub(r'\s*\(.*?\)|\s*\d+\s?GB', '', it[1]).strip(), 'c': re.sub(r'\s*\(.*?\)', '', it[0]).strip(), 'w': []})
        if p['slug'] not in [a['slug'] for a, _ in g['w']]: g['w'].append((p, fd))
    L = sorted((g for g in G.values() if len(g['w']) >= 2), key=lambda g: -len(g['w']))[:10]
    if not L: return ''
    rows = ''.join(f"<tr><td><b>{esc(g['n'])}</b><div class='mut' style='font-size:12.5px'>{esc(g['c'])}</div></td><td class='c'><b>{len(g['w'])}명</b></td><td>{'·'.join(f'<a href={chr(39)}{root}pro/{f}/{p[chr(115)+chr(108)+chr(117)+chr(103)]}/{chr(39)}>{esc(p[chr(110)+chr(97)+chr(109)+chr(101)])}</a>' for p, f in g['w'][:5])}</td></tr>" for g in L)
    return (f"<section class='sec' id='krtwo'><div class='sec-h'><div><h2>국내에서 2명 이상 쓰는 것</h2><p>받은 물건·협업 제품은 빼고 센 숫자 · 이름을 누르면 출처가 나옵니다</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>제품</th><th>인원</th><th>쓰는 사람</th></tr></thead><tbody>{rows}</tbody></table></div></section>")


def kr_cards(pairs, root, n, same=2, first=None):
    """쓰는 사람이 많은 것 → 사진·가격이 있는 것 순. first: 그 분야의 중심 물건을 앞으로, 같은 모델은 한 번만, 같은 종류는 앞쪽에 same개까지"""
    out, seen, cat, rest, use = [], set(), {}, [], {}
    for p, _, it in pairs: use.setdefault(_model(it), set()).add(p['slug'])
    for x in sorted(pairs, key=lambda x: (first is not None and not re.search(first, x[2][0]), -len(use[_model(x[2])]), not _pic(x[2]), not (_price(x[2]) or LINKS.get(_q(x[2]))), -int(x[0]['src']['date'][:7].replace('-', '')))):
        m = _model(x[2])
        if m in seen: continue
        seen.add(m); c = re.sub(r'\s*\(.*?\)', '', x[2][0]).strip()
        if cat.get(c, 0) >= same: rest.append(x); continue
        cat[c] = cat.get(c, 0) + 1; out.append(x)
    return (out + rest)[:n]


def kr_section(root, pat, title, lead, n=6, more='', sid='krchair'):
    """다른 페이지(의자·책상 등)에서 부르는 국내 사용자 묶음"""
    L = kr_cards(kr_pairs(load_fields(), None, pat), root, n, 9)
    if len(L) < 3: return ''
    return (f"<section class='sec' id='{sid}'><div class='sec-h'><div><h2>{esc(title)}</h2><p>{esc(lead)}</p></div>{more}</div><div class='pgrid'>{''.join(item_card(it, root, p, fd) for p, fd, it in L)}</div></section>")

NOTICE = "<p class='note'>이 페이지는 공개된 자료(대회 장비 공개·본인 발언·기사)를 정리한 비공식 정보입니다. 해당 인물·소속사·브랜드와 관계가 없으며, 광고나 추천을 받은 것이 아닙니다. 정보 수정·삭제 요청은 <a href='/contact/'>문의</a>로 보내 주세요.</p>"


CSS = """
.ptabs{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding:4px 0 14px}
.ptabs a{flex:none;padding:9px 16px;border-radius:99px;border:1px solid var(--ln2);font-weight:700;font-size:14px;background:var(--s1)}
.ptabs a.on,.ptabs a:hover{background:var(--tx);color:var(--bg);border-color:var(--tx)}
.fcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.fcard{display:flex;flex-direction:column;gap:4px;padding:16px;border-radius:14px;background:var(--s1);border:1px solid var(--ln)}
.fcard b{font-size:16px}.fcard span{font-size:13px;color:var(--mut)}.fcard i{width:34px;height:34px;border-radius:50%;background:var(--fc);display:grid;place-items:center;color:#fff;font-style:normal;font-weight:800;margin-bottom:6px}
.fcard.soon{opacity:.55}
.plist{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.pperson{display:flex;gap:14px;align-items:center;padding:16px;border-radius:14px;background:var(--s1);border:1px solid var(--ln)}
.pperson:hover{border-color:var(--tx)}
.nav0{flex:none;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:20px;color:#fff;background:var(--fc,#111)}
.pperson b{display:block;font-size:16px}.pperson span{display:block;font-size:13px;color:var(--mut)}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}
.pcard{display:flex;flex-direction:column;background:var(--s1);border-radius:12px;overflow:hidden;border:1px solid var(--ln)}
.pi{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;display:block}
.pi.ph{display:grid;place-items:center;background:var(--s2);color:var(--mut);font-weight:700}
.pb{display:flex;flex-direction:column;gap:3px;padding:10px 12px 12px}
.pb .pw{font-size:12.5px;font-weight:800}.pcat{font-size:12px;color:var(--mut)}.pb b{font-size:14.5px;line-height:1.35}.pn2{font-size:12.5px;color:var(--mut)}
.vb{font-size:11.5px;color:#0a6b3a;font-weight:700}
.fit{font-size:12.5px;color:#0a6b3a;background:#eef8f2;border-radius:6px;padding:4px 7px;margin-top:3px}
@keyframes buyPulseS{50%{transform:scale(1.025)}}.pcard .pb .buy{animation-name:buyPulseS;transform-origin:center}.pcard .pb .buy:hover{transform:none}.pb .buy{align-self:stretch;justify-content:center;max-width:100%;white-space:normal;text-align:center;line-height:1.3;word-break:keep-all}@media(max-width:640px){.pb .buy{padding:8px 6px;font-size:12.5px}.pb .buy span{display:none}}
.phead{display:flex;gap:18px;align-items:center;margin-bottom:14px}.phead .nav0{width:72px;height:72px;font-size:28px}.phead h1{margin:0;font-size:clamp(28px,4vw,40px)}
.rg{font-size:16px;margin:18px 0 10px}.rg span{font-size:13px;color:var(--mut);font-weight:500}
.rbadge{display:inline-block;font-size:12px;font-weight:800;padding:2px 8px;border-radius:6px;background:var(--s2);margin-left:8px;vertical-align:middle}
.promos{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(260px,1fr);gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:18px 0 4px;scrollbar-width:none}
.promo{scroll-snap-align:start;display:flex;flex-direction:column;gap:6px;min-height:150px;padding:20px;border-radius:14px;color:#fff;justify-content:flex-end}
.promo span{font-size:12px;font-weight:800;opacity:.8}.promo b{font-size:22px;line-height:1.25}.promo em{font-style:normal;font-size:13.5px;opacity:.85}
@media(max-width:640px){.gtab{display:block;overflow-x:auto;font-size:14px}.gtab th,.gtab td{padding:7px 8px;word-break:keep-all}.gtab td:first-child,.gtab th:first-child{min-width:5em}}.armchk select{max-width:100%}.armchk{border:1px solid var(--ln2);border-radius:12px;padding:14px 16px;background:var(--s1);margin:8px 0 18px}.armchk label{display:block;margin:6px 0;font-size:15px}.armchk input,.armchk select{margin-left:6px;padding:4px 6px}.armchk button{margin-top:8px;padding:8px 16px;border-radius:8px;background:#111;color:#fff;border:0;font-weight:700}#ares p{margin:6px 0 0}
.gtab{border-collapse:collapse;width:100%;margin:8px 0 18px;font-size:15px}.gtab th,.gtab td{border:1px solid var(--ln2);padding:8px 10px;text-align:left}.gtab th{background:var(--s2)}
.guide{max-width:760px;font-size:16.5px;line-height:1.8}.guide h2{font-size:21px;margin:28px 0 8px}.guide p{margin:0 0 14px}
.srcb{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;padding:12px 16px;border-radius:12px;border:1px solid var(--ln2);background:var(--s1);margin:12px 0 18px;font-size:14px}
.srcb .st{font-weight:800;color:var(--ac)}.srcb a{text-decoration:underline;text-underline-offset:3px}.srcb .sd{color:var(--mut)}
"""



def _early_buys(body, buys, root):
    """결론 표 바로 뒤에 구매 버튼 묶음을 한 번 더 (본문 맨 아래까지 안 내려가도 되게)"""
    if not buys or '</table>' not in body:
        return body
    i = body.find('</table>') + len('</table>')
    if i > len(body) * 0.6:
        return body
    blk = ("<div class='qbuy'><p class='qbuy-h'>이 글의 제품, 쿠팡에서 바로 가격 확인</p><div class='pgrid'>"
           + ''.join(item_card(x, root) for x in buys[:4]) + "</div></div>")
    return body[:i] + blk + body[i:]

def _gn(x):
    return re.sub(r'[^0-9a-z가-힣]', '', (x or '').lower())


def _ghref(g, root):
    return f"{root}{'report/' if g.get('kind') == 'report' else 'compare/' if g['field'] == 'game' else 'pro/' + g['field'] + '/'}{g['slug']}/"


def guide_cards(slug, root, items=()):
    """이 사람의 장비를 근거로 쓴 가이드·비교 글 (GUIDES 의 refs) + 이 사람이 쓰는 모델을 다룬 비교·리포트 글(2026-12-21, 허브 앤 스포크) → 인물 페이지에서 연결"""
    L = sorted([g for g in GUIDES if (g['field'] in FIELD_ORDER or g.get('kind') == 'report') and any(r[0] == slug for r in g.get('refs', []))],
               key=lambda g: g.get('date', '2026-12-15'), reverse=True)
    ks = {_gn(it[3]) for it in items if len(it) > 3 and it[3]} | {_gn(it[1]) for it in items if len(it) > 1}
    ks.discard('')
    def score(g):
        s = 0
        if any(k.startswith(m) for m in g.get('match', []) for k in ks): s += 3   # 1:1 비교 글의 주인공 모델
        s += sum(1 for b in g.get('buys', []) if len(b) > 3 and _gn(b[3]) in ks)
        return s
    more = sorted([(score(g), g.get('date', ''), g) for g in GUIDES if g not in L], key=lambda x: (x[0], x[1]), reverse=True)
    L += [g for s, _d, g in more if s > 0]
    L = L[:6]
    if not L:
        return ''
    cards = ''.join(f"<a class='fcard' href='{_ghref(g, root)}' style='--fc:{FIELD_COLOR.get(g['field'], '#ff4d5a')}'><i>📘</i><b>{esc(g['title'].split(' — ')[0])}</b><span>{esc(g['title'].split(' — ')[-1])}</span></a>" for g in L)
    return f"<section class='sec'><div class='sec-h'><div><h2>이 장비를 다룬 가이드</h2><p>같은 모델을 비교하거나 프로 기록을 세어 본 글</p></div></div><div class='fcards'>{cards}</div></section>"


def pages(shell, write, root, origin):
    """페이지를 쓰고 (urls, search_rows, home_html) 반환"""
    fields = load_fields()
    for f in fields: f['people'].sort(key=lambda p: p.get('region') != 'kr')   # 국내 먼저(안정 정렬)
    urls, rows = [], []
    tabs = lambda cur: "<nav class='ptabs'>" + f"<a href='{root}pro/'{' class=on' if cur == '' else ''}>전체</a>" + ''.join(
        f"<a href='{root}pro/{f['field']}/'{' class=on' if cur == f['field'] else ''}>{esc(f['name'])}</a>" for f in fields) + "</nav>"
    for f in fields:
        fc = FIELD_COLOR.get(f['field'], '#111')
        fd = f['field']
        for p in f['people']:
            path = f"{root}pro/{fd}/{p['slug']}/"
            cards = ''.join(item_card(it, root) for it in p['items'])
            names = ', '.join(it[1] for it in p['items'][:4])
            body = (f"<main class='wrap' style='padding-top:28px'><div class='crumb'><a href='{root}'>홈</a> › <a href='{root}pro/'>프로가 쓰는 것</a> › <a href='{root}pro/{fd}/'>{esc(f['name'])}</a></div>"
                    f"<div class='phead'><span class='nav0' style='--fc:{fc}'>{initial(p)}</span><div><h1>{esc(p['name'])}<span class='ak'>{esc(p['en'])}</span></h1><p class='mut' style='margin:4px 0 0'>{esc(p['role'])}<span class='rbadge'>{'국내' if p.get('region') == 'kr' else '해외'}</span></p></div></div>"
                    f"<p class='psum'>{esc(p['summary'])}</p>{src_badge(p['src'])}{(f"<p class='mut'>⚠ 유튜브가 이 출처 영상에 「유료 프로모션 포함」 표시를 달았습니다({esc(p['paid_label'])} 확인). 이 표시만으로는 어떤 제품이 광고인지 알 수 없어, 아래 물건 메모의 협찬·제공 표기는 본인이 영상에서 말한 것만 옮겼습니다.</p>") if p.get('paid_label') else ''}<p class='mut'>정리 · 프로장비노트 편집팀 · 출처 확인일 {esc(p.get('checked', '2026-12-15'))} · 쿠팡 링크는 같은 모델 검색 결과로 연결되며 판매 상품의 세부 사양·세대는 다를 수 있습니다.</p>"
                    f"<section class='sec' style='padding-top:10px'><div class='sec-h'><div><h2>{esc(p['name'])}{ga(p['name'])} 쓴 장비 {len(p['items'])}가지</h2>{'<p>버튼을 누르면 쿠팡에서 같은 모델을 찾아볼 수 있어요</p>' if BUYMARK in cards else ''}</div></div><div class='pgrid'>{cards}</div></section>"
                    + (f"<section class='sec'><div class='sec-h'><div><h2>{esc(p.get('notes_h', '숫자로 보면'))}</h2></div></div><div class='panel'>" + ''.join(x if x.startswith('<div') else f"<p>{x}</p>" for x in p['notes']) + "</div></section>" if p.get('notes') else '')
                    + f"{guide_cards(p['slug'], root, p['items'])}<section class='sec'>{NOTICE}</section></main>")
            kind = {'streamer': '게이밍 장비', 'creator': '촬영·녹음 장비', 'desk': '책상·PC 장비', 'tech': '태블릿·전자기기'}.get(fd, '쓰는 장비')
            title = f"{p['name']}({p['en']}) {kind} — {', '.join(it[1] for it in p['items'][:2])} | 프로장비노트"
            desc = f"{p['name']} {p['role']}. {names} 등 {len(p['items'])}가지. 출처: {p['src']['outlet']} ({p['src']['date']})."
            write(path, shell(title, desc, path, body))
            urls.append(path)
            rows.append([path[len(root):], p['name'], p['en'] + ' ' + names, '', f['name'], p['role']])
        # 분야 페이지
        path = f"{root}pro/{fd}/"
        def _krpeople(k):   # 그 분야에 따로 등록된 국내 사람이 없으면, 같은 종류 물건을 밝힌 다른 분야 국내 사람
            o = {}
            for p, pf, _ in kr_pairs(fields, k) if k in KR_CAT else []: o.setdefault(p['slug'], dict(p, _f=pf))
            return list(o.values())
        pc = lambda p: f"<a class='pperson' href='{root}pro/{p.get('_f', fd)}/{p['slug']}/'><span class='nav0' style='--fc:{fc}'>{initial(p)}</span><div><b>{esc(p['name'])}</b><span>{esc(p['role'])}</span></div></a>"
        people = ''.join(f"<h3 class='rg'>{lbl} <span>{len(L)}명</span></h3><div class='plist'>{''.join(pc(p) for p in L)}</div>" for lbl, L in [('🇰🇷 국내', [p for p in f['people'] if p.get('region') == 'kr'] or _krpeople(fd)), ('🌍 해외', [p for p in f['people'] if p.get('region') != 'kr'])] if L)
        _krp = kr_pairs(fields, fd) if fd in KR_CAT else []
        krsec = ''
        if _krp:
            _krc = kr_cards(_krp, root, 24, 3 if fd == 'desk' else 2, KR_LEAD[fd]); _nk = len({p['slug'] for p, _, _ in _krp})
            krsec = (f"<section class='sec' id='krfirst' style='padding-top:6px'><div class='sec-h'><div><h2>국내에서 실제로 쓰는 {KR_NAME[fd]}</h2><p>국내 유튜버·스트리머·개발자 등 {_nk}명이 밝힌 것 · 받은 물건·협업 제품은 뺐어요</p></div></div><div class='pgrid'>"
                     + ''.join(item_card(it, root, p, pf) for p, pf, it in _krc) + "</div></section>" + kr_table(_krp, root))
        _own = {(p['slug'], it[1]) for p, _, it in _krp}
        _pairs = [(p, it) for p in f['people'] for it in p['items'] if (p['slug'], it[1]) not in _own and not (krsec and p.get('region') == 'kr')]   # 위에서 보여 준 국내 물건은 다시 싣지 않는다
        _pr = lambda it: float((CAPI.get((it + [''] * 4)[3]) or {}).get('p') or 0)
        _base = lambda it: re.sub(r'\s*\(.*?\)', '', it[0]).strip()   # '마우스 (2026-07)' → '마우스'
        _low, _seen = [], set()
        for p, it in sorted((x for x in _pairs if _pr(x[1])), key=lambda x: (x[0].get('region') != 'kr', _pr(x[1]))):   # 종류마다 조회가가 가장 낮은 것 하나
            if _base(it) in _seen or _pr(it) > 400000 or re.search('협업|협찬|받음|받은', ' '.join(map(str, it))): continue   # 협업·받은 물건은 위 상자에 올리지 않음
            _seen.add(_base(it)); _low.append((p, it))
            if len(_low) == 4: break
        if len(_low) < 2 or krsec: _low = []
        lowsec = (f"<section class='sec' style='padding-top:6px'><div class='sec-h'><div><h2>가격 부담이 적은 것부터</h2><p>아래 사람들이 실제로 쓰는 물건 중 종류마다 쿠팡 조회가가 가장 낮은 것 · 추천 순위나 판매량 순위가 아닙니다</p></div></div><div class='pgrid'>"
                  + ''.join(item_card(it, root, p, fd) for p, it in _low) + "</div></section>") if _low else ''
        _picked = {id(it) for _, it in _low}
        allc = ''.join(item_card(it, root, p, fd) for p, it in sorted((x for x in _pairs if id(x[1]) not in _picked), key=lambda x: (x[0].get('region') != 'kr', not _pr(x[1]), _pr(x[1]))))
        gl = [g for g in GUIDES if g['field'] == fd]
        gsec = (f"<section class='sec'><div class='sec-h'><div><h2>가이드</h2><p>실제로 쓰는 사람들의 장비로 정리한 고르는 법</p></div></div><div class='fcards'>" + ''.join(f"<a class='fcard' href='{root}pro/{fd}/{g['slug']}/' style='--fc:{fc}'><i>📘</i><b>{esc(g['title'].split(' — ')[0])}</b><span>{esc(g['title'].split(' — ')[-1])}</span></a>" for g in gl) + "</div></section>") if gl else ''
        # 2026-12-23 판매: /pro/creator/ 는 싼 물건이 모자라 가이드 14편이 첫 화면을 다 덮었음(GA4 평균 5초) → 처음 꾸리는 순서 4편만 위에, 나머지는 아래로
        _st = {'creator': [('youtube-gear-budget-guide', '1'), ('youtube-mic-guide', '2'), ('video-lighting-guide', '3'), ('youtube-camera-guide', '4')]}.get(fd)
        _gs = {g['slug']: g for g in gl}
        if not lowsec and _st and all(k in _gs for k, _ in _st):
            lowsec = (f"<section class='sec' style='padding-top:6px'><div class='sec-h'><div><h2>처음 꾸린다면 이 순서로</h2><p>예산을 정하고 마이크 → 조명 → 카메라 순으로 보세요 · 각 글에 실제 판매가와 고르는 기준이 있어요</p></div></div><div class='fcards'>"
                      + ''.join(f"<a class='fcard' href='{root}pro/{fd}/{k}/' style='--fc:{fc}'><i>{t}</i><b>{esc(_gs[k]['title'].split(' — ')[0])}</b><span>{esc(_gs[k]['title'].split(' — ')[-1])}</span></a>" for k, t in _st) + "</div></section>")
        # 2026-12-29 17:30: 이 사람들 자료를 모아 센 리포트(tools/report_streamer.py)로 가는 길
        _rep = (f"<p class='mut'>📊 모아서 보면: <a href='{root}report/korean-streamer-gear-vs-pro/'>한국 스트리머 39명 장비 집계 — PC 스트리머 넷 중 셋은 이어폰, 프로 기록과 다른 점</a></p>") if fd == 'streamer' else ''
        body = (f"<main class='wrap' style='padding-top:28px'>{tabs(fd)}<h1>{esc(f['title'])}</h1><p class='lead'>{esc(f['intro'])}</p>{_rep}{krsec}{lowsec or gsec}"
                f"<section class='sec' style='padding-top:6px'><div class='sec-h'><div><h2>인물별로 보기</h2><p>국내 먼저, 해외는 그 아래</p></div></div>{people}</section>"
                f"<section class='sec'><div class='sec-h'><div><h2>{'해외에서 쓰는 것' if krsec else '전체 물건'}</h2><p>{'해외 유튜버·개발자가 밝힌 물건' if krsec else '국내 먼저'} · 가격이 확인된 것은 낮은 순</p></div></div><div class='pgrid'>{allc}</div></section>{gsec if lowsec else ''}<section class='sec'>{NOTICE}</section></main>")
        # 목록 한 쪽에 구매 버튼이 100개 넘게 몰리던 것(스트리머 156개) → 앞쪽 40개만. 나머지는 사람 페이지에서 출처와 함께 본다(2026-12-23)
        _nb = [0]
        def _lim(m):
            _nb[0] += 1
            return m.group(0) if _nb[0] <= 40 else ''
        body = re.sub(r'<a\b[^>]*coupang\.com[^>]*>.*?</a>', _lim, body, flags=re.S)
        write(path, shell((f"{f['title']} | 프로장비노트" if '실제로 쓰는' in f['title'] else f"{f['title']} — 프로가 실제로 쓰는 것 | 프로장비노트"), f"{f['intro'][:140]}", path, body))
        urls.append(path)
        rows.append([path[len(root):], f['title'], f['name'], '', '분야', ''])
    # 가이드 글
    byslug = {(f['field'], p['slug']): (p, f['field']) for f in fields for p in f['people']}
    allp = {p['slug']: (p, f['field']) for f in fields for p in f['people']}
    for g in GUIDES:
        fd = g['field']
        if g.get('kind') == 'report':   # 선수 기록 집계 리포트 → /report/<slug>/
            path = f"{root}report/{g['slug']}/"
            rel = ''.join(f"<a href='{root}{u}'>{esc(t)}</a>" for u, t in g['links'])
            body = (f"<main class='wrap' style='padding-top:28px'><div class='crumb'><a href='{root}'>홈</a> › <a href='{root}trend/'>장비 트렌드</a> › 데이터 리포트</div>"
                    f"<article class='guide'><h1>{esc(g['title'])}</h1><p class='mut'>데이터 리포트 · 프로장비노트 편집팀 · {g['date']}</p>{_early_buys(g['body'], g['buys'], root)}</article>"
                    + (f"<section class='sec'><div class='sec-h'><div><h2>이 글에서 다룬 제품 찾아보기</h2><p>버튼을 누르면 쿠팡에서 같은 모델을 찾아볼 수 있어요</p></div></div><div class='pgrid'>{''.join(item_card(x, root) for x in g['buys'])}</div></section>" if g['buys'] else '')
                    + f"<section class='sec'><div class='chips'>{rel}</div></section><section class='sec'>{NOTICE}</section></main>")
            ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['desc'], "datePublished": g['date'] + "T09:00:00+09:00",
                   "author": {"@type": "Organization", "name": "프로장비노트 편집팀", "url": f"{origin}{root}about/"}, "mainEntityOfPage": origin + path, "image": origin + root + "og.png"}]
            write(path, shell(f"{g['title']} | 프로장비노트", g['desc'], path, body, ld=ld, keywords=g.get('kw', '')))
            urls.append(path)
            rows.append([path[len(root):], g['title'].split(' — ')[0], g['desc'][:60], '', '데이터', ''])
            continue
        if fd == 'game':   # 게임 장비 1:1 비교 글 → /compare/<slug>/
            path = f"{root}compare/{g['slug']}/"
            a, b = g['ko']
            others = ''.join(f"<a href='{root}compare/{o['slug']}/'>{esc(o['ko'][0])} vs {esc(o['ko'][1])}</a>" for o in GUIDES if o['field'] == 'game' and o.get('kind') != 'report' and o is not g)
            body = (f"<main class='wrap' style='padding-top:28px'><div class='crumb'><a href='{root}'>홈</a> › <a href='{root}compare/'>장비 비교</a> › {esc(a)} vs {esc(b)}</div>"
                    f"<article class='guide'><h1>{esc(g['title'])}</h1><p class='mut'>글 · 프로장비노트 편집팀 · {g['date']}</p>{_early_buys(g['body'], g['buys'], root)}</article>"
                    f"<section class='sec'><div class='sec-h'><div><h2>이 글에서 다룬 제품 찾아보기</h2><p>버튼을 누르면 쿠팡에서 같은 모델을 찾아볼 수 있어요</p></div></div><div class='pgrid'>{''.join(item_card(x, root) for x in g['buys'])}</div></section>"
                    f"<section class='sec'><div class='chips'>{others}<a href='{root}compare/'>다른 장비 비교</a><a href='{root}best/{g['slot']}/'>프로 {'마우스' if g['slot'] == 'mouse' else '키보드' if g['slot'] == 'keyboard' else '마우스패드' if g['slot'] == 'pad' else '모니터'} 순위</a></div></section><section class='sec'>{NOTICE}</section></main>")
            ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['desc'], "datePublished": g['date'] + "T09:00:00+09:00",
                   "author": {"@type": "Organization", "name": "프로장비노트 편집팀", "url": f"{origin}{root}about/"}, "mainEntityOfPage": origin + path, "image": origin + root + "og.png"}]
            write(path, shell(f"{g['title']} | 프로장비노트", g['desc'], path, body, ld=ld, keywords=f"{a} vs {b}, {a} {b} 비교, {a} 차이, {b} 차이"))
            urls.append(path)
            rows.append([path[len(root):], f"{a} vs {b} 비교", g['desc'][:60], '', '비교', ''])
            continue
        if fd not in {f['field'] for f in fields}:
            continue
        fname = [f['name'] for f in fields if f['field'] == fd][0]
        cards, seen = [], set()
        for ps, nm in g['refs']:
            if ps not in allp:
                continue
            p, pf = allp[ps]
            for it in p['items']:
                if (not nm or nm.split()[0] in it[1] or nm in it[1]) and (ps, it[1]) not in seen:
                    seen.add((ps, it[1])); cards.append(item_card(it, root, p, pf))
                    if not nm or len([c for c in seen if c[0] == ps]) >= 2:
                        break
        if g['slug'] in GUIDE_CAT:
            _have = {c[1] for c in seen}
            cards = [item_card(it, root, p, pf) for p, pf, it in kr_cards(kr_pairs(fields, None, GUIDE_CAT[g['slug']]), root, 6, 9) if it[1] not in _have] + cards
        path = f"{root}pro/{fd}/{g['slug']}/"
        body = (f"<main class='wrap' style='padding-top:28px'><div class='crumb'><a href='{root}'>홈</a> › <a href='{root}pro/'>프로가 쓰는 것</a> › <a href='{root}pro/{fd}/'>{esc(fname)}</a></div>"
                f"<article class='guide'><h1>{esc(g['title'])}</h1><p class='mut'>글 · 프로장비노트 편집팀 · {g.get('date', '2026-12-15')}</p>{_early_buys(g['body'], g.get('buys', []), root)}</article>"
                + (f"<section class='sec'><div class='sec-h'><div><h2>이 글에서 다룬 제품 찾아보기</h2><p>쿠팡에서 같은 종류의 제품을 비교해 보세요</p></div></div><div class='pgrid'>{''.join(item_card(b, root) for b in g.get('buys', []))}</div></section>" if g.get('buys') else '')
                + (f"<section class='sec'><div class='sec-h'><div><h2>실제로 쓰는 사람과 장비</h2><p>국내 먼저 · 본인 영상·글·인터뷰에서 확인한 것</p></div></div><div class='pgrid'>{''.join(cards)}</div></section>" if cards else '')
                + f"<section class='sec'>{NOTICE}</section></main>")
        write(path, shell(f"{g['title']} | 프로장비노트", g['desc'], path, body))
        urls.append(path)
        rows.append([path[len(root):], g['title'].split(' — ')[0], g['desc'][:60], '', '가이드', ''])
    # 허브
    path = f"{root}pro/"
    fcards = ''.join(f"<a class='fcard' href='{root}pro/{f['field']}/' style='--fc:{FIELD_COLOR.get(f['field'], '#111')}'><i>{esc(f['name'][0])}</i><b>{esc(f['name'])}</b><span>국내 {len({p['slug'] for p, _, _ in kr_pairs(fields, f['field'])}) if f['field'] in KR_CAT else sum(p.get('region') == 'kr' for p in f['people'])}명</span></a>" for f in fields)
    body = (f"<main class='wrap' style='padding-top:28px'>{tabs('')}<h1>프로가 실제로 쓰는 것</h1><p class='lead'>국내 스트리머·유튜버·개발자와 프로게이머가 쓴다고 확인된 게임 장비, 촬영·녹음 장비, 책상 장비, 전자기기를 출처와 함께 모았습니다. 국내 사람을 먼저, 해외는 그 뒤에 보여 드립니다.</p>"
            f"<section class='sec' style='padding-top:6px'><div class='fcards'><a class='fcard' href='{root}' style='--fc:#ff4d5a'><i>게</i><b>게임</b><span>프로게이머 장비</span></a>{fcards}</div></section>"
            + ''.join(f"<section class='sec'><div class='sec-h'><div><h2>{esc(f['name'])}</h2><p>{len(f['people'])}명 · 물건 {sum(len(p['items']) for p in f['people'])}개 · 출처 확인</p></div><a class='more' href='{root}pro/{f['field']}/'>전체 →</a></div><div class='chips'>"
                      + ''.join(f"<a href='{root}pro/{f['field']}/{p['slug']}/'>{esc(p['name'])} · {esc(p['role'])} · {len(p['items'])}개</a>" for p in f['people']) + "</div></section>" for f in fields if f['people'])
            + f"<section class='sec'>{NOTICE}</section></main>")
    write(path, shell("프로가 실제로 쓰는 것 — 게임·유튜버·데스크·전자기기 | 프로장비노트", "프로게이머·유튜버·개발자가 실제로 쓰는 게임 장비, 촬영 장비, 책상 장비, 전자기기를 출처와 함께 정리.", path, body))
    urls.append(path)
    # 첫 화면 블록
    _hk = [x for k in ('creator', 'desk', 'tech') for x in kr_cards([y for y in kr_pairs(fields, k) if _pic(y[2]) and (_price(y[2]) or LINKS.get(_q(y[2])))], root, {'creator': 5, 'desk': 4, 'tech': 1}[k], 2 if k == 'desk' else 1, KR_LEAD[k])]
    _hc, _nb = [], set()   # 첫 화면 구매 버튼은 분야마다 1개
    for p, fd, it in _hk:
        c = item_card(it, root, p, fd)
        if fd in _nb: c = re.sub(r'<a class="buy".*?</a>', '', c, flags=re.S)
        elif 'class="buy"' in c: _nb.add(fd)
        _hc.append(c)
    home = (f"<section class='sec' id='krfields'><div class='sec-h'><div><h2>국내 유튜버·스트리머의 마이크·의자·책상</h2><p>본인 영상과 글에서 밝힌 것만 · 받은 물건은 뺐어요</p></div><a class='more' href='{root}pro/'>전체 분야 →</a></div>"
            f"<div class='ptabs'>{''.join(f'<a href={chr(39)}{root}pro/{f["field"]}/{chr(39)}>{esc(f["name"])}</a>' for f in fields)}</div>"
            f"<div class='hx-grid hx-ppl'>{''.join(_hc)}</div></section>")
    for fd in ARCHIVED:
        try:
            d = json.load(open(os.path.join(HERE, 'data', 'pros_archive', fd + '.json'), encoding='utf-8'))
        except Exception:
            continue
        for old in [f"{root}pro/{fd}/"] + [f"{root}pro/{fd}/{p['slug']}/" for p in d['people']]:
            to = f"{root}pro/"
            write(old, f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>프로장비노트</title><meta name="robots" content="noindex"><link rel="canonical" href="{origin}{to}"><meta http-equiv="refresh" content="0;url={to}"></head><body><a href="{to}">프로가 쓰는 것으로 이동</a></body></html>')
    return urls, rows, home
