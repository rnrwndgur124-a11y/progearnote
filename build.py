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
GAMES = {'valorant': '발로란트', 'counterstrike': 'CS2', 'pubg': '배틀그라운드', 'overwatch': '오버워치 2', 'apexlegends': '에이펙스 레전드', 'rainbowsix': '레인보우 식스 시즈'}
GAME_SHORT = {'valorant': 'val', 'counterstrike': 'cs', 'pubg': 'pubg', 'overwatch': 'ow', 'apexlegends': 'apex', 'rainbowsix': 'r6'}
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
NAVER_VERIFY = ''  # 네이버 서치어드바이저 HTML 태그 content 값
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

def url(p):
    return f"{ROOT}{GAME_SHORT[p['game']]}/{p['slug']}/"

def disp(p):
    return f"{p['id']}" + (f" ({p['ko']})" if p['ko'] and p['ko'] != p['id'] else '')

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

def buy(full, small=False):
    u = LINKS.get(norm(full))
    if not u:
        return ''
    cls = 'buy sm' if small else 'buy'
    return f'<a class="{cls}" href="{esc(u)}" target="_blank" rel="sponsored nofollow noopener">쿠팡 최저가<span aria-hidden="true">↗</span></a>'

ICON = {
 'mouse': '<svg viewBox="0 0 24 24"><rect x="6" y="2.5" width="12" height="19" rx="6"/><path d="M12 2.5v6.5M6 9h12"/></svg>',
 'keyboard': '<svg viewBox="0 0 24 24"><rect x="2" y="6" width="20" height="12" rx="2.5"/><path d="M6 10h.01M9.5 10h.01M13 10h.01M16.5 10h.01M7.5 14h9"/></svg>',
 'pad': '<svg viewBox="0 0 24 24"><rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M15 9.5a2 2 0 0 1 2 2"/></svg>',
 'headset': '<svg viewBox="0 0 24 24"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4.5" height="7" rx="2"/><rect x="16.5" y="13" width="4.5" height="7" rx="2"/></svg>',
 'monitor': '<svg viewBox="0 0 24 24"><rect x="2.5" y="3.5" width="19" height="13" rx="2"/><path d="M9 20.5h6M12 16.5v4"/></svg>',
}
NAV_NAME = {'pubg': '배그', 'apexlegends': '에이펙스', 'rainbowsix': '레식', 'overwatch': '오버워치'}
GAME_CLS = {'valorant': 'g-val', 'counterstrike': 'g-cs', 'pubg': 'g-pubg', 'overwatch': 'g-ow', 'apexlegends': 'g-apex', 'rainbowsix': 'g-r6'}

def age_note(p):
    yr = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
    if not yr:
        return "<p class='note warn'>확인 날짜가 없는 정보입니다. 지금 쓰는 장비와 다를 수 있어요.</p>"
    if yr <= int(TODAY[:4]) - 2:
        return f"<p class='note warn'>{yr}년에 확인된 정보입니다. 지금은 다른 장비를 쓸 수 있어요.</p>"
    return ''

