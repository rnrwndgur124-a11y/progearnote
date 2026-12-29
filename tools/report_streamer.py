"""한국 게임 스트리머·유튜버 장비 공개 영상 집계 리포트 숫자 다시 세기: python3 tools/report_streamer.py
- 스트리머 쪽: data/pros/streamer.json (본인 영상·설명란에서 직접 밝힌 장비만 손으로 옮긴 39명). 한 사람이 같은 종류를 여러 개 밝혀도 '사람 수'로 센다.
- 프로 쪽: data/players.json 장비 기록 중 2025-01-01 이후 확인된 기록(사이트에 싣는 게임), 같은 선수는 기록 하나.
- 받은 제품: 메모(본인 말 요약)에 협찬·제공·공식 협업·광고·선물·받은 이 적힌 것. 본인이 밝힌 것만 셈 → 실제보다 적을 수 있음."""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
S = json.load(open(os.path.join(ROOT, 'data', 'pros', 'streamer.json'), encoding='utf-8'))['people']

def cat(label):
    l = label
    if l.startswith('마우스패드'): return 'pad'
    if l.startswith('마우스'): return 'mouse'
    if l.startswith('이어폰') or l == '유선 이어폰': return 'iem'
    if l == '헤드셋': return 'headset'
    if l == '헤드폰': return 'headphone'
    if l in ('키보드',): return 'kb'          # 송출용·사무용 키보드는 게임용이 아니라 뺀다
    if '마이크' in l: return 'mic'
    if l.startswith('사운드'): return 'sound'
    if l == '오디오 인터페이스': return 'ai'
    if l in ('웹캠', '카메라'): return 'cam'
    if l in ('방송 스위처', '단축키 패드', '방송 컨트롤러', '방송 단축키 패드'): return 'deck'
    if l in ('모니터', '게임용 모니터'): return 'mon'
    if l == '의자': return 'chair'
    if l in ('책상', '전동 책상'): return 'desk'
    if l in ('레이싱 휠',): return 'wheel'
    if l == '스마트폰': return 'phone'
    return 'etc'

def genre(role):
    r = role
    if '배그 모바일' in r: return '배그 모바일'
    if '배틀그라운드' in r: return '배틀그라운드'
    if '발로란트' in r: return '발로란트'
    if '리그 오브 레전드' in r: return '리그 오브 레전드'
    if '레이싱' in r or '카레이서' in r: return '레이싱'
    if '서든어택' in r: return '서든어택'
    return '기타'

GOT = re.compile(r'협찬|제공|협업(?!으로 주문)|광고로|선물|받은 것|받았|받아|보내 준|보내준|받음')
BR = (('레이저', 'Razer'), ('로지텍', 'Logitech'), ('벤큐 조위', 'ZOWIE'), ('조위', 'ZOWIE'), ('벡시', 'VAXEE'), ('vaxee', 'VAXEE'), ('펄사', 'Pulsar'), ('pulsar', 'Pulsar'),
      ('파이널마우스', 'Finalmouse'), ('엔드게임', 'Endgame Gear'), ('wlmouse', 'WLMOUSE'), ('사이록스', 'Scyrox'), ('프리플로우 사이록스', 'Scyrox'), ('로캣', 'Turtle Beach(ROCCAT)'),
      ('터틀비치', 'Turtle Beach(ROCCAT)'), ('커세어', 'Corsair'), ('어택샤크', 'ATTACK SHARK'), ('atk', 'ATK'), ('vxe', 'VXE'), ('소니', 'Sony'))
def mbrand(name):
    n = name.lower()
    for k, v in sorted(BR, key=lambda x: -len(x[0])):
        if n.startswith(k.lower()): return v
    return '기타'
RT = re.compile(r'(?<!아닌 )자석축|래피드|(?<![a-z])he(?![a-z])|\bHE\b|우팅|wooting|apex pro|에이펙스 프로|\bRT\b|rapid|8K HE', re.I)

def per_person():
    out = []
    for p in S:
        c = collections.defaultdict(list)
        for it in p['items']:
            c[cat(it[0])].append(it)
        out.append((p, c))
    return out

