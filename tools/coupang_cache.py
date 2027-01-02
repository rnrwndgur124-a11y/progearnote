"""쿠팡 공식 API(상품 검색)로 인기 제품의 사진·가격·로켓 여부를 받아 data/coupang_api.json에 저장.
지키는 것: 검색 API 1분 50회 제한 → 4초 간격(분당 15회), 한 번에 최대 N개. 오류(제한 경고)가 나면 즉시 멈춘다.
24시간 차단 방지: rCode!=0이면 60초 대기 후 1번 재시도, 또 실패하면 멈춘다.
가격은 받은 날짜와 함께 저장하고, 상품명이 우리 제품과 맞는지 단어로 확인한 것만 'ok'로 표시한다."""
import json, os, re, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coupang_api as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINKS = json.load(open(os.path.join(ROOT, 'data', 'coupang.json'), encoding='utf-8'))
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(ROOT, 'data', 'pros', '*.json'))):   # 인물(스트리머·유튜버 등) 장비도 같이
    for _p in json.load(open(_f, encoding='utf-8')).get('people', []):
        for _it in _p.get('items', []):
            _q = (_it + ['', '', '', ''])[3]
            if _q and len(re.findall(r'[A-Za-z]', _q)) >= 3 and _q not in LINKS:
                LINKS[_q] = ''
try:   # 가이드·비교 글의 구매 카드도 같이. 'U2725QE'처럼 글자+숫자가 섞인 5자 이상 모델 번호가 있는 것만(엉뚱한 상품 방지)
    sys.path.insert(0, ROOT)
    from pro_guides import GUIDES as _GS
    for _g0 in _GS:
        for _b in _g0.get('buys', []):
            _q = (list(_b) + ['', '', '', ''])[3]
            if _q and _q not in LINKS and any(len(t) >= 5 and re.search(r'[A-Za-z]', t) and re.search(r'\d{2}', t) and not re.fullmatch(r'\d+(cm|mm|gb|tb|hz|w)', t.lower()) for t in re.split(r'[^A-Za-z0-9]+', _q)):
                LINKS[_q] = ''
except Exception as _ex:
    print('가이드 키 건너뜀:', _ex)
OUTP = os.path.join(ROOT, 'data', 'coupang_api.json')
try: OUT = json.load(open(OUTP, encoding='utf-8'))
except Exception: OUT = {}
KST = datetime.datetime.utcnow() + datetime.timedelta(hours=9); TODAY = KST.strftime('%Y-%m-%d')
BRANDS = ['logitech g', 'logitech', 'razer', 'zowie', 'benq', 'steelseries', 'hyperx', 'wooting', 'vaxee', 'artisan', 'lethal gaming gear', 'corsair', 'pulsar', 'lamzu', 'finalmouse', 'asus', 'rog', 'sony', 'bose', 'samsung', 'lg', 'xtrfy', 'endgame gear', 'glorious', 'ninjutso', 'g-wolves', 'zaopin', 'darmoshark', 'keychron', 'ducky', 'cherry', 'fnatic', 'roccat', 'turtle beach', 'audio-technica', 'sennheiser', 'beyerdynamic', 'shure', 'apple', 'meta', 'dxracer', 'secretlab', 'herman miller']
KO = {'superlight': '슈퍼라이트', 'wireless': '무선', 'deathadder': '데스애더', 'viper': '바이퍼', 'cloud': '클라우드', 'blackshark': '블랙샤크', 'gigantus': '기간투스'}

def tokens(key):
    s = key.lower()
    for b in sorted(BRANDS, key=len, reverse=True):
        if s.startswith(b + ' '): s = s[len(b) + 1:]; break
    return [t for t in re.split(r'[^a-z0-9+]+', s) if t and t not in ('gaming', 'mouse', 'headset', 'keyboard', 'the')]

