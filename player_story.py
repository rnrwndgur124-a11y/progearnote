"""선수 페이지 고유 분석(2026-12-23): 장비 순위를 나열하는 대신, 같은 게임 프로와 견줘 '이 선수가 남다른 점'만 골라 보여 준다.
후보를 모두 계산해 두드러진 순서로 최대 4개. 두드러진 점이 2개 미만이면 쓰지 않는다. 이유는 추측하지 않는다."""
import collections, html, re
E = html.escape
_C = {}; STAT = collections.Counter()
SK = lambda n: re.sub(r'[^a-z0-9]', '', (n or '').lower().replace('+', 'plus'))   # build.skey 와 같은 열쇠(2026-12-24)

def _g(B, g):
    if g in _C: return _C[g]
    L = [p for p in B.ALL_PS if p['game'] == g and not B.prerel(p)]; D = {'gear': {}, 'w': [], 'hz': collections.Counter(), 'team': collections.defaultdict(list)}
    for k, _ in B.SLOTS:
        c = collections.Counter(B.norm(p['gear'][k]['full']) for p in L if p['gear'].get(k, {}).get('full')); D['gear'][k] = (c, sum(c.values()), {n: i for i, (n, _) in enumerate(c.most_common(), 1)})
    # 2026-12-29 03:30: '모두 ○○ 프로 사용 1위'가 2018년부터 전체 기록 기준이라 최근 2년 1위(순위 페이지)와 다를 수 있음 → 최근 2년 1위도 같이 센다
    LR = B.RECENT.split(B, L)[0]; D['top_r'] = {}
    for k, _ in B.SLOTS:
        c = collections.Counter(B.norm(p['gear'][k]['full']) for p in LR if p['gear'].get(k, {}).get('full'))
        if sum(c.values()) >= 30:
            mc = c.most_common(2); D['top_r'][k] = None if len(mc) > 1 and mc[0][1] == mc[1][1] else mc[0][0]
    for p in L:
        s = B.MSPEC.get(SK(p['gear'].get('mouse', {}).get('full', '')))
        if s and s.get('g'): D['w'].append(s['g'])
        r = re.match(r'\d+', str(p.get('refresh') or ''))
        if r: D['hz'][int(r.group(0))] += 1
        if p['team']: D['team'][p['team']].append(p)
    D['w'].sort(); _C[g] = D; return D

def _wa(x):   # 숫자 뒤 '와/과'(2026-12-28: '중앙값 248와' → '248과', 우리말로 읽음)
    t = f"{x:g}"
    if '.' not in t and t.rstrip('0') != t: return '과'
    return '와' if t[-1] in '2459' else '과'

def _ro(x):   # 숫자 뒤 '로/으로'(2026-12-24: 'eDPI 1236로' → '1236으로')
    t = f"{x:g}".rstrip('0').rstrip('.') if '.' in f"{x:g}" else f"{x:g}"
    if '.' in t: d = t[-1]
    else:
        z = len(t) - len(t.rstrip('0')); d = t.rstrip('0')[-1:] if z == 0 else 'z'
    return '으로' if d in '36z' else '로'

