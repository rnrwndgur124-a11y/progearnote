"""리퀴피디아 공식 MediaWiki API로 선수 장비(Hardware table)를 받아 data/players.json에 저장한다.
이용 규칙: 웹 화면 긁기 금지, API만 사용, 요청 사이 2초 이상, 식별 가능한 User-Agent, gzip.
글 내용은 CC BY-SA 3.0 → 사이트에 출처 표시."""
import datetime, json, os, re, sys, time, gzip, urllib.request, urllib.parse

UA = 'ProGearNote/1.0 (https://progearnote.com/; https://github.com/rnrwndgur124-a11y/progearnote/issues)'
WIKIS = ['valorant', 'counterstrike', 'overwatch', 'pubg', 'apexlegends', 'rainbowsix', 'starcraft2', 'starcraft', 'warcraft', 'ageofempires', 'stormgate', 'dota2', 'rocketleague', 'fortnite', 'callofduty', 'marvelrivals', 'deadlock', 'worldofwarcraft', 'osu', 'fighters', 'smash', 'trackmania', 'hearthstone', 'halo', 'leagueoflegends', 'quake', 'thefinals', 'naraka', 'crossfire', 'teamfortress', 'paladins', 'smite', 'pubgmobile', 'mobilelegends', 'freefire', 'wildrift', 'easportsfc', 'simracing', 'splitgate', 'heroes', 'artifact', 'arenaofvalor', 'brawlstars', 'clashroyale', 'chess']
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'players.json')
KEEP = ('mouse-', 'keyboard-', 'pad-', 'headset-', 'monitor-')
_last = [0.0]
HWKEYS = {}