BAD = re.compile(r'(?i)\bfeet\b|skates?|\bgrips?\b|\btape\b|stickers?|keycaps?|\bcase\b|\bcover\b|\bskin\b|replacement|compatible|\bfor\b|마운트|mount|어댑터|충전기|리모컨|정비|리퍼|중고|전시|반품|호환|교체|그립|테이프|스티커|스킨|케이스|커버|파우치|피트|이어패드|이어쿠션|쿠션|케이블|거치대|보호|필름|키캡|패치|부품|배터리|수리'
                 # 2026-12-22: 본품이 아닌 상품이 'ok'로 붙던 것(키 캡·전원 코드·윈드스크린·의자 실린더·휠·액세서리) 막음
                 r'|키 캡|에 대한|전원 ?코드|윈드 ?스크린|실린더|액세서리|accessor|(?:키보드|마우스|모니터|의자|헤드셋|롤러)용(?![가-힣])')
BAD = re.compile(BAD.pattern
                 # 2026-12-23: 드론 다리·쿨러 클립·키보드 스위치 묶음·모니터 어댑터·이어폰 변환 잰더가 본품으로 붙던 것
                 + r'|BT ?BUNDLE|한정 콜라보|랜딩 ?기어|착륙 ?다리|악세사리|브래킷|금속 클립|후크|스위치 \d+개|\d+\s?PCS|V ?어댑|잰더|젠더|변환'
                 # 2026-12-26 가격 대조: 'CORSAIR STRAFE'에 'K70 K95 … STRAFE 용 … 손목 받침대' 46,680원(공식 110달러 키보드)이 붙던 것
                 + r'|손목 ?받침|팜 ?레스트|핸드 ?레스트|palm ?rest|wrist ?rest|[A-Za-z0-9] 용 '
                 + r'|리뉴얼 제품|renewed'
                 # 2026-12-28 09시 갱신 뒤 대조: 판매자가 '사용하지않음 - …'으로 표시한 상품(젠하이저 MKH416 171만 원)이 카드로 붙던 것
                 + r'|사용하지 ?않음|판매 ?중지|단종')   # 'Pulsar Xlite V2 … 리뉴얼 제품'(해외 'Renewed' = 재생품 표기) — 새 제품인지 확인 안 됨
# 정품일 수 없는 값의 상품은 카드로 달지 않는다(모조품 의심). 값은 국내 정품 시세를 확인하고 넉넉히 낮춰 잡는다.
FLOOR = {'sm7b': 300000}   # 정품 71만~87만 원(다나와, 2026-12 확인)인데 95,240원 상품이 붙어 있었음
def fair(key, price):
    k = re.sub(r'[^a-z0-9]', '', key.lower())
    try: return all(float(price or 0) >= v for m, v in FLOOR.items() if m in k)
    except Exception: return False
SKIP = {'BenQ Zowie', 'MMO 게이밍 키보드', 'Fnatic Focus 2',
        # 2026-12-23 전수 확인: 이름은 걸리지만 다른 모델이 붙던 키(카드 대신 쿠팡 검색 버튼만 남는다)
        'Razer DeathAdder', 'Razer Kraken', 'SteelSeries Rival', 'Corsair K65', 'Corsair Virtuoso', 'ASUS ROG Strix',
        'Logitech G435', 'Logitech G PRO X TKL', 'Logitech PRO X TKL',
        # 2026-12-25 card_check: 'HyperX Cloud'에 클라우드 스팅어 2 코어, 'HyperX Alloy FPS'(단종 첫 판)에 다른 모델 Alloy FPS RGB가 붙던 것
        'HyperX Cloud', 'HyperX Alloy FPS',
        'Wooting 80HE',      # 788,200원 — 후속 80HE+(379,000원)의 두 배, 지금 살 만한 값이 아님
        '캐논 EOS R5',       # 2,078,820원 — 새 제품인지 확인 안 됨
        # 2026-12-26 세대·판 대조: 이름만으로 어느 판인지 정해지지 않는 키
        'Razer Huntsman V3',            # 'V3' 뒤 판(Pro·Pro TKL·Pro Mini·HE)이 없는 표기에 'Huntsman V3 HE Magnetic TKL'이 붙던 것
        'HyperX Origins',               # Alloy Origins(풀배열)·Core·60·65 중 어느 것인지 모르는 표기에 'Alloy Origins 65'가 붙던 것
        'SteelSeries Arctis Nova Pro',  # 유선판(250달러)·무선판(350달러) 이름이 같은데 '무선' 상품이 붙던 것 — 무선 키(… Wireless)는 그대로
        'beyerdynamic DT 1990 PRO',     # 첫 판 키에 후속 'DT 1990 PRO MK II'(814,000원)가 붙던 것
        'Razer Goliathus'}              # 2027-01-02 price_check: 판(스피드·컨트롤·크로마)·크기 없는 줄 이름에 'Goliathus Chroma 3XL'(153,780원)이 붙던 것