CSS = """
:root{color-scheme:dark;--bg:#0a0b0e;--bg2:#0f1115;--s1:#14161b;--s2:#1a1d23;--ln:#23262e;--ln2:#2e323b;--tx:#eceef2;--mut:#8d93a0;--mut2:#5f6572;--ac:#ff4d5a;--ac2:#ff7a84;--val:#ff4655;--cs:#f0a73a;--ow:#f99e1a;--r:14px}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:80px}
body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.6 "Pretendard Variable",Pretendard,system-ui,-apple-system,sans-serif;letter-spacing:-.01em;word-break:keep-all;overflow-wrap:break-word;overflow-x:clip;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1120px;margin:0 auto;padding:0 max(4vw,18px)}
.top{position:sticky;top:0;z-index:10;background:rgba(10,11,14,.82);backdrop-filter:saturate(1.4) blur(14px);-webkit-backdrop-filter:saturate(1.4) blur(14px);border-bottom:1px solid var(--ln)}
.top .wrap{display:flex;align-items:center;gap:18px;height:60px}
.logo{display:flex;align-items:center;gap:9px;font-weight:800;font-size:17px;letter-spacing:-.02em}
.logo i{width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,var(--ac),#b8202d);display:grid;place-items:center}
.logo i svg{width:15px;height:15px;stroke:#fff;fill:none;stroke-width:2}
.logo b{color:var(--mut);font-weight:600}
nav.m{display:flex;gap:4px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
nav.m a{padding:8px 12px;border-radius:9px;font-size:14px;color:var(--mut);white-space:nowrap;transition:.15s}
nav.m a:hover,nav.m a.on{color:var(--tx);background:var(--s2)}
.disc{font-size:12.5px;color:var(--mut2);border-bottom:1px solid var(--ln);background:var(--bg2)}
.disc .wrap{padding-top:7px;padding-bottom:7px}
.hero{position:relative;padding:64px 0 48px;overflow:hidden;border-bottom:1px solid var(--ln)}
.hero:before{content:"";position:absolute;inset:-40% -10% auto;height:520px;background:radial-gradient(600px 260px at 70% 30%,rgba(255,77,90,.16),transparent 70%),radial-gradient(500px 240px at 15% 0%,rgba(120,140,255,.10),transparent 70%);pointer-events:none}
.hero .wrap{position:relative}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--mut);border:1px solid var(--ln2);background:var(--s1);padding:5px 12px;border-radius:99px;margin-bottom:18px}
.eyebrow b{width:6px;height:6px;border-radius:50%;background:#3ddc84;box-shadow:0 0 10px #3ddc84}
h1{font-size:clamp(32px,5vw,56px);line-height:1.08;letter-spacing:-.035em;margin:0 0 14px;font-weight:800;text-wrap:balance}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--ac),var(--ac2));-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{color:var(--mut);font-size:17px;margin:0 0 28px;max-width:620px}
h2{font-size:clamp(21px,2.4vw,26px);letter-spacing:-.03em;margin:0;font-weight:750}
.sec{padding:44px 0 8px}
.sec-h{display:flex;align-items:end;justify-content:space-between;gap:12px;margin-bottom:18px;flex-wrap:wrap}
.sec-h p{margin:4px 0 0;color:var(--mut);font-size:14px}
.more{font-size:14px;color:var(--mut)}.more:hover{color:var(--tx)}
.search{position:relative;max-width:620px}
.search svg{position:absolute;left:18px;top:50%;transform:translateY(-50%);width:20px;height:20px;stroke:var(--mut);fill:none;stroke-width:2}
.search input{width:100%;font:inherit;font-size:16px;padding:16px 18px 16px 50px;border-radius:14px;border:1px solid var(--ln2);background:var(--s1);color:var(--tx);min-height:56px;transition:.15s}
.search input:focus{outline:none;border-color:var(--ac);box-shadow:0 0 0 4px rgba(255,77,90,.14)}
#res{max-width:620px;margin-top:8px;border-radius:14px;overflow:hidden;border:1px solid var(--ln);background:var(--s1)}
#res:empty{display:none}
#res a{display:flex;align-items:center;gap:12px;padding:12px 16px;border-bottom:1px solid var(--ln)}
#res a:last-child{border-bottom:0}#res a:hover{background:var(--s2)}
#res .sub{margin-left:auto;font-size:13px}
.stats{display:flex;gap:28px;margin-top:30px;flex-wrap:wrap}
.stats div{font-size:13px;color:var(--mut)}.stats b{display:block;font-size:24px;color:var(--tx);font-weight:750;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.games{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.gt{position:relative;display:block;padding:22px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln);overflow:hidden;transition:.18s}
.gt:hover{border-color:var(--ln2);transform:translateY(-2px)}
.gt:after{content:"";position:absolute;right:-30px;top:-30px;width:140px;height:140px;border-radius:50%;background:var(--gc);opacity:.13;filter:blur(10px)}
.gt b{font-size:19px;letter-spacing:-.02em}.gt span{display:block;color:var(--mut);font-size:14px;margin-top:4px}
.gt i{display:block;width:28px;height:3px;border-radius:3px;background:var(--gc);margin-bottom:16px}
.g-val{--gc:var(--val)}.g-cs{--gc:var(--cs)}.g-ow{--gc:var(--ow)}.g-pubg{--gc:#f2c230}.g-apex{--gc:#da292a}.g-r6{--gc:#4f8bff}
.rank{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.panel{background:var(--s1);border:1px solid var(--ln);border-radius:var(--r);padding:18px 18px 8px}
.panel h3{display:flex;align-items:center;gap:8px;margin:0 0 10px;font-size:15px;font-weight:650;color:var(--mut)}
.panel h3 svg,.gc-ic svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round}
.ri{display:grid;grid-template-columns:22px minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:10px 0;border-top:1px solid var(--ln)}
.ri:first-of-type{border-top:0}
.ri .n{font-size:13px;color:var(--mut2);font-variant-numeric:tabular-nums}
.ri .t{font-size:14.5px;font-weight:600;line-height:1.35}
.ri .c{font-size:13px;color:var(--mut);font-variant-numeric:tabular-nums}
.ri .tr{grid-column:2/4;height:4px;border-radius:4px;background:var(--s2);overflow:hidden}
.ri .tr i{display:block;height:100%;border-radius:4px;background:linear-gradient(90deg,var(--ac),var(--ac2))}
.ri a.buy,.ri a.buy.sm{grid-column:2/4;justify-self:start;border:0;background:none;padding:0;min-height:0;margin-top:2px;color:var(--mut);font-weight:500}
.ri a.buy:hover{color:var(--tx);background:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.pc{display:flex;gap:13px;align-items:center;padding:14px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln);transition:.15s}
.pc:hover{border-color:var(--ln2);background:var(--s2)}
.av{flex:none;width:42px;height:42px;border-radius:12px;display:grid;place-items:center;font-weight:800;font-size:16px;background:linear-gradient(135deg,var(--s2),#262a33);border:1px solid var(--ln2);color:var(--gc,var(--tx))}
.pc b{display:block;font-size:15.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pc .av{display:grid}
.pc div span{display:block;font-size:13px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tag{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:5px 11px;border-radius:99px;border:1px solid var(--ln2);background:var(--s1);color:var(--mut)}
.tag.g{color:var(--gc);border-color:color-mix(in srgb,var(--gc) 40%,transparent)}
.tags{display:flex;gap:8px;flex-wrap:wrap}
.crumb{font-size:13px;color:var(--mut2);margin-bottom:16px}.crumb a{color:var(--mut)}.crumb a:hover{color:var(--tx)}
.ph{display:flex;align-items:center;gap:20px;margin-bottom:6px}
.ph .av{width:72px;height:72px;border-radius:20px;font-size:28px}
.ph h1{margin:0}
.gear{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.gc{display:flex;flex-direction:column;gap:6px;padding:18px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln)}
.gc-ic{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--mut)}
.gc-ic span{width:30px;height:30px;border-radius:9px;display:grid;place-items:center;background:var(--s2);color:var(--tx)}
.gc .m{font-size:17px;font-weight:700;letter-spacing:-.02em;line-height:1.35;margin-top:4px}
.gc .d{font-size:13px;color:var(--mut)}
.gc .buy{margin-top:auto;align-self:flex-start}
.gc.empty .m{color:var(--mut2);font-weight:500}
a.buy{display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:6px 12px;margin-top:8px;border-radius:9px;border:1px solid var(--ln2);background:var(--s2);color:var(--tx);font-size:13px;font-weight:600;white-space:nowrap;transition:.15s}
a.buy span{color:var(--ac2)}
a.buy:hover{border-color:var(--ac);background:rgba(255,77,90,.1)}
a.buy.sm{min-height:26px;padding:3px 9px;margin-top:6px;font-size:12px}
.note{font-size:14px;color:var(--mut);background:var(--s1);border:1px solid var(--ln);border-radius:12px;padding:12px 16px;margin:0 0 14px}
.note.warn{border-color:rgba(240,167,58,.35);color:#e9c48a;background:rgba(240,167,58,.06)}
.note a{text-decoration:underline;text-underline-offset:3px}
.calc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:18px;align-items:start}
.calc label{display:block;font-size:13px;color:var(--mut);margin:14px 0 6px}
.calc label:first-child{margin-top:0}
.calc input,.calc select{font:inherit;font-size:16px;padding:12px 14px;border-radius:11px;border:1px solid var(--ln2);background:var(--s2);color:var(--tx);width:100%;min-height:48px}
.calc input:focus,.calc select:focus{outline:none;border-color:var(--ac)}
.out{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.out>div{background:var(--s1);border:1px solid var(--ln);border-radius:var(--r);padding:16px 18px}
.out>div:first-child{grid-column:1/-1;background:linear-gradient(135deg,rgba(255,77,90,.16),rgba(255,77,90,.03));border-color:rgba(255,77,90,.35)}
.out .k{font-size:13px;color:var(--mut)}
.out .v{font-size:clamp(26px,3.6vw,40px);font-weight:800;letter-spacing:-.03em;white-space:nowrap;font-variant-numeric:tabular-nums}
.prose{max-width:720px;color:#c9ccd3}.prose h2{margin:30px 0 10px;color:var(--tx)}.prose a{text-decoration:underline;text-underline-offset:3px}
.btn{display:inline-flex;align-items:center;gap:6px;padding:11px 16px;border-radius:11px;background:var(--s2);border:1px solid var(--ln2);font-weight:600;font-size:14px}
.btn:hover{border-color:var(--ac)}
footer{margin-top:72px;border-top:1px solid var(--ln);padding:36px 0 44px;color:var(--mut2);font-size:13px}
footer .fl{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px}footer a{color:var(--mut)}footer a:hover{color:var(--tx)}
@media(max-width:860px){.rank,.games{grid-template-columns:minmax(0,1fr)}.calc{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.top .wrap{height:auto;flex-wrap:wrap;padding-top:10px;padding-bottom:6px;gap:6px}nav.m{margin-left:-12px;width:calc(100% + 12px)}.hero{padding:40px 0 34px}.ph .av{width:56px;height:56px;font-size:22px}.out{grid-template-columns:minmax(0,1fr)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

LOGO_SVG = '<svg viewBox="0 0 24 24"><rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 3v6"/></svg>'

def shell(title, desc, path, body, extra_head='', ld=None):
    canon = ORIGIN + path
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''
    on = lambda p: ' class="on"' if path.startswith(p) else ''
    disc = f'<div class="disc"><div class="wrap">{DISCLOSURE}</div></div>' if 'class="buy' in body else ''
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{esc(canon)}"><meta name="theme-color" content="#0a0b0e">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canon)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}"><meta property="og:image" content="{ORIGIN}{ROOT}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary_large_image">{f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">' if NAVER_VERIFY else ''}
<link rel="icon" href="{ROOT}favicon.svg"><link rel="alternate" type="application/rss+xml" title="{SITE}" href="{ROOT}rss.xml"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{ROOT}style.css?v=2">{extra_head}{ldj}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="{ROOT}"><i>{LOGO_SVG}</i>프로장비<b>노트</b></a>
<nav class="m">{''.join(f'<a href="{ROOT}{GAME_SHORT[g]}/"{on(ROOT+GAME_SHORT[g]+"/")}>{NAV_NAME.get(g, GAMES[g])}</a>' for g in GAMES)}<a href="{ROOT}sens/"{on(ROOT+'sens/')}>감도 변환기</a></nav></div></header>
{disc}
{body}
<footer><div class="wrap">프로장비노트 · 프로게이머 장비를 한국어로 정리하는 비공식 팬 사이트입니다. 선수 장비 정보는 <a href="https://liquipedia.net/">Liquipedia</a>(CC BY-SA 3.0) 자료이며 선수마다 확인 날짜를 표시합니다.
<div class="fl"><a href="{ROOT}about/">사이트 소개</a><a href="{ROOT}privacy/">개인정보처리방침</a><a href="{ROOT}terms/">이용약관</a><a href="{ROOT}contact/">문의</a></div></div></footer>
</body></html>"""