def api(wiki, params):
    wait = 2.2 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    q = urllib.parse.urlencode({**params, 'format': 'json'})
    req = urllib.request.Request(f'https://liquipedia.net/{wiki}/api.php?{q}', headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    data = gzip.decompress(data)
                _last[0] = time.time()
                return json.loads(data)
        except Exception as e:
            _last[0] = time.time()
            print(f'  retry {attempt + 1}: {e}', file=sys.stderr)
            # 2026-12-26: 12/25 예약 실행이 첫 요청부터 429(요청 과다)로 10·20·30초 재시도 뒤 실패 → 429 는 Retry-After 를 따르고 없으면 1·2·3분 쉰다(최대 5분)
            if getattr(e, 'code', None) == 429:
                try:
                    ra = int(e.headers.get('Retry-After') or 0)
                except Exception:
                    ra = 0
                time.sleep(min(300, max(ra, 60 * (attempt + 1))))
            else:
                time.sleep(10 * (attempt + 1))
    raise RuntimeError('API failed')

def tpl(w, name):
    m = re.search(r'\{\{\s*' + name, w, re.I)
    if not m:
        return None
    i, d, j = m.start(), 0, m.start()
    while j < len(w):
        if w.startswith('{{', j):
            d += 1; j += 2; continue
        if w.startswith('}}', j):
            d -= 1; j += 2
            if d == 0:
                break
            continue
        j += 1
    return w[i:j]

def params(t):
    o = {}
    if not t:
        return o
    body = re.sub(r'<ref[^>]*/>', '', t)
    body = re.sub(r'<ref[\s\S]*?</ref>', '', body)
    d, cur, parts, i = 0, '', [], 2
    while i < len(body) - 2:
        c2 = body[i:i + 2]
        if c2 in ('{{', '[['):
            d += 1; cur += c2; i += 2; continue
        if c2 in ('}}', ']]'):
            d -= 1; cur += c2; i += 2; continue
        if body[i] == '|' and d == 0:
            parts.append(cur); cur = ''; i += 1; continue
        cur += body[i]; i += 1
    parts.append(cur)
    for p in parts[1:]:
        k = p.find('=')
        if k > 0:
            o[p[:k].strip()] = p[k + 1:].strip()
    return o

SLOTS = ('mouse', 'keyboard', 'pad', 'headset', 'monitor')
CHANGES = os.path.join(os.path.dirname(OUT), 'changes.json')

def _full(hw, k):
    return ' '.join(x for x in [hw.get(k + '-brand', '').strip(), hw.get(k + '-model', '').strip()] if x)

def record_changes(old, new, day):
    # 장비가 바뀐 선수를 data/changes.json 에 쌓는다 (최근 1000건)
    try:
        ch = json.load(open(CHANGES, encoding='utf-8'))
    except Exception:
        ch = []
    seen = {(c['g'], c['t'], c['s'], c['to']) for c in ch}
    for wiki, rows in new.items():
        prev = {r['t']: r for r in old.get(wiki, [])}
        for r in rows:
            o = prev.get(r['t'])
            if not o:
                continue
            for k in SLOTS:
                a, b = _full(o.get('hw', {}), k), _full(r.get('hw', {}), k)
                if a and b and a.lower() != b.lower() and (wiki, r['t'], k, b) not in seen:
                    ch.append({'d': day, 'g': wiki, 't': r['t'], 's': k, 'from': a, 'to': b})
    ch.sort(key=lambda c: c['d'], reverse=True)
    json.dump(ch[:1000], open(CHANGES, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def main():
    out = {}
    for wiki in WIKIS:
        titles, cont = [], {}
        while True:
            j = api(wiki, {'action': 'query', 'list': 'embeddedin', 'eititle': 'Template:Hardware_table', 'einamespace': 0, 'eilimit': 500, **cont})
            titles += [x['title'] for x in j['query']['embeddedin']]
            if 'continue' not in j:
                break
            cont = {'eicontinue': j['continue']['eicontinue']}
        print(wiki, len(titles), 'pages', file=sys.stderr)
        if not titles:
            continue
        rows = []
        for i in range(0, len(titles), 50):
            j = api(wiki, {'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'titles': '|'.join(titles[i:i + 50])})
            for p in j['query']['pages'].values():
                wt = (p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}).get('*', '')
                inf = params(tpl(wt, 'Infobox player'))
                _hp = params(tpl(wt, 'Hardware table'))
                for _k in _hp: HWKEYS[_k] = HWKEYS.get(_k, 0) + 1
                hw = {k: v[:120] for k, v in _hp.items() if k.startswith(KEEP) or k in ('date', 'refresh-rate', 'w', 'h') or re.fullmatch(r'(mouse-)?(dpi|sens|sensitivity|edpi|hz|polling|zoom|zoom-sens|windows-sens|crosshair)', k)}
                st = {}
                for _m in re.finditer(r'\{\{\s*([A-Za-z][A-Za-z _]*?[Ss]ettings[A-Za-z _]*?)\s*[|\n}]', wt):
                    _nm = _m.group(1).strip()
                    if 'hardware' in _nm.lower() or _nm in st or len(st) >= 4:
                        continue
                    HWKEYS['T:' + _nm] = HWKEYS.get('T:' + _nm, 0) + 1
                    _sp = params(tpl(wt, re.escape(_nm)))
                    _d = {k: v[:40] for k, v in list(_sp.items())[:30] if v and not k.startswith('ref')}
                    if _d:
                        st[_nm] = _d
                rows.append({'t': p['title'], 'id': inf.get('id', p['title']), 'set': st, 'name': inf.get('name', ''), 'rom': inf.get('romanized_name', ''),
                             'lid': inf.get('localid', ''), 'country': inf.get('country', ''), 'status': inf.get('status', ''), 'team': inf.get('team', ''), 'hw': hw,
                             'role': ','.join(x for x in [inf.get('role', ''), inf.get('role2', ''), inf.get('roles', '')] if x)[:60]})
        out[wiki] = rows
    if sum(len(v) for v in out.values()) < 500:
        sys.exit('too few players, keeping old data')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try:
        old = json.load(open(OUT, encoding='utf-8'))
        record_changes(old, out, datetime.datetime.utcnow().strftime('%Y-%m-%d'))
    except FileNotFoundError:
        pass
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(dict(sorted(HWKEYS.items(), key=lambda x: -x[1])[:80]), open(os.path.join(os.path.dirname(OUT), 'hw_keys.json'), 'w'), indent=0)
    print('saved', {k: len(v) for k, v in out.items()}, file=sys.stderr)

if __name__ == '__main__':
    main()