_SKIPL = {x.lower() for x in SKIP}   # 모델 없이 브랜드·종류만 있는 키: 아무 상품이나 걸려서 카드를 달지 않는다
VAR = re.compile(r'\+|ii|iii|s|se|mini|analog|hyperspeed|plus|플러스|gen|dex|ultra|pro|max|lite|x|v\d+|mk\d+|tkl|wireless|ultimate|elite|air|v|origins|fps|core|hdf|jis')   # 2026-12-28: 'GR3X HDF'(필터 넣은 다른 판)·'PCMK 2HE TKL JIS'(일본어 배열)
SLOTW = {'mouse': '마우스|mouse', 'keyboard': '키보드|keyboard', 'headset': '헤드셋|헤드폰|이어폰|headset|headphone', 'monitor': '모니터|monitor', 'pad': '패드|pad|mat'}
SLOT = {}
try:
    for _g, _ps in json.load(open(os.path.join(ROOT, 'data', 'players.json'), encoding='utf-8')).items():
        for _p in _ps:
            _h = _p.get('hw') or {}
            for _sl in ('mouse', 'keyboard', 'headset', 'monitor', 'pad'):
                _b, _m = _h.get(_sl + '-brand', ''), _h.get(_sl + '-model', '')
                if _m:
                    SLOT.setdefault(re.sub(r'\s+', ' ', (_b + ' ' + _m).strip()).lower(), set()).add(_sl)
except Exception:
    pass

# 쿠팡 상품명이 한글이거나 II·III 대신 2·3으로 적힌 경우(2026-12-23 판매 전략): 원래 이름으로 안 맞을 때만 바꿔서 한 번 더 본다.
_KW = [('하야테 오츠', 'hayate otsu'), ('클라우드', 'cloud'), ('알파', 'alpha'), ('슈퍼라이트', 'superlight'), ('데스애더', 'deathadder'), ('데스에더', 'deathadder'),
       ('바이퍼', 'viper'), ('블랙샤크', 'blackshark'), ('기간투스', 'gigantus'), ('헌츠맨', 'huntsman'), ('히엔', 'hien'), ('라이덴', 'raiden'), ('슈퍼글라이드', 'superglide'),
       ('무선', 'wireless'), ('미니', 'mini'), ('프로', 'pro'), ('마야', 'maya'), ('맥스', 'max')]
def _norm2(t):
    t = t.lower()
    for a, b in _KW: t = t.replace(a, ' ' + b + ' ')
    return re.sub(r'(?<![a-z0-9])iii(?![a-z0-9])', '3', re.sub(r'(?<![a-z0-9])ii(?![a-z0-9])', '2', t))

def match(key, name):
    return _match(key, name) or _match(key, name, True)