def bars(c, total, slot=None, n=5):
    out = []
    top = c.most_common(n)
    mx = top[0][1] if top else 1
    for i, (name, v) in enumerate(top, 1):
        out.append(f'<div class="ri"><span class="n">{i}</span><span class="t" title="{esc(name)}">{esc(name)}</span><span class="c">{v}명</span><span class="tr"><i style="width:{round(v / mx * 100)}%"></i></span>{buy(name, True)}</div>')
    return ''.join(out)

def avatar(p):
    ch = (p['id'] or '?')[0].upper()
    return f"<span class='av {GAME_CLS[p['game']]}'>{esc(ch)}</span>"

def pcard(p, line=None):
    line = line if line is not None else p['gear'].get('mouse', {}).get('full', '')
    sub = ' · '.join(x for x in [GAMES[p['game']] if line == '' else '', p['team']] if x)
    return f"<a class='pc' href='{url(p)}'>{avatar(p)}<div><b>{esc(disp(p))}</b><span>{esc(line or sub or GAMES[p['game']])}</span></div></a>"

def player_page(p, by_mouse, teammates):
    g = GAMES[p['game']]
    nm = disp(p)
    mouse = p['gear'].get('mouse', {}).get('full', '')
    title = f"{p['ko'] or p['id']} 마우스·키보드·모니터 — {g} {p['id']} 장비 ({SITE})"
    desc = f"{g} 선수 {nm}" + (f"({p['team']})" if p['team'] else '') + " 장비: " + ', '.join(f"{l} {p['gear'][k]['full']}" for k, l in SLOTS if k in p['gear'])[:150] + f". 확인 날짜 {p['date'] or '미상'}."
    cards = []
    for k, l in SLOTS:
        x = p['gear'].get(k)
        ic = f"<div class='gc-ic'><span>{ICON[k]}</span>{l}</div>"
        if x:
            d = esc(x['desc'])
            if k == 'monitor' and (p['refresh'] or p['res']):
                d = ' · '.join(v for v in [d, esc(p['res']), esc(p['refresh'] + 'Hz' if p['refresh'] else '')] if v)
            cards.append(f"<div class='gc'>{ic}<div class='m'>{esc(x['full'])}</div>{f'<div class=d>{d}</div>' if d else ''}{buy(x['full'])}</div>")
        else:
            cards.append(f"<div class='gc empty'>{ic}<div class='m'>확인 중</div></div>")
    same = [q for q in by_mouse.get(norm(mouse), []) if q is not p][:12] if mouse else []
    same_html = ''
    if same:
        same_html = f"<section class='sec'><div class='sec-h'><div><h2>{esc(mouse)} 쓰는 다른 선수</h2><p>같은 마우스를 쓰는 선수 {len(by_mouse[norm(mouse)]) - 1}명 중 일부</p></div></div><div class='grid'>" + ''.join(pcard(q, (GAMES[q['game']] + (' · ' + q['team'] if q['team'] else ''))) for q in same) + "</div></section>"
    tm = [q for q in teammates if q is not p][:8]
    tm_html = ''
    if tm:
        tm_html = f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['team'])} 팀원 장비</h2></div></div><div class='grid'>" + ''.join(pcard(q) for q in tm) + "</div></section>"
    intro = f"{esc(nm)}" + (f"은(는) {esc(COUNTRY_KO.get(p['country'], p['country']))} 출신" if p['country'] else '') + f" {esc(g)} 선수입니다." + (f" 소속 {esc(p['team'])}." if p['team'] else '') + (f" 본명 {esc(p['name'])}." if p['name'] else '')
    tags = f"<span class='tag g {GAME_CLS[p['game']]}'>{esc(g)}</span>" + (f"<span class='tag'>{esc(p['team'])}</span>" if p['team'] else '') + ("<span class='tag'>한국 선수</span>" if p['kr'] else '') + (f"<span class='tag'>{esc(p['status'])}</span>" if p['status'].lower() != 'active' else '')
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}{GAME_SHORT[p['game']]}/">{esc(g)}</a> / {esc(p['id'])}</div>
<div class="ph">{avatar(p)}<div><h1>{esc(p['id'])}</h1></div></div>
<p class="lead" style="margin:12px 0 18px">{intro}</p><div class="tags">{tags}</div></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>사용 장비</h2><p>확인 날짜 {esc(p['date'] or '미상')}</p></div></div>{age_note(p)}<div class="gear">{''.join(cards)}</div>
<p class="note" style="margin-top:14px">출처: <a href="{esc(p['src'])}" rel="nofollow">Liquipedia · {esc(p['title'])}</a> (CC BY-SA 3.0). 선수는 장비를 자주 바꿉니다. 틀린 정보는 <a href="{ROOT}contact/">문의</a>로 알려 주시면 고칩니다.</p></section>
{same_html}{tm_html}
<section class="sec"><a class="btn" href="{ROOT}sens/">이 선수처럼 감도 맞추기 · 감도 변환기 →</a></section></main>"""
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "dateModified": TODAY, "mainEntity": {"@type": "Person", "name": p['id'], "alternateName": [x for x in [p['ko'], p['name'], p['rom']] if x]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE, "item": BASE},
            {"@type": "ListItem", "position": 2, "name": g + " 프로 장비", "item": f"{ORIGIN}{ROOT}{GAME_SHORT[p['game']]}/"},
            {"@type": "ListItem", "position": 3, "name": p['id'] + " 장비", "item": ORIGIN + url(p)}]}]
    write(url(p), shell(title, desc, url(p), body, ld=ld))

def rank_panels(ps, slots):
    tot = len(ps)
    return ''.join(f"<div class='panel'><h3>{ICON[k]}{l}</h3>{bars(gear_counts(ps, k), tot, k)}</div>" for k, l in slots)

def game_page(gk, ps):
    g = GAMES[gk]
    kr = sorted([p for p in ps if p['kr']], key=lambda p: p['id'].lower())
    act = sorted([p for p in ps if not p['kr'] and p['status'].lower() == 'active'], key=lambda p: p['id'].lower())
    tot = len(ps)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / {esc(g)}</div>
<span class="tag g {GAME_CLS[gk]}" style="margin-bottom:16px">{esc(g)}</span><h1>{esc(g)} 프로 장비</h1>
<p class="lead">{esc(g)} 프로 선수 {tot}명이 실제로 쓰는 마우스·키보드·마우스패드·헤드셋·모니터. 한국 선수 {len(kr)}명은 따로 모았습니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>가장 많이 쓰는 장비</h2><p>{tot}명 기준 · 정보가 있는 선수만 집계</p></div></div><div class="rank">{rank_panels(ps, SLOTS[:3])}</div>
<div class="rank" style="margin-top:14px;grid-template-columns:repeat(2,minmax(0,1fr))">{rank_panels(ps, SLOTS[3:])}</div></section>
<section class="sec" id="kr"><div class="sec-h"><div><h2>한국 선수</h2><p>{len(kr)}명</p></div></div><div class="grid">{''.join(pcard(p) for p in kr)}</div></section>
<section class="sec"><div class="sec-h"><div><h2>활동 중인 해외 선수</h2><p>{len(act)}명</p></div></div><div class="grid">{''.join(pcard(p) for p in act)}</div></section></main>"""
    path = f"{ROOT}{GAME_SHORT[gk]}/"
    write(path, shell(f"{g} 프로 선수 장비 모음 — 마우스·키보드·모니터 순위 ({SITE})", f"{g} 프로게이머 {tot}명이 쓰는 마우스·키보드·마우스패드·헤드셋·모니터와 가장 많이 쓰는 장비 순위. 한국 선수 {len(kr)}명.", path, body))

