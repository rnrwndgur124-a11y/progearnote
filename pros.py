# 프로가 쓰는 것: 분야별(골프·책·…) 인물 → 물건 → 출처 → 쿠팡
import json, os, glob, html

HERE = os.path.dirname(os.path.abspath(__file__))
FIELD_ORDER = ['golf', 'books', 'sports', 'beauty', 'fashion', 'study', 'creator', 'work', 'music']
FIELD_COLOR = {'golf': '#1f8a4c', 'books': '#7a4ce0', 'sports': '#e05a1f', 'beauty': '#e0467a', 'fashion': '#222', 'study': '#1f6fe0', 'creator': '#e0a21f', 'work': '#0f8f9a', 'music': '#b8325a'}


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


LINKS = _load('pros_links.json')   # 검색어 -> link.coupang.com
IMGS = _load('pros_img.json')      # 검색어 -> 상품 이미지


def ga(name):
    c = name.rstrip(' )')[-1:] if name else ''
    if '가' <= c <= '힣':
        return '이' if (ord(c) - 0xAC00) % 28 else '가'
    return '이(가)'


def initial(p):
    return esc((p['name'] or '?')[0])


def buy_btn(q):
    u = LINKS.get(q)
    if not u:
        return ''
    return f'<a class="buy" href="{esc(u)}" target="_blank" rel="sponsored nofollow noopener">🛒 쿠팡 가격 보기<span aria-hidden="true">↗</span></a>'


def item_card(it, root, person=None, field=None):
    cat, name, note, q, fit = (it + ['', '', '', '', ''])[:5]
    img = IMGS.get(q)
    pic = f"<img class='pi' src='{esc(img)}' alt='{esc(name)}' loading='lazy' referrerpolicy='no-referrer'>" if img else f"<div class='pi ph'>{esc(cat)}</div>"
    who = (f"<a class='pw' href='{root}pro/{field}/{person['slug']}/'>{esc(person['name'])}</a><span class='vb'>✔ 실사용 출처 · {esc(person['src']['date'][:7])}</span>") if person else ''
    return f"<div class='pcard'>{pic}<div class='pb'>{who}<span class='pcat'>{esc(cat)}</span><b>{esc(name)}</b>{f'<span class=pn2>{esc(note)}</span>' if note else ''}{f'<span class=fit>👤 {esc(fit)}</span>' if fit else ''}{buy_btn(q)}</div></div>"


def src_badge(s):
    return (f"<div class='srcb'><span class='st'>출처 · {esc(s['type'])}</span><a href='{esc(s['url'])}' target='_blank' rel='noopener nofollow'>{esc(s['outlet'])} ↗</a>"
            f"<span class='sd'>{esc(s['date'])}</span></div>")