def _match(key, name, ko=False):
    """우리 제품명 단어가 순서대로 붙어 있고, 뒤에 다른 모델 번호(예: SUPERLIGHT 2)가 이어지지 않으며,
    부품·중고·리퍼가 아니고, 종류(마우스·헤드셋 등)가 같아야 맞는 상품으로 본다."""
    nl = name.lower().replace('새턴 프로', 'saturn pro').replace('새턴', 'saturn')   # 2026-12-23: LGG 새턴 프로가 펄사 eS 새턴 프로(한글 상품명)로 팔려 영문 단어와 맞춤
    if key.lower() in _SKIPL or BAD.search(name): return False
    _own = key.lower() + (' zowie' if 'benq' in key.lower() else '')
    if any(b in nl and b not in _own for b in ('razer', 'logitech', 'ducky', 'steelseries', 'hyperx', 'corsair', 'zowie', 'wooting', 'glorious', 'vaxee', 'pulsar', 'lamzu')): return False   # 다른 브랜드 이름이 섞이면 호환 부품
    ts = tokens(_norm2(key) if ko else key)
    if ko: nl = _norm2(name)
    if not ts: return False
    pat = r'(?<![0-9a-z])' + r'[\s\-_]*'.join(re.escape(t) for t in ts) + r'(?![0-9a-z+])(?![\-_][0-9a-z])(?![\s\-]*\d(?![0-9.]))'
    m = re.search(pat, nl)
    if not m: return False
    rest = nl[m.end():].lstrip(' -_')
    w = re.match(r'(\+|[a-z]+\d*|[가-힣]+)', rest)
    if w and VAR.fullmatch(w.group(1)) and w.group(1) not in ts: return False   # 60HE '플러스', V2 'HyperSpeed' 같은 다른 모델

    if len(''.join(ts)) < 3: return False            # 'G PRO'처럼 너무 짧은 이름은 엉뚱한 상품이 걸려서 건너뜀
    sls = SLOT.get(key.lower(), set())
    if len(sls) > 1: return False                     # 같은 이름이 키보드·헤드셋 둘 다 있으면(G PRO X) 건너뜀
    for sl in sls:
        if not re.search(SLOTW[sl], nl): return False
    return True

def _brand(k):
    w = k.split()[0].lower() if k.split() else ''
    return w if re.fullmatch(r'[a-z][a-z\-]*', w) else ''   # 한글 브랜드(로지텍·조위)는 비교하지 않음

# 사람이 확인한 같은 제품의 다른 표기 → 이미 맞는 상품으로 확인된 키 (2026-12-22). 단어 순서가 달라 자동 연결이 안 되는 것만.
ALIAS = {**{k: 'Artisan Hayate Otsu V2' for k in ('Artisan Hayate Otsu', 'Artisan Hayate Otsu Soft', 'Artisan Hayate Otsu Mid', 'Artisan Hayate Otsu xsoft')},   # 첫 판은 단종, 아티산이 V2로 바꿈. 단단함은 상품 옵션에서 고른다
         **{k: 'ARTISAN HIEN' for k in ('Artisan FX Hien', 'Artisan FX Hien Soft', 'Artisan Hien Mid', 'Artisan Hien Soft', 'Artisan Hien Soft XL', 'Artisan Hien XSoft', 'Artisan Ninja FX Hien', 'Artisan Hien FX Soft')},
         **{k: 'ARTISAN ZERO' for k in ('Artisan Zero Soft', 'Artisan Zero FX Soft', 'Artisan Zero Mid', 'Artisan Zero Soft XL', 'Artisan Zero Xsoft', 'Artisan FX Zero Xsoft', 'Artisan Ninja FX Zero XSoft')},
         'Artisan Ninja FX Zero Soft': 'ARTISAN ZERO', 'Artisan FX Zero Soft': 'ARTISAN ZERO', 'ARTISAN NINJA FX ZERO': 'ARTISAN ZERO',
         'ARTISAN FX ZERO': 'ARTISAN ZERO', 'Artisan Ninja FX Zero': 'ARTISAN ZERO', 'Artisan Raiden Mid': 'ARTISAN RAIDEN',
         'Artisan FX Raiden Mid': 'ARTISAN RAIDEN', 'Artisan Ninja FX Raiden Mid': 'ARTISAN RAIDEN',
         'Razer BlackShark V2 Pro': 'Razer Blackshark V2 Pro 2023',
         'AVerMedia GC553G2': '에버미디어 GC553G2'}   # 2026-12-29 11시: 상품명 'AVerMedia Live Gamer ULTRA 2.1 GC553G2'는 브랜드와 모델 사이에 줄 이름이 끼어 match()가 못 잇고, 한글 키(에버미디어 GC553G2)만 맞는 상품으로 확인됨   # V2 Pro 첫 판(2020)은 국내 판매가 끝나 지금 파는 2023년판(이름에 2023 표시)