SEARCH_SVG = '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'

def home(all_ps, pages):
    tot = len(all_ps)
    kr = [p for p in pages if p['kr']]
    nprod = len({norm(p['gear'][k]['full']) for p in all_ps for k, _ in SLOTS if k in p['gear']})
    picks = sorted(kr, key=lambda p: (p['status'].lower() != 'active', -(int(p['date'][:4]) if p['date'][:4].isdigit() else 0), -len(p['gear'])))[:12]
    gcount = collections.Counter(p['game'] for p in all_ps)
    tiles = ''.join(f"<a class='gt {GAME_CLS[g]}' href='{ROOT}{GAME_SHORT[g]}/'><i></i><b>{esc(GAMES[g])}</b><span>프로 {gcount[g]}명의 장비 →</span></a>" for g in GAMES)
    body = f"""<section class="hero"><div class="wrap"><span class="eyebrow"><b></b>매일 새벽 자동 갱신 · {TODAY[5:7].lstrip('0')}월 {TODAY[8:].lstrip('0')}일 기준</span>
<h1>프로게이머는<br><em>뭘로 할까?</em></h1>
<p class="lead">발로란트·CS2·배그·오버워치·에이펙스·레식 프로 선수 {tot:,}명의 마우스·키보드·모니터를 한국어로. 선수마다 정보 확인 날짜와 출처를 함께 적습니다.</p>
<div class="search">{SEARCH_SVG}<input id="q" type="search" placeholder="선수 닉네임 또는 본명 (예: MaKo, 김명관, s1mple)" autocomplete="off" aria-label="선수 검색"></div><div id="res"></div>
<div class="stats"><div><b>{tot:,}</b>프로 선수</div><div><b>{len(kr)}</b>한국 선수</div><div><b>{nprod:,}</b>장비 종류</div></div></div></section>
<main class="wrap"><section class="sec"><div class="games">{tiles}</div></section>
<section class="sec"><div class="sec-h"><div><h2>프로들이 가장 많이 쓰는 장비</h2><p>{len(GAMES)}개 게임 {tot:,}명 기준</p></div></div><div class="rank">{rank_panels(all_ps, SLOTS[:3])}</div></section>
<section class="sec"><div class="sec-h"><div><h2>한국 선수 장비</h2><p>최근 정보 순</p></div><a class="more" href="{ROOT}val/#kr">더 보기 →</a></div><div class="grid">{''.join(pcard(p) for p in picks)}</div>
<p class="note" style="margin-top:16px">리그 오브 레전드 선수 장비는 공식 자료로 확인하는 대로 추가합니다.</p></section></main>
<script>
{{const R='{ROOT}';let D=null;const q=document.getElementById('q'),out=document.getElementById('res');
const e=s=>String(s||'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
async function load(){{if(D)return D;try{{D=await (await fetch(R+'search.json')).json();}}catch(x){{D=[];}}return D;}}
q.addEventListener('input',async()=>{{const v=q.value.trim().toLowerCase();if(!v){{out.innerHTML='';return;}}const d=await load();
const m=d.filter(x=>(x[1]+' '+x[2]+' '+x[3]).toLowerCase().includes(v)).slice(0,10);
out.innerHTML=m.length?m.map(x=>`<a href="${{R+x[0]}}"><b>${{e(x[1])}}</b>${{x[3]?' <span style=color:#8d93a0>'+e(x[3])+'</span>':''}}<span class="sub" style="color:#8d93a0">${{e(x[4])}}${{x[5]?' · '+e(x[5]):''}}</span></a>`).join(''):'<a><span style="color:#8d93a0">아직 없는 선수예요</span></a>';}});}}
</script>"""
    write(ROOT, shell(f"{SITE} — 프로게이머 마우스·키보드·모니터 장비 모음 (발로란트·CS2·배그·오버워치·에이펙스·레식)", f"프로게이머 {tot}명의 마우스, 키보드, 마우스패드, 헤드셋, 모니터를 한국어로 정리. 한국 선수 장비, 가장 많이 쓰는 장비 순위, 감도 변환기.", ROOT, body,
        ld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE, "inLanguage": "ko"}))

