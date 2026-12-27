"""손글 분석(data/product_facts.json) record 문장의 숫자를 빌드할 때 사이트 기준으로 계산해 채운다(2026-12-24).
왜: 손으로 적은 숫자가 집계 범위(빠진 게임 포함 여부)·기간(최근 2년 기준일이 매달 바뀜)에 따라 제품 페이지 표와 어긋났다(facts_check.py 40곳).
그래서 record 안의 숫자는 아래 표시로 적고, 숫자는 제품 페이지 표·순위와 같은 함수(build.gear_counts, recent.split, 사이트 GAMES)로 센다.

표시(대괄호 두 겹). Name 을 빼면 지금 페이지 제품, slot 은 지금 페이지 부위. g 는 GAME_SHORT(cs·val·ow·apex·r6 …).
  [[since]]          최근 2년 시작 달(예: 2024년 12월)
  [[today]]          집계 날짜(빌드 날짜)
  [[N]] [[N:slot]]   최근 2년 그 부위가 확인된 프로 수
  [[C]] [[C:Name]]   최근 2년 그 제품을 쓰는 프로 수     [[P]] [[P:Name]] 그 비율(%, 소수 1자리)
  [[R]] [[R:Name]]   최근 2년 순위(같은 수면 '공동 N')  — 이름에 띄어쓰기가 없는 'Custom' 같은 표기는 순위에서 뺀다(사이트 순위표와 같음)
  [[GN:g]] [[GC:g]] [[GC:g:Name]] [[GR:g]] [[GR:g:Name]] [[GP:g]]   같은 값을 그 게임 안에서만
  [[AN]] [[AC]] [[AC:Name]] [[AP]]   전체 기간(모든 해) 값
  [[AGN:g]] [[AGC:g]] [[AGC:g:Name]] 전체 기간 그 게임 안
  [[AR]] [[AGR:g]] [[AGP:g]]           전체 기간 순위·게임 안 비율
  [[KGN:g]] [[KGC:g:Name]]             최근 2년 그 게임 한국 선수(kr) 안에서만 — 기록 수·제품 수(2026-12-27 21시)
  [[KN]] [[KC]] [[KC:Name]]           최근 2년 한국 선수 — 모든 게임(2026-12-28 04시)
  [[KAN]] [[KAC]] [[KAC:Name]] [[KAGN:g]] [[KAGC:g:Name]]   전체 기간 한국 선수 — 모든 게임 / 그 게임(2026-12-28 02시: '한국 선수 기록 39명' 같은 손 숫자를 없애려고)
  [[GYN:g:2024]] [[GYC:g:2024]] [[GYC:g:2024:Name]] [[GYP:g:2024]]  그 게임 그해(장비 날짜) 기록 수·제품 수·비율(%) (2026-12-28 02시)
  [[YN:2026]] [[YC:2026]]              그해 그 부위가 확인된 프로 수 · 그중 이 제품 수
  [[Y:2024]] [[Y:2024:Name]]          그해 확인된 프로 가운데 비율(%) — 제품 페이지 '연도별 사용 비율' 표와 같은 셈법
  Name 자리에 'A|B|C' 를 쓰면 여러 표기를 합친 수, '~정규식' 을 쓰면 norm 이름이 그 식에 맞는 표기를 모두 합친 수(계열 합계).
  ([[R]] 은 하나의 이름에만 쓴다.)
"""
import collections, re

_S = {}


def _ctx(B):
    if _S.get('id') == id(B.ALL_PS):
        return _S
    _S.clear(); _S['id'] = id(B.ALL_PS)
    ps = B.ALL_PS
    new, _ = B.RECENT.split(B, ps)
    _S['new'], _S['all'] = new, ps
    _S['short'] = {v: k for k, v in B.GAME_SHORT.items()}
    return _S