def fill_same_model():
    """'Logitech G PRO X SUPERLIGHT 2'처럼 표기만 다른 같은 모델이 검색에서 못 찾은 경우, 이미 맞는 상품으로 확인된
    다른 표기('로지텍 PRO X SUPERLIGHT 2')의 상품을 같이 쓴다. 모델 단어가 똑같고, 그 상품 이름이 이 표기로도 match()를
    통과하고, 영문 브랜드가 다르지 않을 때만(API 호출 없음, 2026-12-22)."""
    by = {}
    for k, v in OUT.items():
        if v.get('ok') and v.get('i') and not v.get('via') and match(k, v.get('n', '')):
            by.setdefault(''.join(tokens(k)), []).append(k)
    n = 0
    for k in set(LINKS) | set(OUT):
        v = OUT.get(k, {})
        if v.get('ok') and not v.get('via'): continue
        for s in sorted(by.get(''.join(tokens(k)), []), key=lambda x: OUT[x].get('d', ''), reverse=True):
            b1, b2 = _brand(k), _brand(s)
            if s != k and (not b1 or not b2 or b1 == b2) and match(k, OUT[s]['n']):
                OUT[k] = dict(OUT[s], via=s); n += 1; break
        else:
            if v.get('via'): OUT[k] = {'d': v.get('d', TODAY), 'ok': 0}   # 원본이 빠지면 같이 뺀다
    for k, s in ALIAS.items():
        src = OUT.get(s, {})
        if src.get('ok') and src.get('i') and not src.get('via') and not OUT.get(k, {}).get('ok'):
            OUT[k] = dict(src, via=s); n += 1
    print('같은 모델 표기 연결', n, '개')

# 영문 이름으로 찾으면 엉뚱한 상품만 나오는 인기 제품: 검색만 한글로 한다(맞는지는 match가 다시 확인)
QKO = {'ARTISAN ZERO': '아티산 FX 제로 마우스패드', 'Artisan Hayate Otsu V2': '아티산 하야테 오츠 V2 마우스패드', 'HyperX Cloud III Wireless': '하이퍼엑스 클라우드 3 무선 게이밍 헤드셋',
       'HyperX Cloud II Wireless': '하이퍼엑스 클라우드 2 무선 게이밍 헤드셋', 'Lamzu Maya X': '람주 마야 X 무선 마우스', 'Logitech G640': '로지텍 G640 마우스패드', 'Logitech G715': '로지텍 G715 무선 키보드',
       'Lethal Gaming Gear Saturn Pro': '펄사 새턴 프로 마우스패드', 'Razer Huntsman Mini': '레이저 헌츠맨 미니 키보드', 'SteelSeries QcK+': '스틸시리즈 QcK+ 마우스패드', 'ZOWIE G-SR': '벤큐 조위 G-SR 마우스패드',
       'ZOWIE G-SR III': '벤큐 조위 G-SR III 마우스패드', 'ZOWIE G-SR II': '벤큐 조위 G-SR II 마우스패드', 'ZOWIE XL2586X': '벤큐 조위 XL2586X 모니터', 'VAXEE PA': '벡시 VAXEE PA 마우스패드',
       'SteelSeries Apex Pro': '스틸시리즈 에이펙스 프로 키보드', 'Logitech G915 TKL': '로지텍 G915 TKL 키보드', 'Razer Viper Mini': '레이저 바이퍼 미니 마우스', 'Logitech G PRO X Wireless': '로지텍 G PRO X 무선 헤드셋',
       'Pulsar Superglide': '펄사 슈퍼글라이드 유리 마우스패드', 'Alienware AW2523HF': '에일리언웨어 AW2523HF 모니터', 'Razer Blackshark V2 X': '레이저 블랙샤크 V2 X 헤드셋',
       # 2026-12-28 09시: 영문 검색 첫 결과가 레이싱휠·다른 키보드·다른 캡처보드라 맞는 상품을 못 찾고 카드가 빠진 것(12/21까지는 같은 상품 확인됨)
       'Logitech G PRO 2 LIGHTSPEED': '로지텍 프로 2 라이트스피드 무선 게이밍 마우스', 'Corsair K70 MAX': '커세어 K70 MAX 자석축 키보드',
       'AVerMedia GC553G2': '에버미디어 GC553G2 캡처보드', 'Final VR500': '파이널 VR500 게이밍 이어폰'}

