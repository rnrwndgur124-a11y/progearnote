"""선수 손글 분석(data/player_facts.json) 문장의 숫자를 빌드할 때 계산해 채운다(2026-12-25).
왜: '2024년 12월 이후 발로란트 감도 기록 182명' 같은 숫자를 손으로 적었더니 매일 선수 데이터가 갱신되면서 179·181·182명으로
어긋났고, 연도별 중앙값을 다른 해 값으로 잘못 적은 일도 있었다(overwatch:rascal, 2020년 중앙값 4,440을 4,000으로).
그래서 take·facts 문장 안의 집계 숫자는 아래 표시로 적고, 숫자는 사이트 감도 리포트와 같은 기준으로 센다.

감도 표시 [[E:op:기간]] [[E:op:기간:값]] — 그 선수 게임 안에서, eDPI 가 있고 한 바퀴 8~150cm(자릿수 오류 제외, build.sens_recent 와 같음)인 기록만.
  기간: 앞에 k 를 붙이면 한국 선수만(ka·km2024-12). a = 전체 기간(build.GEDPI 와 같은 기준) / m2024-12 = 감도 날짜가 2024년 12월 이후 / f2025 = 2025년 이후 / y2020 = 2020년 한 해
        (감도 날짜가 없으면 장비 날짜, build.sens_year 와 같은 규칙)
  op: n 기록 수 · med 중앙값 · slow 값보다 낮은 사람 · fast 값보다 높은 사람 · eq 같은 사람 · fastpct·slowpct 비율(%, 반올림)
      le·ge 값 이하·이상 · lepct·gepct 그 비율
      dpi 그 DPI 를 쓰는 사람(값=DPI) · hzn 폴링이 적힌 사람 · hz 그 폴링을 쓰는 사람(값=Hz)
해상도 표시 [[R:n:기간]] 해상도가 적힌 기록 수 · [[R:res:기간:1280x960]] 그 해상도 수 (장비 날짜 기준)
장비 표시 [[@부위:제품 표시]] — facts_stats.py 의 제품 표시를 그대로 쓴다(예: [[@mouse:GC:ow:Logitech G PRO X SUPERLIGHT 2]]).
  그 게임 그해 장비: [[@부위:GYN:ow:2021]] [[@부위:GYC:ow:2021:Name]] [[@부위:GYR:ow:2021:Name]](순위) [[@부위:GYTOP:ow:2021]](1위 수) (장비 날짜 기준,
  해는 '2018-2019'처럼 범위도 됨, Name 은 'A|B' 또는 '~정규식')
  그 게임 1위 제품 사용자 수: [[@부위:GTOP:wc3]](최근 2년) [[@부위:AGTOP:wc3]](전체 기간)
  전체 선수 수: [[X:all]] (사이트 기준 선수 기록 수)
  브랜드·나라 묶음 [[X:op:부위:게임:기간:정규식(:나라)]] (2026-12-28 03시: '태국 선수 22명'·'VGN·어택샤크·MCHOSE 기록 34건' 같은 손 숫자를 없애려고)
    부위 = mouse·keyboard … 또는 'mouse+keyboard' 또는 any(모든 부위) · 게임 = GAME_SHORT 또는 * · 기간 = a(전체)·r(최근 2년, 제품 표와 같은 recent.split)·f2024(장비 날짜 그해 이후)
    정규식 = 장비 원래 이름에 대소문자 무시로 찾음('.' 이면 그 부위가 적힌 기록 전부) · 나라 = country 값(예: Thailand), 생략하면 모든 나라
    op: p 사람 수 · n 기록 수(부위별 건수) · cty:나라 그중 그 나라 사람 수 · ncty:나라 그 나라 기록 수 · topncty 기록이 가장 많은 나라의 기록 수 · topcty 사람 수가 가장 많은 나라의 사람 수 · players 나라 조건만 맞는 선수 수(장비 무관, 게임·기간 적용) · pstat:Retired 그중 상태가 그 값인 선수 수(장비 무관) · 나라 자리 KR = 한국 선수 표시
  (2026-12-25 15시: 선수 손글의 '마우스 221명 중 42명(1위)' 같은 장비 개수 문장 121곳을 모두 이 표시로 바꿈)
"""
import re
import statistics
import facts_stats as F


def _sdate(p):
    for d in (p['set'].get('date') or '', p['date'] or ''):
        m = re.match(r'(20\d\d)-(0?[1-9]|1[0-2])-', d)
        if m:
            return f"{m.group(1)}-{int(m.group(2)):02d}"
    return ''