def _count(B, key, ps, slot):
    S = _S
    if key not in S:
        sub = [p for p in ps if p['gear'].get(slot, {}).get('full')]
        c = B.gear_counts(sub, slot)
        rows = [(B.norm(n), v) for n, v in c.most_common()]
        rk = [v for n, v in c.most_common() if B.RECENT.model_like(n)]
        S[key] = (len(sub), dict(rows), rk)
    return S[key]


def _rank(v, rk):
    if not v:
        return '-'
    r = 1 + sum(1 for x in rk if x > v)
    return ('공동 ' if rk.count(v) > 1 else '') + str(r)


def _year(B, y, slot, game=None):
    key = ('Y', y, slot, game)
    if key not in _S:
        sub = [p for p in _S['all'] if p['date'][:4] == y and p['gear'].get(slot, {}).get('full') and (game is None or p['game'] == game)]
        _S[key] = (len(sub), collections.Counter(B.norm(p['gear'][slot]['full']) for p in sub))
    return _S[key]


def value(B, x, tok):
    if tok.startswith('X:'):   # 2026-12-28 03시: 브랜드·나라 묶음 표시는 선수 손글과 같은 함수(player_stats._x)
        import player_stats
        return player_stats._x(B, tok.split(':')[1:])
    S = _ctx(B)
    a = tok.split(':')
    op = a[0]
    slot = x['slot']
    if op == 'since':
        return B.RECENT.since_txt(B)
    if op == 'today':
        return B.TODAY
    if op == 'N' and len(a) > 1:
        slot = a[1]
    game = None
    if op in ('GN', 'GC', 'GR', 'GP', 'AGN', 'AGC', 'AGR', 'AGP', 'KGN', 'KGC', 'KAGN', 'KAGC'):
        game = S['short'][a[1]]
        rest = a[2:]
    elif op in ('GYN', 'GYC', 'GYP'):
        game = S['short'][a[1]]
        rest = a[3:]
    elif op in ('Y', 'YN', 'YC'):
        rest = a[2:]
    else:
        rest = a[1:] if op not in ('N', 'KN') else []
    name = ':'.join(rest) if rest else x['name']
    me = B.norm(name)
    def pick(rows):
        if name.startswith('~'):
            r = re.compile(name[1:]); return sum(v for k, v in rows.items() if r.search(k))
        if '|' in name:
            return sum(rows.get(B.norm(n), 0) for n in name.split('|'))
        return rows.get(me, 0)
    if op in ('GYN', 'GYC', 'GYP'):
        t, c = _year(B, a[2], slot, game)
        if op == 'GYN': return f"{t:,}"
        if op == 'GYC': return f"{pick(c):,}"
        return f"{pick(c) / t * 100:.1f}" if t else '0'
    if op in ('Y', 'YN', 'YC'):
        t, c = _year(B, a[1], slot)
        if op == 'YN': return f"{t:,}"
        if op == 'YC': return f"{pick(c):,}"
        return f"{pick(c) / t * 100:.1f}" if t else '0'
    alltime = op.startswith('A') or op.startswith('KA')
    base = S['all'] if alltime else S['new']
    if game:
        base = [p for p in base if p['game'] == game]
    kr = op.startswith('K')
    if kr:
        base = [p for p in base if p.get('kr')]
    n, rows, rk = _count(B, (alltime, game, slot) + (('kr',) if kr else ()), base, slot)
    v = pick(rows)
    if op in ('N', 'GN', 'AN', 'AGN', 'KN', 'KGN', 'KAN', 'KAGN'):
        return f"{n:,}"
    if op in ('C', 'GC', 'AC', 'AGC', 'KC', 'KGC', 'KAC', 'KAGC'):
        return f"{v:,}"
    if op in ('P', 'GP', 'AP', 'AGP'):
        return f"{v / n * 100:.1f}" if n else '0'
    if op in ('R', 'GR', 'AR', 'AGR'):
        return _rank(v, rk)
    raise KeyError(tok)


def render(B, x, text):
    return re.sub(r'\[\[([^\]]+)\]\]', lambda m: value(B, x, m.group(1)), text)