def sens_page():
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 감도 변환기</div><h1>FPS 감도 변환기</h1>
<p class="lead">발로란트·CS2·오버워치 2 감도를 서로 바꾸고, 마우스를 몇 cm 움직여야 한 바퀴 도는지(cm/360) 바로 계산합니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="calc"><div class="panel" style="padding:20px">
<label for="g">지금 하는 게임</label><select id="g"><option value="val">발로란트</option><option value="cs">CS2</option><option value="ow">오버워치 2</option></select>
<label for="dpi">마우스 DPI</label><input id="dpi" type="number" inputmode="decimal" value="800" min="50" step="50">
<label for="sv">게임 감도</label><input id="sv" type="number" inputmode="decimal" value="0.4" min="0.001" step="0.01"></div>
<div><div class="out" id="out"></div><p class="note" style="margin-top:12px">게임별 회전 값(발로란트 0.07, CS2 0.022, 오버워치 2 0.0066)으로 계산합니다.</p></div></div></section>
<section class="sec prose"><h2>읽는 법</h2><p>cm/360은 마우스를 몇 cm 움직였을 때 캐릭터가 한 바퀴(360도) 도는지입니다. 숫자가 클수록 저감도입니다. eDPI는 DPI × 게임 감도로, 같은 게임 안에서 선수끼리 감도를 비교할 때 씁니다.</p></section></main>
<script>
{{const Y={{val:.07,cs:.022,ow:.0066}},N={{val:'발로란트',cs:'CS2',ow:'오버워치 2'}};const $=i=>document.getElementById(i);
function c(){{const g=$('g').value,d=parseFloat($('dpi').value),v=parseFloat($('sv').value);if(!(d>0&&v>0)){{$('out').innerHTML='<div><div class="k">입력 확인</div><div class="v" style="font-size:20px">DPI와 감도를 넣어 주세요</div></div>';return}}
const deg=d*v*Y[g],cm=2.54*360/deg;$('out').innerHTML=`<div><div class="k">한 바퀴 거리 (cm/360)</div><div class="v">${{cm.toFixed(1)}} cm</div></div>`+Object.keys(Y).filter(k=>k!==g).map(k=>`<div><div class="k">${{N[k]}} 감도</div><div class="v">${{(deg/(d*Y[k])).toFixed(k==='val'?3:2)}}</div></div>`).join('')+`<div><div class="k">eDPI</div><div class="v">${{Math.round(d*v)}}</div></div>`;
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
<p><a class="btn" href="https://github.com/rnrwndgur124-a11y/progearnote/issues/new">문의 남기기 (GitHub)</a></p>
<p class="sub">장비 제보 때는 선수 이름과 근거(방송 화면, 선수 SNS, 공식 발표 링크)를 같이 적어 주시면 빨리 반영됩니다.</p>"""),
    }
    for k, (t, b) in P.items():
        b = b.replace('CONTACT', f'{ROOT}contact/')
        body = f'<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / {t}</div><h1>{t}</h1></div></section><main class="wrap"><section class="sec prose">{b}</section></main>'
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
    open(os.path.join(OUT, 'favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff4d5a"/><stop offset="1" stop-color="#b8202d"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="url(#g)"/><rect x="22" y="12" width="20" height="40" rx="10" fill="none" stroke="#fff" stroke-width="4"/><line x1="32" y1="12" x2="32" y2="26" stroke="#fff" stroke-width="4"/></svg>')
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
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'og.png'), os.path.join(OUT, 'og.png'))
    items = [(f'{ROOT}{GAME_SHORT[g]}/', f'{GAMES[g]} 프로 선수 장비 모음', f'{GAMES[g]} 프로게이머가 쓰는 마우스·키보드·모니터와 많이 쓰는 장비 순위') for g in GAMES]
    recent = sorted([p for p in pages if p['date'][:4].isdigit()], key=lambda p: p['date'], reverse=True)[:60]
    items += [(url(p), f"{p['id']} 장비 — {GAMES[p['game']]}", ', '.join(p['gear'][k]['full'] for k, _ in SLOTS if k in p['gear'])) for p in recent]
    rss = '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>' + SITE + '</title><link>' + BASE + '</link><description>프로게이머 마우스·키보드·모니터 장비 모음</description><language>ko</language>\n' + ''.join(f'<item><title>{esc(t)}</title><link>{ORIGIN}{u}</link><description>{esc(d)}</description></item>\n' for u, t, d in items) + '</channel></rss>\n'
    open(os.path.join(OUT, 'rss.xml'), 'w', encoding='utf-8').write(rss)
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    nf = shell(f'페이지를 찾을 수 없어요 | {SITE}', '없는 페이지', f'{ROOT}404.html', f'<section class="hero"><div class="wrap"><h1>페이지를 찾을 수 없어요</h1><p class="lead">주소가 바뀌었거나 없는 선수일 수 있어요.</p><a class="btn" href="{ROOT}">첫 화면으로 가기 →</a></div></section>')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    print(f'players={len(ps)} pages={len(pages)} kr={sum(p["kr"] for p in pages)} urls={len(urls)}')

if __name__ == '__main__':
    main()