def pro_side():
    """2025-01-01 이후 확인된 프로 장비 기록(사이트에 싣는 게임, 선수당 기록 하나): 헤드셋 칸 이어폰 비율, 마우스 브랜드, 깊이 재는 키보드, 조위 모니터"""
    sys.argv = ['x']; sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        from facts_env import B, ps
        import report_headset_shift as H
        import report_keyboard as K
    R = [p for p in ps if (p.get('date') or '') >= '2025']
    out = {}
    for nm, L in (('all', R), ('kr', [p for p in R if p['country'] == 'South Korea'])):
        h = collections.Counter()
        for p in L:
            g = p['gear'].get('headset', {})
            if g.get('full'): h[H.kind(g.get('brand', '') or g['full'].split()[0], g.get('model', '') or g['full'])] += 1
        mb = collections.Counter(p['gear']['mouse']['full'].split()[0].lower() for p in L if p['gear'].get('mouse', {}).get('full'))
        d = collections.Counter(K.deep(p) for p in L if p['gear'].get('keyboard', {}).get('model'))
        mo = collections.Counter(bool(re.search(r'zowie|benq', p['gear']['monitor']['full'], re.I)) for p in L if p['gear'].get('monitor', {}).get('full'))
        out[nm] = dict(people=len(L), hs=sum(h.values()), iem=h['이어폰'], iem_pct=round(h['이어폰'] / max(1, sum(h.values())) * 100, 1),
                       mouse=sum(mb.values()), mouse_top=[(b, v, round(v / sum(mb.values()) * 100, 1)) for b, v in mb.most_common(3)],
                       kb=sum(d.values()), deep=d[True], deep_pct=round(d[True] / max(1, sum(d.values())) * 100, 1),
                       mon=sum(mo.values()), zowie=mo[True], zowie_pct=round(mo[True] / max(1, sum(mo.values())) * 100, 1),
                       games=collections.Counter(p['game'] for p in L).most_common(6))
    h = collections.Counter()
    for p in R:
        g = p['gear'].get('headset', {})
        if p['game'] == 'pubg' and g.get('full'): h[H.kind(g.get('brand', '') or g['full'].split()[0], g.get('model', '') or g['full'])] += 1
    out['pubg_hs'] = dict(h)
    return out