def run(limit):
    keys = list(LINKS); pos = {k: i for i, k in enumerate(keys)}
    # 2026-12-25: 하루 80개 × 7일 = 560개라 961개 전체를 오래된 순으로 돌리면 인기 제품도 7일을 넘겨 사진·가격 카드가 빠졌다.
    # 호출 수는 그대로 두고 순서만 바꾼다: 받은 지 6일 이상 된 것(내일이면 7일 기준을 넘김)을 인기순(coupang.json 순서)으로 먼저, 나머지는 오래된 순.
    _cut = (KST - datetime.timedelta(days=6)).strftime('%Y-%m-%d')
    # 2026-12-27 04시: 그래도 12/17~19에 확인된 맞는 상품 94개가 7일을 넘겨 카드가 빠지고 검색 버튼(엉뚱한 상품이 섞임)으로 돌아갔다.
    # 6일 넘은 것 중 이미 맞는 상품으로 확인된 것(ok)을 먼저(지금 카드가 붙어 있는 것), 그다음 못 찾았던 것을 인기순으로. 호출 수는 그대로.
    def _old(k): return OUT.get(k, {}).get('d', '0000') <= _cut
    def _ok(k): return bool(OUT.get(k, {}).get('ok')) and not OUT.get(k, {}).get('via')
    keys.sort(key=lambda k: ((0, OUT[k].get('d', ''), pos[k]) if _ok(k) else (1, 0, pos[k])) if _old(k) else (2, OUT.get(k, {}).get('d', '0000'), pos[k]))
    _low = {k.lower(): k for k in keys}; first = [_low[q.lower()] for q in QKO if q.lower() in _low]
    first = [k for k in first if not OUT.get(k, {}).get('ok') or '콜라보' in OUT[k].get('n', '')]
    keys = first + [k for k in keys if k not in first]; _q = {a.lower(): b for a, b in QKO.items()}
    for k, v in OUT.items():   # 저장된 것도 매번 새 기준으로 다시 확인(API 호출 없음)
        if v.get('ok') and not v.get('via') and not (match(k, v.get('n', '')) and fair(k, v.get('p'))):
            v['ok'] = 0; print('제외', k, '→', v.get('n', '')[:50])
    done = 0
    for k in keys[:limit]:
        try:
            j = C.call('GET', '/products/search', {'keyword': _q.get(k.lower(), k), 'limit': 10, 'imageSize': '320x320'})
        except Exception as ex:
            print('중단:', str(ex)[:160]); break
        if str(j.get('rCode')) != '0':
            print('경고 rCode', j.get('rCode'), str(j.get('rMessage'))[:120], '→ 60초 대기 후 재시도')
            time.sleep(60)
            try:
                j = C.call('GET', '/products/search', {'keyword': _q.get(k.lower(), k), 'limit': 10, 'imageSize': '320x320'})
            except Exception as ex2:
                print('재시도 실패:', str(ex2)[:160]); break
            if str(j.get('rCode')) != '0':
                print('중단 rCode', j.get('rCode'), '재시도도 실패'); break
        items = (j.get('data') or {}).get('productData') or []
        best = next((it for it in items if match(k, it.get('productName', '')) and fair(k, it.get('productPrice'))), None)
        if best:
            OUT[k] = {'n': best['productName'][:80], 'p': best.get('productPrice'), 'i': best.get('productImage'),
                      'r': bool(best.get('isRocket')), 'u': best.get('productUrl'), 'd': TODAY, 'ok': 1}
        else:
            OUT[k] = {'d': TODAY, 'ok': 0, 'top': (items[0]['productName'][:60] if items else '')}
        done += 1
        print(('O ' if best else 'x ') + k, '→', (OUT[k].get('n') or OUT[k].get('top', ''))[:50], OUT[k].get('p', ''))
        time.sleep(4)
    fill_same_model()
    json.dump(OUT, open(OUTP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    ok = sum(1 for v in OUT.values() if v.get('ok'))
    print(f'이번 {done}개 · 저장 {len(OUT)}개 · 맞는 상품 {ok}개')

if __name__ == '__main__':
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 80)