def _pool(B, game, win):
    key = ('E', id(B.ALL_PS), game, win)
    if key in F._S:
        return F._S[key]
    out = []
    if win[:1] == 'k':   # 2026-12-28: 한국 선수(kr)만 — '한국 프로 96명 중앙값' 같은 손 숫자를 없애려고. 예: ka · km2024-12
        out = [p for p in _pool(B, game, win[1:]) if p.get('kr')]
        F._S[key] = out
        return out
    if win == 'a':   # 전체 기간: 선수 페이지 '○○ 프로 N명 중' 문장과 같은 build.GEDPI 기준(날짜 없어도 포함, 중앙값의 1/6~6배만)
        L = sorted(p['set']['edpi'] for p in B.ALL_PS if p['game'] == game and p['set'].get('edpi'))
        m = L[len(L) // 2] if L else 0
        out = [p for p in B.ALL_PS if p['game'] == game and p['set'].get('edpi') and m / 6 <= p['set']['edpi'] <= m * 6]
        F._S[key] = out
        return out
    for p in B.ALL_PS:
        if p['game'] != game or not p['set'].get('edpi'):
            continue
        if game in B.YAW and not (8 <= B.sens_cm(p) <= 150):
            continue
        d = _sdate(p)
        if not d:
            continue
        if win[0] == 'm' and d >= win[1:]:
            out.append(p)
        elif win[0] == 'f' and d[:4] >= win[1:]:
            out.append(p)
        elif win[0] == 'y' and d[:4] == win[1:]:
            out.append(p)
    F._S[key] = out
    return out


def _fmt(v):
    v = float(v)
    return f"{v:,.0f}" if v == int(v) else f"{v:,.1f}".rstrip('0')


def _hz(p):
    m = re.match(r'\s*(\d[\d,]*)', str(p['set'].get('hz') or ''))
    return int(m.group(1).replace(',', '')) if m else None


def value(B, p, tok):
    if tok.startswith('@'):
        slot, rest = tok[1:].split(':', 1)
        a = rest.split(':')
        if a[0] in ('GYN', 'GYC', 'GYR', 'GYTOP'):
            game = {v: k for k, v in B.GAME_SHORT.items()}[a[1]]
            y0, _, y1 = a[2].partition('-')   # '2021' 또는 '2018-2019'(두 해 포함)
            y1 = y1 or y0
            sub = [q for q in B.ALL_PS if q['game'] == game and y0 <= q['date'][:4] <= y1 and q['gear'].get(slot, {}).get('full')]
            if a[0] == 'GYN':
                return f"{len(sub):,}"
            c = B.gear_counts(sub, slot)
            rows = {}
            for n, v in c.items():
                rows[B.norm(n)] = rows.get(B.norm(n), 0) + v
            rk = [v for n, v in c.most_common() if B.RECENT.model_like(n)]
            if a[0] == 'GYTOP':
                return f"{max(rk) if rk else 0:,}"
            nm = ':'.join(a[3:])
            if nm.startswith('~'):
                r = re.compile(nm[1:]); v = sum(x for k, x in rows.items() if r.search(k))
            else:
                v = sum(rows.get(B.norm(n), 0) for n in nm.split('|'))
            if a[0] == 'GYC':
                return f"{v:,}"
            return F._rank(v, rk)
        if a[0] in ('GTOP', 'AGTOP'):   # 그 게임 안 1위 제품의 사용자 수(최근 2년 / 전체 기간)
            F._ctx(B)
            game = {v: k for k, v in B.GAME_SHORT.items()}[a[1]]
            base = [q for q in (F._S['new'] if a[0] == 'GTOP' else F._S['all']) if q['game'] == game]
            n, rows, rk = F._count(B, (a[0] == 'AGTOP', game, slot), base, slot)
            return f"{max(rk) if rk else 0:,}"
        F._ctx(B)
        return F.value(B, {'slot': slot, 'name': ''}, rest)
    a = tok.split(':')
    if a[0] == 'X':
        return _x(B, a[1:])
    if a[0] == 'F':   # 2026-12-28 01시: 모니터 주사율 — 장비 날짜 기준, 주사율이 적힌 기록(제조사 최대값 초과 오류·게임 출시 전 기록 제외). [[F:n:m2024-12]] [[F:ge:m2024-12:480]] [[F:eq:m2024-12:600]]
        win = a[2]
        def _rhz(q):
            r = str(q.get('refresh') or '')
            return int(r) if r.isdigit() and 60 <= int(r) <= 1000 else 0
        L = [_rhz(q) for q in B.ALL_PS if q['game'] == p['game'] and _rhz(q) and q['date'] and not B.prerel(q)
             and (win == 'a' or (win[0] == 'm' and q['date'][:7] >= win[1:]) or (win[0] == 'f' and q['date'][:4] >= win[1:]) or (win[0] == 'y' and q['date'][:4] == win[1:]))]
        if a[1] == 'n':
            return f"{len(L):,}"
        x = int(a[3])
        return f"{sum(1 for v in L if (v >= x if a[1] == 'ge' else v == x)):,}"
    if a[0] == 'R':   # 해상도: 장비 날짜 기준, 해상도가 적힌 기록
        win = a[2]
        L = [q for q in B.ALL_PS if q['game'] == p['game'] and q.get('res') and q['date'] and (win == 'a' or (win[0] == 'm' and q['date'][:7] >= win[1:]) or (win[0] == 'f' and q['date'][:4] >= win[1:]))]
        if a[1] == 'n':
            return f"{len(L):,}"
        return f"{sum(1 for q in L if q['res'] == a[3]):,}"
    if a[0] != 'E':
        raise KeyError(tok)
    op, win = a[1], a[2]
    L = _pool(B, p['game'], win)
    e = sorted(q['set']['edpi'] for q in L)
    if op == 'n':
        return f"{len(e):,}"
    if op == 'med':
        return _fmt(statistics.median(e))
    if op == 'min':
        return _fmt(e[0])
    if op == 'hzn':
        return f"{sum(1 for q in L if _hz(q)):,}"
    x = float(a[3])
    if op == 'dpi':
        return f"{sum(1 for q in L if q['set'].get('dpi') == int(x)):,}"
    if op == 'hz':
        return f"{sum(1 for q in L if _hz(q) == int(x)):,}"
    c = {'slow': sum(v < x for v in e), 'fast': sum(v > x for v in e), 'eq': sum(v == x for v in e), 'le': sum(v <= x for v in e), 'ge': sum(v >= x for v in e)}
    if op in c:
        return f"{c[op]:,}"
    if op in ('fastpct', 'slowpct', 'lepct', 'gepct'):
        return f"{round(c[op[:-3]] / len(e) * 100)}"
    raise KeyError(tok)


def _x(B, a):
    """[[X:…]] 브랜드·나라 묶음 집계(설명은 맨 위)."""
    import collections
    if a[0] == 'all':
        return f"{len(B.ALL_PS):,}"
    op = a[0]
    if op == 'pstat':   # [[X:pstat:Retired:부위:게임:기간:정규식(:나라)]] 조건이 맞는 선수 중 status 가 그 값인 사람
        want, a = a[1], a[1:]
    if op in ('cty', 'ncty'):
        want, a = a[1], a[1:]
    slots, game, win, rx = a[1], a[2], a[3], a[4]
    cty = a[5] if len(a) > 5 else ''
    F._ctx(B)
    base = F._S['new'] if win == 'r' else F._S['all']
    gm = {v: k for k, v in B.GAME_SHORT.items()}
    if game != '*':
        base = [q for q in base if q['game'] == gm[game]]
    if win[:1] == 'f':
        base = [q for q in base if (q['date'] or '')[:4] >= win[1:]]
    if cty:
        base = [q for q in base if (q.get('kr') if cty == 'KR' else q.get('country') == cty)]   # KR = 사이트의 한국 선수 표시(kr)
    if op == 'players':
        return f"{len(base):,}"
    if op == 'pstat':
        return f"{sum(1 for q in base if (q.get('status') or '').lower() == want.lower()):,}"
    r = re.compile(rx, re.I)
    hit, n = [], 0
    for q in base:
        ks = [k for k, g in q['gear'].items() if g.get('full') and (slots == 'any' or k in slots.split('+')) and r.search(g['full'])]
        if ks:
            hit.append(q); n += len(ks)
    if op == 'p':
        return f"{len(hit):,}"
    if op == 'n':
        return f"{n:,}"
    if op == 'cty':
        return f"{sum(1 for q in hit if q.get('country') == want):,}"
    if op == 'ncty':   # 그 나라 선수의 기록 수(부위별 건수)
        return f"{sum(len([k for k, g in q['gear'].items() if g.get('full') and (slots == 'any' or k in slots.split('+')) and r.search(g['full'])]) for q in hit if q.get('country') == want):,}"
    if op in ('topncty', 'topnctyname'):   # 기록 수가 가장 많은 나라의 기록 수 / 그 나라 이름
        c = collections.Counter()
        for q in hit:
            if q.get('country'):
                c[q['country']] += len([k for k, g in q['gear'].items() if g.get('full') and (slots == 'any' or k in slots.split('+')) and r.search(g['full'])])
        if op == 'topnctyname':
            return c.most_common(1)[0][0] if c else ''
        return f"{c.most_common(1)[0][1] if c else 0:,}"
    if op == 'topcty':
        c = collections.Counter(q.get('country') for q in hit if q.get('country'))
        return f"{c.most_common(1)[0][1] if c else 0:,}"
    raise KeyError(op)


def render(B, p, text):
    return re.sub(r'\[\[([^\]]+)\]\]', lambda m: value(B, p, m.group(1)), text)
