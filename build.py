"""프로장비노트 정적 사이트 생성기.
data/players.json (리퀴피디아 Hardware table 수집본) -> OUT 폴더에 index, 선수 페이지, 도구, 사이트맵을 만든다."""
import json, os, re, sys, html, datetime, collections, shutil

OUT = sys.argv[1] if len(sys.argv) > 1 else '_site'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'players.json')
SITE = '프로장비노트'
ORIGIN = 'https://progearnote.com'
ROOT = '/'
BASE = ORIGIN + ROOT
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
GAMES = {'valorant': '발로란트', 'counterstrike': 'CS2', 'overwatch': '오버워치 2'}
GAME_SHORT = {'valorant': 'val', 'counterstrike': 'cs', 'overwatch': 'ow'}
SLOTS = [('mouse', '마우스'), ('keyboard', '키보드'), ('pad', '마우스패드'), ('headset', '헤드셋'), ('monitor', '모니터')]
COUNTRY_KO = {'South Korea': '대한민국', 'Korea': '대한민국', 'Japan': '일본', 'China': '중국', 'Taiwan': '대만', 'United States': '미국',
  'Canada': '캐나다', 'Brazil': '브라질', 'France': '프랑스', 'Germany': '독일', 'United Kingdom': '영국', 'Russia': '러시아', 'Ukraine': '우크라이나',
  'Denmark': '덴마크', 'Sweden': '스웨덴', 'Finland': '핀란드', 'Norway': '노르웨이', 'Poland': '폴란드', 'Spain': '스페인', 'Turkey': '튀르키예',
  'Philippines': '필리핀', 'Indonesia': '인도네시아', 'Thailand': '태국', 'Vietnam': '베트남', 'Singapore': '싱가포르', 'Australia': '호주',
  'Argentina': '아르헨티나', 'Chile': '칠레', 'Mexico': '멕시코', 'Belgium': '벨기에', 'Netherlands': '네덜란드', 'Czech Republic': '체코',
  'Lithuania': '리투아니아', 'Latvia': '라트비아', 'Estonia': '에스토니아', 'Kazakhstan': '카자흐스탄', 'Israel': '이스라엘', 'Portugal': '포르투갈',
  'Italy': '이탈리아', 'Hong Kong': '홍콩', 'Malaysia': '말레이시아', 'Mongolia': '몽골', 'Slovakia': '슬로바키아', 'Bosnia and Herzegovina': '보스니아',
  'Serbia': '세르비아', 'Hungary': '헝가리', 'Romania': '루마니아', 'Bulgaria': '불가리아', 'Croatia': '크로아티아', 'Switzerland': '스위스',
  'Austria': '오스트리아', 'Ireland': '아일랜드', 'New Zealand': '뉴질랜드', 'Saudi Arabia': '사우디아라비아', 'Morocco': '모로코', 'Uzbekistan': '우즈베키스탄'}

esc = lambda s: html.escape(str(s or ''), quote=True)
LINKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coupang.json')
DISCLOSURE = '이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.'

def norm(full):
    s = (full or '').lower()
    s = re.sub(r'zowie by benq|benq zowie|zowie benq', 'zowie', s)
    s = s.replace('logitech g pro superlight', 'logitech g pro x superlight').replace('logitech pro x superlight', 'logitech g pro x superlight')
    s = re.sub(r'\b(wireless gaming headset|gaming headset|gaming mouse|gaming keyboard)\b', '', s)
    return re.sub(r'[^a-z0-9+]', '', s)

try:
    LINKS = {norm(k): v for k, v in json.load(open(LINKS_FILE, encoding='utf-8')).items()}
except FileNotFoundError:
    LINKS = {}

def buy(full, small=False):
    u = LINKS.get(norm(full))
    if not u:
        return ''
    return f' <a class="buy{" sm" if small else ""}" href="{esc(u)}" target="_blank" rel="sponsored nofollow noopener">쿠팡에서 보기</a>'

def clean(v):
    v = re.sub(r'<!--.*?-->', '', v or '', flags=re.S)
    v = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r'\{\{[^{}]*\}\}', '', v)
    v = re.sub(r'<[^>]+>', '', v)
    v = re.sub(r"'''?", '', v)
    return re.sub(r'\s+', ' ', v).strip()