def story(B, p):
    _rel = B.RELEASED.get(p['game'])
    if _rel and re.match(r'20\d\d-\d\d', p.get('date') or '') and p['date'] < _rel:
        return ''   # 2026-12-27 22시: 게임이 나오기 전 날짜의 장비 기록(예: 발로란트 Zest 2018-11-17)을 그 게임 프로 전체와 견주지 않는다
    D = _g(B, p['game']); g = B.GAMES[p['game']]; me = E(p['id']); F = []
    s = p.get('set') or {}; e = s.get('edpi'); pool = B.GEDPI.get(p['game'], [])
    if e and len(pool) >= 60:
        lo = sum(x < e for x in pool) / len(pool) * 100; med = sorted(pool)[len(pool) // 2]
        if lo <= 12: F.append((3 - lo / 10, 'sens', f"<b>감도가 아주 낮은 편입니다.</b> eDPI {e:g}{_ro(e)}, {g} 프로 {len(pool):,}명 가운데 이보다 낮은 사람은 {lo:.0f}%뿐입니다. 중앙값 {med:g}의 {e / med:.2f}배라 같은 각도를 돌리려면 손을 더 많이 움직여야 합니다."))
        elif lo >= 88: F.append((3 - (100 - lo) / 10, 'sens', f"<b>감도가 아주 높은 편입니다.</b> eDPI {e:g}{_ro(e)}, {g} 프로 {len(pool):,}명 가운데 {lo:.0f}%가 이보다 낮은 감도를 씁니다. 중앙값 {med:g}의 {e / med:.2f}배라 손을 조금만 움직여도 화면이 크게 돕니다."))
        elif abs(e / med - 1) <= .06: F.append((1.0, 'sens', f"<b>감도는 거의 한가운데입니다.</b> eDPI {e:g}{_ro(e)} {g} 프로 {len(pool):,}명의 중앙값 {med:g}{_wa(med)} 비슷합니다. 처음 감도를 정할 때 기준으로 삼기 좋은 값입니다."))
    m = p['gear'].get('mouse', {}).get('full'); ms = B.MSPEC.get(SK(m or ''))
    if ms and ms.get('g') and len(D['w']) >= 60:
        lt = sum(x < ms['g'] for x in D['w']) / len(D['w']) * 100; mw = D['w'][len(D['w']) // 2]
        if lt >= 85: F.append((2.2 + (lt - 85) / 20, 'w', f"<b>무거운 마우스를 씁니다.</b> {B.glink(m)}{B.jn(m, '은', '제품')} 공식 무게 {ms['g']:g}g으로, 무게를 아는 {g} 프로 {len(D['w']):,}명 중 {lt:.0f}%가 더 가벼운 마우스를 씁니다(중앙값 {mw:g}g)."))
        elif lt <= 15: F.append((2.2 + (15 - lt) / 20, 'w', f"<b>가벼운 마우스를 고른 쪽입니다.</b> {B.glink(m)}{B.jn(m, '은', '제품')} 공식 무게 {ms['g']:g}g이고, 이보다 가벼운 마우스를 쓰는 {g} 프로는 {lt:.0f}%입니다(중앙값 {mw:g}g)."))
    rare = []; pop = []
    for k, _ in B.SLOTS:
        f = p['gear'].get(k, {}).get('full'); c, n, rk = D['gear'][k]
        if not f or n < 80: continue
        v = c[B.norm(f)]
        if v <= max(2, n * .004) and B.RECENT.model_like(f): rare.append((v, k, f, n))
        if rk.get(B.norm(f)) == 1: pop.append((k, f, v / n * 100))
    if rare:
        rare.sort(key=lambda t: t[0]); v, k, f, n = rare[0]
        F.append((2.6 - v / 5, 'rare', f"<b>{B.SLOT_KO[k]}는 흔치 않은 선택입니다.</b>" .replace('셋는', '셋은').replace('스는', '스는') + f" {B.glink(f)}{B.jn(f, '을', '제품')} 쓰는 {g} 프로는 {n:,}명 중 {v}명" + ("으로, 우리 기록에서는 이 선수뿐입니다." if v == 1 else "뿐입니다.") + (f" {B.SLOT_KO[rare[1][1]]}({B.glink(rare[1][2])})도 {rare[1][0]}명만 씁니다." if len(rare) > 1 else '')))
    if len(pop) >= 3:
        diff = [(k, D['top_r'][k]) for k, f, x in pop if D['top_r'].get(k) and D['top_r'][k] != B.norm(f)]
        _nm = lambda nk: B.PRODUCTS.get(nk, {}).get('name', nk)
        tail = (" 지금 살 장비를 고른다면 " + B.RECENT.since_txt(B) + " 이후 기록 1위도 같이 보세요: " + ', '.join(f"{B.SLOT_KO[k]} {B.glink(_nm(nk))}" for k, nk in diff) + "." if diff
                else " 최근 2년 기록으로 세어도 1위가 같아, 무난한 조합을 찾는다면 참고하기 좋습니다." if all(D['top_r'].get(k) for k, f, x in pop)
                else " 최근 2년 기록은 부위에 따라 30명이 안 되거나 공동 1위라 따로 견주지 않았습니다.")
        F.append((1.6 + len(pop) / 4, 'pop', f"<b>가장 많이 쓰는 제품을 골라 모은 구성입니다.</b> " + ', '.join(f"{B.SLOT_KO[k]} {B.glink(f)}({x:.0f}%)" for k, f, x in pop) + f"가 모두 2018년부터 모은 {g} 프로 전체 기록에서 사용 1위입니다." + tail))
    br = collections.Counter(x['full'].split()[0].lower() for x in p['gear'].values() if x.get('full'))
    if br and br.most_common(1)[0][1] >= 4:
        b, v = br.most_common(1)[0]; nm = next(x['full'].split()[0] for x in p['gear'].values() if x['full'].lower().startswith(b))
        F.append((2.3, 'brand', f"<b>장비를 한 브랜드로 맞췄습니다.</b> 기록된 {sum(br.values())}개 가운데 {v}개가 {E(nm)}입니다. 후원 때문인지는 기록에 없습니다."))
    tm = [q for q in D['team'].get(p['team'], []) if q is not p] if p['team'] else []
    if len(tm) >= 2:
        best = None
        for k, _ in B.SLOTS:
            f = p['gear'].get(k, {}).get('full')
            if not f: continue
            a = [q for q in tm if q['gear'].get(k, {}).get('full')]; same = [q for q in a if B.norm(q['gear'][k]['full']) == B.norm(f)]
            if len(same) >= 2 and len(same) / len(a) >= .5 and (not best or len(same) > best[0]): best = (len(same), len(a), k, f, same)
        if best:
            v, n, k, f, same = best
            F.append((2.0 + v / 10, 'team', f"<b>팀 동료와 같은 {B.SLOT_KO[k]}입니다.</b> 기록이 있는 {E(p['team'])} 동료 {n}명 중 {v}명({', '.join(E(q['id']) for q in same[:4])})도 {B.glink(f)}{B.jn(f, '을', '제품')} 씁니다."))
        ed = [q for q in tm if (q.get('set') or {}).get('edpi')]
        if e and len(ed) >= 2:
            ab = sum(q['set']['edpi'] < e for q in ed)
            if ab in (0, len(ed)): F.append((1.9, 'tsens', f"<b>팀에서 감도가 가장 {'낮습니다' if ab == 0 else '높습니다'}.</b> 감도 기록이 있는 {E(p['team'])} 동료 {len(ed)}명은 eDPI {min(q['set']['edpi'] for q in ed):g}~{max(q['set']['edpi'] for q in ed):g}이고, {me}{B.jn(me, '은', '제품')} {e:g}입니다."))
    hz = re.match(r'\d+', str(p.get('refresh') or '')); T = sum(D['hz'].values())
    if hz and T >= 80:
        h = int(hz.group(0)); up = sum(v for x, v in D['hz'].items() if x >= h) / T * 100
        if h >= 360 and up <= 25: F.append((1.7 + (25 - up) / 25, 'hz', f"<b>주사율이 높은 모니터 설정입니다.</b> {h}Hz로 기록돼 있고, {g} 프로 {T:,}명 중 {h}Hz 이상을 쓰는 사람은 {up:.0f}%입니다."))
        elif h <= 144 and sum(v for x, v in D['hz'].items() if x > h) / T >= .6: F.append((1.7, 'hz', f"<b>주사율은 {h}Hz로 기록돼 있습니다.</b> {g} 프로의 {sum(v for x, v in D['hz'].items() if x > h) / T * 100:.0f}%가 이보다 높은 주사율을 쓰므로, 오래된 설정일 수 있습니다."))
    F.sort(key=lambda t: -t[0])
    if len(F) < 2: STAT['few'] += 1; return ''
    for _, k, _t in F[:4]: STAT[k] += 1
    yr = p['date'][:10] or '날짜 미상'
    return (f"<section class='sec' id='story'><div class='sec-h'><div><h2>{me} 세팅에서 눈에 띄는 점</h2><p>{E(yr)} 기록을 같은 게임 프로 전체와 비교했습니다</p></div></div><ul style='padding-left:20px;line-height:1.8;max-width:760px'>"
            + ''.join(f"<li style='margin:0 0 10px'>{t}</li>" for _, _, t in F[:4]) + "</ul></section>")