if __name__ == '__main__':
    P = per_person(); N = len(P)
    print('사람', N, '출처 날짜', min(p['src']['date'] for p in S), '~', max(p['src']['date'] for p in S))
    print('장르', collections.Counter(genre(p['role']) for p in S).most_common())
    has = collections.Counter(k for _, c in P for k in c)
    print('종류별 밝힌 사람', has.most_common())
    # 듣는 장치
    lis = collections.Counter(); lis_g = collections.defaultdict(collections.Counter)
    for p, c in P:
        k = 'headset/phones' if (c['headset'] or c['headphone']) else ('iem' if c['iem'] else None)
        if k: lis[k] += 1; lis_g[genre(p['role'])][k] += 1
    print('\n듣는 장치(헤드셋·헤드폰 있으면 그쪽)', dict(lis), {g: dict(v) for g, v in lis_g.items()})
    pcm = [p['slug'] for p, c in P if genre(p['role']) != '배그 모바일' and c['iem'] and not (c['headset'] or c['headphone'])]
    print('  PC 쪽 이어폰만', len(pcm), pcm)
    print('  헤드셋·헤드폰', [(p['slug'], [i[1] for i in c['headset'] + c['headphone']]) for p, c in P if c['headset'] or c['headphone']])
    qc = [p['slug'] for p, c in P if any(re.search(r'QC20', i[1]) for i in c['iem'])]
    print('  보스 QC20(같은 모양 포함)', len(qc), qc)
    snd = [(p['slug'], genre(p['role']), [i[1] for i in c['sound']]) for p, c in P if c['sound']]
    print('\n사운드카드', len(snd), snd)
    print('  사운드카드+이어폰', sum(1 for p, c in P if c['sound'] and c['iem']))
    # 마우스 — 사람마다 첫 마우스(본인이 주로 쓴다고 한 것이 먼저 적혀 있음)
    mm = [(p['slug'], c['mouse'][0][1]) for p, c in P if c['mouse']]
    print('\n마우스 밝힌 사람', len(mm), collections.Counter(mbrand(n) for _, n in mm).most_common())
    allm = collections.Counter()
    for p, c in P:
        allm.update({mbrand(i[1]) for i in c['mouse']})
    print('  한 번이라도 밝힌 브랜드(사람)', allm.most_common())
    vv = [s for s, n in mm if re.search(r'바이퍼 V[34] 프로', n)]; print('  첫 마우스 바이퍼 V3/V4 프로', len(vv), vv)
    sl = [s for s, n in mm if re.search(r'SUPERLIGHT 2|슈퍼라이트 2|지슈라2', n, re.I)]; print('  첫 마우스 지슈라2 계열', len(sl), sl)
    ss = [s for s, n in mm if re.search(r'SUPERSTRIKE', n, re.I)]; print('  첫 마우스 슈퍼스트라이크', len(ss), ss)
    # 키보드 — 게임용(송출용·사무용 제외, '작업용' 메모 제외)
    kb = []
    for p, c in P:
        g = [i for i in c['kb'] if '작업용' not in i[2]]
        if g: kb.append((p['slug'], bool(RT.search(g[0][1] + ' ' + g[0][2])), [i[1] for i in g]))   # 첫 게임용 키보드(주로 쓴다고 한 것)
    print('\n게임용 키보드 밝힌 사람', len(kb), '첫 키보드가 래피드 트리거·자석축', sum(1 for _, r, _ in kb if r))
    print('  아님', [(s, n) for s, r, n in kb if not r])
    G = {p['slug']: genre(p['role']) for p in S}
    print('  장르별', {g: (sum(1 for s, r, _ in kb if G[s] == g and r), sum(1 for s, _, _ in kb if G[s] == g)) for g in set(G.values())})
    wt = [s for s, r, n in kb if any(re.search(r'우팅|wooting', x, re.I) for x in n)]; print('  우팅', len(wt), wt)
    # 방송 장비
    mic = collections.Counter(); mics = []
    for p, c in P:
        for i in c['mic']: mic[i[1]] += 1
        if c['mic']: mics.append(p['slug'])
    print('\n마이크 밝힌 사람', len(mics), mic.most_common(4))
    print('  오디오 인터페이스', has['ai'], '웹캠·카메라', has['cam'], '스트림덱류', has['deck'])
    # 모니터
    mon = [(p['slug'], c['mon'][0][1]) for p, c in P if c['mon']]
    zw = [s for s, n in mon if '조위' in n]
    print('\n모니터 밝힌 사람', len(mon), '조위', len(zw), [n for _, n in mon if '조위' not in n])
    hz = collections.Counter()
    for s, n in mon:
        m = re.search(r'(\d{3})Hz', n) or (re.search(r'XL2586X\+', n) and ['', '600']) or (re.search(r'XL2566X\+', n) and ['', '400'])
        hz[m[1] if m else '?'] += 1
    print('  주사율(이름에 적힌 것)', hz)
    # 받은 제품
    tot = got = 0; gp = set()
    for p, c in P:
        for k in ('mouse', 'kb', 'mic', 'iem', 'headset', 'headphone', 'mon', 'sound'):
            for i in c[k]:
                tot += 1
                if GOT.search(i[2]): got += 1; gp.add(p['slug'])
    print('\n주요 장비 항목', tot, '받았다고 밝힌 항목', got, f'{got/tot*100:.1f}%', '그런 사람', len(gp))
    pl = {p['slug'] for p, c in P if p.get('paid_label')}
    print('  유튜브 유료 프로모션 표시 영상', len(pl), '그중 받은 제품 밝힌 사람', len(pl & gp), '없음', sorted(pl - gp))
    fm = [(p['slug'], c['mouse'][0][2][:40]) for p, c in P if c['mouse'] and GOT.search(c['mouse'][0][2])]
    print('  첫 마우스가 받은 것', len(fm), fm)
    for nm, v in pro_side().items():
        print(f'\n[{nm}]', v)