def slug(s):
    s = re.sub(r'[^0-9A-Za-z]+', '-', s).strip('-').lower()
    return s or 'player'

def load():
    raw = json.load(open(DATA, encoding='utf-8'))
    players, seen = [], set()
    for game, rows in raw.items():
        if game not in GAMES:
            continue
        for r in rows:
            hw = r.get('hw') or {}
            gear = {}
            for k, _ in SLOTS:
                b, m, d = clean(hw.get(f'{k}-brand')), clean(hw.get(f'{k}-model')), clean(hw.get(f'{k}-desc'))
                if m or b:
                    gear[k] = {'brand': b, 'model': m, 'desc': d, 'full': f'{b} {m}'.strip()}
            if len(gear) < 2:
                continue
            rr = clean(hw.get('refresh-rate'))
            w, h = clean(hw.get('w')), clean(hw.get('h'))
            pid = clean(r.get('id')) or r['t']
            s = slug(r['t'])
            key = (game, s)
            if key in seen:
                continue
            seen.add(key)
            country = clean(r.get('country'))
            players.append({
                'game': game, 'slug': s, 'title': r['t'], 'id': pid,
                'ko': clean(r.get('lid')), 'name': clean(r.get('name')), 'rom': clean(r.get('rom')),
                'country': country, 'kr': country in ('South Korea', 'Korea'),
                'status': clean(r.get('status')) or 'Active', 'team': clean(r.get('team')),
                'gear': gear, 'refresh': rr, 'res': f'{w}x{h}' if w and h else '',
                'date': clean(hw.get('date')),
                'src': f'https://liquipedia.net/{game}/' + r['t'].replace(' ', '_'),
            })
    return players

def page_worthy(p):
    # 얇은 페이지를 만들지 않는다: 한국 선수, 또는 활동 중이면서 장비 3칸 이상
    yr = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
    return p['kr'] or (p['status'].lower() == 'active' and len(p['gear']) >= 3 and yr >= 2022)

def age_note(p):
    yr = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
    if not yr:
        return "<div class='box' style='border-left:4px solid var(--red)'>이 선수 장비 정보는 확인 날짜가 없습니다. 지금 쓰는 장비와 다를 수 있어요.</div>"
    if yr <= int(TODAY[:4]) - 2:
        return f"<div class='box' style='border-left:4px solid var(--red)'>{yr}년에 확인된 정보입니다. 시간이 꽤 지나서 지금은 다른 장비를 쓸 수 있어요.</div>"
    return ''

def url(p):
    return f"{ROOT}{GAME_SHORT[p['game']]}/{p['slug']}/"