PROMOS = [('golf', 'PGA 우승자의 골프백', '셰플러·매킬로이·김주형이 우승할 때 든 클럽', '#0f5132'),
          ('books', '억만장자가 읽은 책', '빌 게이츠·머스크·버핏이 직접 추천', '#3b1f7a'),
          ('sports', '세계 1등이 신는 신발', '손흥민 축구화부터 킵초게 마라톤화까지', '#7a2e0f'),
          ('creator', '2천만 유튜버의 책상', 'MKBHD가 10년 쓴 의자·스피커', '#111111')]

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
.pb .buy{align-self:flex-start}
.phead{display:flex;gap:18px;align-items:center;margin-bottom:14px}.phead .nav0{width:72px;height:72px;font-size:28px}.phead h1{margin:0;font-size:clamp(28px,4vw,40px)}
.rg{font-size:16px;margin:18px 0 10px}.rg span{font-size:13px;color:var(--mut);font-weight:500}
.rbadge{display:inline-block;font-size:12px;font-weight:800;padding:2px 8px;border-radius:6px;background:var(--s2);margin-left:8px;vertical-align:middle}
.promos{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(260px,1fr);gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:18px 0 4px;scrollbar-width:none}
.promo{scroll-snap-align:start;display:flex;flex-direction:column;gap:6px;min-height:150px;padding:20px;border-radius:14px;color:#fff;justify-content:flex-end}
.promo span{font-size:12px;font-weight:800;opacity:.8}.promo b{font-size:22px;line-height:1.25}.promo em{font-style:normal;font-size:13.5px;opacity:.85}
.srcb{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;padding:12px 16px;border-radius:12px;border:1px solid var(--ln2);background:var(--s1);margin:12px 0 18px;font-size:14px}
.srcb .st{font-weight:800;color:var(--ac)}.srcb a{text-decoration:underline;text-underline-offset:3px}.srcb .sd{color:var(--mut)}
"""


def pages(shell, write, root, origin):
    """페이지를 쓰고 (urls, search_rows, home_html) 반환"""
    fields = load_fields()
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
                    f"<p class='psum'>{esc(p['summary'])}</p>{src_badge(p['src'])}<p class='mut'>정리 · 프로장비노트 편집팀 · 출처 확인일 {esc(p.get('checked', '2026-12-15'))} · 쿠팡 링크는 같은 모델 검색 결과로 연결되며 판매 상품의 세부 사양(로프트·샤프트·판본)은 다를 수 있습니다.</p>"
                    f"<section class='sec' style='padding-top:10px'><div class='sec-h'><div><h2>{esc(p['name'])}{ga(p['name'])} {'추천한 책' if fd == 'books' else '쓴 것'} {len(p['items'])}가지</h2><p>버튼을 누르면 쿠팡에서 같은 모델을 찾아볼 수 있어요</p></div></div><div class='pgrid'>{cards}</div></section>"
                    f"<section class='sec'>{NOTICE}</section></main>")
            kind = {'golf': '골프 클럽·볼', 'books': '추천 책', 'sports': '신발·장비', 'creator': '책상·촬영 장비'}.get(fd, '쓰는 물건')
            title = f"{p['name']}({p['en']}) {kind} — {', '.join(it[1] for it in p['items'][:2])} | 프로장비노트"
            desc = f"{p['name']} {p['role']}. {names} 등 {len(p['items'])}가지. 출처: {p['src']['outlet']} ({p['src']['date']})."
            write(path, shell(title, desc, path, body))
            urls.append(path)
            rows.append([path[len(root):], p['name'], p['en'] + ' ' + names, '', f['name'], p['role']])
        # 분야 페이지
        path = f"{root}pro/{fd}/"
        pc = lambda p: f"<a class='pperson' href='{root}pro/{fd}/{p['slug']}/'><span class='nav0' style='--fc:{fc}'>{initial(p)}</span><div><b>{esc(p['name'])}</b><span>{esc(p['role'])}</span></div></a>"
        people = ''.join(f"<h3 class='rg'>{lbl} <span>{len(L)}명</span></h3><div class='plist'>{''.join(pc(p) for p in L)}</div>" for lbl, L in [('🇰🇷 국내', [p for p in f['people'] if p.get('region') == 'kr']), ('🌍 해외', [p for p in f['people'] if p.get('region') != 'kr'])] if L)
        allc = ''.join(item_card(it, root, p, fd) for p in f['people'] for it in p['items'])
        body = (f"<main class='wrap' style='padding-top:28px'>{tabs(fd)}<h1>{esc(f['title'])}</h1><p class='lead'>{esc(f['intro'])}</p>"
                f"<section class='sec' style='padding-top:6px'><div class='sec-h'><div><h2>인물별로 보기</h2><p>국내·해외로 나눠 봤어요</p></div></div>{people}</section>"
                f"<section class='sec'><div class='sec-h'><div><h2>전체 물건</h2><p>누가 썼는지와 함께</p></div></div><div class='pgrid'>{allc}</div></section><section class='sec'>{NOTICE}</section></main>")
        write(path, shell(f"{f['title']} — 프로가 실제로 쓰는 것 | 프로장비노트", f"{f['intro'][:140]}", path, body))
        urls.append(path)
        rows.append([path[len(root):], f['title'], f['name'], '', '분야', ''])
    # 허브
    path = f"{root}pro/"
    fcards = ''.join(f"<a class='fcard' href='{root}pro/{f['field']}/' style='--fc:{FIELD_COLOR.get(f['field'], '#111')}'><i>{esc(f['name'][0])}</i><b>{esc(f['name'])}</b><span>{len(f['people'])}명 · {sum(len(p['items']) for p in f['people'])}개</span></a>" for f in fields)
    body = (f"<main class='wrap' style='padding-top:28px'>{tabs('')}<h1>프로가 실제로 쓰는 것</h1><p class='lead'>게이머·골퍼·세계적 대가까지, 그 사람들이 직접 쓰거나 추천한 물건을 출처와 함께 모았습니다. 출처가 확인된 것만 올립니다.</p>"
            f"<section class='sec' style='padding-top:6px'><div class='fcards'><a class='fcard' href='{root}' style='--fc:#ff4d5a'><i>게</i><b>게임</b><span>프로게이머 장비</span></a>{fcards}</div></section><section class='sec'>{NOTICE}</section></main>")
    write(path, shell("프로가 실제로 쓰는 것 — 골프·책·게임 분야별 | 프로장비노트", "프로 골퍼, 세계적 대가, 프로게이머가 실제로 쓰거나 추천한 물건을 출처와 함께 정리.", path, body))
    urls.append(path)
    # 첫 화면 블록
    ppl = [(p, f['field']) for f in fields for p in f['people']]
    feat = [(p, fd, p['items'][i]) for i in range(3) for p, fd in ppl if i < len(p['items'])][:16]
    have = {f['field'] for f in fields}
    promos = ''.join(f"<a class='promo' href='{root}pro/{k}/' style='background:{c}'><span>기획전</span><b>{esc(t)}</b><em>{esc(d)}</em></a>" for k, t, d, c in PROMOS if k in have)
    home = (f"<div class='promos'>{promos}</div><section class='sec'><div class='sec-h'><div><h2>프로가 실제로 쓰는 것</h2><p>골퍼·대가 분야 새로 열림 · 출처 확인된 것만</p></div><a class='more' href='{root}pro/'>전체 분야 →</a></div>"
            f"<div class='fcards' style='margin-bottom:16px'><a class='fcard' href='{root}#games' style='--fc:#ff4d5a'><i>게</i><b>게임</b><span>프로게이머 7천여 명</span></a>{fcards}</div>"
            f"<div class='pgrid'>{''.join(item_card(it, root, p, fd) for p, fd, it in feat)}</div></section>")
    return urls, rows, home