def disp(p):
    return f"{p['id']}" + (f" ({p['ko']})" if p['ko'] and p['ko'] != p['id'] else '')

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#101114);--ink:light-dark(#121316,#eef0f3);--sub:light-dark(#5b5f68,#a3a8b2);--line:light-dark(#e3e5e9,#2a2d33);--card:light-dark(#fff,#17191d);--soft:light-dark(#f5f6f8,#16181c);--stage:#15171b;--red:#e5322d}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Noto Sans KR",system-ui,sans-serif;word-break:keep-all;overflow-wrap:break-word;overflow-x:clip}
a{color:inherit}
.wrap{max-width:1100px;margin:0 auto;padding:0 max(4vw,16px)}
header.top{background:var(--stage);color:#fff}
header.top .wrap{display:flex;gap:16px;align-items:center;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}
.logo{font-family:"Black Han Sans",sans-serif;font-size:22px;text-decoration:none;color:#fff}
.logo b{color:var(--red);font-weight:400}
nav.m{display:flex;gap:14px;flex-wrap:wrap;margin-left:auto;font-size:15px}
nav.m a{text-decoration:none;opacity:.85;padding:6px 0}nav.m a:hover{opacity:1}
.hero{background:var(--stage);color:#fff;padding:28px 0 36px}
h1{font-size:clamp(28px,4.2vw,44px);line-height:1.12;margin:0 0 10px;font-weight:900;text-wrap:balance}
h2{font-size:clamp(21px,2.6vw,28px);line-height:1.2;margin:34px 0 12px;font-weight:900}
.lead{color:#c4c8d0;margin:0 0 18px;max-width:680px}
.sub{color:var(--sub);font-size:14px}
.search input{width:100%;font:inherit;font-size:17px;padding:14px 16px;border-radius:12px;border:2px solid #3a3e46;background:#0d0e11;color:#fff;min-height:52px}
.search input:focus{outline:none;border-color:var(--red)}
#res{display:grid;gap:8px;margin-top:10px}
#res a{display:block;background:#1f2228;border-radius:10px;padding:10px 14px;text-decoration:none}
#res a:hover{background:#2a2e35}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.chip{font:inherit;font-size:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:8px 14px;min-height:40px;text-decoration:none;display:inline-flex;align-items:center}
.hero .chip{background:transparent;color:#e7e9ee;border-color:#3a3e46}
.chip:hover{border-color:var(--red)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.pc{border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--card);text-decoration:none;display:block}
.pc:hover{border-color:var(--red)}
.pc b{font-size:17px}.pc span{display:block;color:var(--sub);font-size:14px}
table{width:100%;border-collapse:collapse;margin:8px 0}
th,td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{width:7.5em;color:var(--sub);font-weight:500}
td .m{font-weight:700;font-size:17px}
.bar{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;font-size:15px;margin-bottom:10px}
.bar .tr{grid-column:1/-1;height:9px;background:var(--line);border-radius:6px;overflow:hidden}
.bar .tr i{display:block;height:100%;background:var(--red)}
.bar .c{color:var(--sub);white-space:nowrap}
.rows{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
.box{background:var(--soft);border-radius:14px;padding:16px 18px;margin:16px 0}
.src{font-size:14px;color:var(--sub)}
.badge{display:inline-block;font-size:13px;padding:2px 9px;border-radius:6px;background:var(--soft);border:1px solid var(--line);margin-right:6px}
footer{background:var(--stage);color:#b9bec7;font-size:14px;margin-top:48px;padding:28px 0}
footer a{color:#fff}
.calc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:24px;align-items:start}
.calc label{display:block;font-size:14px;color:var(--sub);margin:10px 0 4px}
.calc input,.calc select{font:inherit;font-size:16px;padding:12px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);width:100%;min-height:48px}
.out{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.out>div{background:var(--soft);border-radius:12px;padding:12px 14px}
.out .v{font-size:clamp(24px,3.2vw,34px);font-weight:900;white-space:nowrap}
a.buy{display:inline-flex;align-items:center;min-height:36px;padding:4px 12px;margin-top:6px;border-radius:8px;background:var(--red);color:#fff;font-size:14px;font-weight:700;text-decoration:none;white-space:nowrap}
a.buy.sm{min-height:28px;padding:2px 9px;font-size:13px;margin:0}
.disc{font-size:13px;color:var(--sub);background:var(--soft);border-bottom:1px solid var(--line);padding:8px 0}
.crumb{font-size:14px;color:#9aa0aa;margin-bottom:8px}.crumb a{color:#c4c8d0}
@media(max-width:700px){.calc{grid-template-columns:minmax(0,1fr)}nav.m{margin-left:0;width:100%}th{width:6em}}
"""

def shell(title, desc, path, body, extra_head='', ld=None):
    canon = ORIGIN + path
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{esc(canon)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canon)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<link rel="icon" href="{ROOT}favicon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{ROOT}style.css">{extra_head}{ldj}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="{ROOT}">프로장비<b>노트</b></a>
<nav class="m"><a href="{ROOT}val/">발로란트</a><a href="{ROOT}cs/">CS2</a><a href="{ROOT}ow/">오버워치 2</a><a href="{ROOT}sens/">감도 변환기</a></nav></div></header>
{('<div class="disc"><div class="wrap">' + DISCLOSURE + '</div></div>') if 'class="buy' in body else ''}
{body}
<footer><div class="wrap">프로장비노트는 프로게이머 장비를 한국어로 정리하는 비공식 팬 사이트입니다. 선수 장비 정보 출처: <a href="https://liquipedia.net/">Liquipedia</a> (CC BY-SA 3.0), 확인 날짜를 선수마다 표시합니다.<br>
<a href="{ROOT}about/">사이트 소개</a> · <a href="{ROOT}privacy/">개인정보처리방침</a> · <a href="{ROOT}terms/">이용약관</a> · <a href="{ROOT}contact/">문의</a></div></footer>
</body></html>"""

def write(path, content):
    rel = path[len(ROOT):] if path.startswith(ROOT) else path.lstrip('/')
    full = os.path.join(OUT, rel)
    if not rel or full.endswith('/') or not os.path.splitext(full)[1]:
        full = os.path.join(full, 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

def gear_counts(ps, slot):
    c, nm = collections.Counter(), {}
    for p in ps:
        g = p['gear'].get(slot)
        if g and g['full']:
            k = norm(g['full']); c[k] += 1
            nm.setdefault(k, collections.Counter())[g['full']] += 1
    return collections.Counter({nm[k].most_common(1)[0][0]: v for k, v in c.items()})

def bars(c, total, n=5):
    out = []
    for name, v in c.most_common(n):
        out.append(f'<div class="bar"><span>{esc(name)}{buy(name, True)}</span><span class="c">{v}명</span><span class="tr"><i style="width:{round(v/total*100) if total else 0}%"></i></span></div>')
    return ''.join(out)

def player_page(p, by_mouse, teammates):
    g = GAMES[p['game']]
    nm = disp(p)
    mouse = p['gear'].get('mouse', {}).get('full', '')
    title = f"{p['ko'] or p['id']} 마우스·키보드·모니터 — {g} {p['id']} 장비 ({SITE})"
    desc = f"{g} 선수 {nm}" + (f"({p['team']})" if p['team'] else '') + " 장비: " + ', '.join(f"{l} {p['gear'][k]['full']}" for k, l in SLOTS if k in p['gear'])[:150] + f". 확인 날짜 {p['date'] or '미상'}."
    rows = []
    for k, l in SLOTS:
        if k in p['gear']:
            x = p['gear'][k]
            extra = f" <span class='sub'>{esc(x['desc'])}</span>" if x['desc'] else ''
            if k == 'monitor' and (p['refresh'] or p['res']):
                extra += f"<br><span class='sub'>{esc(p['res'])} {esc(p['refresh'] + 'Hz' if p['refresh'] else '')}</span>"
            rows.append(f"<tr><th>{l}</th><td><span class='m'>{esc(x['full'])}</span>{extra}<br>{buy(x['full'])}</td></tr>")
        else:
            rows.append(f"<tr><th>{l}</th><td class='sub'>확인 중</td></tr>")
    same = [q for q in by_mouse.get(norm(mouse), []) if q is not p][:12] if mouse else []
    same_html = ''
    if same:
        same_html = f"<h2>{esc(mouse)} 쓰는 다른 선수</h2><p class='sub'>이 사이트에 정리된 선수 중 같은 마우스를 쓰는 선수 {len(by_mouse[norm(mouse)]) - 1}명 가운데 일부입니다.</p><div class='grid'>" + ''.join(
            f"<a class='pc' href='{url(q)}'><b>{esc(disp(q))}</b><span>{esc(GAMES[q['game']])} · {esc(q['team'] or '팀 정보 없음')}</span></a>" for q in same) + "</div>"
    tm = [q for q in teammates if q is not p][:8]
    tm_html = ''
    if tm:
        tm_html = f"<h2>{esc(p['team'])} 팀원 장비</h2><div class='grid'>" + ''.join(
            f"<a class='pc' href='{url(q)}'><b>{esc(disp(q))}</b><span>{esc(q['gear'].get('mouse', {}).get('full', '마우스 확인 중'))}</span></a>" for q in tm) + "</div>"
    intro = f"{esc(nm)}" + (f"은(는) {esc(COUNTRY_KO.get(p['country'], p['country']))} 출신" if p['country'] else '') + f" {esc(g)} 선수입니다." + (f" 소속: {esc(p['team'])}." if p['team'] else '') + (f" 본명: {esc(p['name'])}." if p['name'] else '')
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> › <a href="{ROOT}{GAME_SHORT[p['game']]}/">{esc(g)}</a> › {esc(p['id'])}</div>
<h1>{esc(nm)} 장비</h1><p class="lead">{intro}</p>
<span class="chip">{esc(g)}</span>{f'<span class="chip">{esc(p["team"])}</span>' if p['team'] else ''}{'<span class="chip">한국 선수</span>' if p['kr'] else ''}{f'<span class="chip">{esc(p["status"])}</span>' if p['status'].lower()!='active' else ''}
</div></section>
<main class="wrap"><h2>사용 장비</h2>{age_note(p)}<table>{''.join(rows)}</table>
<div class="box src">정보 확인 날짜: <b>{esc(p['date'] or '미상')}</b> · 출처: <a href="{esc(p['src'])}" rel="nofollow">Liquipedia {esc(p['title'])}</a> (CC BY-SA 3.0). 선수가 장비를 바꿨을 수 있으니 날짜를 함께 봐 주세요. 틀린 정보는 <a href="{ROOT}contact/">문의</a>로 알려 주시면 고칩니다.</div>
{same_html}{tm_html}
<p style="margin-top:28px"><a class="chip" href="{ROOT}sens/">이 선수처럼 감도 맞추기 → 감도 변환기</a></p></main>"""
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "dateModified": TODAY, "mainEntity": {"@type": "Person", "name": p['id'], "alternateName": [x for x in [p['ko'], p['name'], p['rom']] if x]}}
    write(url(p), shell(title, desc, url(p), body, ld=ld))

def game_page(gk, ps):
    g = GAMES[gk]
    kr = sorted([p for p in ps if p['kr']], key=lambda p: p['id'].lower())
    act = sorted([p for p in ps if not p['kr'] and p['status'].lower() == 'active'], key=lambda p: p['id'].lower())
    tot = len(ps)
    ranks = ''.join(f"<div><h3>{l}</h3>{bars(gear_counts(ps, k), tot)}</div>" for k, l in SLOTS[:4])
    card = lambda p: f"<a class='pc' href='{url(p)}'><b>{esc(disp(p))}</b><span>{esc(p['team'] or '팀 정보 없음')}</span><span>{esc(p['gear'].get('mouse', {}).get('full', ''))}</span></a>"
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> › {esc(g)}</div><h1>{esc(g)} 프로 선수 장비</h1>
<p class="lead">{esc(g)} 프로 선수 {tot}명의 마우스·키보드·마우스패드·헤드셋·모니터. 한국 선수 {len(kr)}명은 따로 모았습니다.</p></div></section>
<main class="wrap"><h2>{esc(g)} 프로들이 제일 많이 쓰는 장비</h2><p class="sub">이 사이트에 정리된 {tot}명 기준, 정보가 있는 선수만 셉니다.</p><div class="rows">{ranks}</div>
<h2>한국 선수 ({len(kr)}명)</h2><div class="grid">{''.join(card(p) for p in kr)}</div>
<h2>활동 중인 해외 선수 ({len(act)}명)</h2><div class="grid">{''.join(card(p) for p in act)}</div></main>"""
    path = f"{ROOT}{GAME_SHORT[gk]}/"
    write(path, shell(f"{g} 프로 선수 장비 모음 — 마우스·키보드·모니터 순위 ({SITE})", f"{g} 프로게이머 {tot}명이 쓰는 마우스·키보드·마우스패드·헤드셋·모니터와 가장 많이 쓰는 장비 순위. 한국 선수 {len(kr)}명.", path, body))

def home(all_ps, pages):
    tot = len(all_ps)
    kr = [p for p in pages if p['kr']]
    ranks = ''.join(f"<div><h3>{l}</h3>{bars(gear_counts(all_ps, k), tot)}</div>" for k, l in SLOTS[:3])
    picks = sorted(kr, key=lambda p: (p['status'].lower() != 'active', -len(p['gear'])))[:12]
    card = lambda p: f"<a class='pc' href='{url(p)}'><b>{esc(disp(p))}</b><span>{esc(GAMES[p['game']])} · {esc(p['team'] or '팀 정보 없음')}</span><span>{esc(p['gear'].get('mouse', {}).get('full', ''))}</span></a>"
    body = f"""<section class="hero"><div class="wrap"><h1>프로게이머는 뭘로 할까?</h1>
<p class="lead">발로란트·CS2·오버워치 2 프로 선수 {tot}명의 마우스·키보드·모니터를 한국어로. 선수마다 정보 확인 날짜와 출처를 같이 적습니다.</p>
<div class="search"><input id="q" type="search" placeholder="선수 닉네임 또는 본명 (예: MaKo, 김명관, s1mple)" autocomplete="off" aria-label="선수 검색"></div><div id="res"></div>
<div class="chips"><a class="chip" href="{ROOT}val/">발로란트</a><a class="chip" href="{ROOT}cs/">CS2</a><a class="chip" href="{ROOT}ow/">오버워치 2</a><a class="chip" href="{ROOT}sens/">감도 변환기</a></div></div></section>
<main class="wrap"><h2>프로들이 제일 많이 쓰는 장비</h2><p class="sub">세 게임 {tot}명 기준.</p><div class="rows">{ranks}</div>
<h2>한국 선수 장비</h2><div class="grid">{''.join(card(p) for p in picks)}</div>
<p class="sub" style="margin-top:12px">리그 오브 레전드 선수 장비는 공식 자료로 확인하는 대로 추가합니다.</p></main>
<script>
{{const R='{ROOT}';let D=null;const q=document.getElementById('q'),out=document.getElementById('res');
const e=s=>String(s||'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
async function load(){{if(D)return D;try{{D=await (await fetch(R+'search.json')).json();}}catch(x){{D=[];}}return D;}}
q.addEventListener('input',async()=>{{const v=q.value.trim().toLowerCase();if(!v){{out.innerHTML='';return;}}const d=await load();
const m=d.filter(x=>(x[1]+' '+x[2]+' '+x[3]).toLowerCase().includes(v)).slice(0,12);
out.innerHTML=m.length?m.map(x=>`<a href="${{R+x[0]}}"><b>${{e(x[1])}}</b> ${{x[2]?'('+e(x[2])+')':''}} <span style="color:#9aa0aa">· ${{e(x[4])}}${{x[5]?' · '+e(x[5]):''}}</span></a>`).join(''):'<p class="sub" style="color:#9aa0aa">아직 없는 선수예요.</p>';}});}}
</script>"""
    write(ROOT, shell(f"{SITE} — 프로게이머 마우스·키보드·모니터 장비 모음 (발로란트·CS2·오버워치)", f"프로게이머 {tot}명의 마우스, 키보드, 마우스패드, 헤드셋, 모니터를 한국어로 정리. 한국 선수 장비, 가장 많이 쓰는 장비 순위, 감도 변환기.", ROOT, body,
        ld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE, "inLanguage": "ko"}))

def sens_page():
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> › 감도 변환기</div><h1>FPS 감도 변환기</h1>
<p class="lead">발로란트·CS2·오버워치 2 감도를 서로 바꾸고, 마우스를 몇 cm 움직여야 한 바퀴 도는지(cm/360) 계산합니다.</p></div></section>
<main class="wrap"><div class="calc" style="margin-top:24px"><div>
<label for="g">지금 하는 게임</label><select id="g"><option value="val">발로란트</option><option value="cs">CS2</option><option value="ow">오버워치 2</option></select>
<label for="dpi">마우스 DPI</label><input id="dpi" type="number" inputmode="decimal" value="800" min="50" step="50">
<label for="sv">게임 감도</label><input id="sv" type="number" inputmode="decimal" value="0.4" min="0.001" step="0.01"></div>
<div><div class="out" id="out"></div><p class="sub">게임별 회전 값(발로란트 0.07, CS2 0.022, 오버워치 2 0.0066)으로 계산합니다.</p></div></div>
<h2>읽는 법</h2><p>cm/360은 마우스를 몇 cm 움직였을 때 캐릭터가 한 바퀴(360도) 도는지입니다. 숫자가 클수록 저감도입니다. eDPI는 DPI × 게임 감도로, 같은 게임 안에서 선수끼리 감도를 비교할 때 씁니다.</p></main>
<script>
{{const Y={{val:.07,cs:.022,ow:.0066}},N={{val:'발로란트',cs:'CS2',ow:'오버워치 2'}};const $=i=>document.getElementById(i);
function c(){{const g=$('g').value,d=parseFloat($('dpi').value),v=parseFloat($('sv').value);if(!(d>0&&v>0)){{$('out').innerHTML='<div>DPI와 감도를 넣어 주세요</div>';return}}
const deg=d*v*Y[g],cm=2.54*360/deg;$('out').innerHTML=`<div><div class="sub">한 바퀴 거리</div><div class="v">${{cm.toFixed(1)}} cm</div></div>`+Object.keys(Y).filter(k=>k!==g).map(k=>`<div><div class="sub">${{N[k]}} 감도</div><div class="v">${{(deg/(d*Y[k])).toFixed(k==='val'?3:2)}}</div></div>`).join('')+`<div><div class="sub">eDPI</div><div class="v">${{Math.round(d*v)}}</div></div>`;
try{{localStorage.setItem('pgn_sens',JSON.stringify({{g,d,v}}))}}catch(e){{}}}}
try{{const s=JSON.parse(localStorage.getItem('pgn_sens')||'null');if(s){{$('g').value=s.g;$('dpi').value=s.d;$('sv').value=s.v}}}}catch(e){{}}
['g','dpi','sv'].forEach(i=>$(i).addEventListener('input',c));c();}}
</script>"""
    write(f"{ROOT}sens/", shell(f"FPS 감도 변환기 — 발로란트 · CS2 · 오버워치 감도 변환, cm/360 계산 ({SITE})", "발로란트 감도를 CS2·오버워치 2 감도로 바꾸고 cm/360, eDPI를 바로 계산하는 무료 감도 변환기.", f"{ROOT}sens/", body))

def static_pages():
    P = {
     'about': ('사이트 소개', """<p>프로장비노트는 프로게이머들이 실제로 쓰는 마우스, 키보드, 마우스패드, 헤드셋, 모니터를 한국어로 찾아보기 쉽게 정리한 비공식 팬 사이트입니다.</p>
<h2>정보는 어디서 오나요</h2><p>선수 장비 정보는 e스포츠 위키 <a href="https://liquipedia.net/">Liquipedia</a>의 공개 자료(CC BY-SA 3.0)를 바탕으로 하며, 선수마다 원래 문서 링크와 정보 확인 날짜를 표시합니다. 선수 사진, 팀 로고, 공식 이미지는 쓰지 않습니다.</p>
<h2>업데이트</h2><p>자료는 주기적으로 다시 받아 갱신합니다. 선수는 장비를 자주 바꾸기 때문에 날짜가 오래된 정보는 현재와 다를 수 있습니다.</p>
<h2>라이선스</h2><p>선수 장비 정보 정리본은 원 출처와 같은 CC BY-SA 3.0 조건을 따릅니다.</p>"""),
     'privacy': ('개인정보처리방침', """<p>프로장비노트는 회원가입을 받지 않으며 이름, 연락처 같은 개인정보를 수집하지 않습니다.</p>
<h2>브라우저에 저장되는 정보</h2><p>감도 변환기에 넣은 값은 다음 방문 때 편하도록 이용자 브라우저(localStorage)에만 저장되며 서버로 보내지 않습니다. 브라우저 설정에서 언제든 지울 수 있습니다.</p>
<h2>광고와 쿠키</h2><p>이 사이트는 앞으로 Google 애드센스 등 제3자 광고와 제휴 링크를 사용할 수 있습니다. 이 경우 광고 회사가 쿠키를 사용해 관심 기반 광고를 보여 줄 수 있으며, 이용자는 Google 광고 설정에서 맞춤 광고를 끌 수 있습니다. 제휴 링크가 들어가는 경우 해당 페이지에 따로 표시합니다.</p>
<h2>문의</h2><p>개인정보 관련 문의는 <a href="CONTACT">문의 페이지</a>를 이용해 주세요.</p>"""),
     'terms': ('이용약관', """<p>프로장비노트는 게임사, 대회 주최사, 팀, 선수, 장비 제조사와 관계없는 비공식 팬 사이트입니다. 게임 이름과 상표는 각 권리자의 것입니다.</p>
<h2>정보의 정확성</h2><p>선수 장비 정보는 공개 자료를 정리한 것으로, 선수가 장비를 바꿨거나 원 자료가 틀렸을 수 있습니다. 구매 결정 전 제조사 정보를 함께 확인해 주세요.</p>
<h2>책임의 한계</h2><p>이 사이트의 정보를 이용해 생긴 손해에 대해 운영자는 법이 허용하는 범위에서 책임지지 않습니다.</p>"""),
     'contact': ('문의', """<p>틀린 장비 정보 제보, 빠진 선수 추가 요청, 기능 제안, 제휴 문의는 아래로 보내 주세요.</p>
<p><a class="chip" href="https://github.com/rnrwndgur124-a11y/progearnote/issues/new">문의 남기기 (GitHub)</a></p>
<p class="sub">장비 제보 때는 선수 이름과 근거(방송 화면, 선수 SNS, 공식 발표 링크)를 같이 적어 주시면 빨리 반영됩니다.</p>"""),
    }
    for k, (t, b) in P.items():
        b = b.replace('CONTACT', f'{ROOT}contact/')
        body = f'<section class="hero"><div class="wrap"><h1>{t}</h1></div></section><main class="wrap" style="max-width:760px">{b}</main>'
        write(f"{ROOT}{k}/", shell(f"{t} | {SITE}", f"{SITE} {t}", f"{ROOT}{k}/", body))

def main():
    os.makedirs(OUT, exist_ok=True)
    ps = load()
    pages = [p for p in ps if page_worthy(p)]
    # 출력 폴더 정리(.git 보존)
    for n in os.listdir(OUT):
        if n in ('.git', 'CNAME', 'README.md', '.nojekyll'):
            continue
        fp = os.path.join(OUT, n)
        shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
    open(os.path.join(OUT, 'style.css'), 'w').write(CSS)
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, 'CNAME'), 'w').write('progearnote.com\n')
    open(os.path.join(OUT, 'favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#15171b"/><rect x="22" y="12" width="20" height="34" rx="10" fill="#fff"/><line x1="32" y1="14" x2="32" y2="26" stroke="#e5322d" stroke-width="3"/></svg>')
    by_mouse, by_team = collections.defaultdict(list), collections.defaultdict(list)
    for p in pages:
        m = p['gear'].get('mouse', {}).get('full')
        if m: by_mouse[norm(m)].append(p)
        if p['team']: by_team[(p['game'], p['team'])].append(p)
    for p in pages:
        player_page(p, by_mouse, by_team.get((p['game'], p['team']), []))
    for gk in GAMES:
        game_page(gk, [p for p in pages if p['game'] == gk])
    home(pages, pages)
    sens_page()
    static_pages()
    search = [[url(p)[len(ROOT):], p['id'], p['ko'], p['name'], GAMES[p['game']], p['team']] for p in pages]
    json.dump(search, open(os.path.join(OUT, 'search.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    urls = [ROOT, f'{ROOT}sens/'] + [f'{ROOT}{s}/' for s in GAME_SHORT.values()] + [url(p) for p in pages] + [f'{ROOT}{k}/' for k in ('about', 'privacy', 'terms', 'contact')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{ORIGIN}{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(sm)
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    nf = shell(f'페이지를 찾을 수 없어요 | {SITE}', '없는 페이지', f'{ROOT}404.html', f'<section class="hero"><div class="wrap"><h1>페이지를 찾을 수 없어요</h1><p class="lead"><a href="{ROOT}" style="color:#fff">첫 화면으로 가기</a></p></div></section>')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    print(f'players={len(ps)} pages={len(pages)} kr={sum(p["kr"] for p in pages)} urls={len(urls)}')

if __name__ == '__main__':
    main()
