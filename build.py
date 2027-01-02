"""프로장비노트 정적 사이트 생성기.
data/players.json (리퀴피디아 Hardware table 수집본) -> OUT 폴더에 index, 선수 페이지, 도구, 사이트맵을 만든다."""
import math, hashlib, json, os, re, sys, html, datetime, collections, shutil, functools, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_ko import BRAND_KO, PRODUCT_KO, NICK_KO, GAME_ALIAS
import guides as GUIDES
from chair_lck import BODY as CHAIR_LCK
import recent as RECENT
import facts_stats as FSTAT
import player_stats as PSTAT
import rtkb
import cost as COST

OUT = sys.argv[1] if len(sys.argv) > 1 else '_site'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'players.json')
SITE = '프로장비노트'
ORIGIN = 'https://progearnote.com'
ROOT = '/'
BASE = ORIGIN + ROOT
NOW_ISO = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).replace(microsecond=0).isoformat().replace('+00:00', '+09:00')
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
GAMES = {'valorant': '발로란트', 'counterstrike': 'CS2·CS:GO', 'pubg': '배틀그라운드', 'overwatch': '오버워치', 'apexlegends': '에이펙스 레전드', 'rainbowsix': '레인보우 식스 시즈', 'starcraft2': '스타크래프트 2', 'starcraft': '스타크래프트', 'warcraft': '워크래프트 3', 'ageofempires': '에이지 오브 엠파이어', 'stormgate': '스톰게이트', 'dota2': '도타 2', 'rocketleague': '로켓 리그', 'fortnite': '포트나이트', 'callofduty': '콜 오브 듀티', 'marvelrivals': '마블 라이벌즈', 'deadlock': '데드락', 'worldofwarcraft': '월드 오브 워크래프트', 'osu': 'osu!', 'fighters': '격투 게임', 'smash': '대난투', 'trackmania': '트랙매니아', 'hearthstone': '하스스톤', 'halo': '헤일로', 'leagueoflegends': '리그 오브 레전드', 'quake': '퀘이크', 'thefinals': '더 파이널스', 'naraka': '나라카', 'crossfire': '크로스파이어', 'teamfortress': '팀 포트리스 2', 'paladins': '팔라딘스', 'smite': '스마이트', 'pubgmobile': '배그 모바일', 'mobilelegends': '모바일 레전드', 'freefire': '프리 파이어', 'wildrift': '와일드 리프트', 'easportsfc': 'EA FC', 'simracing': '심레이싱', 'splitgate': '스플릿게이트', 'heroes': '히어로즈', 'artifact': '아티팩트', 'arenaofvalor': '펜타스톰', 'brawlstars': '브롤스타즈', 'clashroyale': '클래시 로얄', 'chess': '체스'}
# 2026-12-28 18시: 오버워치·CS 기록은 후속작(오버워치 2 2022-10-04, CS2 2023-09-27) 출시 전 것이 더 많다(오버워치 260/509, CS 1,373/2,006). 'N명 중 M명' 같은 전체 집계에 '오버워치 2'·'CS2'만 쓰면 틀려서 시리즈 이름으로 바꿈(두 AI 공통 권고). 감도 변환기는 지금 게임 기준이라 그대로.
GAME_SHORT = {'valorant': 'val', 'counterstrike': 'cs', 'pubg': 'pubg', 'overwatch': 'ow', 'apexlegends': 'apex', 'rainbowsix': 'r6', 'starcraft2': 'sc2', 'starcraft': 'sc', 'warcraft': 'wc3', 'ageofempires': 'aoe', 'stormgate': 'sg', 'dota2': 'dota', 'rocketleague': 'rl', 'fortnite': 'fn', 'callofduty': 'cod', 'marvelrivals': 'mr', 'deadlock': 'dl', 'worldofwarcraft': 'wow', 'osu': 'osu', 'fighters': 'fgc', 'smash': 'smash', 'trackmania': 'tm', 'hearthstone': 'hs', 'halo': 'halo', 'leagueoflegends': 'lol', 'quake': 'qk', 'thefinals': 'tf', 'naraka': 'nk', 'crossfire': 'cf', 'teamfortress': 'tf2', 'paladins': 'pal', 'smite': 'smite', 'pubgmobile': 'pubgm', 'mobilelegends': 'mlbb', 'freefire': 'ff', 'wildrift': 'wr', 'easportsfc': 'fc', 'simracing': 'sim', 'splitgate': 'spg', 'heroes': 'hots', 'artifact': 'art', 'arenaofvalor': 'aov', 'brawlstars': 'bs', 'clashroyale': 'cr', 'chess': 'chess'}
SLOTS = [('mouse', '마우스'), ('keyboard', '키보드'), ('pad', '마우스패드'), ('headset', '헤드셋'), ('monitor', '모니터')]
SLOT_KO_ = dict(SLOTS)
COUNTRY_KO = {'India': '인도', 'South Africa': '남아프리카공화국', 'England': '잉글랜드', 'Belarus': '벨라루스', 'Colombia': '콜롬비아', 'Peru': '페루', 'Uruguay': '우루과이', 'Kosovo': '코소보', 'Egypt': '이집트', 'Scotland': '스코틀랜드', 'Iceland': '아이슬란드', 'United Arab Emirates': '아랍에미리트', 'cn': '중국', 'Slovenia': '슬로베니아', 'Pakistan': '파키스탄', 'Algeria': '알제리', 'North Macedonia': '북마케도니아', 'Greece': '그리스', 'Guatemala': '과테말라', 'Wales': '웨일스', 'Puerto Rico': '푸에르토리코', 'Venezuela': '베네수엘라', 'Réunion': '레위니옹', 'Iraq': '이라크', 'Syria': '시리아', 'Lebanon': '레바논', 'Czechia': '체코', 'vn': '베트남', 'Sri Lanka': '스리랑카', 'Tunisia': '튀니지', 'Costa Rica': '코스타리카', 'UK': '영국', 'uk': '영국', 'Northern Ireland': '북아일랜드', 'us': '미국', 'USA': '미국', 'Albania': '알바니아', 'Dominican Republic': '도미니카공화국', 'Paraguay': '파라과이', 'Jordan': '요르단', 'Kyrgyzstan': '키르기스스탄', 'Montenegro': '몬테네그로', 'Iran': '이란', 'Moldova': '몰도바', 'ca': '캐나다', 'Cuba': '쿠바', 'Qatar': '카타르', 'Bahrain': '바레인', 'Palestine': '팔레스타인', 'Brunei': '브루나이', 'Honduras': '온두라스', 'Azerbaijan': '아제르바이잔', 'Luxembourg': '룩셈부르크', 'Yemen': '예멘', 'kr': '대한민국', 'Panama': '파나마', 'Bolivia': '볼리비아', 'Bangladesh': '방글라데시', 'South Korea': '대한민국', 'Korea': '대한민국', 'Japan': '일본', 'China': '중국', 'Taiwan': '대만', 'United States': '미국',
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
INDEXNOW_KEY = '7f3c9a1e5b2d4f8a9c6e0b1d2a3f4e5c'
NAVER_VERIFY = 'd3eff838f9d792223588342958e185a3323a6171'  # 네이버 서치어드바이저 HTML 태그 content 값
from page_intro import intro_html
INTRO_N = {'pages': 0, 'all': 0}
DISCLOSURE = '이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.'

import re as _re_jo
_JO_PAIR = {'와': ('와', '과'), '은': ('는', '은'), '이': ('가', '이'), '을': ('를', '을'), '로': ('로', '으로')}
_JO_RAW = {'와': '와(과)', '은': '은(는)', '이': '이(가)', '을': '을(를)', '로': '(으)로'}
_JO_LET = dict(zip('abcdefghijklmnopqrstuvwxyz', 'vvvvvvvvvvvlbbvvvlvvvvvvvv'))   # 영문 글자 이름으로 읽을 때(TKL → 엘, XL2566K → 케이, M → 엠)
_JO_DIG = {'2': 'v', '4': 'v', '5': 'v', '1': 'B', '7': 'B'}   # 우리말(이·사·오 / 일·칠)로 읽든 영어(투·포·파이브 / 원·세븐)로 읽든 같은 것만. 1·7은 받침은 있지만 ㄹ인지 갈려 '(으)로'는 모름
_JO_CAPW = {'PRO', 'HE', 'MAX', 'DEX', 'MINI', 'PLUS', 'FPS', 'TKL', 'RGB', 'USB'}


def _jo_tail(w):
    """마지막 소리가 받침 없음 'v' · ㄹ받침 'l' · 다른 받침 'b' · 모름 None (2026-12-25: '와(과)' 같은 병기 조사를 줄이려고)"""
    w = _re_jo.sub(r'<[^>]+>', '', str(w or '')).strip()
    w = _re_jo.sub(r'\s*\([^()]*\)$', '', w).rstrip(' .,·)]』」\'"')   # 꼬리 괄호 설명은 읽지 않음
    if not w:
        return None
    if _re_jo.fullmatch(r'\d[\d,]*(\.\d+)?', w):   # 2026-12-28 11시: 숫자만 있는 말은 우리말로 읽는다(4800 사천팔백 → '으로', 248 이백사십팔 → '과'). 끝이 0인 정수는 십·백·천·만으로 끝나 모두 받침 있음
        t = w.replace(',', '')
        if '.' not in t and t.rstrip('0') != t and t.strip('0'):
            return 'b'
        return {'0': 'b', '1': 'l', '2': 'v', '3': 'b', '4': 'v', '5': 'v', '6': 'b', '7': 'l', '8': 'l', '9': 'v'}[t[-1]]
    c = w[-1]
    if c == '+':
        return 'v'   # 플러스
    if '가' <= c <= '힣':
        j = (ord(c) - 0xAC00) % 28
        return 'v' if j == 0 else ('l' if j == 8 else 'b')
    if c.isdigit():
        return _JO_DIG.get(c)
    m = _re_jo.search(r'([A-Za-z]+)$', w)
    if not m:
        return None
    tok = m.group(1); before = w[:m.start()]
    if not _re_jo.search(r'[a-z]', w.split()[-1]):   # 마지막 낱말에 소문자가 없으면 모델 코드·약자(Zowie XL2546K → 케이)   # 소문자가 없는 모델 코드·약자
        if tok in _JO_CAPW or len(tok) >= 5:
            tok = tok.lower()
        elif not _re_jo.search(r'[AEIOU]', tok) or (len(tok) == 1 and before[-1:].isdigit()):
            return _JO_LET[tok[-1].lower()]
        else:
            return None
    elif len(tok) == 1 and before[-1:].isdigit():
        return None   # Fl0w3R · XM1r 처럼 숫자 뒤 한 글자는 읽는 법이 갈림
    t = tok.lower()
    if len(t) == 1:
        return _JO_LET[t]
    a, z = t[-2], t[-1]
    V = 'aeiouy'
    if z in 'aiouywrsxzfvhjq':
        return 'v'
    if z == 'l':
        return 'l'
    if z in 'mn':
        return 'b'
    if z == 'g':
        return 'b' if a == 'n' else None
    if z == 'e':
        if a in 'nm': return 'b'
        if a == 'l': return 'l'
        if a == 'p': return None   # Type 타입 / Scope 스코프
        return 'v'
    if z == 'k' and a == 'c':
        return 'b'
    if z == 'd' and a == 'e':
        return 'v'   # Skewed 스큐드
    if z in 'bdptck':
        return 'v' if a not in V else None
    return None


def jo(w, k):
    """w 뒤에 붙일 조사. k = '와' '은' '이' '을' '로'. 읽는 법을 모르면 '와(과)'처럼 둘 다 적던 꼴을 그대로 돌려준다."""
    t = _jo_tail(w)
    if t is None:
        return _JO_RAW[k]
    a, b = _JO_PAIR[k]
    if k == '로':
        return _JO_RAW[k] if t == 'B' else (b if t == 'b' else a)
    return a if t == 'v' else b



def jn(w, k, noun):
    """jo() 와 같지만, 읽는 법을 몰라 '와(과)'처럼 병기하게 될 때는 w 뒤에 noun(선수·제품·해상도 등)을 붙여 그 말에 맞는 조사를 단다(2026-12-28 모바일 점검: 'JJoNak와(과)' 245쪽 등 병기 조사 정리)."""
    j = jo(w, k)
    if '(' not in j:
        return j
    return ' ' + noun + jo(noun, k)

@functools.lru_cache(maxsize=None)
def norm(full):
    s = (full or '').lower()
    s = s.replace('ⅱ', 'ii').replace('ⅲ', 'iii')   # 2026-12-24: 로마 숫자 글자(Ⅱ)로 적힌 'HyperX Cloud Ⅱ'가 첫 클라우드로 합쳐지던 문제
    s = re.sub(r'zowie by benq|benq zowie|zowie benq', 'zowie', s)
    s = re.sub(r'^benq (xl\d)', r'zowie \1', s)
    s = re.sub(r'^zowie xl2566x$', 'zowie xl2566x+', s)   # 2026-12-27 04시: 'XL2566X'(+ 없음) 7건이 'XL2566X+' 페이지와 따로 나뉘어 같은 리뷰 세 곳을 두 페이지에 적고 있었음. 리뷰 세 곳 모두 제품명을 XL2566X+로만 적음(기존 두 손글)
    s = re.sub(r'^dell alienware', 'alienware', s); s = re.sub(r'^kingston hyperx', 'hyperx', s); s = re.sub(r'^hyper x ', 'hyperx ', s)
    s = re.sub(r'^logitech pro\b', 'logitech g pro', s); s = re.sub(r'^logitech g mx518', 'logitech mx518', s)
    s = re.sub(r'^asus rog (pg25\d)', r'asus \1', s)
    s = re.sub(r'hyperx cloud ?2\b', 'hyperx cloud ii', s); s = re.sub(r'hyperx cloud 3\b', 'hyperx cloud iii', s)
    s = s.replace('g4me zero', 'game zero').replace('aqua control 2', 'aqua control ii')
    s = re.sub(r'^(logitech g pro x superlight|razer viper ultimate|logitech g715|astro a50) wireless$', r'\1', s)
    s = re.sub(r'^(logitech g703|logitech g305|logitech g733) lightspeed$', r'\1', s)
    s = re.sub(r'^logitech g pro x lightspeed$', 'logitech g pro x wireless', s)
    s = re.sub(r'^logitech g pro x 2$', 'logitech g pro x 2 lightspeed', s)
    s = s.replace('logitech g pro superlight', 'logitech g pro x superlight').replace('logitech pro x superlight', 'logitech g pro x superlight')
    s = re.sub(r'^logitech superlight\b', 'logitech g pro x superlight', s)   # 2026-12-26 08시: 'Logitech Superlight(2)' 표기 20건이 슈퍼라이트(2) 페이지와 따로 세이던 것
    s = re.sub(r'^artisan (ninja fx zero|zero fx|fx zero)\b', 'artisan fx zero', s)
    s = re.sub(r'^artisan (?:ninja fx hien|hien fx|fx hien)\b', 'artisan fx hien', s)   # 2026-12-27 19시: 제로와 같은 규칙을 히엔에도 — 'Hien FX Soft'(5)·'Ninja FX Hien'(7)이 'FX Hien Soft'·'FX Hien'과 단어 순서만 달라 페이지가 갈려 있던 것(아티산 공식 글로벌 몰 상품명 'FX HIEN', NINJA FX 줄). FX 없는 'Hien'은 판 구분이 확인 안 돼 그대로   # 2026-12-26 08시: 아티산 공식이 'NINJA FX ZERO'를 FX 제로 줄로 안내 — 'Ninja FX Zero Soft'·'Zero FX Soft'가 'FX Zero Soft'와 따로 세이던 것
    s = re.sub(r'^razer (viper|deathadder) pro (v\d)\b', r'razer \1 \2 pro', s)   # 2026-12-26: 'Razer Viper pro V4'·'Viper Pro V3'가 V4 Pro·V3 Pro 와 따로 세이던 것(단어 순서만 다름)
    s = re.sub(r'^asus (?:tuf gaming |tuf )(vg2[57]9qm)$', r'asus \1', s)   # 2026-12-26 19시: 'ASUS TUF Gaming VG259QM'·'ASUS TUF VG259QM'·'Asus VG259QM'(VG279QM 도)가 같은 모니터인데 페이지가 따로 나뉘어 같은 리뷰를 두 번 적던 것(에이수스 공식 이름 = TUF Gaming VG259QM)
    s = re.sub(r'^(?:sony (?:inzone )?|inzone )m10s$', 'sony inzone m10s', s)   # 22시: 'INZONE M10S'(브랜드 없이) 2건도   # 2026-12-26 19시: 'SONY M10S' = 'Sony INZONE M10S'
    s = re.sub(r'^(?:bose|보스) (?:qc ?20|quietcomfort ?20)$', 'bose quietcomfort 20', s)   # 2026-12-29 21:30: 스트리머 메모의 한글 '보스 QC20'도(첫 화면 헤드셋 순위에서 같은 이어폰이 두 줄로 갈렸음)   # 2026-12-26 19시: 'BOSE QC20' = 'Bose QuietComfort 20'
    s = re.sub(r'^hyperx fury ?s(?: pro)?(?: (?:- size )?(?:s|m|l|xl|large|\(extra large\)))?$', 'hyperx fury s', s)   # 2026-12-26 21시: 'FURY S Pro' 상품 번호가 HX-MPFS(= FURY S)라 같은 패드인데 페이지가 둘(88·22명)로 갈려 있던 것. 표면이 다른 'Speed Edition' 표기는 그대로 둔다
    s = re.sub(r'^logitech g713 tkl$', 'logitech g713', s)   # 2026-12-26 21시: G713 은 원래 텐키리스(87키)라 'G713 TKL' 표기는 같은 키보드
    # 2026-12-26 22시: 같은 제품이 표기만 달라 제품 페이지가 갈린 것(기존 손글 출처로 같은 제품임이 확인된 것만)
    s = re.sub(r'^(wooting|logitech|artisan) \1\b ?', r'\1 ', s)   # 'Wooting Wooting 60HE'·'Logitech Logitech G PRO TKL' — 브랜드를 두 번 적은 것
    s = re.sub(r'^logitech g715 tkl(?: mechanical wireless)?$', 'logitech g715', s)   # G715 는 87키 텐키리스 한 가지(PC 게이머 2022-08-11, logitech-g715 손글)
    s = re.sub(r'^logitech g pro tkl$', 'logitech g pro', s)   # G PRO 키보드는 원래 텐키리스(디지털 트렌드 2017-04-05, logitech-g-pro 손글). 'G PRO X TKL'은 다른 제품이라 그대로
    s = re.sub(r'^(steelseries qck heavy) \(?(?:xxl|large)\)?$', r'\1', s)   # 크기만 다른 판(공식 페이지 Medium·Large·XXL, steelseries-qck-heavy 손글)
    s = re.sub(r'^(artisan (?:fx )?(?:zero|hien) (?:xsoft|soft|mid)) (?:xs|s|m|l|xl|xxl)$', r'\1', s)
    s = re.sub(r'^(artisan (?:fx )?(?:zero|hien)) (?:xs|s|m|l|xl|xxl) (xsoft|soft|mid)$', r'\1 \2', s)   # 2026-12-27 19시: 크기를 단단함 앞에 적은 표기('FX Zero XL Soft' 4건)도 같은 판(ChatGPT 권고 '크기만 다른 판은 통합, 단단함은 유지')   # 아티산 패드 크기(S~XXL)만 덧붙인 표기. 색 표기는 공식이 '색에 따라 미끄럼이 다를 수 있다'고 해 합치지 않음
    s = re.sub(r'^vaxee pa zygen$', 'vaxee pa', s)   # 2026-12-26 23시: 프로세팅스 VAXEE PA 리뷰가 '지그젠·아웃셋 무늬 판은 겉모습만 다르고 미끄러짐은 같다'고 밝힘 — 같은 패드인데 페이지가 둘(70·19명)로 갈려 있던 것. 표면이 다른 'PA Black'은 그대로
    # 2026-12-27 00시: 같은 제품이 이름만 달라 페이지가 갈린 것(이번에 연 원문으로 확인)
    s = re.sub(r'^logitech (?:g102|g203)(?: lightsync(?: rgb)?)?$', 'logitech g102', s)   # 로지텍 공식 설명서 제목이 'G102 | G203 LIGHTSYNC' 한 권이고 말레이시아 G102 판매 페이지 본문이 G203 으로 소개(아시아 이름 G102). '프로디지'(앞 세대)는 그대로 둔다
    s = re.sub(r'^logitech (?:g )?g91[35](?: lightspeed)?(?: wireless)?$', 'logitech g915', s)   # 로지텍 말레이시아 공식 페이지 주소·제목은 G913, 본문 이름은 G915(풀사이즈). TKL 은 확인 전이라 그대로
    s = re.sub(r'^alienware aw2521hf(?:a|l|la)$', 'alienware aw2521hf', s)   # 피씨모니터스: AW2521HF 는 영국·유럽에서 'AW2521HFA'로 이름이 바뀜, HFL 은 밝은 색 판(디스플레이닌자: 색만 다르고 값 같음)
    s = re.sub(r'^lamzu (?:thorn 4k|thorn fanatic edition|thorn x fnatic|x fnatic thorn)$', 'lamzu thorn', s)   # '쏜 4K'·퓨나틱 특별판은 4K 수신기를 넣은 같은 쏜(테크파워업·프로세팅스, 기존 lamzu-thorn-4k 손글)
    s = re.sub(r'^aoc ag251fz$', 'aoc agon ag251fz', s)   # 2026-12-27 08시: 'AOC AG251FZ'(16건)와 'AOC AGON AG251FZ'(16건)가 같은 모니터인데 페이지가 갈려 있던 것 — 탐스하드웨어(2017-10-15)는 'AOC AG251FZ', 테크스팟(2017-05-10)·TFT센트럴(2017-01-06)은 'AOC Agon AG251FZ'로 같은 24.5형 240Hz 프리싱크 모니터를 리뷰. 후속 'AG251FZ2'·'AG251FG'(G-Sync)는 다른 제품이라 그대로
    s = re.sub(r'^(?:obinslab|obins) anne pro (?:2|ii)$|^anne pro ii$', 'anne pro 2', s)   # 2026-12-27 10시: 'Obinslab Anne Pro 2'(9)·'obins Anne Pro 2'(2)·'Anne Pro II'가 'Anne Pro 2'(12)와 페이지가 갈려 있던 것 — 테크파워업·스위치앤클릭이 같은 61키 60% 키보드를 'Anne Pro 2/II'로, RTINGS 가 'Obinslab Anne Pro 2'로 리뷰. 판매사가 다른 'Epomaker Anne Pro 2'는 확인 전이라 그대로
    s = re.sub(r'^logitech g pro x tkl (?:lightspeed|wireless)$', 'logitech g pro x tkl', s)   # 2026-12-27 11시: 'G PRO X TKL LIGHTSPEED'(5)·'Wireless'(1)가 'G PRO X TKL'(42) 페이지와 따로 세이던 것 — 기존 logitech-g-pro-x-tkl 손글이 이미 2023년 무선판(트러스티드리뷰·PC게임즈엔) 기준이고, 프로세팅스(2023-11-21)·LanOC 리뷰도 같은 키보드를 'G Pro X TKL'로 부름. 유선 래피드판('… TKL Rapid')은 그대로
    s = re.sub(r'^logitech (?:g )?(?:pro )?(?:x2? )?superstrike(?: lunar eclipse)?$', 'logitech g pro x2 superstrike', s)
    s = re.sub(r'^logitech (?:g )?(?:pro )?x3 superstrike$', 'logitech g pro x3 superstrike', s)   # 2026-12-28 00시: 12/27 11시 통합은 X3(2026-09-23 발표, 비교 글 /compare/…-x2-…-vs-…-x3-… 의 출처 7곳·컴퓨존 판매가)를 X2로 잘못 합쳤다. X3 기록은 모두 2026-11-03 이후라 X3 발표 뒤 것. 세대 표기 없는 'PRO X SUPERSTRIKE'·'G Pro Superstrike' 5건은 모두 X3 발표 전(2025-09~2026-08) 날짜라 X2로 둔다   # 2026-12-27 11시: 'G Pro X3 Superstrike'(4)·'G PRO X SUPERSTRIKE'(4)·'X3 Superstrike'·'G Pro Superstrike'·'… Lunar Eclipse'가 'PRO X2 SUPERSTRIKE' 페이지와 따로 세이던 것 — 로지텍 공식 블로그(2025-09-17 공개, 2026-02-10 출시)와 말레이시아 공식 상품 페이지에 슈퍼스트라이크 마우스는 'PRO X2 SUPERSTRIKE' 하나뿐이고 X3·X(2 없음) 모델은 없음, 'Lunar Eclipse'는 공식 페이지의 색 이름
    s = re.sub(r'^razer (huntsman v2|blackwidow v3) tenkeyless$', r'razer \1 tkl', s)   # 2026-12-28 07시: 'Huntsman V2 Tenkeyless'(13)·'BlackWidow V3 Tenkeyless'(4)가 '… TKL' 페이지(23·8)와 갈려 있던 것 — 레이저 공식 상품명은 'Tenkeyless'(호주 상점 Huntsman V2 Tenkeyless, 미국 BlackWidow V3 Tenkeyless 페이지), 톰스하드웨어·테크레이더(Huntsman V2 TKL)·포크디(2020-10-21, 'BlackWidow V3 TKL … Form factor: Tenkeyless (TKL)')는 같은 키보드를 TKL로 부름
    s = re.sub(r'^x-?ray ?pad aqua ?control plus$', 'x-raypad aqua control+', s)   # 2026-12-27 15시: 'Aqua Control Plus'(4)가 'Aqua Control+'(43) 페이지와 따로 세이던 것 — 맥스게이밍 미국 상품명이 'Aqua Control Plus'(제조사 번호 XPAD-AQP), 프로세팅스 리뷰 제목도 'Aqua Control Plus'로 같은 패드. 판매처가 표면이 다르다고 적은 '+ White'·'+ Black' 같은 색 표기는 그대로
    s = re.sub(r'\b(wireless gaming headset|gaming headset|gaming mouse|gaming keyboard)\b', '', s)
    return re.sub(r'[^a-z0-9+]', '', s)

try:
    # 2026-12-26 22시: 표기만 다른 이름이 norm 으로 합쳐지면 예전에는 파일에서 뒤에 나온 것(예: 'QcK Heavy XXL' 링크)이 대표 제품 링크를 덮어썼다.
    # 이제 대표 표기(소문자로 기호만 뺀 이름이 norm 과 같은 것)를 먼저, 없으면 먼저 나온 것을 쓴다(ChatGPT: '크기만 다른 판을 합쳐도 구매 링크 차이는 보존').
    def _exact(k): return re.sub(r'[^a-z0-9+]', '', k.lower()) == norm(k)
    def _pick(d, k, v):
        n = norm(k)
        if n not in d or (_exact(k) and not _exact(d[n][0])): d[n] = (k, v)
    _L = {}
    for _k, _v in json.load(open(LINKS_FILE, encoding='utf-8')).items(): _pick(_L, _k, _v)
    LINKS = {n: kv[1] for n, kv in _L.items()}
except FileNotFoundError:
    LINKS = {}
# 쿠팡 공식 API로 받은 상품 사진·가격(tools/coupang_cache.py, 매일 새벽). 7일 넘은 가격은 쓰지 않는다.
CAPI = {}; _CA = {}
try:
    _cutoff = (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=7)).isoformat()
    for _k, _v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coupang_api.json'), encoding='utf-8')).items():
        # 2026-12-24 23시: '(신제품 XL2566X+ 발송)'처럼 다른 모델을 보내는 상품은 같은 제품이 아니라서 쓰지 않는다(XL2566K·XL2540K 버튼이 실제로는 X+ 모델로 감).
        if re.search(r'신제품\s*\S+\s*(대체)?\s*발송', _v.get('n', '')): continue
        if _v.get('ok') and _v.get('p') and _v.get('u') and _v.get('d', '') >= _cutoff:
            _pick(_CA, _k, _v)
    CAPI = {n: kv[1] for n, kv in _CA.items()}
except Exception:
    CAPI = {}

def cp(full):
    return CAPI.get(norm(full or ''))

def won(x):
    try:
        return f"{int(float(x)):,}원"
    except Exception:
        return ''

def clean(v):
    v = re.sub(r'<!--.*?-->', '', v or '', flags=re.S)
    v = re.sub(r'<!--.*', '', v, flags=re.S)   # 2026-12-24: 닫히지 않은 위키 주석(예: 'Canada\n<!--', 'Custom IROK FE87 <!--')이 화면에 '&lt;!--'로 보이던 것
    v = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r'\{\{[^{}]*\}\}', '', v)
    v = re.sub(r'<[^>]+>', '', v)
    v = re.sub(r"'''?", '', v)
    return re.sub(r'\s+', ' ', v).strip()

# 선수 상태 원문(리퀴피디아 영어·오타 섞임)을 하나로 맞추고, 화면에는 한국어로 (2026-12-22)
def norm_status(v):
    w = (clean(v).split() or ['Active'])[0].lower()
    return {'retire': 'Retired', 'retired': 'Retired', 'inactive': 'Inactive', 'banned': 'Banned', 'suspended': 'Banned', 'passed': 'Deceased', 'deceased': 'Deceased', 'streamer': 'Streamer'}.get(w, 'Active')
STATUS_KO = {'Retired': '은퇴', 'Inactive': '활동 중단', 'Banned': '출전 정지 기록', 'Deceased': '작고', 'Streamer': '스트리머 전향'}

def slug(s):
    s = re.sub(r'[^0-9A-Za-z]+', '-', s).strip('-').lower()
    return s or 'player'

def norm_date(v):
    """21-04-2018 · 8/11/2017 처럼 거꾸로 적힌 날짜를 연도가 앞에 오게(정렬·연도별 집계가 틀어지지 않게)"""
    v = re.sub(r'\s*([-/.])\s*', r'\1', v or '')
    if re.match(r'^\d{5}-', v): return ''   # '20204-09-01'처럼 연도 자리가 틀린 값은 어느 해인지 알 수 없어 비운다
    # 2026-12-28 00시 데이터 오류 점검: '2026-2-6'처럼 0이 빠진 날짜는 글자 비교에서 '2026-12-23'보다 뒤로 가 '가장 최근'으로 잘못 정렬됐다 → 두 자리로 맞춘다
    m = re.match(r'^((?:19|20)\d\d)[-/.](\d{1,2})(?:[-/.](\d{1,2}))?$', v)
    if m:
        y, mo, dd = m.groups()
        if not 1 <= int(mo) <= 12 or (dd and not 1 <= int(dd) <= 31): return y
        return f'{y}-{int(mo):02d}' + (f'-{int(dd):02d}' if dd else '')
    m = re.match(r'^(\d{1,2})[-/.](\d{1,2})[-/.](20\d\d)$', v)
    if not m: return v
    a, b, y = m.groups()
    return f'{y}-{int(b):02d}-{int(a):02d}' if int(a) > 12 else y   # 일·월 순서를 알 수 없으면 연도만

# 2026-12-25 22시 장비 기록 오류 검사 2단계(ChatGPT·Gemini 합의): 다른 부위 제품이 들어간 칸. 손으로 확인한 확실한 이름만.
# 이름(norm) → 그 제품의 실제 부위. 다른 칸에 적힌 기록은 원천 값을 그대로 보여 주되 '기록 오류 가능' 표시, 순위·사용자 수 집계·구매 버튼·제품 페이지 연결에서 뺀다.
TRUE_SLOT = {'logitechg640': 'pad', 'logitechgprowireless': 'mouse', 'logitechgproxwireless': 'headset', 'logitechgprox2lightspeed': 'headset',
             'logitechgprox2': 'headset', 'logitechg403': 'mouse', 'razervipermini': 'mouse', 'xraypadaquacontrolii': 'pad', 'vaxeepa': 'pad',
             'logitechg430': 'headset', 'logitechg713tkl': 'keyboard', 'logitechgprox2superlight': 'mouse', 'logitechg100s': 'mouse',
             'lamzumaya': 'mouse', 'gigabyteg27q': 'monitor', 'hyperxfury': 'pad', 'hyperxpulsefire': 'mouse'}
# 그 부위에 그 이름의 제품이 없는 것(같은 이름은 다른 부위에만 있음)
NO_SUCH = {('mouse', 'logitechgprox'): "로지텍 마우스 중에는 'G PRO X'만으로 된 이름이 없습니다(같은 이름은 헤드셋·키보드). 'G PRO X SUPERLIGHT'를 줄여 적었을 수 있습니다."}
# 같은 이름이 부위마다 다른 제품인 것: 사용자가 가장 많은 부위(지금 제품 페이지 주소)는 그대로 두고, 나머지 부위는 이름 뒤에 부위를 붙여 따로 센다.
# 이걸 안 하면 'G PRO X' 키보드 181명 기록이 헤드셋 페이지로 이어지고 같은 검색 구매 버튼을 썼다.
SPLIT_NAME = {('keyboard', 'logitechgprox'): 'Keyboard', ('mouse', 'logitechgpro'): 'Mouse', ('headset', 'logitechgpro'): 'Headset'}
SLOT_ERR = collections.Counter()

# 감도 기록 오류 자동 감지(2026-12-28 12시 30분, ChatGPT 12:30 권고 2번): 리포트 104(CS → 발로란트) 집계에서 7건이 나온 두 종류를
# 빌드 단계에서 막는다. 걸린 기록은 감도·eDPI 를 페이지와 모든 통계에서 빼고(DPI 는 유지) 선수 페이지에 이유를 한 줄 적는다.
# ① 한 바퀴(cm/360)가 2.5cm 미만 또는 250cm 초과 = 사람이 쓸 수 없는 값(소수점 빠짐: 발로란트 628·CS 97 등). 레인보우 식스는 배율 체계가 달라 제외.
# ② 같은 사람(실명+아이디)의 발로란트 감도 칸이 CS 감도와 같은 숫자이고 1.0 이상 = 3.18로 나누지 않고 옮겨 적은 값.
SENS_YAW = {'valorant': .07, 'counterstrike': .022, 'overwatch': .0066, 'apexlegends': .022}
SENS_ERR = collections.Counter()
def sens_guard(players):
    def drop(p, why):
        p['sens_err'] = (dict(p['set']), why); SENS_ERR[p['game']] += 1
        for k in ('sens', 'edpi', 'sraw'): p['set'].pop(k, None)
    for p in players:
        e, y = p['set'].get('edpi'), SENS_YAW.get(p['game'])
        if e and y:
            cm = 360 * 2.54 / (e * y)
            if cm < 2.5 or cm > 250:
                drop(p, f"적힌 감도(DPI {p['set'].get('dpi', '-')} × {p['set'].get('sens', 0):g})로는 한 바퀴가 {cm:.1f}cm라 사람이 쓰기 어려운 값입니다. " + ("소수점이 빠지는 등" if cm < 2.5 else "DPI나 감도 숫자가") + " 잘못 적힌 기록으로 보고 감도는 싣지 않았습니다.")
    cs = {}
    for p in players:
        if p['game'] == 'counterstrike' and p['name'] and isinstance(p['set'].get('sens'), (int, float)):
            cs[(p['name'].strip().lower(), (p['id'] or p['title']).lower())] = p['set']['sens']
    for p in players:
        v = p['set'].get('sens')
        if p['game'] == 'valorant' and p['name'] and isinstance(v, (int, float)) and v >= 1.0 and cs.get((p['name'].strip().lower(), (p['id'] or p['title']).lower())) == v:
            drop(p, f"발로란트 감도 칸에 같은 선수의 CS 감도와 똑같은 숫자({v:g})가 적혀 있습니다. 두 게임은 감도 단위가 약 3.18배 달라, 변환하지 않고 옮겨 적은 값으로 보고 싣지 않았습니다.")

def load():
    raw = json.load(open(DATA, encoding='utf-8'))
    players, seen = [], set()
    for game, rows in raw.items():
        if game not in GAMES:
            continue
        for r in rows:
            hw = r.get('hw') or {}
            st_ok, st_old = set_for(game, r.get('set'), norm_date(clean(hw.get('date'))))
            gear = {}
            for k, _ in SLOTS:
                b, m, d = clean(hw.get(f'{k}-brand')), clean(hw.get(f'{k}-model')), clean(hw.get(f'{k}-desc'))
                if m or b:
                    gear[k] = {'brand': b, 'model': m, 'desc': d, 'full': f'{b} {m}'.strip()}
            # 장비 표에 마우스·패드가 비어 있고 마우스 설정 표에만 적힌 선수(예: 배그 헤븐)는 설정 표 값을 쓴다
            for tn, d in (r.get('set') or {}).items():
                if 'mouse' not in tn.lower(): continue
                for k, bk, mk in (('mouse', 'brand', 'model'), ('pad', 'pad-brand', 'pad-model')):
                    b, m = clean(d.get(bk)).replace('Razor', 'Razer'), clean(d.get(mk)).replace('Hyate', 'Hayate')
                    if k not in gear and m:
                        if b and m.lower().startswith(b.lower()): m = m[len(b):].strip()
                        gear[k] = {'brand': b, 'model': m, 'desc': '', 'full': f'{b} {m}'.strip()}
            if len(gear) < 2:
                continue
            gerr = {}
            for k in list(gear):
                n_ = norm(gear[k]['full']); t_ = TRUE_SLOT.get(n_)
                if t_ and t_ != k:
                    _f = gear[k]['full']; gerr[k] = (gear.pop(k), f"{SLOT_KO_[k]} 칸에 보통 {SLOT_KO_[t_]} 제품에 쓰는 이름(「{_f}」)이 적혀 있어, 부위가 잘못 적혔을 수 있습니다.")
                elif (k, n_) in NO_SUCH:
                    gerr[k] = (gear.pop(k), NO_SUCH[(k, n_)])
                elif (k, n_) in SPLIT_NAME:
                    gear[k]['model'] += ' ' + SPLIT_NAME[(k, n_)]; gear[k]['full'] += ' ' + SPLIT_NAME[(k, n_)]
            for k in gerr: SLOT_ERR[k] += 1
            rr = norm_hz(clean(hw.get('refresh-rate')))
            w, h = norm_res(clean(hw.get('w')), clean(hw.get('h')))
            pid = clean(r.get('id')) or r['t']
            s = slug(r['t'])
            if s in ('mouse', 'keyboard', 'pad', 'headset', 'monitor'):
                s += '-player'
            key = (game, s)
            if key in seen:
                continue
            seen.add(key)
            country = clean((r.get('country') or '').split('<!--')[0])
            country = 'South Korea' if country.lower() in ('south korea', 'korea', 'kr') else country
            players.append({
                'game': game, 'slug': s, 'title': r['t'], 'id': pid,
                'ko': clean(r.get('lid')), 'name': clean(r.get('name')), 'rom': clean(r.get('rom')),
                'country': country, 'kr': country in ('South Korea', 'Korea', 'kr'),
                'status': norm_status(r.get('status')), 'team': clean(r.get('team')),
                'gear': gear, 'gear_err': gerr, 'refresh': rr, 'res': f'{w}x{h}' if w and h else '',
                'date': norm_date(clean(hw.get('date'))), 'set': st_ok, 'set_old': st_old, 'cam': (r.get('set') or {}).get('Camera settings table') or {}, 'ctl': (r.get('set') or {}).get('Controls settings table') or {}, 'dz': (r.get('set') or {}).get('Deadzone settings table') or {},
                'src': f'https://liquipedia.net/{game}/' + r['t'].replace(' ', '_'),
            })
    sens_guard(players)
    for p in players:   # 주사율 기록 오류(제조사 최대값 초과)는 표시만 하고 주사율 통계에서는 뺀다(2026-12-25 22시, ChatGPT 21:30 권고)
        e = mon_err(p)
        if e: p['hz_err'] = e; p['refresh_rec'] = p['refresh']; p['refresh'] = ''
    return players

# 애드센스 심사 대비: 정보가 적은 자동 페이지는 검색 색인에서 뺀다(페이지는 그대로 둠). 승인 뒤 False로 되돌릴 수 있음.
AD_SAFE = True
# 2026-12-19 1차 색인 정리(ChatGPT·Gemini 토론 반영): 서치콘솔 노출이 있었던 주소는 무조건 유지하고,
# 장비 기록이 2022년 이전이거나 장비 4칸 이하인 선수 페이지만 noindex,follow (사이트맵에서도 뺌). 2~3주 지켜본 뒤 2차 결정.
try:
    GSC_KEEP = {k for k in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'gsc_keep.txt'), encoding='utf-8').read().split() if k.startswith('/')}
except Exception:
    GSC_KEEP = set()
try:
    GA_VISITED = {k for k in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'ga_visited.txt'), encoding='utf-8').read().split() if k.startswith('/')}
except Exception:
    GA_VISITED = set()
def _paths(fn):
    try: return {k for k in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', fn), encoding='utf-8').read().split() if k.startswith('/')}
    except Exception: return set()
# 2026-12-24 19시: GA4 방문 목록이 서치콘솔에서 실제로 클릭된 주소를 놓쳐서, 검색으로 사람이 들어오던 페이지의 색인·구매 버튼까지 빠졌다(12/23 쿠팡 클릭 5). 두 목록을 합친다.
GSC_CLICKED = _paths('gsc_clicked.txt'); GA_VISITED |= GSC_CLICKED
GSC_DEMAND = _paths('gsc_demand.txt')   # 검색 노출이 있는 선수 페이지: 버튼만 유지
def _months_ago(n):
    y, m = int(TODAY[:4]), int(TODAY[5:7]) - n
    while m < 1: y, m = y - 1, m + 12
    return f'{y}-{m:02d}-{TODAY[8:10]}'
def index_worthy(p):
    """선수 페이지를 검색에 올릴지. 4차 정리(2026-12-23 03시): GA4 28일 방문 기록을 보니 선수 페이지 방문은 한국·유명 선수에 몰려 있고 해외 무명 선수 수백 쪽은 0회였다.
    올리는 것: 실제 방문 있음 / 유명 / 한국(2023년 이후 기록 또는 노출 있음) / 해외는 현역 + 최근 18개월 기록 + 팀·감도·장비 5개가 모두 있는 경우.
    나머지는 페이지는 두고 noindex,follow. 새 기록이 들어오면 자동으로 풀린다."""
    if not AD_SAFE: return True
    u = url(p)
    if u in PLAYER_THIN: return False
    if u in GA_VISITED or f"{p['game']}:{p['id'].lower()}" in FAMOUS or self_gear(p) or f"{p['game']}:{p['slug']}" in PLAYER_FACTS: return True
    if p['kr']: return p['date'][:4] >= '2023' or u in GSC_KEEP
    # 5차(2026-12-23 18시, 두 AI 토론 절충): 해외 선수는 손글 분석이나 검색 노출이 있을 때만. 손글이 생기면 자동으로 풀린다.
    if f"{p['game']}:{p['id'].lower()}" not in PLAYER_FACTS and u not in GSC_KEEP: return False
    return (p['date'] >= _months_ago(18) and p['status'].lower() == 'active' and bool(p['team']) and bool((p.get('set') or {}).get('edpi')) and len(p['gear']) >= 5)

THIN_PROD = set()
# 2026-12-23 11시: 방문은 있지만 기록이 오래된 1건뿐이고 확인된 출처를 찾지 못해 보강할 수 없는 선수 페이지(753자) → 페이지는 두고 noindex,follow(두 AI 조건부 동의). 출처가 생기면 여기서 빼고 player_facts.json 으로 보강.
PLAYER_THIN = {'/osu/reol/'}
VARIANT_HUB = {'artisan-hien-xsoft': ('artisan-hien',), 'artisan-hien-mid': ('artisan-hien',), 'artisan-fx-hien-soft': ('artisan-hien',),
               'artisan-zero-mid': ('artisan-zero',), 'artisan-ninja-fx': ('artisan-zero', 'artisan-hien')}
def variant_note(x):
    hubs = VARIANT_HUB.get(x['slug'])
    if not hubs or prod_index_worthy(x): return ''
    nm = {'artisan-hien': '아티산 히엔', 'artisan-zero': '아티산 제로'}
    links = '·'.join(f"<a href='{ROOT}gear/{h}/#hard'>{nm[h]} 단단함·세대별 프로 기록</a>" for h in hubs)
    return (f"<p class='note' style='margin:0 0 14px'>이 표기({esc(x['name'])})로 적힌 최근 2년 프로 기록은 몇 건뿐이라, 단단함(XSOFT·SOFT·MID)과 FX 세대를 한 표로 나란히 센 "
            f"{links}에서 함께 보는 편이 정확합니다. 이 페이지는 검색에 따로 올리지 않고, 기록 목록만 남겨 둡니다.</p>")

def prod_index_worthy(x):
    if not AD_SAFE: return True
    if x['slug'] in THIN_PROD: return False
    if f"{ROOT}gear/{x['slug']}/" in GA_VISITED: return True
    if x['slug'] in PRODUCT_FACTS: return True
    # 2026-12-29 12시(두 AI 토론 합의): 단단함 표기만 다른 아티산 변형 중 방문·서치콘솔 노출이 없고 최근 2년 기록이 3명 이하인 것은
    # 대표 페이지의 '단단함·세대별 프로 기록' 표(#hard)에서 함께 본다 → noindex,follow, 페이지 맨 위에 대표 페이지 안내(variant_note)
    if x['slug'] in VARIANT_HUB and f"{ROOT}gear/{x['slug']}/" not in GSC_KEEP and sum(q['date'] >= _months_ago(24) for q in x['users']) <= 3: return False
    # 3차(2026-12-23): 최근 2년 안에 확인된 프로가 2명 이상 쓰는 제품만 색인(옛날 제품의 같은 틀 페이지 제외)
    return len(x['users']) >= 6 and sum(q['date'] >= _months_ago(24) for q in x['users']) >= 2

# 선수 본인이 직접 밝힌 최신 장비(data/self_gear.json). Liquipedia보다 새롭고 2년 안일 때만 쓴다. 2026-12-20
SELF_GEAR = {}
try:
    for _k, _v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'self_gear.json'), encoding='utf-8')).items():
        if not _k.startswith('_') and _v.get('date', '') >= str(int(TODAY[:4]) - 2) + TODAY[4:]:
            SELF_GEAR[_k] = _v
except FileNotFoundError:
    pass

# 선수 페이지 손으로 쓴 고유 분석(data/player_facts.json): 원문을 열어 확인한 경력·대회·발언 + 세팅의 장단점. 2026-12-23
PLAYER_FACTS = {}
try:
    PLAYER_FACTS = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'player_facts.json'), encoding='utf-8')).items() if not k.startswith('_')}
except FileNotFoundError:
    pass

def facts_html(p):
    f = PLAYER_FACTS.get(f"{p['game']}:{p['slug']}")
    if not f: return ''
    sup = lambda ns: ''.join(f"<sup><a href='#fsrc{n}'>[{n}]</a></sup>" for n in ns)
    R_ = lambda t: PSTAT.render(sys.modules[__name__], p, t)   # [[E:…]]·[[R:…]]·[[@…]] 집계 숫자는 빌드 때 계산(player_stats.py)
    li = ''.join(f"<li>{R_(t)}{sup(ns)}</li>" for t, ns in f['facts'])
    tk = ''.join(f"<p>{R_(x)}</p>" for x in f.get('take', []))
    sr = ''.join(f"<li id='fsrc{i}'>{esc(x['outlet'])} 「<a href='{esc(x['url'])}' rel='nofollow noopener' target='_blank'>{esc(x['title'])}</a>」 ({esc(x['date'])})</li>" for i, x in enumerate(f['src'], 1))
    if not f['facts']:   # 2026-12-24: 기사 원문을 못 구한 선수는 리퀴피디아 장비 기록을 우리가 직접 센 분석만 싣는다(경력·발언 없음)
        return (f"<section class='sec' id='facts'><div class='sec-h'><div><h2>{esc(p['id'])} 장비 기록 분석</h2><p>리퀴피디아 장비 기록을 프로장비노트가 직접 센 값 · {esc(f['checked'])} 집계</p></div></div><div class='panel'>{tk}"
                + f"<ol class='note' style='margin-top:12px;padding-left:20px'>{sr}</ol><p class='note'>경력·발언은 확인된 기사를 찾지 못해 싣지 않았습니다. 틀린 곳은 문의로 알려 주시면 고칩니다.</p></div></section>")
    return (f"<section class='sec' id='facts'><div class='sec-h'><div><h2>{esc(p['id'])} 경력과 확인된 사실</h2><p>기사·공식 발표 원문을 열어 확인한 내용만 · {esc(f['checked'])} 확인</p></div></div><div class='panel'><ul class='facts'>{li}</ul>"
            + (f"<h3 style='margin-top:16px'>이 세팅의 장단점</h3><p class='note'>숫자는 리퀴피디아 장비 기록을 프로장비노트가 직접 센 값입니다. 역할·영웅에 따른 득실은 위 기사 내용이 아니라 편집자의 해석입니다.</p>{tk}" if tk else '')   # 2026-12-25 19:30 ChatGPT: 확인된 사실과 편집자 해석을 구분
            + f"<ol class='note' style='margin-top:12px;padding-left:20px'>{sr}</ol><p class='note'>기사 내용은 우리 말로 짧게 요약했습니다. 틀린 곳은 문의로 알려 주시면 고칩니다.</p></div></section>")

# 제품 페이지 손으로 쓴 고유 분석(data/product_facts.json): 제조사 발표·독립 리뷰 원문 확인 사실 + 우리 기록 + 사지 않아도 되는 조건. 2026-12-23
PRODUCT_FACTS = {}
try:
    PRODUCT_FACTS = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'product_facts.json'), encoding='utf-8')).items() if not k.startswith('_')}
except FileNotFoundError:
    pass

def pfacts_html(x):
    f = PRODUCT_FACTS.get(x['slug'])
    if not f: return ''
    sup = lambda ns: ''.join(f"<sup><a href='#psrc{n}'>[{n}]</a></sup>" for n in ns)
    li = ''.join(f"<li>{t}{sup(ns)}</li>" for t, ns in f['facts'])
    rc = ''.join(f"<p>{FSTAT.render(sys.modules[__name__], x, t)}</p>" for t in f.get('record', []))   # 숫자 표시([[C]] 등)는 사이트 기준으로 빌드 때 계산(2026-12-24)
    def _alt(m):   # 판매(2026-12-23 04시): '안 사도 되는 조건'의 대체품 링크 옆에 그 제품의 쿠팡 조회가(날짜)를 붙여 바로 비교하게. 쿠팡 링크는 늘리지 않음.
        y = next((v for v in PRODUCTS.values() if v['slug'] == m.group(1)), None); c = cp(y['name']) if y else None
        if not c or not c.get('p') or norm(y['name']) in DISCONTINUED: return m.group(0)
        return m.group(0) + f" <span class='mut' style='font-size:13px'>(쿠팡 조회가 {int(float(c['p'])):,}원 · {esc(c['d'][5:].replace('-', '/'))} 기준)</span>"
    _alt_re = r"<a href='/gear/([a-z0-9-]+)/'>[^<]+</a>"
    sk = ''.join("<li>" + re.sub(_alt_re, _alt, t) + "</li>" for t in f.get('skip', []))
    sr = ''.join(f"<li id='psrc{i}'>{esc(s['outlet'])} 「<a href='{esc(s['url'])}' rel='nofollow noopener' target='_blank'>{esc(s['title'])}</a>」 ({esc(s['date'])})</li>" for i, s in enumerate(f['src'], 1))
    nm = esc(prod_ko(x['name']))
    return (f"<section class='sec' id='facts'><div class='sec-h'><div><h2>{nm} 한눈에 — 발표·리뷰에서 확인한 것</h2><p>제조사 발표와 독립 리뷰 원문을 열어 확인한 내용만 · {esc(f['checked'])} 확인</p></div></div><div class='panel'><ul class='facts'>{li}</ul>"
            + (f"<h3 style='margin-top:16px'>프로 장비 기록으로 보면</h3>{rc}" if rc else '')
            + (f"<h3 style='margin-top:16px'>이런 분은 안 사도 됩니다</h3><ul class='facts'>{sk}</ul>" if sk else '')
            + f"<ol class='note' style='margin-top:12px;padding-left:20px'>{sr}</ol><p class='note'>리뷰 내용은 우리 말로 짧게 요약했습니다. 출처끼리 숫자가 다르면 둘 다 적었습니다. 틀린 곳은 문의로 알려 주시면 고칩니다.</p></div></section>")

def self_gear(p):
    s = SELF_GEAR.get(f"{p['game']}:{p['slug']}")
    return s if s and s['date'] > (p.get('date') or '') else None

def skey(n):
    """스펙 찾기 열쇠. '+'를 'plus'로 남겨 XL2546X 와 XL2546X+, 60HE 와 60HE+ 가 같은 열쇠가 되던 오류를 막는다(2026-12-24)."""
    return re.sub(r'[^a-z0-9]', '', (n or '').lower().replace('+', 'plus'))

MSPEC = {}
GW = {}
GWR = {}   # 2024년 이후 기록 평균 마우스 무게(30명 이상) — 전체 기간 평균은 연도가 섞임(2026-12-28)
GEDPI = {}
try:
    for _x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'mouse_specs.json'), encoding='utf-8')):
        for _n in [_x['name']] + _x.get('alias', []):
            MSPEC[skey(_n)] = _x
except Exception:
    pass
MONSPEC = {}
try:
    for _x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'monitor_specs.json'), encoding='utf-8')):
        for _n in [_x['name']] + _x.get('alias', []):
            MONSPEC[skey(_n)] = _x
except Exception:
    pass

KBSPEC = {}
try:
    for _f in ('keyboard_specs.json', 'other_specs.json'):
        for _x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', _f), encoding='utf-8')):
            for _n in [_x['name']] + _x.get('alias', []):
                KBSPEC[skey(_n)] = _x
except Exception:
    pass

def kb_spec_html(nm):
    x = KBSPEC.get(skey(nm))
    if not x: return ''
    tr = ''.join(f"<tr><td class='mut'>{esc(a)}</td><td><b>{esc(b)}</b></td></tr>" for a, b in x['rows'])
    return (f"<section class='sec'><div class='sec-h'><div><h2>{'주요 스펙' if x.get('srcname') else '제조사 공식 스펙'}</h2></div></div><div class='tw'><table class='tbl'><tbody>{tr}</tbody></table></div>"
            f"<p class='mut' style='font-size:13px;margin-top:8px'>출처: <a href='{esc(x['src'])}' rel='nofollow noopener' target='_blank'>{(x['srcname'] if x.get('srcname') != '리뷰' else 'PC Gamer 리뷰') if x.get('srcname') else '제조사 페이지'} ↗</a> · 용어가 어렵다면 <a href='{ROOT}glossary/'>장비 용어 사전</a></p></section>")

def norm_hz(r):
    """2026-12-30: 모니터 주사율 칸 표기 정리. '240hz'·'360 Hz'·'360.00'·'SAMSUNG G40 240HZ' 처럼 단위·소수점이 붙은 기록은
    숫자가 아니라서 주사율 통계에서 빠지고 화면에 '240hzHz'로 보였다 → 숫자 하나만 남긴다. 숫자를 바꾸지는 않는다(143.98 은 그대로)."""
    r = (r or '').strip()
    m = re.fullmatch(r'(\d{2,4})(?:\.0+)?\s*(?:hz)?', r, re.I) or re.fullmatch(r'.*?\b(\d{2,3})\s*hz', r, re.I)
    return m.group(1) if m else r

def norm_res(w, h):
    """2026-12-30: 해상도 칸 표기 정리. '3.840'(천 단위 점) → 3840. 가로·세로가 640×480보다 작거나 가로/세로 비가 1 미만·3.6 초과인 값
    (예: 1440x7900, 176x1224, 16x10 같은 비율 표기, 1080x1920 세로 표기)은 잘못 적혔을 수 있어 표시·통계에서 뺀다. 원천 기록은 고치지 않는다."""
    w, h = (w or '').strip(), (h or '').strip()
    if not (w and h): return '', ''
    f = lambda x: x.replace('.', '') if re.fullmatch(r'\d\.\d{3}', x) else x
    w, h = f(w), f(h)
    mw, mh = re.match(r'\d+', w), re.match(r'\d+', h)
    if not (mw and mh): return '', ''
    a, b = int(mw.group()), int(mh.group())
    if a < 640 or b < 480 or not 1.0 <= a / b <= 3.6: return '', ''
    return w, h

def mon_err(p):
    """선수 기록의 모니터 주사율이 그 모델 제조사 최대 주사율(monitor_specs.json)보다 높으면 그 최대값, 아니면 0. 원천 값은 고치지 않는다(2026-12-25)."""
    g = p['gear'].get('monitor') or {}
    x = MONSPEC.get(skey(g.get('full', ''))) if g.get('full') else None
    r = p.get('refresh') or ''
    try:
        return int(x['hz']) if x and r.isdigit() and int(r) > int(x['hz']) else 0
    except (TypeError, ValueError):
        return 0

def mon_spec_html(nm):
    x = MONSPEC.get(skey(nm))
    if not x: return ''
    rows = [('화면 크기', x.get('size')), ('최대 주사율', f"{x['hz']}Hz"), ('해상도', x.get('res')), ('패널', x.get('panel')), ('특징', x.get('extra'))]
    tr = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(str(b))}</b></td></tr>" for a, b in rows if b)
    return (f"<section class='sec'><div class='sec-h'><div><h2>{'주요 스펙' if x.get('srcname') else '제조사 공식 스펙'}</h2></div></div><div class='tw'><table class='tbl'><tbody>{tr}</tbody></table></div>"
            f"<p class='mut' style='font-size:13px;margin-top:8px'>출처: <a href='{esc(x['src'])}' rel='nofollow noopener' target='_blank'>{esc(x.get('srcname') or '제조사 제품 페이지')} ↗</a> · 주사율 고르는 법은 <a href='{ROOT}guide/240hz-vs-360hz/'>240Hz vs 360Hz 가이드</a></p></section>")

def user_sens_html(nm, users):
    by = collections.defaultdict(list); dp = collections.Counter()
    for p in users:
        st = p.get('set') or {}
        if st.get('edpi') and p['game'] in GEDPI: by[p['game']].append(st['edpi'])
        if st.get('dpi'): dp[st['dpi']] += 1
    rows = [(g, sorted(v)) for g, v in by.items() if len(v) >= 5]
    if not rows: return ''
    rows.sort(key=lambda x: -len(x[1]))
    tr = ''.join(f"<tr><td><a href='{ROOT}{GAME_SHORT[g]}/sens/'>{esc(GAMES[g])}</a></td><td class='c'>{len(v)}명</td><td class='c'><b>{v[len(v)//2]:g}</b></td><td class='c'>{edpi_med(g):g}</td></tr>" for g, v in rows[:5] if edpi_med(g))
    d0 = dp.most_common(1)[0] if dp else None
    YG = {'valorant': 'val', 'counterstrike': 'cs', 'overwatch': 'ow', 'apexlegends': 'apex', 'quake': 'qk'}
    mine = {}
    for p in users:
        st = p.get('set') or {}; gs = YG.get(p['game'])
        if gs and page_worthy(p) and st.get('edpi') and st.get('dpi') and st.get('sens'):
            mine.setdefault(gs, []).append([url(p)[len(ROOT):], disp(p), p['team'] or '', st['dpi'], st['sens'], st['edpi']])
    mine = {g: v[:300] for g, v in mine.items() if len(v) >= 3}
    box = ''
    if mine:
        GN = {'val': '발로란트', 'cs': 'CS2', 'ow': '오버워치 2', 'apex': '에이펙스', 'qk': '퀘이크'}
        opts = ''.join(f"<option value='{g}'>{GN[g]} ({len(v)}명)</option>" for g, v in sorted(mine.items(), key=lambda x: -len(x[1])))
        box = (f"<div class='panel' style='padding:16px;margin-top:14px'><b>내 감도와 비슷한 {esc(nm)} 사용 프로 찾기</b>"
               f"<div style='display:flex;gap:8px;flex-wrap:wrap;margin:10px 0'><select id='ms_g' style='padding:10px;border-radius:8px;background:#1b1f27;color:#eceef2;border:1px solid #333a46;font-size:16px'>{opts}</select>"
               f"<input id='ms_d' type='number' inputmode='numeric' placeholder='DPI' style='width:90px;padding:10px;border-radius:8px;background:#1b1f27;color:#eceef2;border:1px solid #333a46;font-size:16px'>"
               f"<input id='ms_v' type='number' inputmode='decimal' step='any' placeholder='게임 감도' style='width:110px;padding:10px;border-radius:8px;background:#1b1f27;color:#eceef2;border:1px solid #333a46;font-size:16px'></div><div id='ms_o' class='feed'></div></div>"
               f"<script>(function(){{const M={json.dumps(mine, ensure_ascii=False, separators=(',', ':'))},$=i=>document.getElementById(i),H=s=>String(s).replace(/[&<>\"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}})[m]);"
               f"function c(){{const g=$('ms_g').value,d=+$('ms_d').value,v=+$('ms_v').value,o=$('ms_o');if(!(d>0&&v>0)){{o.innerHTML='<p class=\"note\">DPI와 게임 감도를 넣으면 이 마우스를 쓰는 프로 중 감도가 가장 비슷한 선수를 보여 줍니다.</p>';return}}const e=d*v;"
               f"o.innerHTML=M[g].map(x=>[Math.abs(Math.log(x[5]/e)),x]).sort((a,b)=>a[0]-b[0]).slice(0,5).map(a=>{{const x=a[1];return `<a href=\"{ROOT}${{x[0]}}\"><div><b>${{H(x[1])}}</b> <span>${{x[2]?H(x[2])+' · ':''}}DPI ${{x[3]}} · 감도 ${{x[4]}} · eDPI ${{x[5]}}</span></div></a>`}}).join('')}}"
               f"try{{const s=JSON.parse(localStorage.getItem('pgn_sens')||'null');if(s&&M[s.g]){{$('ms_g').value=s.g;$('ms_d').value=s.d;$('ms_v').value=s.v}}}}catch(e){{}}"
               f"['ms_g','ms_d','ms_v'].forEach(i=>$(i).addEventListener('input',()=>{{c();try{{localStorage.setItem('pgn_sens',JSON.stringify({{g:$('ms_g').value,d:$('ms_d').value,v:$('ms_v').value}}))}}catch(e){{}}}}));c()}})()</script>")
    return (f"<section class='sec'><div class='sec-h'><div><h2>{esc(nm)} 쓰는 프로들의 감도</h2><p>{('가장 많이 쓰는 DPI ' + str(d0[0]) + ' (' + str(round(d0[1] / sum(dp.values()) * 100)) + '%)') if d0 else ''}</p></div></div>"
            f"<div class='tw'><table class='tbl'><thead><tr><th>게임</th><th>사용 프로</th><th>이 마우스 사용자 eDPI 중앙값</th><th>게임 전체 중앙값</th></tr></thead><tbody>{tr}</tbody></table></div>{box}</section>") if tr else ''

try:
    from pro_guides import GUIDES as _PG
    DEEP = [g for g in _PG if g['field'] == 'game' and g.get('kind') != 'report']
    REPORTS = [g for g in _PG if g.get('kind') == 'report']   # players.json 집계 리포트 → /report/<slug>/
    SETS = [g for g in _PG if g.get('kind') == 'gameset']   # 예산별 게임 장비 세트 견적
except Exception:
    DEEP, SETS, REPORTS = [], [], []

W_REP = f"<a href='{ROOT}report/superlight-2-weight-size/'>지슈라2 무게, 리뷰 매체가 잰 값</a>" if any(d['slug'] == 'superlight-2-weight-size' for d in DEEP + REPORTS) else ''

def set_cards():
    return ''.join(f"<a class='gpost' href='{ROOT}pro/{d['field']}/{d['slug']}/'><span class='tagx'>세트 견적</span><b>{esc(d['title'])}</b></a>" for d in SETS)

def sens_rep(g, kr=False):
    out = f"<a href='{ROOT}report/pro-mouse-weight-sensitivity/'>게임별 프로 감도·무게 비교 →</a>" if any(d['slug'] == 'pro-mouse-weight-sensitivity' and g in d['games'] for d in REPORTS) else ''
    if kr and g == 'overwatch' and any(d['slug'] == 'overwatch-korean-pro-sensitivity' for d in REPORTS):
        out = f"<a href='{ROOT}report/overwatch-korean-pro-sensitivity/'>한국 오버워치 프로 감도 모음 →</a> " + out
    if g == 'apexlegends' and any(d['slug'] == 'apex-pro-controller-settings' for d in REPORTS):
        out = f"<a href='{ROOT}report/apex-pro-controller-settings/'>에이펙스 패드 선수 153명 설정 모음 →</a> " + out
    if g == 'pubg' and any(d['slug'] == 'pubg-pro-gear-list' for d in REPORTS):
        out = f"<a href='{ROOT}report/pubg-pro-gear-list/'>배그 프로 장비·감도 모음(DPI별 감도 환산) →</a> " + out
    return out

def report_cards(gk=None, k=None):
    return ''.join(f"<a class='gpost' href='{ROOT}report/{d['slug']}/'><span class='tagx'>데이터 리포트</span><b>{esc(d['title'])}</b></a>" for d in REPORTS if (not gk or gk in d['games']) and (not k or k in d.get('slots', [d['slot']])))

_CS_ROLE = None
def cs_role(p):
    """CS 선수 역할(리퀴피디아 역할 칸): 'AWP' | 'Rifle' | '' — AWP·라이플 리포트를 역할이 맞는 선수에게만 붙이려고(2026-12-27 13시)"""
    global _CS_ROLE
    if _CS_ROLE is None:
        _CS_ROLE = {}
        try:
            for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'players.json'), encoding='utf-8')).get('counterstrike', []):
                t = {x.strip().lower() for x in (r.get('role') or '').split(',')}
                a, f = bool(t & {'awp', 'awper'}), bool(t & {'rifle', 'rifler'})
                _CS_ROLE[r['id']] = 'AWP' if a and not f else ('Rifle' if f and not a else '')
        except Exception: pass
    return _CS_ROLE.get(p['id'], '')

def player_guides(p):
    """선수 페이지 → 그 선수 게임·장비를 다룬 리포트 2~3개 고정 연결(허브 앤 스포크, 2026-12-19)"""
    ms = norm(p['gear'].get('mouse', {}).get('full', '') or '')
    out = []
    for d in REPORTS:
        if p['game'] not in d['games']: continue
        sl = d.get('slots', [d['slot']]) if isinstance(d.get('slots', d['slot']), list) else [d['slot']]
        s = 2 + (3 if len(d['games']) <= 2 else 0)
        if any(r[0] == p['slug'] for r in d.get('refs', [])): s += 5
        if d['slug'] == 'overwatch-korean-pro-sensitivity': s += 2 if p['kr'] else -2
        if d['slug'] == 'superlight-2-weight-size': s += 3 if 'superlight 2' in ms or 'superlight2' in ms.replace(' ', '') else -5
        if 'mouse' in sl and p.get('set'): s += 1
        if 'pad' in sl and 'pad' in p['gear']: s += 1
        if d['slug'] == 'pro-mouse-polling-rate': s += 4 if str((p.get('set') or {}).get('hz', '')).strip().lower().replace('hz', '') in ('2000', '4000', '8000', '4k', '8k') else -1   # 높은 폴링을 쓰는 선수
        if d['slug'] == 'pro-gamer-mousepad-guide': s += 2   # 실제로 팔리는 마우스패드 글
        if d['slug'] == 'cs2-awper-vs-rifler-sensitivity-gear': s += {'AWP': 4, 'Rifle': 0}.get(cs_role(p), -8)   # 역할 칸이 없는 선수에겐 붙이지 않음
        if d['slug'] == 'pro-mouse-weight-sensitivity' and p.get('set'): s += 1
        if len(sl) >= 3: s -= 1   # 여러 부위를 두루 다룬 글은 뒤로
        out.append((s, 'pad' in sl and len(sl) <= 2, d))
    out.sort(key=lambda x: -x[0])
    pick, pads = [], 0
    for s, isp, d in out:
        if isp and pads: continue
        pads += isp; pick.append(d)
        if len(pick) == 3: break
    return pick

def player_guides_html(p):
    ds = player_guides(p)
    if not ds: return ''
    return (f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['id'])} 세팅 따라 하기 전에 읽어 볼 글</h2></div></div><div class='gposts'>"
            + ''.join(f"<a class='gpost' href='{ROOT}report/{d['slug']}/'><span class='tagx'>데이터 리포트</span><b>{esc(d['title'])}</b></a>" for d in ds) + "</div></section>")

def report_sec(k=None):
    c = report_cards(k=k)
    return f"<section class='sec'><div class='sec-h'><div><h2>직접 집계한 데이터 리포트</h2><p>프로 선수 기록을 세어 본 결과와 해석</p></div></div><div class='gposts'>{c}</div></section>" if c else ''

def game_guides(ps):
    """게임 페이지용: 이 게임에서 많이 쓰는 장비의 비교 글과 세트 견적"""
    h = (report_cards(ps[0]['game']) if ps else '') + deep_links([n for k, _ in SLOTS for n, _c in gear_counts(ps, k).most_common(5)])
    return f"<section class='sec'><div class='sec-h'><div><h2>사기 전에 읽어 볼 글</h2><p>많이 쓰는 장비끼리 비교하고, 예산에 맞춰 조합했습니다</p></div></div><div class='gposts'>{h}</div></section>" if h else ''

def deep_links(names):
    """이 장비들을 다룬 심층 비교 글 링크(선수·장비·순위 페이지용)"""
    ns = [norm(n) for n in names if n]
    hit = [d for d in DEEP if any(n.startswith(m) for n in ns for m in d['match'])]
    return ''.join(f"<a class='gpost' href='{ROOT}compare/{d['slug']}/'><span class='tagx'>{dict(SLOTS)[d['slot']]} 비교</span><b>{esc(d['title'])}</b></a>" for d in hit) + (set_cards() if hit else '')

def deep_slot(k):
    """순위 페이지용: 그 부위의 심층 비교 글"""
    ds = [d for d in DEEP if d['slot'] == k]
    return f"<section class='sec'><div class='sec-h'><div><h2>사기 전에 비교하기</h2></div></div><div class='gposts'>{''.join(f"<a class='gpost' href='{ROOT}compare/{d['slug']}/'><span class='tagx'>{dict(SLOTS)[k]} 비교</span><b>{esc(d['title'])}</b></a>" for d in ds)}{set_cards()}</div></section>" if ds or SETS else ''

def cmp_links(nm):
    n = skey(nm); out = []
    for k, a, b in globals().get('CMP_PAIRS', []):
        S_ = MSPEC if k == 'mouse' else (MONSPEC if k == 'monitor' else KBSPEC)
        def keys(x):
            sp = S_.get(skey(x))
            return {skey(y) for y in ([sp['name']] + sp.get('alias', []))} if sp else {skey(x)}
        if n in keys(a) or n in keys(b):
            other = b if n in keys(a) else a
            out.append(f"<a href='{ROOT}compare/{slug(a)}-vs-{slug(b)}/'>vs {esc(prod_ko(other))} 비교</a>")
    dl = deep_links([nm])
    return f"<section class='sec'><div class='sec-h'><div><h2>많이 비교하는 장비</h2></div></div>{f'<div class=gposts style=margin-bottom:12px>{dl}</div>' if dl else ''}<div class='chips'>{''.join(out)}</div></section>" if out or dl else ''

def spec_html(nm):
    x = MSPEC.get(skey(nm))
    if not x: return ''
    rows = [('무게', f"{x['g']}g" + (f" ({x['gnote']})" if x.get('gnote') else '')),
            ('크기 (길이×너비×높이)', f"{x['l']} × {x['w']} × {x['h']} mm" if x.get('l') else x.get('size', '')),
            ('센서', x.get('sensor', '')), ('연결', x.get('conn', '')), ('모양', x.get('shape', '')), ('출시', f"{x['year']}년" if x.get('year') else '')]
    tr = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(str(b))}</b></td></tr>" for a, b in rows if b)
    return (f"<section class='sec'><div class='sec-h'><div><h2>제조사 공식 스펙</h2><p>무게는 케이블·수신기 제외 기준</p></div></div><div class='tw'><table class='tbl'><tbody>{tr}</tbody></table></div>"
            f"<p class='mut' style='font-size:13px;margin-top:8px'>출처: <a href='{esc(x['src'])}' rel='nofollow noopener' target='_blank'>제조사 제품 페이지 ↗</a>{(' · ' + esc(x['snote'])) if x.get('snote') else ''} · 다른 마우스와 크기 비교는 <a href='{ROOT}mouse-size/'>프로 마우스 크기·무게 비교</a>에서</p></section>")

def _num(v):
    m = re.search(r'-?\d+(?:\.\d+)?', (v or '').replace(',', '.'))
    return float(m.group()) if m else None

# 배그는 감도 막대가 로그 눈금(50 올리면 10배)이라 DPI×감도(eDPI)로 비교하면 틀린다 → 한 바퀴 거리로 (이용자 분석 공식, 2026-12-22)
def pubg_cm(dpi, s): return 360 / (0.0044444 * 10 ** (s / 50)) / dpi * 2.54
def pubg_800(dpi, s): return round(s + 50 * math.log10(dpi / 800))

def edpi_pct(g, e):
    L = GEDPI.get(g) or []
    if len(L) < 20 or not e: return None
    import bisect
    return round(bisect.bisect_left(L, e) / len(L) * 100)

def edpi_med(g):
    L = GEDPI.get(g) or []
    return L[len(L) // 2] if len(L) >= 20 else None

# 게임이 나오기 전 날짜의 감도는 다른 게임(CS:GO 등)에서 쓰던 값이라 그 게임 감도로 싣지 않는다 (베타 시작일 기준)
# 2026-12-28 02시: 제품 발표일(손글 분석 product_facts 출처 기사 날짜로만). 이보다 90일 넘게 앞선 장비 기록은 선수 페이지에 그 사실을 적는다(지우지 않음 — 시제품일 수도 있음). 점검: tools/prerel_gear.py
ANNOUNCED = {
    'Logitech G PRO Wireless': ('2018-08-21', 'logitech-g-pro-wireless · PC Gamer 2018-08-21 (TechPowerUp·Engadget 같은 날)'),
    'Logitech G PRO X SUPERLIGHT 2': ('2023-09-05', 'logitech-g-pro-x-superlight-2 · Engadget 2023-09-05'),
    'Razer Viper V3 Pro': ('2024-04-23', 'razer-viper-v3-pro · Razer 뉴스룸 2024-04-23'),
    'Razer DeathAdder V3 Pro': ('2022-08-16', 'razer-deathadder-v3-pro · PC Gamer 2022-08-16'),
}
def before_announce(p):
    """(제품 이름, 발표일, 앞선 일수) — 마우스 기록 날짜가 발표일보다 90일 넘게 앞설 때만."""
    import datetime as _dt
    g = (p.get('gear') or {}).get('mouse', {}).get('full')
    if not g: return None
    k = next((x for x in ANNOUNCED if norm(x) == norm(g)), None)
    if not k: return None
    try: pd = _dt.date.fromisoformat(p.get('date') or '')
    except Exception: return None
    ad = _dt.date.fromisoformat(ANNOUNCED[k][0])
    return (k, ANNOUNCED[k][0], (ad - pd).days) if (ad - pd).days > 90 else None
CUR_NAME = {'counterstrike': 'CS2'}   # 후속작 출시 뒤 기록만 있는 선수 소개 문장
ERA_NAME = {'overwatch': ('2022-10-04', '오버워치'), 'counterstrike': ('2023-09-27', '카운터 스트라이크')}   # 오버워치 2 출시 2022-10-04, CS2 출시 2023-09-27(두 게임 모두 같은 시리즈 이름은 어느 시기든 맞음)
RELEASED = {'valorant': '2020-04-07', 'apexlegends': '2019-02-04', 'marvelrivals': '2024-05-10', 'deadlock': '2024-08-23'}
# 2026-12-28 13시: 데드락은 정식 출시 전 '공식 공개일'(밸브 2024-08-23 금요일 공개 — VGC 2024-08-24 'officially announced … early development', PC Gamer 2024-08-24 'quiet Friday')을 기준으로 둔다.
# 공개 전에도 초대제 비공개 테스트가 있었을 수 있어 '다른 게임에서 쓰던 설정'이라고 단정하지 않는 전용 문구를 쓴다(PLAN 12:30 다음 ①).
RELEASED_NOTE = {'deadlock': '데드락이 공식 공개(2024년 8월 23일)되기 전 날짜라, 비공개 테스트 때 값인지 다른 게임에서 쓰던 값인지 기록만으로는 알 수 없어 싣지 않았습니다.'}
def prerel(p):
    """게임이 나오기 전 날짜의 장비 기록(다른 게임 시절 장비). 2026-12-27 22시 ChatGPT 권고: 그 게임 사용자 수·순위·비교에서 뺀다(기록·날짜는 그 선수 페이지에 그대로 둔다)."""
    r = RELEASED.get(p.get('game')); d = p.get('date') or ''
    return bool(r and re.match(r'20\d\d-\d\d', d) and d < r)

def set_for(game, raw, gear_date):
    st = norm_set(raw)
    d = next((x for x in (st.get('date') or '', gear_date or '') if re.match(r'20\d\d-\d\d', x)), '')
    return ({}, d[:4]) if st and game in RELEASED and d and d < RELEASED[game] else (st, '')

def norm_set(raw):
    """리퀴피디아 설정 틀 값들을 dpi/sens/edpi/zoom/hz/win 으로 정리"""
    o = {}
    for tname, d in (raw or {}).items():
        if 'mouse' not in tname.lower() and 'sens' not in ' '.join(d.keys()).lower() and 'dpi' not in ' '.join(d.keys()).lower():
            continue
        for k, v in d.items():
            v = clean(v) if isinstance(v, str) else v   # 설정 값의 위키 주석(예: '<!--6-->') 제거
            kl = k.lower().replace(' ', '').replace('_', '').replace('-', '')
            if kl in ('dpi', 'mousedpi', 'cpi'): o.setdefault('dpi', v)
            elif kl == 'edpi': o.setdefault('edpi', v)
            elif 'zoom' in kl or 'scope' in kl or kl.startswith('ads'): o.setdefault('zoom', v)
            elif 'polling' in kl or kl in ('hz', 'pollrate'): o.setdefault('hz', v)
            elif 'windows' in kl or 'ptr' in kl or 'pointer' in kl or kl == 'winsens': o.setdefault('win', v)
            elif kl in ('sens', 'sensitivity', 'ingamesens', 'ingamesensitivity', 'gamesens') or (('sens' in kl) and 'x' not in kl[-1:]): o.setdefault('sens', v)
            elif kl in ('date', 'lastupdated', 'updated'): o.setdefault('date', v)
    dpi, sens = _num(o.get('dpi')), _num(o.get('sens'))
    if dpi and (dpi < 50 or dpi > 30000): dpi = None
    out = {}
    if dpi: out['dpi'] = int(dpi)
    if sens is not None and sens > 0: out['sens'] = sens
    e = _num(o.get('edpi'))
    if not e and dpi and sens: e = dpi * sens
    if e and e > 0: out['edpi'] = round(e, 1)
    if o.get('sens') and len(re.findall(r'\d+(?:\.\d+)?', o['sens'])) >= 3: out['sraw'] = clean(o['sens'])[:40]
    for k in ('zoom', 'hz', 'win', 'date'):
        if o.get(k) and o[k].strip().lower() not in ('none', 'n/a', '-', '?', 'unknown'): out[k] = (norm_date(clean(o[k])) if k == 'date' else o[k])[:20]
    # 2026-12-30: 폴링 칸에 감도 값이 잘못 들어간 원본(예: val Wolverine 'polling 0.19')이 '폴링 레이트 0.19'로 보이던 것 → 숫자 125~8000Hz 가 아니면 표시하지 않는다
    if 'hz' in out:
        _hzs = str(out['hz']).replace(',', '').strip().lower()
        _hzn = _num(_hzs)
        if _hzn and re.match(r'^\d+(\.\d+)?\s*k', _hzs): _hzn *= 1000   # '4k' = 4,000Hz
        if not _hzn or not 125 <= _hzn <= 8000: out.pop('hz')
    return out if ('dpi' in out or 'edpi' in out) else {}

def page_worthy(p):
    # 얇은 페이지를 만들지 않는다: 한국 선수, 또는 활동 중이면서 장비 3칸 이상
    yr = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
    if (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now'): return True   # 2026-12-24: 리퀴피디아 기록이 오래돼도 원문으로 확인한 최근 장비·손글 분석이 있으면 페이지를 만든다(예: s1mple 2021 기록)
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
    if full.endswith('index.html'): content = pad_finder.link_in(sys.modules[__name__], '/' + rel.strip('/') + '/', content)
    open(full, 'w', encoding='utf-8').write(content)
    if full.endswith('index.html'):
        import hashlib
        norm_c = re.sub(r'20\d\d\s*[-./년]\s*\d{1,2}\s*[-./월]\s*\d{1,2}\s*일?', '', content)
        PAGE_HASH['/' + rel.strip('/') + ('/' if rel.strip('/') else '')] = hashlib.md5(norm_c.encode('utf-8')).hexdigest()[:12]

PAGE_HASH = {}
CHANGED = set()

def lastmods():
    # 실제로 내용이 바뀐 날만 lastmod로 (매일 전부 오늘 날짜로 내보내면 구글이 lastmod를 무시함)
    prev = {}
    try:
        import urllib.request
        prev = json.loads(urllib.request.urlopen(ORIGIN + ROOT + 'lastmod.json', timeout=20).read().decode('utf-8'))
    except Exception:
        pass
    out = {}
    for path, h in PAGE_HASH.items():
        o = prev.get(path)
        out[path] = [h, o[1] if (o and o[0] == h) else TODAY]
        if not (o and o[0] == h):
            CHANGED.add(path)
    json.dump(out, open(os.path.join(OUT, 'lastmod.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    return out

def gear_counts(ps, slot):
    c, nm = collections.Counter(), {}
    for p in ps:
        g = p['gear'].get(slot)
        if g and g['full']:
            k = norm(g['full']); c[k] += 1
            nm.setdefault(k, collections.Counter())[g['full']] += 1
    return collections.Counter({(PREFER_NAME.get(k) or nm[k].most_common(1)[0][0]): v for k, v in c.items()})   # PREFER_NAME: 표기 수가 같아 대표 이름이 갈리면 제품 페이지 이름과 순위표 이름이 어긋나던 것(2026-12-27, 순위 0위로 찍힘)

DISCONTINUED = {norm(x) for x in ('BOSE QC20', 'Bose QuietComfort 20', 'Bose QuietComfort20', 'ZOWIE XL2546', 'ZOWIE XL2546S',   # XL2546S(2026-12-30): B&H 'No Longer Available', 조위 발표글 = XL2546에 DyAc+만 더한 판 → 후속 XL2546K(succ)
                                 'BenQ XL2411Z', 'ZOWIE XL2411Z',
                                 'Glorious GMMK PRO', 'Glorious GMMK Pro', 'GMMK Pro')}   # GMMK PRO(2026-12-29 12시): 베스트바이 같은 모델 번호(GLO-GMMK-P75-FOX-B) 'This item is no longer available in new condition'(2026-11-29 저장본), 글로리어스 공식 몰 같은 이름 페이지는 후속 GMMK 3 PRO 상품 — 쿠팡 135,390원 판매 글은 재고 판매일 수 있어 연결 안 함   # XL2411Z: PC Case Gear 상품 페이지 'This product has been discontinued'(2026-12-27 18시 확인)
# 쿠팡 API 상품이 같은 제품인지 확인되지 않는 것(공식가와 차이가 너무 큼 등): 확인될 때까지 구매 버튼을 달지 않는다(2026-12-23 20시, Wallhack SP-004 = 'ARCADE TWINS' 29,200원 vs 공식 119달러)
UNVERIFIED = {norm(x) for x in ('Wallhack SP-004',
                                 'SteelSeries Rival 600', 'Finalmouse Ultralight 2',   # 2026-12-30 09시: 쿠팡 263,320원(리뷰 당시 79.99달러의 두 배 넘음)·333,630원(한정 판매 제품) — 새 제품 정식 유통인지 확인 전 버튼 없음(product_facts noshop)
                                 'ZOWIE XL2411K',   # 2026-12-26 18시: 쿠팡 116,450원 — 출처의 다른 나라 값(뉴질랜드 약 470달러)과 차이가 크고 국내 시세를 확인 못 함(ChatGPT·Gemini 모두 '확인 전 버튼 보류')
                                 'HyperX FURY S',
                                 'Razer Huntsman V3',   # 2026-12-27 20시: 판 표시 없는 기록(V3 X·8KHz·HE·Pro 구분 불가), 쿠팡 첫 결과는 2026-10 리뷰된 V3 HE TKL — 같은 판 확인 전 버튼 없음
                                 'Lethal Gaming Gear Saturn',   # 2026-12-27 17시: 일반판(스탠다드). 영국 판매점 전 크기 품절, 쿠팡 검색 첫 결과는 다른 제품(LGG 주피터 프로) — 같은 상품 확인 전 버튼 없음
                                 'LG UltraGear',
                                 'Artisan Ninja FX',   # 2026-12-29 20시: 줄 이름(공식 'NINJA FX SERIES' = 제로·TYPE-99·라이덴 등 여러 패드). 쿠팡 검색 첫 결과는 스틸시리즈 QcK Large — 같은 제품을 고를 수 없어 버튼 없음   # 2026-12-27 22시: 모델 번호 없는 줄 이름(LG 공식 '여러 게이밍 모니터 시리즈') — 같은 제품을 고를 수 없어 버튼 없음
                                 'Logitech G713')}   # 2026-12-26 21시: 쿠팡 상품명이 '무선 게이밍 키보드'(G713 은 유선, 무선판은 G715) — 같은 상품인지 확인될 때까지 보류(ChatGPT 권고)   # 2026-12-26 21시: 쿠팡 카드 97,390원('Speed Pro L' = 스피드 에디션)·78,500원(크기 표기 없음) — 리뷰의 2018년 미국 값(XL 29.99달러)의 2배가 넘고 판·크기를 확인 못 함
DISCONTINUED |= UNVERIFIED   # XL2546(K 없는 원판): 조위 호주 공식 비교표 'Discontinued'·B&H 판매 종료(2026-12-23 확인)   # 단종품: 구매 버튼을 달지 않는다

# 2026-12-27 04시(구매 링크 정합성): 쿠팡 API로 같은 상품을 못 찾아 검색 링크만 남은 제품 중, 쿠팡 파트너스 검색 첫 결과가
# 아예 다른 종류의 물건(아이크림·탄산음료·자동차 부품·충전기·레이싱휠 등)인 것은 검색 버튼을 달지 않는다. 검색 결과 기록(coupang_api.json 'top')만 쓴다.
_SLOTW = {'mouse': '마우스|mouse', 'keyboard': '키보드|keyboard|키패드', 'headset': '헤드셋|헤드폰|이어폰|이어버드|headset|headphone|earbud', 'monitor': '모니터|monitor', 'pad': '패드|pad|매트|mat'}
_SB = {}
try:
    for _k, _v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coupang_api.json'), encoding='utf-8')).items():
        _SB.setdefault(norm(_k), []).append(_v)
except Exception:
    pass
def search_bad(full):
    """쿠팡 검색 첫 결과가 이 제품과 다른 종류의 물건이면 (날짜, 첫 결과 이름), 아니면 None."""
    n = norm(full or ''); vs = _SB.get(n) or []; x = PRODUCTS.get(n)
    if not vs or not x or x.get('slot') not in _SLOTW or any(v.get('ok') for v in vs): return None
    tops = [v.get('top') or '' for v in vs]
    if not all(tops): return None   # 첫 결과 기록이 없으면(검색을 안 했거나 결과 0개인지 모름) 그대로 둔다
    if any(re.search(_SLOTW[x['slot']], t, re.I) for t in tops): return None
    # 첫 결과에 모델 이름(4자 이상이거나 숫자가 든 3자 이상, 브랜드·색 제외)이 들어 있으면 같은 계열 상품일 수 있어 그대로 둔다(기록은 60자에서 잘림)
    _b = (full or '').split()[0].lower() if (full or '').split() else ''
    toks = [t for t in re.split(r'[^a-z0-9]+', (full or '').lower()) if t and t != _b and t not in ('black', 'white', 'gaming', 'wireless', 'edition', 'mouse', 'pro') and (len(t) >= 4 or (len(t) >= 3 and re.search(r'\d', t)))]
    if any(t in tp.lower() for t in toks for tp in tops): return None
    v = max(vs, key=lambda v: v.get('d', ''))
    return (v.get('d', ''), v.get('top') or '')

def buy(full, small=False):
    u = LINKS.get(norm(full))
    if not u or norm(full) in DISCONTINUED:
        return ''
    if not cp(full) and search_bad(full) and not (SUCC_OF.get(norm(full)) and cp(SUCC_OF[norm(full)])):
        return ''
    cls = 'buy sm' if small else 'buy'
    c = cp(full)
    if c:   # 쿠팡 API로 확인한 그 상품: 상품 페이지로 바로, 오늘 가격·로켓 표시
        d = c['d'][5:].replace('-', '/')
        if small:
            return f'<a class="{cls}" href="{esc(c["u"])}" target="_blank" rel="sponsored nofollow noopener">🛒 {won(c["p"])} · 쿠팡<span aria-hidden="true">↗</span></a>'
        return (f'<div class="cpp"><b>{won(c["p"])}</b>{"<span class=rk>🚀 로켓배송</span>" if c.get("r") else ""}<small>{d} 쿠팡 조회가 · 바뀔 수 있음</small></div>'
                f'<a class="{cls}" href="{esc(c["u"])}" target="_blank" rel="sponsored nofollow noopener">🛒 쿠팡에서 가격·재고 확인<span aria-hidden="true">↗</span></a>')
    sc = SUCC_OF.get(norm(full)) if small else None   # 같은 판이 쿠팡에 없으면 검색(엉뚱한 상품이 섞임) 대신 확인된 후속 모델로, 후속이라고 밝힌다(2026-12-23)
    if sc and cp(sc) and norm(sc) not in DISCONTINUED:
        return f'<a class="{cls}" href="{esc(cp(sc)["u"])}" target="_blank" rel="sponsored nofollow noopener">🛒 후속 {esc(prod_ko(sc))} {won(cp(sc)["p"])}<span aria-hidden="true">↗</span></a>'
    return f'<a class="{cls}" href="{esc(u)}" target="_blank" rel="sponsored nofollow noopener">🛒 쿠팡에서 가격 확인<span aria-hidden="true">↗</span></a>'

def buy_card(full):
    """제품 페이지 첫 화면용 큰 카드: 쿠팡 사진·상품명·오늘 가격·로켓·날짜. API 자료가 없으면 기존 버튼."""
    c = cp(full)
    if not c or norm(full) in DISCONTINUED:
        return buy(full)
    d = c['d'][5:].replace('-', '/')
    return (f'<a class="cpc" href="{esc(c["u"])}" target="_blank" rel="sponsored nofollow noopener">'
            f'<img src="{esc(c["i"])}" alt="{esc(c["n"])}" loading="lazy" referrerpolicy="no-referrer">'
            f'<span class="cpt"><span class="cpn">{esc(c["n"])}</span><b>{won(c["p"])}</b>'
            f'<span class="cpd">{"🚀 로켓배송 · " if c.get("r") else ""}{d} 쿠팡 조회가 · 바뀔 수 있음</span>'
            f'<span class="cpb">쿠팡에서 가격·재고 확인 ↗</span></span></a>')

def now_used_sec(gk, slots, title, lead, ps=None, note=None):
    """2026-12-24 19시(판매): 검색 방문은 있는데 장비 기록이 오래돼 그 장비로는 구매를 권하지 않는 페이지용.
    옛 장비 대신 최근 24개월 기록에서 가장 많이 쓰는 것 가운데 쿠팡에서 같은 상품이 확인된 것만 부위별 1개. 3명 미만이면 넣지 않는다."""
    ps = ps or [p for p in ALL_PS if (gk is None or p['game'] == gk) and p['date'] >= _months_ago(24)]
    out = []
    for sl, lab in slots:
        c = gear_counts(ps, sl); tot = sum(c.values())
        for rk, (n, v) in enumerate(c.most_common(12), 1):
            if v < 3: break
            sc_ = SUCC_OF.get(norm(n)) if not cp(n) else None   # 같은 판이 쿠팡에 없으면 확인된 후속 모델 카드(후속이라고 밝힘)
            if sc_ and (not cp(sc_) or norm(sc_) in DISCONTINUED): sc_ = None
            if (not cp(n) and not sc_) or norm(n) in DISCONTINUED: continue
            nm = glink(n) if gear_url(n) else esc(prod_ko(n))
            if sc_:
                out.append(f"<div class='gc'><div class='gc-ic'>{lab} {rk}위 · {tot}명 중 {v}명</div><div class='m'>{nm}</div><p class='mut' style='font-size:13px;margin:6px 0'>같은 판은 쿠팡에서 확인하지 못했습니다. 아래는 지금 파는 후속 <b>{esc(prod_ko(sc_))}</b>입니다.</p>{buy_card(sc_)}</div>"); break
            out.append(f"<div class='gc'><div class='gc-ic'>{lab} {rk}위 · {tot}명 중 {v}명</div><div class='m'>{nm}</div>{buy_card(n)}</div>"); break
    if not out: return ''
    return f"<section class='sec' id='nowused'><div class='sec-h'><div><h2>{title}</h2><p>{lead} {note or '순위는 최근 2년 안에 확인된 기록을 센 자체 집계이고'}, 쿠팡에서 같은 상품이나 후속 모델이 확인된 것만 골랐습니다.</p></div></div><div class='gear'>{''.join(out)}</div></section>"

SUCC_OF = {}
def succ_card(nm, x):
    """판매(2026-12-23 05시): 손글 분석(product_facts)에 후속 모델(succ)이 적힌 제품이고, 이 판은 쿠팡 API에서 같은 상품을 못 찾아 검색 링크(엉뚱한 상품이 섞임)만 있을 때
    → 지금 파는 후속 모델의 확인된 쿠팡 카드로 바꾼다. 버튼 수는 그대로 1개, 후속 모델이라고 분명히 적는다."""
    f = PRODUCT_FACTS.get(x['slug']) or {}
    sc = f.get('succ')
    if f.get('noshop') and (not cp(nm) or norm(nm) in DISCONTINUED):   # 12/29: 단종 판정(DISCONTINUED)도 안내 문장 표시   # 2026-12-23 09시: 국내 쿠팡에서 같은 상품이 확인되지 않고 검색 링크가 엉뚱한 상품만 보여 주는 제품 → 버튼 대신 사실 안내(대체품 가격은 아래 '안 사도 되는 조건')
        return f"<p class='mut' style='font-size:13px;margin:10px 0 6px'>{f['noshop']}</p>"
    if f.get('buynote') and cp(nm):   # 2026-12-23 07시: 쿠팡 상품명이 다른 판(후속 모델) 발송을 밝힌 경우, 버튼 바로 위에 그대로 알린다
        return f"<p class='mut' style='font-size:13px;margin:10px 0 6px'>{f['buynote']}</p>" + buy_card(nm)
    if f.get('searchnote') and not cp(nm) and not (sc and cp(sc)) and buy(nm):   # 2026-12-23 15시: 쿠팡 API로 같은 상품을 확인 못 해 검색 링크만 있는 제품 → 검색 결과에 섞이는 다른 판을 버튼 바로 위에 알린다(버튼 수 그대로)
        return f"<p class='mut' style='font-size:13px;margin:10px 0 6px'>{f['searchnote']}</p>" + buy_card(nm)
    if not sc or cp(nm) or not cp(sc) or norm(sc) in DISCONTINUED:
        _sb = None if cp(nm) else search_bad(nm)
        if _sb and LINKS.get(norm(nm)) and norm(nm) not in DISCONTINUED:
            _d = _sb[0][5:].replace('-', '/')
            return f"<p class='mut' style='font-size:13px;margin:10px 0 6px'>쿠팡 파트너스 상품 검색({_d})에서 이 제품을 찾지 못했고 첫 결과가 다른 종류의 물건이라 구매 버튼을 달지 않았습니다. 판매처는 제조사 공식 페이지에서 확인하세요.</p>"
        return buy_card(nm)
    return (f"<p class='mut' style='font-size:13px;margin:10px 0 6px'>이 판은 쿠팡에서 같은 상품을 확인하지 못했습니다. 아래는 지금 판매 중인 <b>후속 모델 {esc(prod_ko(sc))}</b>입니다(차이는 아래 '한눈에' 참고).</p>" + buy_card(sc))

PRODUCTS = {}  # norm -> {'name','slug','slot','users'}
OLD_SLUG = {'x-raypad-aqua-control-plus': norm('X-raypad Aqua Control+'), 'zowie-xl2566x-monitor': norm('ZOWIE XL2566X+'), 'aoc-ag251fz': norm('AOC AGON AG251FZ'), 'obinslab-anne-pro-2': norm('Anne Pro 2')}   # 2026-12-27: 이름만 다른 같은 제품을 합쳐 없어진 주소(색인돼 있던 것)
GSTAT = {}  # (game, slot) -> (Counter(norm), total)
ALLP = []
PAGES_LIST = []
ALL_PS = []   # 선수 페이지가 없는 사람까지 모두(집계용)
GLIST_HOME = []
RANK = {}  # norm -> (slot rank, users)
CHANGES = []
PRO_HOME = ''


def brand_ko(full):
    f = (full or '').lower()
    for b in sorted(BRAND_KO, key=len, reverse=True):
        if f.startswith(b):
            return BRAND_KO[b]
    return ''

def prod_ko(full):
    # '로지텍 G PRO X SUPERLIGHT' 처럼 브랜드만 한글로
    b = brand_ko(full)
    if not b:
        return full
    parts = full.split(' ', 1)
    for key in sorted(BRAND_KO, key=len, reverse=True):
        if full.lower().startswith(key):
            return re.sub(r' (Keyboard|Mouse|Headset)$', lambda m: ' ' + {'Keyboard': '키보드', 'Mouse': '마우스', 'Headset': '헤드셋'}[m.group(1)], (b + ' ' + full[len(key):].strip()).strip())   # SPLIT_NAME 으로 붙인 부위 이름은 한글로
    return full

try:
    IMGS = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coupang_img.json'), encoding='utf-8')).items()}
except Exception:
    IMGS = {}

def _simple_key(full):
    s = re.sub(r'zowie by benq|benq zowie|zowie benq', 'zowie', (full or '').lower())
    s = re.sub(r'^razer (viper|deathadder) pro (v\d)\b', r'razer \1 \2 pro', s)   # 2026-12-26: 'Razer Viper pro V4'·'Viper Pro V3'가 V4 Pro·V3 Pro 와 따로 세이던 것(단어 순서만 다름)
    s = re.sub(r'\b(wireless gaming headset|gaming headset|gaming mouse|gaming keyboard)\b', '', s)
    return re.sub(r'[^a-z0-9+]', '', s)

def img_for(full, slot, cls='pimg'):
    u = (cp(full) or {}).get('i') or IMGS.get(norm(full)) or IMGS.get(_simple_key(full))
    if u:
        return f"<img class='{cls} real' src='{esc(u)}' alt='{esc(full)}' loading='lazy' referrerpolicy='no-referrer'>"
    return f"<img class='{cls}' src='{ROOT}img/{slot}.svg' alt='' loading='lazy'>"

try:
    FURN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'furniture.json'), encoding='utf-8'))
except Exception:
    FURN = {'products': {}, 'teams': [], 'events': []}
TEAM_CHAIR = {a: t for t in FURN['teams'] for a in t['alias']}

def fimg(key, cls='pimg'):
    u = IMGS.get(key)
    slot = 'desk' if FURN['products'].get(key, {}).get('kind') == 'desk' else 'chair'
    if u:
        return f"<img class='{cls} real' src='{esc(u)}' alt='{esc(FURN['products'][key]['name'])}' loading='lazy' referrerpolicy='no-referrer'>"
    return f"<img class='{cls}' src='{ROOT}img/{slot}.svg' alt='' loading='lazy'>"

def fbuy(key, small=False):
    pr = FURN['products'][key]
    return buy(pr['name'], small)

def gear_url(full, slot=None):
    x = PRODUCTS.get(norm(full))
    if x and slot and x['slot'] != slot: return ''   # 2026-12-25 22시: 다른 부위 제품 페이지로 잇지 않는다
    return f"{ROOT}gear/{x['slug']}/" if x else ''

BADGE_BASIS = '최근 2년 프로 사용'   # main()에서 실제 기준(최근 2년/전체 기간 섞임 없음)으로 바꿔 둔다
def badge(full):
    r = RANK.get(norm(full))
    if not r: return ''
    # 2026-12-29 04시 ChatGPT 권고: 배지 기준(최근 2년)을 화면에서 바로 알 수 있게 title 로도 밝힌다
    if r[0] <= 3: return f"<span class='bdg hot' title='{BADGE_BASIS} 부위별 1~3위'>🔥 HOT</span>"
    if r[0] <= 10: return f"<span class='bdg pop' title='{BADGE_BASIS} 부위별 4~10위'>인기</span>"
    return ''

def glink(full, slot=None):
    u = gear_url(full, slot)
    return f'<a href="{u}">{esc(full)}</a>' if u else esc(full)

def nick(p):
    return NICK_KO.get(f"{p['game']}:{p['id'].lower()}", '')

def ko_name(p):
    return p['name'] if p['name'] and re.search('[가-힣]', p['name']) else ''

def kw(*xs):
    out, seen = [], set()
    for x in xs:
        for t in (x if isinstance(x, (list, tuple)) else str(x or '').split(',')):
            t = t.strip()
            if t and t not in seen:
                seen.add(t); out.append(t)
    return ', '.join(out[:30])

ICON = {
 'mouse': '<svg viewBox="0 0 24 24"><rect x="6" y="2.5" width="12" height="19" rx="6"/><path d="M12 2.5v6.5M6 9h12"/></svg>',
 'keyboard': '<svg viewBox="0 0 24 24"><rect x="2" y="6" width="20" height="12" rx="2.5"/><path d="M6 10h.01M9.5 10h.01M13 10h.01M16.5 10h.01M7.5 14h9"/></svg>',
 'pad': '<svg viewBox="0 0 24 24"><rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M15 9.5a2 2 0 0 1 2 2"/></svg>',
 'headset': '<svg viewBox="0 0 24 24"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4.5" height="7" rx="2"/><rect x="16.5" y="13" width="4.5" height="7" rx="2"/></svg>',
 'monitor': '<svg viewBox="0 0 24 24"><rect x="2.5" y="3.5" width="19" height="13" rx="2"/><path d="M9 20.5h6M12 16.5v4"/></svg>',
}
NAV_NAME = {'quake': '퀘이크', 'thefinals': '더 파이널스', 'naraka': '나라카', 'crossfire': '크파', 'teamfortress': '팀포2', 'paladins': '팔라딘스', 'smite': '스마이트', 'pubgmobile': '배그M', 'mobilelegends': '모바일 레전드', 'freefire': '프리파이어', 'wildrift': '와리', 'easportsfc': 'EA FC', 'simracing': '심레이싱', 'splitgate': '스플릿게이트', 'heroes': '히오스', 'artifact': '아티팩트', 'arenaofvalor': '펜타스톰', 'brawlstars': '브롤', 'clashroyale': '클로', 'chess': '체스', 'dota2': '도타2', 'rocketleague': '로켓리그', 'fortnite': '포트나이트', 'callofduty': '콜옵', 'marvelrivals': '마블 라이벌즈', 'deadlock': '데드락', 'worldofwarcraft': '와우', 'osu': 'osu!', 'fighters': '격투 게임', 'smash': '대난투', 'trackmania': '트랙매니아', 'hearthstone': '하스스톤', 'halo': '헤일로', 'leagueoflegends': '롤', 'starcraft2': '스타2', 'starcraft': '스타', 'warcraft': '워3', 'ageofempires': 'AoE', 'stormgate': '스톰게이트', 'pubg': '배그', 'apexlegends': '에이펙스', 'rainbowsix': '레식', 'overwatch': '오버워치'}
GAME_CLS = {'valorant': 'g-val', 'counterstrike': 'g-cs', 'pubg': 'g-pubg', 'overwatch': 'g-ow', 'apexlegends': 'g-apex', 'rainbowsix': 'g-r6', 'starcraft2': 'g-sc2', 'starcraft': 'g-sc', 'warcraft': 'g-wc3', 'ageofempires': 'g-aoe', 'stormgate': 'g-sg', 'dota2': 'g-dota', 'rocketleague': 'g-rl', 'fortnite': 'g-fn', 'callofduty': 'g-cod', 'marvelrivals': 'g-mr', 'deadlock': 'g-dl', 'worldofwarcraft': 'g-wow', 'osu': 'g-osu', 'fighters': 'g-fgc', 'smash': 'g-smash', 'trackmania': 'g-tm', 'hearthstone': 'g-hs', 'halo': 'g-halo', 'leagueoflegends': 'g-lol', 'quake': 'g-qk', 'thefinals': 'g-tf', 'naraka': 'g-nk', 'crossfire': 'g-cf', 'teamfortress': 'g-tf2', 'paladins': 'g-pal', 'smite': 'g-smite', 'pubgmobile': 'g-pubgm', 'mobilelegends': 'g-mlbb', 'freefire': 'g-ff', 'wildrift': 'g-wr', 'easportsfc': 'g-fc', 'simracing': 'g-sim', 'splitgate': 'g-spg', 'heroes': 'g-hots', 'artifact': 'g-art', 'arenaofvalor': 'g-aov', 'brawlstars': 'g-bs', 'clashroyale': 'g-cr', 'chess': 'g-chess'}

# 은퇴 등 기록 뒤에 생긴 일 — 출처를 확인한 것만 (2026-12-22)
STATUS_NOTE = {('valorant', 'flashback'): ('2026-01-08', 'DRX가 은퇴를 발표했습니다. 아래 장비·감도는 은퇴 전 2024-02-03 기록이고, 은퇴 뒤 본인이 장비를 새로 공개한 자료는 찾지 못했습니다.', 'https://www.sheepesports.com/us/articles/flashback-retires-drx-confirm-hermes-as-his-replacement/en', 'Sheep Esports')}

def age_note(p, top_old=False):
    sn = STATUS_NOTE.get((p['game'], p['slug']))
    if sn:
        return f"<p class='note warn'><b>{sn[0]} 은퇴</b> · {esc(sn[1])} <a href='{sn[2]}' rel='nofollow noopener' target='_blank'>{esc(sn[3])} 기사 ↗</a></p>"
    if top_old: return ''   # 첫 화면에 '과거 장비 기록' 경고가 이미 있음
    yr = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
    if not yr:
        return "<p class='note warn'>확인 날짜가 없는 정보입니다. 지금 쓰는 장비와 다를 수 있어요.</p>"
    if yr <= int(TODAY[:4]) - 2:
        return f"<p class='note warn'>{yr}년에 확인된 정보입니다. 지금은 다른 장비를 쓸 수 있어요.</p>"
    return ''

import pros as _pros0
PROS_CSS = _pros0.CSS
THEME_CSS = r'''
.hero{padding:26px 0 22px}.hero h1{font-size:clamp(26px,3.6vw,38px);margin-bottom:8px}.hero .lead{font-size:15px;margin-bottom:16px}.hero .eyebrow{margin-bottom:12px}
.stats{margin-top:16px;gap:22px}.stats b{font-size:19px}.reveal{font-size:15px;padding:9px 14px;margin:2px 0 12px}
.sec{padding:34px 0 6px}.sec-h h2{font-size:21px}
.fcard{align-items:center;text-align:center;border:0;background:none;padding:6px 2px}.fcard i{width:58px;height:58px;font-size:20px;margin:0 auto 6px}.fcards{grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:6px}
.pgrid{grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:18px 12px}.pcard{border:0;border-radius:0;background:none}.pi{border-radius:10px;background:#fff}.pb{padding:8px 2px 0}
@media(max-width:600px){.pgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.hero .lead{display:none}.hero .lead.on{display:block;margin-bottom:0}}

/* === 검정 + 빨강 테마 (2026-12-26 회장님 지시: 12월 초 원래 디자인으로 복구). 바탕·카드·버튼 색은 아래 CSS 의 원래 값을 그대로 쓴다. === */
:root{--mut:#a3a9b5;--mut2:#858b98}
.top .wrap{flex-wrap:nowrap;height:auto;min-height:56px;padding-top:6px;padding-bottom:0}
.top .wrap+.wrap{min-height:0}
.logo{font-size:20px}
.tsearch{margin-left:auto;font-size:13.5px;color:var(--mut);border:1px solid var(--ln2);background:var(--s1);border-radius:99px;padding:7px 14px;white-space:nowrap}.tsearch:hover{color:var(--tx);border-color:var(--ac)}
nav.ft{display:flex;gap:20px;overflow-x:auto;scrollbar-width:none;width:100%}
nav.ft a{flex:none;padding:10px 0 12px;font-size:15px;font-weight:800;color:var(--mut);border-bottom:3px solid transparent;white-space:nowrap}
nav.ft a:hover,nav.ft a.on{color:#fff;border-bottom-color:var(--ac)}
.pw{color:var(--ac2)}
.subnav{background:var(--bg2);border-bottom:1px solid var(--ln)}
.subnav nav.m{margin-left:0;padding:6px 0}
nav.m a{font-size:13px;padding:6px 10px}
.reveal{border-color:rgba(255,77,90,.35)}
.vb{color:#7de0a8}.fit{color:#7de0a8;background:rgba(125,224,168,.1)}.cpp .rk{color:#6db3ff}
.pi,.gimg.real,.timg.real,.rimg.real,.himg.real{background:#fff}
.fcard i,.nav0{box-shadow:0 0 0 1px var(--ln2)}.pperson .nav0{display:grid;place-items:center;font-size:20px;color:#fff;margin:0}
.promo{border:1px solid var(--ln2)}
.armchk button{background:var(--ac2)!important;background:#e0242f!important}
@media(max-width:600px){.top .wrap{padding-top:8px}.tsearch{font-size:12.5px;padding:6px 11px}nav.ft{gap:16px}nav.ft a{font-size:14px}nav.m{margin-left:0;width:100%}}
/* === 구매 버튼: 12월 초 원래 모양(빨강 그라데이션·빛 번짐·커졌다 작아지는 움직임). 회장님 확인 없이 바꾸지 않는다. === */
.cpc .cpb{background:linear-gradient(135deg,#ff4d5a,#e0242f)!important;color:#fff!important;font-weight:800;padding:10px 16px;font-size:14.5px;box-shadow:0 4px 14px rgba(255,77,90,.45);animation:buyPulse 1.6s ease-in-out infinite;transform-origin:left center}.cpc:hover .cpb{animation-play-state:paused}
.gc .cpc .cpb,.hx-card a.buy{animation-name:buyPulseC;transform-origin:center}@keyframes buyPulseC{0%,100%{transform:scale(1)}50%{transform:scale(1.03);box-shadow:0 6px 22px rgba(255,77,90,.7)}}
@media(prefers-reduced-motion:reduce){.cpc .cpb,a.buy,.ri a.buy,.ri a.buy.sm,.pcard .pb .buy{animation:none}}
/* === 홈 === */
.wrap{max-width:1200px}
.hx-la{display:block;padding-top:12px}.hx-la b{display:block;font-size:21px;line-height:1.4;word-break:keep-all}.hx-la p{font-size:14.5px;line-height:1.7;color:var(--mut);margin:10px 0 12px;word-break:keep-all}.hx-la span{font-size:14.5px;font-weight:700;border-bottom:1.5px solid var(--ac);padding-bottom:2px}.hx-rps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 40px}.hx-rp{display:block;padding:20px 0;border-top:1px solid var(--ln)}.hx-rp span{font-size:13px;color:var(--mut)}.hx-rp b{display:block;font-size:18px;line-height:1.45;margin:4px 0 8px;word-break:keep-all}.hx-rp p{font-size:14.5px;line-height:1.7;color:var(--mut);margin:0;word-break:keep-all}#hxeditor h3{font-size:18px;margin:22px 0 6px}#hxeditor p{line-height:1.8;max-width:46em}#hxeditor a{text-decoration:underline;text-underline-offset:3px}@media(max-width:760px){.hx-rps{grid-template-columns:minmax(0,1fr)}}
.hx-hero{padding:34px 0 30px}.hx-hero .hx-w{display:grid;grid-template-columns:minmax(0,1fr) 440px;gap:56px;align-items:center}
/* 2027-01-02 회장님 지시: 첫 화면 맨 위에 마우스·헤드셋·키보드를 쓰는 AI 가상 모델 사진 */
.hx-shot{background:#050507}.hero.hx-shot:before{display:none}.hx-sl{position:absolute;overflow:hidden;touch-action:pan-y;top:0;bottom:0;right:max(0px,calc(50% - 800px));width:min(900px,68%)}.hx-sl{-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 34%);mask-image:linear-gradient(90deg,transparent 0,#000 34%)}.hx-tr{display:flex;height:100%;transition:transform .7s cubic-bezier(.4,0,.2,1)}.hx-tr picture{flex:0 0 100%;height:100%;display:block}.hx-tr img{width:100%;height:100%;object-fit:cover;object-position:60% 35%;display:block;user-select:none}.hx-dt{position:absolute;z-index:3;right:max(24px,calc(50% - 590px));bottom:22px;display:flex;align-items:center;gap:7px}.hx-dt i{width:8px;height:8px;border-radius:9px;background:rgba(255,255,255,.35);transition:.3s}.hx-dt i.on{width:24px;background:var(--ac)}.hx-dt button{width:38px;height:38px;border:1px solid rgba(255,255,255,.22);border-radius:50%;background:rgba(0,0,0,.5);color:#fff;font-size:22px;line-height:1;cursor:pointer;padding:0 0 3px}
.hero.hx-shot .hx-w{grid-template-columns:minmax(0,560px);min-height:540px;align-content:center;gap:0}.hx-shot .lead{color:#c3c7d1!important}.hx-ai{display:block;margin-top:22px;font-size:11.5px;color:#9aa0ad;text-shadow:0 1px 3px #000}.hx-under{padding-top:28px}
@media(min-width:1601px){.hx-sl{-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 34%,#000 84%,transparent);mask-image:linear-gradient(90deg,transparent 0,#000 34%,#000 84%,transparent)}}
@media(max-width:860px){.hero.hx-shot{padding:0 0 24px}.hx-sl{position:relative;display:block;right:auto;width:100%;aspect-ratio:960/764}.hx-tr img{object-position:50% 30%}.hx-sl{-webkit-mask-image:linear-gradient(180deg,#000 90%,transparent);mask-image:linear-gradient(180deg,#000 90%,transparent)}.hx-dt{right:auto;left:0;width:100%;justify-content:center;bottom:auto;top:calc(100vw*.7958 - 20px)}.hx-dt button{display:none}.hero.hx-shot .hx-w{min-height:0;margin-top:10px;grid-template-columns:minmax(0,1fr)}}
.hx-hero h1{font-size:clamp(28px,3.5vw,44px);line-height:1.22;letter-spacing:-.03em;margin:0 0 12px;word-break:keep-all}
.hx-hero .lead{font-size:16px;color:var(--mut);max-width:34em;margin:0 0 20px;word-break:keep-all}
.hx-go{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:16px}.hx-go a{font-size:14.5px;font-weight:700;border-bottom:1.5px solid var(--ac);padding-bottom:2px}
.hx-top{background:var(--s1);border:1px solid var(--ln);border-radius:var(--r);padding:18px 20px}
.hx-k{font-size:14px;font-weight:800;display:flex;justify-content:space-between;gap:10px}.hx-k em{font-style:normal;font-weight:500;color:var(--mut);font-size:12.5px}
.hx-main{display:grid;grid-template-columns:150px 1fr;gap:18px;align-items:center;padding:12px 0}
.hx-main img{width:150px;height:150px;object-fit:contain;background:#fff;border-radius:10px}.hx-main b{display:block;font-size:22px;line-height:1.25;margin-bottom:6px;word-break:keep-all}.hx-main span{display:block;font-size:14px;color:var(--mut);line-height:1.6}.hx-main strong{color:var(--tx);font-size:17px}
.hx-rows a{display:grid;grid-template-columns:18px 40px 1fr auto;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--ln);font-size:14.5px}.hx-rows img{width:40px;height:40px;object-fit:contain;background:#fff;border-radius:10px}.hx-rows i{font-style:normal;font-weight:800}.hx-rows b{font-weight:600}.hx-rows span{color:var(--mut);font-variant-numeric:tabular-nums}
.hx-bans{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;padding-top:26px}
.hx-ban{display:grid;grid-template-columns:1fr 116px;align-items:center;gap:8px;min-height:132px;padding:14px 12px 14px 20px;border-radius:var(--r);background:linear-gradient(135deg,rgba(255,77,90,.18),var(--s1) 60%);border:1px solid var(--ln2);color:#fff;overflow:hidden}
.hx-ban b{display:block;font-size:19px;line-height:1.3}.hx-ban span{display:block;font-size:13.5px;color:#c4c4c4;margin-top:5px;word-break:keep-all}.hx-ban img{width:108px;height:108px;object-fit:contain;background:#fff;border-radius:8px;padding:6px;justify-self:end}
.hx .sec{padding:44px 0 0}.hx .sec-h h2{font-size:23px;letter-spacing:-.02em}
.hx-tabs{display:flex;gap:22px;border-bottom:1px solid var(--ln2);margin-bottom:18px;overflow-x:auto;scrollbar-width:none}
.hx-tabs button{flex:none;border:0;background:none;padding:10px 0;font:inherit;font-size:16px;font-weight:700;color:var(--mut);cursor:pointer;border-bottom:3px solid transparent;margin-bottom:-1px;min-height:44px}.hx-tabs button[aria-selected=true]{color:var(--tx);border-bottom-color:var(--ac)}.hx-tabs button:focus-visible{outline:2px solid var(--ac);outline-offset:-2px}
.hx-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:22px 14px}
.hx-card{display:flex;flex-direction:column}.hx-card>a:first-child{position:relative;display:block;flex:1}.hx-card img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border:1px solid var(--ln);border-radius:8px;padding:12px}.hx-card i{color:#111;position:absolute;left:10px;top:8px;font-style:normal;font-weight:800;font-size:17px}
.hx-card b{display:block;font-size:15px;line-height:1.35;margin:10px 0 3px;word-break:keep-all}.hx-card span{font-size:13.5px;color:var(--mut)}.hx-card strong{color:var(--tx)}
.hx-card a.buy{margin-top:9px;justify-content:center;min-height:40px;border-radius:7px;font-size:13.5px;font-weight:700}.hx-card a.buy span{color:#fff}
.hx-note{font-size:13.5px;color:var(--mut);margin:18px 0 0}.hx-who{display:block;font-size:13px;color:var(--mut);line-height:1.5;margin-top:2px}.hx-who strong{color:var(--tx)}.hx-who a{color:var(--mut);text-decoration:underline;text-underline-offset:2px;display:inline}.krline{margin:12px 0;font-size:15px;color:var(--mut)}.krline b{color:var(--tx);margin-right:6px}.krline a{color:var(--tx);text-decoration:underline;text-underline-offset:3px}#krrank td:last-child a{text-decoration:underline;text-underline-offset:2px}
.hx-note a{color:var(--tx);font-weight:700;white-space:nowrap}
.hx-gs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 16px}.hx-g{display:block}.hx-gp{background:#fff;border-radius:8px;height:168px;display:grid;place-items:center;overflow:hidden}.hx-gp img{height:138px;width:80%;object-fit:contain;background:#fff;border-radius:10px}.hx-g span{display:block;font-size:13px;color:var(--mut);margin:11px 0 3px}.hx-g b{font-size:17px;line-height:1.42;word-break:keep-all}.hx-g:hover b{text-decoration:underline;text-underline-offset:4px}
.hx-games{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:0 24px}.hx-games a{display:flex;justify-content:space-between;align-items:center;padding:13px 0;border-bottom:1px solid var(--ln);font-size:15px}.hx-games span{color:var(--mut);font-size:13.5px;font-variant-numeric:tabular-nums}.hx-games a:hover b,.hx-tools a:hover b{text-decoration:underline;text-underline-offset:4px}
.hx-two{display:grid;grid-template-columns:1.5fr 1fr;gap:48px}.hx-tools a{display:block;padding:14px 0;border-bottom:1px solid var(--ln);font-size:15.5px}
@media(max-width:1000px){.hx-hero .hx-w{grid-template-columns:minmax(0,1fr);gap:26px}.hx-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.hx-bans{grid-template-columns:repeat(3,minmax(230px,1fr));overflow-x:auto;scrollbar-width:none}}
@media(max-width:640px){.hx-hero{padding:22px 0}.hx-hero .lead{display:block;font-size:15px}.hx-main{grid-template-columns:112px 1fr;gap:12px}.hx-main img{width:112px;height:112px}.hx-main b{font-size:19px}.hx-top{padding:14px 15px}.hx-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 10px}.hx-gs{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 10px}.hx-gp{height:120px}.hx-gp img{height:98px}.hx-g b{font-size:15px}.hx .sec{padding-top:34px}.hx .sec-h h2{font-size:20px}.hx-two{grid-template-columns:1fr;gap:34px}.hx-games{grid-template-columns:1fr 1fr;gap:0 16px}}
/* 글 안의 구매 버튼 글씨가 링크색(빨강)으로 덮여 빨간 바탕에 안 보이던 것 (2026-12-23) */
.post a.buy,.guide a.buy,.prose a.buy,.faq a.buy{color:#fff!important;border-bottom:0;text-decoration:none}.post a.buy span,.guide a.buy span,.prose a.buy span{color:#fff}
.post a.cpc,.guide a.cpc{border-bottom:1px solid var(--ln2)}
.gc .cpc{display:flex;flex-direction:column;align-items:stretch;gap:10px;padding:12px;max-width:none}.gc .cpc img{width:100%;height:150px;object-fit:contain}.gc .cpc .cpt{min-width:0}.gc .cpc b{white-space:nowrap}.gc .cpc .cpb{text-align:center;white-space:nowrap}
#pick3 .gear{grid-template-columns:repeat(3,minmax(0,1fr))}@media(max-width:760px){#pick3 .gear{grid-template-columns:1fr}}
.hx .feed>*:nth-child(n+8){display:none}
.hx .grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:0 24px}.hx .pc{border:0;border-bottom:1px solid var(--ln);border-radius:0;padding:12px 0;background:none}.hx .feed a{border:0;border-bottom:1px solid var(--ln);border-radius:0;padding:12px 0;background:none}.hx .feed{gap:0}
.hx-ppl .pcard{height:100%}.hx-ppl .pb{flex:1}.hx-ppl .cpp{margin-top:auto}.hx-ppl .fit{display:none}
@media(max-width:1000px){.hx .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}}
@media(max-width:640px){.hx .feed>*:nth-child(n+6){display:none}.hx-ban{grid-template-columns:1fr 84px;min-height:104px;padding:12px 10px 12px 16px}.hx-ban img{width:80px;height:80px}.hx-ban b{font-size:17px}.hx-ban span{font-size:13px}.hx-bans{grid-template-columns:repeat(3,264px);padding-top:20px}.hx-grid>*:nth-child(5){display:none}.hx-hero .search{margin-top:14px}}
'''
CSS = """
:root{color-scheme:dark;--bg:#0a0b0e;--bg2:#0f1115;--s1:#14161b;--s2:#1a1d23;--ln:#23262e;--ln2:#2e323b;--tx:#eceef2;--mut:#8d93a0;--mut2:#5f6572;--ac:#ff4d5a;--ac2:#ff7a84;--val:#ff4655;--cs:#f0a73a;--ow:#f99e1a;--r:14px}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:80px}
body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.6 "Pretendard Variable",Pretendard,system-ui,-apple-system,sans-serif;letter-spacing:-.01em;word-break:keep-all;overflow-wrap:break-word;overflow-x:clip;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1120px;margin:0 auto;padding:0 max(4vw,18px)}
.top{position:sticky;top:0;z-index:10;background:rgba(10,11,14,.82);backdrop-filter:saturate(1.4) blur(14px);-webkit-backdrop-filter:saturate(1.4) blur(14px);border-bottom:1px solid var(--ln)}
.top .wrap{display:flex;align-items:center;gap:18px;height:60px}
.logo{display:flex;flex:none;white-space:nowrap;align-items:center;gap:9px;font-weight:800;font-size:17px;letter-spacing:-.02em}
.logo i{width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,var(--ac),#b8202d);display:grid;place-items:center}
.logo i svg{width:15px;height:15px;stroke:#fff;fill:none;stroke-width:2}
.logo b{color:var(--mut);font-weight:600}
nav.m{display:flex;gap:4px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
nav.m a{flex:none;padding:8px 12px;border-radius:9px;font-size:14px;color:var(--mut);white-space:nowrap;transition:.15s}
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
.g-val{--gc:var(--val)}.g-cs{--gc:var(--cs)}.g-ow{--gc:var(--ow)}.g-pubg{--gc:#f2c230}.g-apex{--gc:#da292a}.g-r6{--gc:#4f8bff}.g-sc2{--gc:#3fb6ff}.g-sc{--gc:#7c9cff}.g-wc3{--gc:#e0a83a}.g-aoe{--gc:#c98a4b}.g-sg{--gc:#9b6bff}.g-dota{--gc:#c23c2a}.g-rl{--gc:#2d8cf0}.g-fn{--gc:#8a5cff}.g-cod{--gc:#9aa33a}.g-mr{--gc:#e2363c}.g-dl{--gc:#b88a4a}.g-wow{--gc:#f0b232}.g-osu{--gc:#ff66aa}.g-fgc{--gc:#ff7a3d}.g-smash{--gc:#e8443a}.g-tm{--gc:#3fbf6f}.g-hs{--gc:#d1a24a}.g-halo{--gc:#4aa3d8}.g-lol{--gc:#c9a64a}.g-qk{--gc:#c9772a}.g-tf{--gc:#e84a5f}.g-nk{--gc:#9b5de5}.g-cf{--gc:#d64545}.g-tf2{--gc:#cf6a32}.g-pal{--gc:#e0b04a}.g-smite{--gc:#5a8dee}.g-pubgm{--gc:#f2a900}.g-mlbb{--gc:#4f7cff}.g-ff{--gc:#ff8a00}.g-wr{--gc:#2fb5c9}.g-fc{--gc:#22c55e}.g-sim{--gc:#64748b}.g-spg{--gc:#38bdf8}.g-hots{--gc:#7c3aed}.g-art{--gc:#a3a3a3}.g-aov{--gc:#facc15}.g-bs{--gc:#fde047}.g-cr{--gc:#60a5fa}.g-chess{--gc:#e5e7eb}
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
.ri a.buy,.ri a.buy.sm{grid-column:2/4;justify-self:start;white-space:normal;max-width:100%;min-width:0;border:0;background:none;padding:0;min-height:0;margin-top:2px;color:var(--mut);font-weight:500}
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
.cpp{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 8px;margin-top:8px}.cpp b{font-size:16px}.cpp .rk{font-size:12px;font-weight:700;color:#0073e9}.cpp small{flex-basis:100%;font-size:11.5px;color:var(--mut)}.cpp+.buy{margin-top:6px}
.cpc{display:flex;gap:14px;align-items:center;margin:14px 0 4px;padding:12px;border:1px solid var(--ln2);border-radius:14px;background:var(--s1);color:var(--tx);max-width:520px}.cpc:hover{border-color:var(--tx)}.cpc img{width:96px;height:96px;object-fit:contain;background:#fff;border-radius:10px;flex:none}.cpt{display:flex;flex-direction:column;gap:3px;min-width:0}.cpn{font-size:13px;color:var(--mut);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.cpt b{font-size:20px}.cpd{font-size:12px;color:var(--mut)}.cpb{margin-top:4px;align-self:flex-start;padding:7px 12px;border-radius:9px;background:var(--tx);color:var(--bg);font-size:13.5px;font-weight:700}
a.buy span{color:var(--ac2)}
a.buy:hover{border-color:var(--ac);background:rgba(255,77,90,.1)}
a.buy.sm{min-height:26px;padding:3px 9px;margin-top:6px;font-size:12px}
.qk{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:14px 0 4px}@media(min-width:760px){.qk{grid-template-columns:repeat(4,minmax(0,1fr))}}.qc{border:1px solid var(--ln2);background:var(--s2);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:3px;min-width:0}.qc .ql{font-size:12px;color:var(--mut)}.qc b{font-size:14px;line-height:1.35;overflow:hidden;text-overflow:ellipsis}.qc b a{color:var(--tx)}.qc .qv{font-size:13px;color:var(--tx)}.qc a.buy{margin-top:4px}.qsrc{font-size:12px;color:var(--mut);margin:6px 0 0}.qbuy{margin:18px 0 22px;padding:14px;border:1px solid var(--ln2);border-radius:14px;background:var(--s2)}.qbuy-h{font-weight:700;margin:0 0 10px}.qbuy .pgrid{margin:0}.qc .ql svg{width:14px;height:14px;vertical-align:-2px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round}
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
.ak{font-size:.42em;color:var(--mut);font-weight:600;letter-spacing:0;margin-left:6px;vertical-align:middle}
.ri .t a:hover,.gc .m a:hover,h2 a:hover{color:var(--ac2)}.gc .m a{border-bottom:1px dashed var(--ln2)}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 6px}.chips a{font-size:14px;padding:7px 13px;border-radius:99px;background:var(--s1);border:1px solid var(--ln2);color:var(--mut)}.chips a:hover,.chips a.on{color:var(--tx);border-color:var(--ac)}
.tbl{width:100%;border-collapse:collapse;font-size:14.5px;background:var(--s1);border:1px solid var(--ln);border-radius:var(--r);overflow:hidden}
.tbl th,.tbl td{text-align:left;padding:11px 14px;border-top:1px solid var(--ln)}.tbl th{color:var(--mut);font-weight:600;font-size:13px;background:var(--s2);border-top:0}
.tbl td.n{color:var(--mut2);width:44px;font-variant-numeric:tabular-nums}.tbl td.c{white-space:nowrap;font-variant-numeric:tabular-nums;color:var(--mut)}.tbl td a.buy{margin-top:0}
.tw{overflow-x:auto;border-radius:var(--r)}
.faq details{background:var(--s1);border:1px solid var(--ln);border-radius:12px;padding:14px 18px;margin-bottom:10px}.faq summary{cursor:pointer;font-weight:650}.faq p{margin:10px 0 0;color:#c9ccd3}
.big{font-size:clamp(40px,6vw,64px);font-weight:800;letter-spacing:-.04em;line-height:1;color:var(--tx)}
.share{margin:10px 0 2px;font-size:12.5px;color:var(--mut)}.share i{display:block;height:5px;border-radius:9px;background:linear-gradient(90deg,var(--ac),#ff9aa2);margin-bottom:6px;max-width:100%}.share b{color:var(--tx)}.share em{font-style:normal;color:#ffb648;font-weight:700}
.cta2{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cta3{grid-template-columns:repeat(3,1fr)}.cta2 a{display:block;padding:18px 20px;border-radius:var(--r);background:linear-gradient(135deg,rgba(255,77,90,.16),rgba(255,77,90,.04));border:1px solid rgba(255,77,90,.35)}.cta2 a:hover{border-color:var(--ac)}.cta2 b{display:block;font-size:17px;margin-bottom:4px}.cta2 span{font-size:13.5px;color:var(--mut)}
.pn{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}.pn a{padding:11px 16px;border-radius:12px;background:var(--s1);border:1px solid var(--ln2);font-weight:650;font-size:14.5px}.pn a:hover{border-color:var(--ac)}
.stars{display:flex;gap:12px;overflow-x:auto;padding:4px 2px 10px;scrollbar-width:thin}.stars a{flex:none;width:96px;text-align:center}.stars .av{width:64px;height:64px;font-size:26px;margin:0 auto 8px;display:grid;place-items:center;border-radius:50%}.stars b{display:block;font-size:14px}.stars span{display:block;font-size:12px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tops{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}.top1{padding:16px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln);display:flex;flex-direction:column;gap:6px}.top1 .k{font-size:12.5px;color:var(--mut);display:flex;align-items:center;gap:6px}.top1 .k svg{width:16px;height:16px}.top1 .n{font-weight:750;font-size:15.5px;line-height:1.35}.top1 .p{font-size:28px;font-weight:800;letter-spacing:-.03em}.top1 .p small{font-size:12.5px;color:var(--mut);font-weight:600;margin-left:4px}.top1 ol{margin:4px 0 0;padding-left:18px;font-size:13px;color:var(--mut)}.top1 ol a:hover{color:var(--tx)}.top1 .buy{margin-top:auto}
.feed{display:grid;gap:8px}.feed a{display:flex;gap:12px;align-items:center;padding:12px 14px;border-radius:12px;background:var(--s1);border:1px solid var(--ln)}.feed a:hover{border-color:var(--ln2)}.feed .av{flex:none}.feed b{font-size:14.5px}.feed span{display:block;font-size:13px;color:var(--mut)}.feed time{margin-left:auto;font-size:12px;color:var(--mut2);white-space:nowrap}
.today{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center;padding:20px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln)}.today .av{width:72px;height:72px;font-size:30px;display:grid;place-items:center;border-radius:18px}.today h3{margin:0 0 4px;font-size:20px}.today ul{margin:8px 0 0;padding:0;list-style:none;font-size:14px;color:#c9ccd3;display:grid;gap:3px}
.tool{padding:20px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln)}.tool label{display:block;font-size:13px;color:var(--mut);margin:12px 0 6px}.tool input{width:100%;padding:12px 14px;border-radius:10px;border:1px solid var(--ln2);background:var(--bg);color:var(--tx);font:inherit;font-size:15px}
.dl{position:relative}.dl .opts{position:absolute;left:0;right:0;top:100%;z-index:5;background:var(--s2);border:1px solid var(--ln2);border-radius:10px;max-height:260px;overflow:auto}.dl .opts div{padding:10px 14px;cursor:pointer;font-size:14px}.dl .opts div:hover{background:var(--s1)}.dl .opts small{color:var(--mut);margin-left:6px}
.vs{display:grid;grid-template-columns:1fr 1fr;gap:12px}.vsrow{display:grid;grid-template-columns:110px 1fr 1fr;gap:10px;padding:12px 14px;border-top:1px solid var(--ln);font-size:14px;align-items:center}.vsrow:first-child{border-top:0}.vsrow .k{color:var(--mut);font-size:13px}.vsrow .same{color:#7de0a8;font-weight:700}
.gimg{width:100%;aspect-ratio:16/9;max-height:170px;object-fit:cover;border-radius:12px;margin-bottom:12px;background:#111318}.gimg.real,.timg.real,.rimg.real,.himg.real{object-fit:contain;background:#fff}
.timg{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;margin-bottom:6px;background:#111318}
.rt{display:flex;gap:12px;align-items:center}.rimg{width:56px;height:42px;flex:none;border-radius:8px;object-fit:cover;background:#111318}
.phero{display:grid;grid-template-columns:1fr 340px;gap:28px;align-items:center}.himg{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:18px;border:1px solid var(--ln);background:#111318}
@media(max-width:600px){.rimg{width:40px;height:30px}.rt{gap:8px}.tbl .sub{display:none}.tbl th:nth-child(4),.tbl td:last-child{padding-left:0}}
@media(max-width:860px){.phero{grid-template-columns:1fr}.himg{max-width:420px;max-height:180px;object-fit:contain}.phero:has(.cpc) .himg{display:none}.hero .phero .lead{display:block;margin-bottom:14px}}   /* 2026-12-28 두 AI 권고: 모바일 첫 화면은 제목·요약이 먼저(이미지가 맨 위 266px을 차지해 제목이 618px에서 시작했음). 같은 상품 사진이 바로 아래 쿠팡 카드에 있으면 큰 사진은 모바일에서 빼고, 없으면 제목·요약 뒤에 180px 이하로 */
a.buy{background:linear-gradient(135deg,#ff4d5a,#e0242f);border:0;color:#fff;font-weight:800;box-shadow:0 4px 14px rgba(255,77,90,.45);animation:buyPulse 1.6s ease-in-out infinite;transform-origin:left center}
a.buy span{color:#fff}a.buy:hover{background:linear-gradient(135deg,#ff6b76,#ff2a37);color:#fff;animation-play-state:paused;transform:scale(1.08)}
.ri a.buy,.ri a.buy.sm{background:none;box-shadow:none;color:var(--ac2);animation:buyPulse 1.6s ease-in-out infinite}
@keyframes buyPulse{0%,100%{transform:scale(1)}50%{transform:scale(1.09);box-shadow:0 6px 22px rgba(255,77,90,.7)}}
@media(prefers-reduced-motion:reduce){a.buy{animation:none}}
.chairbox{display:grid;grid-template-columns:260px 1fr;gap:20px;align-items:center;padding:18px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln)}.chairbox h3{margin:6px 0}.chairbox .gimg{margin:0}.tagx{font-size:12px;padding:3px 9px;border-radius:99px;background:var(--s2);border:1px solid var(--ln2);color:var(--mut)}@media(max-width:700px){.chairbox{grid-template-columns:1fr}}
.bdg{display:inline-block;margin-left:6px;padding:2px 7px;border-radius:6px;font-size:11px;font-weight:800;letter-spacing:.02em;vertical-align:1px;white-space:nowrap}.bdg.hot{background:linear-gradient(135deg,#ff4d5a,#ff8a3d);color:#fff;animation:hotGlow 1.8s ease-in-out infinite}.bdg.pop{background:rgba(255,182,72,.16);color:#ffb648;border:1px solid rgba(255,182,72,.4)}
@keyframes hotGlow{0%,100%{box-shadow:0 0 0 rgba(255,77,90,0)}50%{box-shadow:0 0 12px rgba(255,77,90,.7)}}
.hotl{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.hotl a{display:flex;align-items:center;gap:8px;padding:12px 14px;border-radius:12px;background:var(--s1);border:1px solid var(--ln)}.hotl a:hover{border-color:var(--ac)}.hotl .hr{width:22px;font-weight:800;color:var(--ac2)}.hotl .mut{margin-left:auto;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:45%}
@media(max-width:700px){.hotl{grid-template-columns:1fr}.tbl a.buy{font-size:0;padding:6px 9px;min-height:30px}.tbl a.buy::before{content:'🛒 쿠팡';font-size:12px}.tbl a.buy span{display:none}}
.post{max-width:780px;margin:0 auto;font-size:17px;line-height:1.85;color:#d9dce2}.post h2{font-size:23px;margin:36px 0 12px;color:var(--tx)}.post p{margin:0 0 16px}.post a{color:var(--ac2);border-bottom:1px solid rgba(255,77,90,.35)}.post b{color:var(--tx)}
.glist{display:grid;gap:8px}.glist a{padding:12px 14px;border-radius:10px;background:var(--s1);border:1px solid var(--ln);font-size:15px;border-bottom:1px solid var(--ln)}
.gposts{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.gpost{display:flex;flex-direction:column;gap:8px;padding:20px;border-radius:var(--r);background:var(--s1);border:1px solid var(--ln)}.gpost:hover{border-color:var(--ac)}.gpost b{font-size:18px;line-height:1.4}.gpost .tagx{align-self:flex-start}
@media(max-width:700px){.gposts{grid-template-columns:1fr}.post{font-size:16px}}
.psum{font-size:16px;line-height:1.8;color:#d2d5db;max-width:860px;margin:0}
.mut{font-size:13px;color:var(--mut)}.reveal{display:inline-flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:4px 0 18px;padding:12px 18px;border-radius:14px;background:rgba(255,77,90,.12);border:1px solid rgba(255,77,90,.45);font-size:17px}.reveal b{color:#fff}.reveal span{font-size:13.5px;color:#ff9aa2}.reveal:hover{border-color:var(--ac)}[hidden]{display:none!important}.feed .av{display:grid;place-items:center}.top1 .k svg,.today svg,.tool label svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;vertical-align:-3px;margin-right:4px}
@media(max-width:860px){.tops{grid-template-columns:1fr 1fr}.cta2,.cta3{grid-template-columns:1fr}.vsrow{grid-template-columns:76px 1fr 1fr;font-size:13px}}
@media(max-width:860px){.rank,.games{grid-template-columns:minmax(0,1fr)}.calc{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.tbl th,.tbl td{padding:9px 8px}.tbl{font-size:13.5px}.top .wrap{height:auto;flex-wrap:wrap;padding-top:10px;padding-bottom:6px;gap:6px}nav.m{margin-left:-12px;width:calc(100% + 12px)}.hero{padding:40px 0 34px}.ph .av{width:56px;height:56px;font-size:22px}.out{grid-template-columns:minmax(0,1fr)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""+PROS_CSS+THEME_CSS

LOGO_SVG = '<svg viewBox="0 0 24 24"><rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 3v6"/></svg>'

_BTN_RE = re.compile(r'(<div class="cpp">(?:(?!</div>).)*</div>)?<a class="(?:buy[^"]*|cpc)" href="([^"]+)"[^>]*rel="sponsored[^>]*>.*?</a>', re.S)
DEDUP_STAT = collections.Counter()

def dedupe_buy(body):
    """애드센스 기준: 한 페이지에 같은 쿠팡 상품 버튼은 한 번만. 두 번째부터는 지운다."""
    seen = set()
    def f(m):
        u = m.group(2)
        if u in seen:
            DEDUP_STAT['removed'] += 1
            return ''
        seen.add(u); DEDUP_STAT['kept'] += 1
        return m.group(0)
    return _BTN_RE.sub(f, body)

KR_GAME_ORDER = ['valorant', 'overwatch', 'pubg', 'apexlegends', 'rainbowsix', 'counterstrike']   # 회장님 지시(2026-12-27): 국내에서 많이 하고 한국 선수가 많은 게임부터
def kr_games(): return sorted(GAMES, key=lambda g: KR_GAME_ORDER.index(g) if g in KR_GAME_ORDER else 99)

def shell(title, desc, path, body, extra_head='', ld=None, keywords='', noindex=False, more=True):
    body = dedupe_buy(body)
    canon = ORIGIN + path
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''
    on = lambda p: ' class="on"' if path.startswith(p) else ''
    disc = f'<div class="disc"><div class="wrap">{DISCLOSURE}</div></div>' if ('class="buy' in body or 'class="cpc"' in body) else ''
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><link rel="preconnect" href="https://ads-partners.coupang.com"><link rel="preconnect" href="https://thumbnail.coupangcdn.com"><meta name="theme-color" content="#0a0b0e">{'<meta name="robots" content="noindex,follow">' if noindex else ''}<meta name="google-adsense-account" content="{ADSENSE_PUB}"><meta name="description" content="{esc(desc)}">{f'<meta name="keywords" content="{esc(keywords)}">' if keywords else ''}<link rel="canonical" href="{esc(canon)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canon)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}"><meta property="og:image" content="{ORIGIN}{ROOT}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary_large_image">{f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">' if NAVER_VERIFY else ''}
<script async src="https://www.googletagmanager.com/gtag/js?id=G-59Q7DFRHMS"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-59Q7DFRHMS');document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[rel~=sponsored]');if(!a)return;var d='';try{{d=new URL(a.href).hostname}}catch(_){{}}gtag('event','affiliate_click',{{link_domain:d,item:(a.getAttribute('data-n')||a.closest('[data-n]')&&a.closest('[data-n]').getAttribute('data-n')||a.textContent||'').trim().slice(0,90),page_type:location.pathname.split('/')[1]||'home'}})}},true);</script>
<link rel="icon" href="{ROOT}favicon.svg"><link rel="alternate" type="application/rss+xml" title="{SITE}" href="{ROOT}rss.xml"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{ROOT}style.css?v=19">{extra_head}{ldj}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="{ROOT}"><i>{LOGO_SVG}</i>프로장비<b>노트</b></a><a class="tsearch" href="{ROOT}#q">🔍 선수·물건 검색</a></div><div class="wrap"><nav class="ft"><a href="{ROOT}"{' class="on"' if path == ROOT else ''}>추천</a><a href="{ROOT}kr/"{on(ROOT+"kr/")}>한국 프로</a><a href="{ROOT}pro/streamer/"{on(ROOT+"pro/streamer/")}>국내 스트리머</a><a href="{ROOT}best/mouse/"{on(ROOT+"best/")}>게임 장비 랭킹</a><a href="{ROOT}pro/creator/"{on(ROOT+"pro/creator/")}>유튜버 장비</a><a href="{ROOT}pro/desk/"{on(ROOT+"pro/desk/")}>데스크 셋업</a><a href="{ROOT}chair/"{on(ROOT+"chair/")}>의자·책상</a><a href="{ROOT}pro/tech/"{on(ROOT+"pro/tech/")}>AI·VR 기기</a></nav></div></header>
<div class="subnav"><div class="wrap"><nav class="m"><a href="{ROOT}lol/"{on(ROOT+'lol/')}>롤</a>{''.join(f'<a href="{ROOT}{GAME_SHORT[g]}/"{on(ROOT+GAME_SHORT[g]+"/")}>{NAV_NAME.get(g, GAMES[g])}</a>' for g in kr_games())}<a href="{ROOT}guide/mmorpg-gear-guide/"{on(ROOT+'guide/mmorpg')}>MMORPG</a><a href="{ROOT}guide/"{on(ROOT+'guide/')}>가이드</a><a href="{ROOT}chair/"{on(ROOT+'chair/')}>의자·책상</a><a href="{ROOT}match/"{on(ROOT+'match/')}>내 장비 찾기</a><a href="{ROOT}compare/"{on(ROOT+'compare/')}>장비 비교</a><a href="{ROOT}best/mouse/"{on(ROOT+'best/')}>장비 순위</a><a href="{ROOT}now/"{on(ROOT+'now/')}>최근 2년 순위</a><a href="{ROOT}trend/"{on(ROOT+'trend/')}>트렌드</a><a href="{ROOT}kr/"{on(ROOT+'kr/')}>한국 선수</a><a href="{ROOT}setup/"{on(ROOT+'setup/')}>해상도</a><a href="{ROOT}edpi/"{on(ROOT+'edpi/')}>프로 감도</a><a href="{ROOT}sens/"{on(ROOT+'sens/')}>감도 변환기</a></nav></div></div>
{disc}
{body}
{'' if noindex else intro_html(path, INTRO_N)}
{'' if (path == ROOT or not more) else f'<div class="wrap"><section class="sec"><div class="sec-h"><div><h2>더 둘러보기</h2></div></div><div class="cta2 cta3"><a href="{ROOT}quiz/"><b>🧩 오늘의 퀴즈</b><span>장비만 보고 프로 맞히기</span></a><a href="{ROOT}mouse-size/"><b>📏 내 손에 맞는 마우스</b><span>손 길이로 크기 추천</span></a><a href="{ROOT}compare/"><b>🆚 인기 장비 1:1 비교</b><span>공식 스펙·프로 사용 수</span></a></div></section></div>'}
<footer><div class="wrap">프로장비노트 · 프로게이머 장비를 한국어로 정리하는 비공식 팬 사이트입니다. 선수 장비 정보는 <a href="https://liquipedia.net/">Liquipedia</a> 자료(<a href="https://creativecommons.org/licenses/by-sa/3.0/deed.ko" rel="license nofollow">CC BY-SA 3.0</a>)를 프로장비노트가 한국어로 옮기고 요약·집계한 것이며, 선수마다 원래 문서 링크와 확인 날짜를 표시합니다.
<script src="{ROOT}stat.js?v=10" defer></script><div class="fl"><a href="{ROOT}about/">사이트 소개</a><a href="{ROOT}editorial/">편집 원칙</a><a href="{ROOT}guide/">가이드</a><a href="{ROOT}glossary/">용어 사전</a><a href="{ROOT}privacy/">개인정보처리방침</a><a href="{ROOT}terms/">이용약관</a><a href="{ROOT}contact/">문의</a></div></div></footer>
</body></html>"""

def bars(c, total, slot=None, n=5):
    out = []
    top = c.most_common(n)
    mx = top[0][1] if top else 1
    for i, (name, v) in enumerate(top, 1):
        out.append(f'<div class="ri"><span class="n">{i}</span><span class="t" title="{esc(name)}">{glink(name)}{badge(name)}</span><span class="c">{v}명</span><span class="tr"><i style="width:{round(v / mx * 100)}%"></i></span>{buy(name, True)}</div>')
    return ''.join(out)

def avatar(p):
    ch = (p['id'] or '?')[0].upper()
    return f"<span class='av {GAME_CLS[p['game']]}'>{esc(ch)}</span>"

def pcard(p, line=None):
    line = line if line is not None else p['gear'].get('mouse', {}).get('full', '')
    sub = ' · '.join(x for x in [GAMES[p['game']] if line == '' else '', p['team']] if x)
    return f"<a class='pc' href='{url(p)}'>{avatar(p)}<div><b>{esc(disp(p))}</b><span>{esc(line or sub or GAMES[p['game']])}</span></div></a>"

# 2026-12-16 구글 노출 상위 선수 페이지: 제목·설명·첫 문단에 실제 감도와 마우스를 바로 적어 본다(효과를 보고 전체로 넓힐지 정함, 기준값은 docs/PLAN_2027.md)
TITLE_V2 = {('overwatch', x) for x in ('lip', 'skewed', 'jjonak', 'seonjun', 'mag', 'bernar', 'jaewoo', 'tr33', 'chiyo', 'alphayi')} | {('valorant', x) for x in ('t3xture', 'flashback', 'tenz', 'kanade', 'rb', 'marteen', 'jinggg')} | {('pubg', 'heaven'), ('apexlegends', 'obly'), ('apexlegends', 'imperialhal'), ('apexlegends', 'yukaf'), ('counterstrike', 'w0nderful'), ('counterstrike', 'zks')} | {('overwatch', x) for x in ('profit', 'carpe', 'fielder')}
GAME_SEARCH = {'overwatch': '오버워치', 'pubg': '배그', 'apexlegends': '에이펙스'}   # 사람들이 검색하는 짧은 게임 이름
ALT_SPELL = {('valorant', 't3xture'): '텍스쳐'}   # 많이 검색하는 다른 한글 표기

def head_v2(p, lead, alt, sg=None):
    """(제목, 설명, 첫 문단) — 기록에 있는 값만 쓴다. sg = 본인이 밝힌 최신 장비(self_gear)"""
    st, g = p.get('set') or {}, GAME_SEARCH.get(p['game'], GAMES[p['game']])
    sp, kn = ALT_SPELL.get((p['game'], p['slug'])), ko_name(p)
    who = f"{lead}({'·'.join(x for x in (p['id'], kn if kn != lead else '', sp) if x)})" if lead and p['kr'] else p['id'] + (f"({lead})" if lead else '')
    m, kb = (prod_ko(p['gear'].get(k, {}).get('full', '')) for k in ('mouse', 'keyboard'))
    d = (st.get('date') or p['date'] or '') if st else p['date']
    gear = ', '.join(f"{l} {prod_ko(p['gear'][k]['full'])}" for k, l in SLOTS if k in p['gear'])
    nw = None if sg else (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now')   # 2026-12-25: 제목·첫 문단도 원문 확인한 최근 장비(now)를 쓴다(제목이 몇 년 전 값으로 남아 페이지 본문과 어긋나던 것)
    if sg or nw:
        sg = sg or nw
        _it = {x[0]: x[1] for x in sg['items']}
        m, kb = prod_ko(_it.get('mouse', '')) or m, prod_ko(_it.get('keyboard', '')) or kb
        gear = ', '.join(f"{l} {prod_ko(_it[k])}" for k, l in SLOTS if _it.get(k))
        _ss = sg.get('set') or {}
        if _ss.get('dpi') and _ss.get('sens'):
            st = {'dpi': _ss['dpi'], 'sens': float(_ss['sens']), 'edpi': float(_ss['dpi']) * float(_ss['sens']), 'date': sg['date']}
        d = sg['date']
    y = d[:4] if d[:4].isdigit() else ''
    old = f" {y}년" if y and int(y) < int(TODAY[:4]) else ''
    if st.get('dpi') and st.get('sens'):
        t = f"{g} {who}{old} 감도·세팅 — DPI {st['dpi']} · {st['sens']:g}" + (f", {m}" if m else '')
        first = f"{who}의 {g} 감도는 DPI {st['dpi']}, 게임 감도 {st['sens']:g}" + (f"(DPI 800이면 {pubg_800(st['dpi'], st['sens'])}, 한 바퀴 약 {pubg_cm(st['dpi'], st['sens']):.0f}cm)입니다." if p['game'] == 'pubg' else f"(eDPI {st['edpi']:g})입니다.") + ((f" {sg['date']} 갱신 {(PLAYER_FACTS[p['game'] + ':' + p['slug']]['src'][sg['src'] - 1]['outlet'])}에 날짜와 함께 적힌 값입니다.") if nw else (f" {sg['date']} 본인이 {sg['src']['type']}에 직접 적은 값입니다.") if sg else (f" {st['date']}에 기록된 값입니다." if st.get('date') else (f" 감도 확인 날짜는 없고, 장비는 {p['date']} 기록입니다." if p['date'] else '')))
    else:
        t = f"{g} {who}{old} 세팅 — " + ', '.join(x for x in (m, kb) if x)
        first = f"{who}의 {g} 장비를 {d + ' 기록' if d else '날짜가 없는 기록'}으로 정리했습니다. 감도는 아직 확인된 기록이 없습니다."
    desc = (f"{first} 장비: {gear}." if st.get('dpi') else f"{who}의 {g} 장비({d or '날짜 미상'} 기록): {gear}.") + " 같은 게임 프로와 비교한 사용 순위와 출처를 함께 봅니다."
    return t, desc, first

YAW = {'overwatch': 0.0066, 'valorant': 0.07, 'counterstrike': 0.022, 'apexlegends': 0.022}
def popular_extra(p, st_):
    # 인기 선수(서치콘솔 노출 있는 페이지) 보강(2026-12-22): 한 바퀴 거리 계산, 같은 게임 한국 프로와 비교, 마우스 대체품(공식 스펙 비교).
    if url(p) not in GSC_KEEP or p['game'] not in YAW or not st_.get('edpi'): return ''
    g, yw, e = GAMES[p['game']], YAW[p['game']], st_['edpi']
    cm = lambda x: 360 / (yw * x) * 2.54
    # 2026-12-27 14시: '감도를 회전값으로 계산하면 … 약 Ncm' 문단과 거리별 일반론 세 문장(보통 크기 패드라면… 등)은 ow 페이지마다 같은 꼴로 붙어 있었다(ow 공통 글자 2위)
    # → 계산값은 감도 표의 한 줄로 옮기고 일반론은 뺀다(선수별 해설은 손글에만).
    out = []
    kr = sorted([q for q in PAGES_LIST if q['game'] == p['game'] and q['kr'] and (q.get('set') or {}).get('edpi')], key=lambda q: q['set']['edpi'])
    if len(kr) >= 5:
        ks = [q['set']['edpi'] for q in kr]; md = ks[len(ks) // 2]
        lo = sum(1 for x in ks if x < e)
        near = sorted([q for q in kr if q is not p], key=lambda q: abs(q['set']['edpi'] - e))[:6]
        yrs = sorted(y for y in ((q['set'].get('date') or q.get('date') or '')[:4] for q in kr) if y.isdigit())
        per = f"(기록 연도 {yrs[0]}~{yrs[-1]}년, 우리 사이트 자체 집계)" if yrs else '(우리 사이트 자체 집계)'
        # 2026-12-26 21시: '한국 ○○ 프로 N명의 eDPI 중앙값은 …' 문장은 선수와 관계없이 82쪽(ow)·34쪽(cs)에 글자 하나 다르지 않게 똑같이 붙어 있었다 → 그 선수 값과의 비교만 남기고 전체 분포는 리포트·감도 표 링크로
        rep = f"{ROOT}report/overwatch-korean-pro-sensitivity/" if p['game'] == 'overwatch' and any(d['slug'] == 'overwatch-korean-pro-sensitivity' for d in REPORTS) else f"{ROOT}{GAME_SHORT[p['game']]}/sens/"
        side = f"가운데 값({md:g})보다 {'낮은' if e < md else '높은'} 쪽이고" if e != md else f"가운데 값({md:g})과 같고"
        out.append(f"<p>{esc(p['id'])}의 eDPI({e:g})는 감도 기록이 있는 한국 선수 {len(kr)}명{per}의 {side}, {esc(p['id'])}보다 낮은 감도를 쓰는 한국 선수는 {lo}명입니다(<a href='{rep}'>전체 분포 보기</a>). 감도가 가까운 한국 선수 {len(near)}명(<a href='{ROOT}editorial/#method'>한 바퀴 계산 방법</a>):</p>")
        out.append("<div class='tw'><table class='tbl'><thead><tr><th>선수</th><th>DPI · 감도</th><th>eDPI</th><th>한 바퀴(계산값)</th><th>마우스</th></tr></thead><tbody>"
                   + ''.join(f"<tr><td><a href='{url(q)}'>{esc(q['id'])}</a></td><td>{esc(str(q['set'].get('dpi', '-')))} · {esc(str(q['set'].get('sens', '-')))}</td><td>{q['set']['edpi']:g}</td><td>{cm(q['set']['edpi']):.1f}cm</td><td>{esc(q['gear'].get('mouse', {}).get('full', '-'))}</td></tr>" for q in near) + "</tbody></table></div>")
    _cur_m = p['gear'].get('mouse', {}).get('full', '')
    _sg2 = self_gear(p)   # 2026-12-28: 본인 발표·최근 출처에 마우스가 있으면 대체 마우스 표도 그 마우스 기준(스펙이 없으면 표를 그리지 않음 — 옛 마우스 기준으로 그리지 않는다)
    _nwm = {x[0]: x[1] for x in ((_sg2 or {}).get('items') or ((PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now') or {}).get('items') or [])}.get('mouse')
    if _nwm: _cur_m = _nwm
    ms = MSPEC.get(skey(_cur_m))
    if ms and ms.get('l'):
        fam = '인체공학' if '인체공학' in ms['shape'] else '대칭'
        used = collections.Counter(skey(q['gear']['mouse']['full']) for q in PAGES_LIST if q['game'] == p['game'] and 'mouse' in q['gear'])
        cand = {}
        for k, x in MSPEC.items():
            if x is ms or x['name'] in cand or not x.get('l') or ('인체공학' in x['shape']) != (fam == '인체공학'): continue
            n = sum(used.get(skey(a), 0) for a in [x['name']] + x.get('alias', []))
            if n: cand[x['name']] = (n, x)
        alts = sorted(cand.values(), key=lambda t: -t[0])[:3]
        if alts:
            out.append(f"<h3 style='margin:18px 0 6px'>{esc(ms['name'])}{jn(ms['name'], '와', '모델')} 비슷한 모양의 대체 마우스</h3><p>{esc(ms['name'])}는 제조사 기준 {ms['g']:g}g · 길이 {ms['l']:g}mm · {esc(ms['conn'])} · {esc(ms['shape'])} 마우스입니다. 같은 {fam}형 가운데 {esc(g)} 프로가 많이 쓰는 모델을 공식 스펙으로 나란히 놓았습니다. 손에 맞는지는 <a href='{ROOT}mouse-size/'>크기 비교</a>로 먼저 확인하세요(<a href='{ROOT}editorial/#method'>표를 읽는 법</a>).</p>"
                       + "<div class='tw'><table class='tbl'><thead><tr><th>마우스</th><th>쓰는 프로</th><th>무게</th><th>길이</th><th>연결</th></tr></thead><tbody>"
                       + ''.join(f"<tr><td>{glink(x['name'])}</td><td>{n}명</td><td>{x['g']:g}g ({x['g'] - ms['g']:+.0f}g)</td><td>{x['l']:g}mm ({x['l'] - ms['l']:+.0f}mm)</td><td>{esc(x['conn'])}</td></tr>" for n, x in alts) + "</tbody></table></div>")
    if not out: return ''
    return f"<div class='sec-h' style='margin-top:22px'><div><h3 style='margin:0'>{esc(p['id'])} 감도·마우스, 숫자로 비교하면</h3></div></div>" + ''.join(out)

def change_log_html(p):
    # 우리가 매일 기록을 비교해 직접 찾은 장비 교체(2026-12-06부터). 표기만 바뀐 것은 뺀다. 이유는 본인 발언이 없으면 적지 않는다.
    L = [c for c in CHANGES if c['g'] == p['game'] and c['t'] == p['title'] and skey(norm(c['from'])) != skey(norm(c['to']))]
    if not L: return ''
    key = lambda n: MSPEC.get(skey(n))
    rows = []
    for c in L:
        cnt = GSTAT.get((p['game'], c['s']), ({}, 0))[0]
        note = [f"{GAMES[p['game']]} 프로 가운데 이전 제품 {cnt.get(norm(c['from']), 0)}명 · 새 제품 {cnt.get(norm(c['to']), 0)}명"]
        a, b = key(c['from']), key(c['to'])
        if c['s'] == 'mouse' and a and b and a.get('g') and b.get('g'):
            note.append(f"공식 무게 {a['g']:g}g → {b['g']:g}g ({b['g'] - a['g']:+g}g)")
            if a.get('l') and b.get('l'): note.append(f"길이 {a['l']:g}mm → {b['l']:g}mm")
            if a.get('conn') != b.get('conn'): note.append(f"{a.get('conn')} → {b.get('conn')}")
            if a.get('shape') != b.get('shape'): note.append(f"{a.get('shape')} → {b.get('shape')}")
        rows.append(f"<tr><td>{esc(c['d'])}</td><td>{dict(SLOTS)[c['s']]}</td><td>{glink(c['from'])}</td><td><b>{glink(c['to'])}</b></td><td>{esc(' · '.join(note))}</td></tr>")
    return (f"<section class='sec' id='changes'><div class='sec-h'><div><h2>{esc(p['id'])} 장비 교체 기록</h2><p>프로장비노트가 매일 기록을 비교해 찾은 변경입니다</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>찾은 날</th><th>종류</th><th>이전</th><th>지금</th><th>무엇이 달라졌나</th></tr></thead><tbody>"
            + ''.join(rows) + "</tbody></table></div><p class='note' style='margin-top:10px'>찾은 날은 자료가 바뀐 것을 확인한 날이라, 선수가 실제로 바꾼 날은 더 빠를 수 있습니다. 바꾼 이유는 본인이 밝힌 것이 없으면 적지 않습니다.</p></section>")

import player_story
def player_page(p, by_mouse, teammates):
    g = GAMES[p['game']]
    nm = disp(p)
    mouse = p['gear'].get('mouse', {}).get('full', '')
    nk, kn = nick(p), ko_name(p)
    _kl = p['ko'] if p['ko'] and re.search('[가-힣]', p['ko']) and p['ko'] != kn else ''
    alt = '·'.join(dict.fromkeys(x for x in [nk, _kl, kn] if x))
    dup_ = sum(1 for q in PAGES_LIST if q['game'] == p['game'] and q['id'] == p['id']) > 1
    _lead = nk or _kl
    _yr = (p.get('date') or '')[:4]
    _sg = self_gear(p)
    _oldtag = f' ({_yr}년 기록)' if _yr.isdigit() and int(_yr) <= int(TODAY[:4]) - 2 and not _sg and not (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now') else ''   # 원문 확인한 최근 장비(now)가 있으면 '몇 년 기록' 꼬리표를 달지 않는다
    title = (f"{_lead}({'·'.join(dict.fromkeys(x for x in [p['id'], kn] if x))})" if p['kr'] and _lead else f"{p['id']}{f'({alt})' if alt else ''}") + f"{(' (' + (p['name'] or p['team']) + ')') if dup_ else ''} {'감도·' if p.get('set') else ('카메라 설정·' if p['game'] == 'rocketleague' and p.get('cam') else '')}마우스 장비 세팅 — {g} 프로{_oldtag} ({SITE})"
    _who = (f"{_lead}({p['id']})" if p['kr'] and _lead else nm)
    desc = (f"{_who}의 {g} " + (('마우스 감도·DPI·한 바퀴 거리와 ' if p['game'] == 'pubg' else '마우스 감도·DPI·eDPI와 ') if p.get('set') else '') + "장비: " + ', '.join(f"{l} {p['gear'][k]['full']}" for k, l in SLOTS if k in p['gear'])[:130]
            + f". {p['date'] or '날짜 미상'} 공개 기록 기준, 출처 Liquipedia.")
    if alt and not (p['kr'] and _lead): desc = f"{alt} " + desc
    v2_first = ''
    if (p['game'], p['slug']) in TITLE_V2:
        title, desc, v2_first = head_v2(p, _lead or kn, alt, _sg)
    keys = kw([f"{n} {w}" for n in [p['id'], nk, kn] if n for w in ('마우스', '장비', '세팅', '감도')], [f"{p['id']} {prod_ko(p['gear'][k]['full'])}" for k, _ in SLOTS if k in p['gear']][:2], f"{g} 프로 장비, {GAME_ALIAS[p['game']]}")
    cards = []; _nog = []
    # 2026-12-29 09시(ChatGPT 08:30 1번 '출처 간 불일치 때 버튼 기준 일관성'): 본인 발표(self_gear)나 날짜 있는 최근 출처(now)가 같은 부위를 적었으면
    # 아래 '과거 장비 기록'(Liquipedia) 칸에는 구매 버튼을 달지 않는다. 다른 제품이면 옛 장비 구매 유도, 같은 제품이면 위 버튼과 중복. 최근 목록에 없는 부위만 버튼 유지.
    _cov = {x[0] for x in ((_sg or (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now') or {}).get('items') or [])}
    for k, l in SLOTS:
        x = p['gear'].get(k)
        ic = f"<div class='gc-ic'><span>{ICON[k]}</span>{l}</div>"
        if x:
            d = esc(x['desc'])
            _rr = p.get('refresh_rec') or p['refresh']
            if k == 'monitor' and (_rr or p['res']):
                d = ' · '.join(v for v in [d, esc(p['res']), esc(_rr + 'Hz' if _rr else '')] if v)
            _err = p.get('hz_err', 0) if k == 'monitor' else 0
            if _err:   # 2026-12-25 21시(두 AI 합의): 기록 주사율이 제조사 최대값보다 높으면 원천 값은 그대로 두고 표시 + 그 칸 구매 버튼 제외(22시: 주사율 통계에서도 뺌)
                d += f"<span class='recerr' style='display:block;color:#b45309;font-size:12px'>⚠ 기록 오류 가능: 이 모델의 제조사 최대 주사율은 {_err}Hz인데 기록은 {esc(_rr)}Hz입니다. 모델명이나 주사율 중 하나가 잘못 적혔을 수 있습니다. 이 주사율은 사이트의 주사율 통계에 넣지 않았습니다.</span>"
            cnt, tot = GSTAT.get((p['game'], k), (collections.Counter(), 0))
            nk_ = norm(x['full']); n_ = cnt.get(nk_, 0)
            rk_ = sorted(cnt.values(), reverse=True).index(n_) + 1 if n_ else 0
            share = '' if prerel(p) else f"<div class='share'><i style='width:{max(3, round(n_ / tot * 100)) if tot else 0}%'></i><span>{esc(GAMES[p['game']])} 프로 {tot}명 중 <b>{n_}명</b> 사용 · {rk_}위{' · <em>희귀 장비</em>' if n_ <= 2 else (' · <em>대세 장비</em>' if rk_ <= 3 else '')}</span></div>" if tot and n_ else ''
            cards.append(f"<div class='gc'>{img_for(x['full'], k, 'gimg')}{ic}<div class='m'>{glink(x['full'], k)} {badge(x['full'])}</div>{f'<div class=d>{d}</div>' if d else ''}{share}{'' if k in _cov else ('@@MBUY@@' if k == 'mouse' else ('' if _err else buy(x['full'])))}</div>")
        elif k in p.get('gear_err', {}):   # 2026-12-25 22시: 다른 부위 제품이 적힌 칸 — 원래 기록은 보여 주되 표시하고 집계·구매 버튼·제품 페이지 연결에서 뺀다
            ge, why = p['gear_err'][k]
            cards.append(f"<div class='gc'>{ic}<div class='m'>{esc(ge['full'])}</div><div class=d><span class='recerr' style='display:block;color:#b45309;font-size:12px'>⚠ 기록 오류 가능: {esc(why)} 원래 기록은 그대로 보여 주고, 이 칸은 순위·사용자 수 집계와 구매 버튼에서 뺐습니다.</span></div></div>")
        else:
            _nog.append(l)   # 2026-12-23 16시: 기록 없는 칸은 '확인 중' 빈 카드 대신 한 줄로(데이터 없는 블록 안 그리기)
    same = [q for q in by_mouse.get(norm(mouse), []) if q is not p and q['id'].lower() != p['id'].lower()][:12] if mouse else []   # 2026-12-28 11시: 같은 사람의 다른 게임 페이지(termi CS2 등)는 '다른 선수'가 아님
    same_html = ''
    if same:
        same_html = f"<section class='sec'><div class='sec-h'><div><h2>{glink(mouse)} 쓰는 다른 선수</h2><p>같은 마우스를 쓰는 선수 {len(by_mouse[norm(mouse)]) - 1}명 중 일부</p></div></div><div class='grid'>" + ''.join(pcard(q, (GAMES[q['game']] + (' · ' + q['team'] if q['team'] else ''))) for q in same) + "</div></section>"
    mine = {k: norm(p['gear'][k]['full']) for k in p['gear'] if p['gear'][k]['full']}
    _sgx = self_gear(p)   # 2026-12-28: 본인 발표·최근 출처 장비가 있으면 '세팅이 비슷한 프로'도 그 장비로 비교(옛 리퀴피디아 장비 기준이면 맨 위 장비와 어긋남)
    for _it in ((_sgx or {}).get('items') or ((PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now') or {}).get('items') or []):
        if _it[0] in SLOT_KO and _it[1]: mine[_it[0]] = norm(_it[1])
    sim = []
    if len(mine) >= 2:
        for q in PAGES_LIST:
            if q is p or q['id'].lower() == p['id'].lower(): continue   # 2026-12-28 11시: 같은 사람의 다른 게임 페이지가 '비슷한 프로'로 나오던 것(termi)
            if q['game'] == p['game'] and (prerel(p) or prerel(q)): continue   # 게임 출시 전 기록(다른 게임 시절 장비)은 같은 게임 선수와 견주지 않음(두 AI 공통 권고)
            _sm = [SLOT_KO[k] for k, v in mine.items() if k in q['gear'] and norm(q['gear'][k]['full']) == v]; m = len(_sm)
            if m >= 3 or (m == 2 and q['game'] == p['game']): sim.append((m, q['kr'] == p['kr'], q, '·'.join(_sm)))   # 다른 게임에서 2개만 같은 선수는 우연이라 뺀다
        sim.sort(key=lambda x: (-x[0], x[2]['game'] != p['game'], not x[1], x[2]['id'].lower()))
    sim_html = (f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['id'])}{jn(p['id'], '와', '선수')} 세팅이 비슷한 프로</h2><p>같은 게임에서 2개, 다른 게임에서 3개 이상 겹치는 선수 {len(sim)}명</p></div></div><div class='grid'>"
                + ''.join(pcard(q, f"{w} 같음 · {GAMES[q['game']]}") for m, _, q, w in sim[:6]) + "</div></section>") if sim else ''
    same_game = [q for q in PAGES_LIST if q['game'] == p['game']]
    i_ = same_game.index(p)
    pv_, nx_ = same_game[i_ - 1], same_game[(i_ + 1) % len(same_game)]
    nav_html = f"<div class='pn'><a href='{url(pv_)}'>← {esc(pv_['id'])}</a><a href='{ROOT}vs/?a={GAME_SHORT[p['game']]}/{p['slug']}'>⚔ 다른 선수와 장비 비교</a><a href='{url(nx_)}'>{esc(nx_['id'])} →</a></div>"
    # 선수마다 데이터로 쓰는 요약 문단
    gnm = GAMES[p['game']]; parts = []; _spec_s = None
    who = f"{p['id']}{f'({alt})' if alt else ''}"
    for k, ko in (('mouse', '마우스'), ('keyboard', '키보드'), ('monitor', '모니터')):
        x = p['gear'].get(k)
        if not (x and x['full']): continue
        cnt, tot = GSTAT.get((p['game'], k), (collections.Counter(), 0)); n_ = cnt.get(norm(x['full']), 0)
        if not tot or not n_: continue
        rk_ = sorted(cnt.values(), reverse=True).index(n_) + 1
        tail = '가장 많이 쓰이는 ' if rk_ == 1 else (f'{rk_}번째로 많이 쓰이는 ' if rk_ <= 10 else ('흔치 않은 ' if n_ <= 2 else ''))
        # 2026-12-23 16시: 'N명 중 M명이 쓰는 K번째' 문장은 바로 아래 사용 장비 카드 막대와 같은 숫자라 뺀다(같은 뜻 두 번).
        _sp = (MSPEC if k == 'mouse' else MONSPEC if k == 'monitor' else {}).get(skey(x['full']))
        if _sp and k == 'mouse':
            _spec_s = f"마우스 {esc(x['full'])}{jn(x['full'], '은', '제품')} 제조사 기준 무게 {_sp['g']}g" + (f", 길이 {_sp['l']}mm" if _sp.get('l') else '') + f"의 {esc(_sp.get('conn', ''))} {esc(_sp.get('shape', ''))} 마우스입니다."
            parts.append(_spec_s)
        elif _sp and k == 'monitor':
            parts.append(f"모니터 {esc(x['full'])}{jn(x['full'], '은', '제품')} {esc(_sp.get('size', ''))} {_sp['hz']}Hz {esc(_sp.get('panel', ''))} 패널 제품입니다.")
    if (p['refresh'].isdigit() or p['res']) and 'monitor' not in p['gear']:
        parts.append(f"화면은 {esc(p['res'] or '')}{' · ' if p['res'] and p['refresh'] else ''}{esc(p['refresh'] + 'Hz') if p['refresh'] else ''}{jn(p['refresh'] + 'Hz' if p['refresh'] else p['res'], '로', '해상도')} 설정해 씁니다.")
    st_ = p.get('set') or {}
    # 2026-12-28 모바일 점검: 맨 위는 본인 발표(self_gear)·날짜 있는 최근 출처(player_facts now)의 감도인데, 아래 '감도·마우스 설정' 표와 비교(분위수·비슷한 선수)는
    # 몇 년 전 리퀴피디아 값으로 계산돼 한 페이지에 감도가 두 개였음(예: 쪼낙 맨 위 DPI 1600·1.6, 아래 표 1000·2.0). 더 새 값이 있으면 표·비교를 그 값으로 하고 옛 값은 한 줄로 남긴다.
    _st_old = ''
    _nsrc = None
    if _sg and (_sg.get('set') or {}).get('dpi') and _sg['set'].get('sens'):
        _nsrc = (_sg['set'], _sg['date'], f"본인 {_sg['src']['type']}")
    else:
        _nw0 = (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('now') or {}
        if (_nw0.get('set') or {}).get('dpi') and _nw0['set'].get('sens'):
            _nsrc = (_nw0['set'], _nw0['date'], PLAYER_FACTS[f"{p['game']}:{p['slug']}"]['src'][_nw0['src'] - 1]['outlet'])
    if _nsrc and _nsrc[1] > (st_.get('date') or p['date'] or ''):
        try:
            _d, _s = float(str(_nsrc[0]['dpi']).replace(',', '')), float(str(_nsrc[0]['sens']).replace(',', ''))
            _new = {'dpi': int(_d) if _d == int(_d) else _d, 'sens': _s, 'edpi': round(_d * _s, 4), 'date': _nsrc[1]}
            if _nsrc[0].get('zoom') and p['game'] == 'overwatch': _new['zoom'] = _nsrc[0]['zoom']
            if _nsrc[0].get('hz'): _new['hz'] = _nsrc[0]['hz']
            if st_.get('edpi') and abs(st_['edpi'] - _new['edpi']) > 1e-6:
                _st_old = (f"<p class='mut' style='font-size:13px;margin-top:8px'>위 값은 {esc(_nsrc[2])}({esc(_nsrc[1])}) 기준입니다. "
                           f"리퀴피디아 기록({esc(st_.get('date') or p['date'])})은 DPI {esc(str(st_.get('dpi', '-')))} · 감도 {esc(str(st_.get('sens', '-')))}(eDPI {st_['edpi']:g})였습니다. 아래 비교는 새 값으로 계산했습니다.</p>")
            elif not st_.get('edpi'):
                _st_old = f"<p class='mut' style='font-size:13px;margin-top:8px'>위 값은 {esc(_nsrc[2])}({esc(_nsrc[1])}) 기준입니다.</p>"
            st_ = dict({k: v for k, v in st_.items() if k not in ('zoom', 'win', 'hz')}, **_new)   # 줌·윈도우 감도·폴링은 새 출처에 없으면 옛 값을 새 출처 값처럼 섞지 않는다
        except (ValueError, TypeError, KeyError):
            pass
    set_html = ''
    if st_:
        pc_ = edpi_pct(p['game'], st_.get('edpi')); md_ = edpi_med(p['game'])
        _pb = p['game'] == 'pubg' and st_.get('dpi') and st_.get('sens')
        if _pb: pc_ = None
        rows_ = [('DPI', st_.get('dpi')), ('게임 감도', st_.get('sens')), ('eDPI (DPI×감도)', f"{st_['edpi']:g}" if st_.get('edpi') else None), ('한 바퀴 도는 데 마우스 이동(계산값)', f"약 {360 / (YAW[p['game']] * st_['edpi']) * 2.54:.1f}cm" if st_.get('edpi') and p['game'] in YAW and url(p) in GSC_KEEP else None), ('줌·스코프 감도', st_.get('zoom')), ('폴링 레이트', st_.get('hz')), ('윈도우 감도', st_.get('win'))]
        if _pb:
            _cm, _8 = pubg_cm(st_['dpi'], st_['sens']), pubg_800(st_['dpi'], st_['sens'])
            rows_ = [('DPI', st_.get('dpi')), ('일반 감도', f"{st_['sens']:g}"), ('원문 감도 표기(순서대로)', ' · '.join(st_['sraw'].split()) if st_.get('sraw') else None), ('DPI 800이면 일반 감도', _8 if 1 <= _8 <= 100 else None), ('한 바퀴 도는 데 마우스 이동(계산값)', f"약 {_cm:.0f}cm"), ('폴링 레이트', st_.get('hz')), ('윈도우 감도', st_.get('win'))]
        tr_ = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(str(b))}</b></td></tr>" for a, b in rows_ if b not in (None, ''))
        cmp_ = ''
        if _pb:
            _L = sorted(pubg_cm(q['set']['dpi'], q['set']['sens']) for q in PAGES_LIST if q['game'] == 'pubg' and (q.get('set') or {}).get('dpi') and q['set'].get('sens'))
            _slow = sum(1 for x in _L if x > _cm + 0.05)
            cmp_ = (f"<p style='margin-top:10px'>배그 감도 막대는 50을 올릴 때마다 실제 속도가 10배가 되는 눈금이라, 다른 게임처럼 DPI×감도(eDPI)로 비교하면 틀립니다. 그래서 <b>마우스를 몇 cm 움직여야 한 바퀴 도는지</b>로 바꿔 비교했습니다(이용자들이 설정 파일을 분석해 찾은 공식, 기본 시야 일반 감도 기준). "
                    + (f"감도 기록이 있는 배그 프로 {len(_L)}명 중 {esc(p['id'])}보다 느린 사람은 {_slow}명입니다." if len(_L) >= 10 else '') + "</p>"
                    + ("<p class='mut' style='font-size:13px'>원문에는 감도 숫자가 이름 없이 순서대로만 적혀 있어, 첫 번째 값만 일반 감도로 읽었습니다. 나머지는 수직·조준·조준경 감도일 수 있지만 원문에 항목 이름이 없습니다.</p>" if st_.get('sraw') else ''))
            parts.append(f"마우스 감도는 DPI {st_['dpi']} · 일반 감도 {st_['sens']:g}{jo(format(st_['sens'], 'g'), '로')}, DPI 800이면 {_8}에 해당하고 한 바퀴에 마우스를 약 {_cm:.0f}cm 움직입니다(계산값).")
        if pc_ is not None and md_:
            cmp_ = f"<p style='margin-top:10px'>{esc(g)} 프로 {len(GEDPI[p['game']]):,}명 중 감도가 낮은 쪽에서 <b>{pc_}%</b> 위치입니다. 중앙값 eDPI는 {md_:g}{jo(format(md_, 'g'), '로')}, {esc(p['id'])}{jn(p['id'], '은', '선수')} " + ('더 낮은(느린) 감도' if st_['edpi'] < md_ else ('비슷한 감도' if st_['edpi'] == md_ else '더 높은(빠른) 감도')) + "를 씁니다.</p>"
        elif st_.get('edpi') and not _pb:
            parts.append(f"마우스 감도는 DPI {st_.get('dpi', '-')} · 게임 감도 {st_.get('sens', '-')}(eDPI {st_['edpi']:g})입니다.")
        near_ = sorted([q for q in PAGES_LIST if q is not p and q['game'] == p['game'] and (q.get('set') or {}).get('edpi')], key=lambda q: abs(q['set']['edpi'] - st_.get('edpi', 0)))[:8] if st_.get('edpi') else []
        if _pb:
            near_ = sorted([q for q in PAGES_LIST if q is not p and q['game'] == 'pubg' and (q.get('set') or {}).get('dpi') and q['set'].get('sens')], key=lambda q: abs(math.log(pubg_cm(q['set']['dpi'], q['set']['sens']) / _cm)))[:8]
        _px = popular_extra(p, st_)
        near_ = [q for q in near_ if f"href='{url(q)}'" not in _px]   # 2026-12-23 16시: 바로 아래 한국 선수 표에 이미 있는 선수는 칩에서 뺀다(같은 이름 두 번)
        near_html = (f"<div class='sec-h' style='margin-top:18px'><div><h3 style='margin:0'>감도가 비슷한 {esc(g)} 프로</h3></div></div><div class='chips'>" + ''.join(f"<a href='{url(q)}'>{esc(q['id'])} · " + (f"한 바퀴 약 {pubg_cm(q['set']['dpi'], q['set']['sens']):.0f}cm" if _pb else f"eDPI {q['set']['edpi']:g}") + "</a>" for q in near_) + "</div>") if near_ else ''
        set_html = (f"<section class='sec' id='sens'><div class='sec-h'><div><h2>{esc(p['id'])} 감도·마우스 설정</h2>{('<p>' + ('공개·갱신 날짜 ' if _st_old else '확인 날짜 ') + esc(st_['date']) + '</p>') if st_.get('date') and st_['date'] != p['date'] else ''}</div></div><div class='tw'><table class='tbl'><tbody>{tr_}</tbody></table></div>{_st_old}{cmp_}"
                    f"{near_html}{_px}</section>")   # 2026-12-26 23시: 표 아래 도구 링크 줄은 페이지 맨 아래 '더 보기' 한 줄로 합침(두 AI: 선수 페이지마다 똑같이 붙는 블록 축소)
    if not set_html and p['game'] == 'rocketleague' and p.get('cam'):
        cam_, dz_, ctl_ = p['cam'], p.get('dz') or {}, p.get('ctl') or {}
        RF = [('fov', '시야각(FOV)', cam_), ('height', '카메라 높이', cam_), ('angle', '카메라 각도', cam_), ('distance', '카메라 거리', cam_), ('stiffness', '강성', cam_), ('swivelspeed', '회전 속도', cam_), ('transitionspeed', '전환 속도', cam_),
              ('camerashake', '카메라 흔들림', cam_), ('ballcam', '볼 카메라', cam_), ('deadzone', '데드존', dz_), ('dodge_deadzone', '닷지 데드존', dz_), ('aerial_sens', '공중 감도', dz_), ('steering_sens', '조향 감도', dz_), ('shape', '데드존 모양', dz_), ('controller', '조작 장치', ctl_)]
        VK = {'no': '끔', 'yes': '켬', 'toggle': '토글', 'hold': '누르고 있기', 'playstation': '플레이스테이션 패드', 'xbox': '엑스박스 패드', 'cross': '크로스', 'circle': '원형', 'square': '사각형', 'kbm': '키보드·마우스', 'keyboard': '키보드·마우스'}
        tr_ = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(VK.get(str(d.get(k)).strip().lower(), str(d.get(k)).strip()))}</b></td></tr>" for k, a, d in RF if str(d.get(k) or '').strip())
        if tr_:
            parts.append(f"카메라는 FOV {esc(str(cam_.get('fov', '-')))} · 높이 {esc(str(cam_.get('height', '-')))} · 각도 {esc(str(cam_.get('angle', '-')))} · 거리 {esc(str(cam_.get('distance', '-')))}로 설정해 씁니다.")
            set_html = (f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['id'])} 카메라·컨트롤러 설정</h2><p>{('확인 날짜 ' + esc(cam_.get('date', ''))) if cam_.get('date') else '리퀴피디아 선수 문서 기준'}</p></div></div><div class='tw'><table class='tbl'><tbody>{tr_}</tbody></table></div>"
                        f"<div class='chips' style='margin-top:10px'><a href='{ROOT}{GAME_SHORT['rocketleague']}/camera/'>로켓 리그 프로 카메라 평균값 보기 →</a></div></section>")
    if p.get('sens_err'):
        parts.append(esc(p['sens_err'][1]))
    if p.get('set_old'):
        parts.append(f"공개된 감도 기록은 {p['set_old']}년 값입니다. " + (RELEASED_NOTE[p['game']] if p['game'] in RELEASED_NOTE else f"{esc(gnm)}가 나오기 전 다른 게임에서 쓰던 설정이라 싣지 않았습니다."))
    self_html = ''
    _sgi = {x[0]: x for x in _sg['items']} if _sg else {}
    if _sg:
        _ss = _sg.get('set') or {}
        parts.insert(0, f"{esc(_sg['date'])}에 {esc(p['id'])} 본인이 {esc(_sg['src']['type'])}에 직접 밝힌 최신 장비는 " + ', '.join(f"{dict(SLOTS)[k]} {esc(prod_ko(_sgi[k][1]))}" for k, _ in SLOTS if k in _sgi) + (f", 감도는 DPI {esc(_ss['dpi'])} · 게임 감도 {esc(_ss['sens'])}" if _ss.get('dpi') else '') + f"입니다. 아래 '사용 장비'의 Liquipedia 기록({esc(p['date'] or '날짜 미상')})보다 새로운 정보입니다.")
        _sc = []
        for k, l in SLOTS:
            if k not in _sgi: continue
            _f, _n = _sgi[k][1], _sgi[k][2]
            _sc.append(f"<div class='gc'>{img_for(_f, k, 'gimg')}<div class='gc-ic'><span>{ICON[k]}</span>{l}</div><div class='m'>{glink(_f)} {badge(_f)}</div>{f'<div class=d>{esc(_n)}</div>' if _n else ''}{buy(_f)}</div>")
        _str = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(str(b))}</b></td></tr>" for a, b in (('DPI', _ss.get('dpi')), ('게임 감도', _ss.get('sens')), ('eDPI', f"{float(_ss['dpi']) * float(_ss['sens']):g}" if _ss.get('dpi') and _ss.get('sens') else None), ('줌 감도', _ss.get('zoom'))) if b)
        _s = _sg['src']
        self_html = (f"<section class='sec' id='latest'><div class='sec-h'><div><h2>{esc(p['id'])} 최신 장비 — 본인이 직접 밝힌 목록</h2><p>본인 {esc(_s['type'])} · {esc(_sg['date'])} 공개 · {esc(_sg.get('checked', ''))} 확인</p></div></div>"
                     f"<div class='gear'>{''.join(_sc)}</div>" + (f"<div class='tw' style='margin-top:12px'><table class='tbl'><tbody>{_str}</tbody></table></div>" if _str else '')
                     + f"<p class='note' style='margin-top:12px'>출처: <a href='{esc(_s['url'])}' rel='nofollow noopener' target='_blank'>{esc(_s['outlet'])}</a> ({esc(_s['date'])}){(' · ' + esc(_sg['also'])) if _sg.get('also') else ''}. 본인이 적은 목록을 그대로 옮겼고, 이후에 바뀌었을 수 있습니다.</p></section>")
    # 2026-12-23 21시: player_facts 'now' = 제3자 출처(프로세팅스 등)가 날짜와 함께 정리한 최근 장비. 본인 발표(self_gear)가 없을 때만 쓴다.
    # 리퀴피디아 기준 집계(gear_counts·순위)와 출처가 달라 집계에는 섞지 않고, 쿠팡 API에서 같은 상품이 확인된 제품에만 버튼을 단다.
    _pfk = f"{p['game']}:{p['slug']}"
    _nw = None if _sg else (PLAYER_FACTS.get(_pfk) or {}).get('now')
    now_html = ''
    if _nw:
        _ns = PLAYER_FACTS[_pfk]['src'][_nw['src'] - 1]
        _ni = {x[0]: x for x in _nw['items']}
        _nc = []
        for k, l in SLOTS:
            if k not in _ni: continue
            _f, _n = _ni[k][1], _ni[k][2]
            _b = buy(_f) if cp(_f) and norm(_f) not in DISCONTINUED else ''
            _nc.append(f"<div class='gc'>{img_for(_f, k, 'gimg')}<div class='gc-ic'><span>{ICON[k]}</span>{l}</div><div class='m'>{glink(_f)}</div>{f'<div class=d>{_n}</div>' if _n else ''}{_b}</div>")
        _nst = _nw.get('set') or {}
        _ntr = ''.join(f"<tr><td class='mut'>{a}</td><td><b>{esc(str(b))}</b></td></tr>" for a, b in (('DPI', _nst.get('dpi')), ('게임 감도', _nst.get('sens')), ('eDPI', f"{float(_nst['dpi']) * float(_nst['sens']):g}" if _nst.get('dpi') and _nst.get('sens') else None), ('폴링', _nst.get('hz'))) if b)
        _nold = (lambda d, c: (int(c[:4]) - int(d[:4])) * 12 + int(c[5:7]) - int(d[5:7]) > 6)(_nw['date'], PLAYER_FACTS[_pfk]['checked'])   # 2026-12-26 ChatGPT 권고: 갱신 6개월 넘은 목록은 '최근'이 아니라 '마지막 확인'
        _nlab = '마지막 확인 장비' if _nold else '최근 확인 장비'
        now_html = (f"<section class='sec' id='latest'><div class='sec-h'><div><h2>{esc(p['id'])} {_nlab} — 출처·날짜</h2><p>{esc(_ns['outlet'])} {esc(_nw['date'])} 갱신 기준 · {esc(PLAYER_FACTS[_pfk]['checked'])} 원문 확인</p></div></div>"
                    f"<div class='gear'>{''.join(_nc)}</div>" + (f"<div class='tw' style='margin-top:12px'><table class='tbl'><tbody>{_ntr}</tbody></table></div>" if _ntr else '')
                    + f"<p class='note' style='margin-top:12px'>출처: <a href='{esc(_ns['url'])}' rel='nofollow noopener' target='_blank'>{esc(_ns['outlet'])} 「{esc(_ns['title'])}」</a>. 선수 본인 발표가 아니라 해당 매체가 정리한 목록이며, 이후에 바뀌었을 수 있습니다. "
                    + (f"{_nw['note']} " if _nw.get('note') else '')
                    + f"아래 '과거 장비 기록'(Liquipedia {esc(p['date'] or '날짜 미상')})과 출처가 달라 우리 사이트의 사용자 수·순위 집계에는 넣지 않았습니다. 쿠팡 버튼은 쿠팡에서 같은 상품이 확인된 제품에만 달았습니다.</p></section>")
    pstory = player_story.story(sys.modules[__name__], p) if index_worthy(p) and not _sg else ''   # 본인이 밝힌 더 새 장비가 있으면 옛 기록과 섞이지 않게 뺀다
    if _spec_s and '비슷한 모양의 대체 마우스' in set_html: parts.remove(_spec_s)   # 아래 대체 마우스 표 머리말에 같은 사양이 있음
    # 2026-12-24 12시: 출처·날짜 있는 최근 장비(now)가 있으면 맨 위 요약에 날짜 없는 옛 리퀴피디아 값(예: 화면 1920x1080)이 최근 값과 엇갈려 보여서 뺀다.
    summary = '' if (pstory and v2_first) or _nw else ' '.join(parts[:1] if (pstory and not _sg) else parts)   # 눈에 띄는 점이 있으면 장비 순위를 읽어 주던 문장을 대신한다
    _dl = deep_links([p['gear'][k]['full'] for k in ('mouse', 'keyboard', 'monitor') if k in p['gear']])
    deep_html = f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['id'])} 장비, 사기 전에 비교하기</h2><p>같은 값대의 다른 제품과 나란히 놓고 봤어요</p></div></div><div class='gposts'>{_dl}</div></section>" if _dl else ''
    tc = TEAM_CHAIR.get((p['team'] or '').lower())
    chair_html = ''
    if tc:
        pr = FURN['products'][tc['p']]
        chair_html = (f"<section class='sec'><div class='chairbox'>{fimg(tc['p'], 'gimg')}<div><div class='mut'>🪑 {esc(tc['team'])} 공식 의자 파트너{(' · ' + esc(tc['year'])) if tc['year'] else ''}</div>"
                      f"<h3>{esc(pr['ko'])}</h3><p class='mut'>{esc(pr['name'])} — 팀과 브랜드가 발표한 공식 의자입니다. 발표 뒤 바뀌었거나 선수 개인 의자와 다를 수 있어요.</p>{fbuy(tc['p'])} <a class='more' href='{ROOT}chair/'>프로 의자·책상 전체 보기 →</a></div></div></section>")
    tm = [q for q in teammates if q is not p][:8]
    tm_html = ''
    if tm:
        tm_html = f"<section class='sec'><div class='sec-h'><div><h2>{esc(p['team'])} 팀원 장비</h2></div></div><div class='grid'>" + ''.join(pcard(q) for q in tm) + "</div></section>"
    qas_ = []
    _ms = _sgi['mouse'][1] if 'mouse' in _sgi else p['gear'].get('mouse', {}).get('full')
    _msd = _sg['date'] + ' 본인 공개' if 'mouse' in _sgi else p['date']
    if _ms: qas_.append((f"{p['id']} 마우스는 뭔가요?", f"{esc(p['id'])}{jn(p['id'], '은', '선수')} " + (f"<a href='{gear_url(_ms)}'>{esc(prod_ko(_ms))}</a>" if gear_url(_ms) else esc(prod_ko(_ms))) + f"{jn(prod_ko(_ms), '을', '제품')} 씁니다" + (f" ({esc(_msd)} 확인)." if _msd else '.')))
    if st_ and st_.get('edpi'):
        qas_.append((f"{p['id']} 감도는 얼마인가요?", (f"DPI {st_['dpi']}, 일반 감도 {st_['sens']:g}입니다. DPI 800을 쓴다면 {pubg_800(st_['dpi'], st_['sens'])}{'으로' if str(pubg_800(st_['dpi'], st_['sens']))[-1] in '036' else '로'} 맞춰야 같은 속도이고, 한 바퀴에 마우스를 약 {pubg_cm(st_['dpi'], st_['sens']):.0f}cm 움직입니다(계산값)." if p['game'] == 'pubg' and st_.get('dpi') and st_.get('sens') else f"DPI {esc(str(st_.get('dpi')))}, 게임 감도 {esc(str(st_.get('sens')))}로 eDPI는 {st_['edpi']:g}입니다.") + (f" 줌 감도는 {esc(str(st_['zoom']))}입니다." if st_.get('zoom') else '') + (f" 폴링 레이트는 {esc(str(st_['hz']))}{'Hz' if str(st_['hz']).strip().isdigit() else ''}입니다." if st_.get('hz') else '')))
    _o = [f"{SLOT_KO[k]} {prod_ko(p['gear'][k]['full'])}" for k in ('keyboard', 'monitor', 'headset', 'pad') if p['gear'].get(k, {}).get('full')]
    if _o: qas_.append((f"{p['id']} 키보드·모니터 등 다른 장비는?", esc(' · '.join(_o)) + '.'))
    cost_html, _cq = COST.block(dict(p, gear={x[0]: {'full': x[1]} for x in (_sg or _nw)['items']}) if (_sg or _nw) else p, norm, TODAY)   # 2026-12-28: 본인 발표(self_gear)가 있을 때도 그 장비로   # 2026-12-25: now 표가 있으면 장비 값도 now 장비로(전에는 몇 년 전 리퀴피디아 장비 값이라 맨 위 카드와 어긋남)
    if _cq: qas_.append((f"{p['id']} 장비를 다 맞추면 얼마인가요?", _cq))
    faq_html, faq_ld = '', None   # 2026-12-23: 위에 이미 나온 마우스·감도·장비·합계를 되풀이하는 질문이라 뺌(한 페이지 안 반복 제거)
    _stale = not index_worthy(p) and p['date'] < _months_ago(24)
    if _stale: cost_html = ''   # 2년 넘은 기록에 지금 값을 매기는 계산기는 쓸모가 없음
    _ctry = p['country'] and p['country'] not in ('xx', 'Non-representing')
    # 2026-12-28 18시: 후속작 출시 전 날짜의 기록만 있는 선수는 소개 문장에 시리즈 이름을 쓴다(2019년 기록 선수를 '오버워치 2 선수'라고 하면 틀림, '오버워치 선수'는 어느 쪽이든 맞음). 제목·집계 이름은 그대로.
    _era = ERA_NAME.get(p['game'])
    if _era and re.match(r'20\d\d-\d\d', p.get('date') or '') and p['date'] < _era[0]: gi = _era[1]
    else: gi = CUR_NAME.get(p['game'], g)
    if _ctry and '(' in jo(nm, '은'):   # 2026-12-28: 'X은(는) 러시아 출신' 병기 대신 '러시아 출신 CS2 선수 X입니다'
        intro = f"{esc(COUNTRY_KO.get(p['country'], p['country']))} 출신 {esc(gi)} 선수 {esc(nm)}입니다."
    else:
        intro = f"{esc(nm)}" + (f"{jo(nm, '은')} {esc(COUNTRY_KO.get(p['country'], p['country']))} 출신" if _ctry else '') + f" {esc(gi)} 선수입니다." + (f" 소속 {esc(p['team'])}." if p['team'] else '') + (f" 본명 {esc(p['name'])}." if p['name'] else '')
    tags = f"<span class='tag g {GAME_CLS[p['game']]}'>{esc(g)}</span>" + (f"<span class='tag'>{esc(p['team'])}</span>" if p['team'] else '') + ("<span class='tag'>한국 선수</span>" if p['kr'] else '') + (f"<span class='tag'>{esc(STATUS_KO.get(_pst, _pst))}</span>" if (_pst := ((PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('status') or p['status'])).lower() != 'active' else '')   # 2026-12-27: 손글에서 원문으로 확인한 상태(예: 리퀴피디아 '은퇴'인데 2026 현역인 Bernar)를 우선
    _qc = []
    # 첫 화면 대표 마우스 큰 카드(쿠팡 API 사진·오늘 가격이 있을 때만, 2026-12-19)
    _nwi = {x[0]: x[1] for x in _nw['items']} if _nw else {}   # 2026-12-25 09시: now 표가 있으면 맨 위 카드도 now 값(제목·설명과 같은 값). 전에는 제목은 2026 값, 맨 위 카드는 2023 리퀴피디아 값이라 어긋났다(36쪽).
    _big = _ms_full = _sgi['mouse'][1] if 'mouse' in _sgi else (_nwi.get('mouse') or p['gear'].get('mouse', {}).get('full', ''))
    _big = buy_card(_ms_full) if _ms_full and cp(_ms_full) and norm(_ms_full) not in DISCONTINUED else ''
    _fh = facts_html(p)   # 2026-12-29 21:50(두 AI 공통 1순위, 영구): 손글 분석이 있는 선수는 첫 화면에 구매 버튼을 두지 않고, 대표 마우스 카드는 분석 바로 아래로 내린다(버튼 수는 늘리지 않음)
    if _big:
        _big = f"<div class='bigm'><div class='mut' style='font-size:13px'>🖱 {esc(p['id'])}{'의 기록 속' if _oldtag else jn(p['id'], '이', '선수') + ' 쓰는'} 마우스 · {esc(prod_ko(_ms_full))}</div>{_big}</div>"
    for _k in ('mouse',) if p['gear'] or _sgi else ():   # 2026-12-23 16시(두 AI 1순위): 키보드·패드는 바로 아래 '사용 장비' 표 한 곳에만. 첫 화면은 대표 마우스·감도만.
        _x = {'full': _sgi[_k][1]} if _k in _sgi else ({'full': _nwi[_k]} if _nwi.get(_k) else p['gear'].get(_k))
        if _x and _x.get('full'):
            _l = dict(SLOTS).get(_k, _k)
            _qc.append(f"<div class='qc'><span class='ql'>{ICON[_k]} {_l}</span><b>{glink(_x['full'])}</b></div>")
    _ss_ = (_sg or _nw or {}).get('set') or {}
    if _ss_.get('dpi') and _ss_.get('sens'):
        _sv2 = f"DPI {_ss_['dpi']} · 감도 {_ss_['sens']}"
        _qc.append(f"<div class='qc'><span class='ql'>🎯 감도</span><span class='qv'>{esc(_sv2)}</span><a class='ql' href='#latest'>최신 장비 ↓</a></div>")
    elif st_ and (st_.get('edpi') or st_.get('dpi')):
        _sv = ' · '.join(v for v in [f"DPI {st_['dpi']}" if st_.get('dpi') else '', f"감도 {st_['sens']:g}" if st_.get('sens') else '', (f"한 바퀴 약 {pubg_cm(st_['dpi'], st_['sens']):.0f}cm" if p['game'] == 'pubg' and st_.get('dpi') and st_.get('sens') else f"eDPI {st_['edpi']:g}") if st_.get('edpi') else ''] if v)
        _qc.append(f"<div class='qc'><span class='ql'>🎯 감도</span><span class='qv'>{esc(_sv)}</span><a class='ql' href='#sens'>감도 자세히 ↓</a></div>")
    _ba = before_announce(p)
    _ba_txt = f" · 이 날짜는 {esc(_ba[0])} 발표일({_ba[1]})보다 {_ba[2]}일 앞섭니다. 시제품이었거나 날짜·모델명이 나중에 고쳐졌을 수 있어요" if _ba else ''
    _big_after, _big = (_big if _fh else ''), ''   # 21:58: 손글 분석이 없는 선수 페이지도 첫 화면엔 장비 이름·감도만. 구매는 아래 '사용 장비' 표(분석이 있으면 분석 아래 큰 카드)
    quick_html = (f"<div class='qk'>{''.join(_qc)}</div>{_big}<p class='qsrc'>" + (f"<b>과거 장비 기록</b> · {esc(p['date'])} 기준이라 지금 쓰는 장비와 다를 수 있습니다 · " if _oldtag else '') + (f"출처 본인 {esc(_sg['src']['type'])} · {esc(_sg['date'])} (Liquipedia 기록 {esc(p['date'] or '미상')})</p>" if _sg else (f"출처 {esc(PLAYER_FACTS[_pfk]['src'][_nw['src'] - 1]['outlet'])} · {esc(_nw['date'])} 갱신 (Liquipedia {esc(p['date'] or '날짜 미상')} 기록은 아래 사용 장비 표)</p>" if _nw else (f"출처 Liquipedia{_ba_txt}</p>" if _oldtag else f"출처 Liquipedia · 기록 날짜 {esc(p['date'] or '미상')}{_ba_txt}</p>")))) if _qc else ''
    # 2026-12-23 14시(두 AI 공통 '선수 페이지 틀 축소'): 첫 화면 '과거 장비 기록 · 날짜 기준이라 다를 수 있음'이 이미 보이면, 같은 날짜·같은 경고를 사용 장비 칸과 출처 줄에서 다시 쓰지 않는다(정보 삭제가 아니라 같은 뜻 중복 제거).
    _top_old = bool(_oldtag and _qc)
    _mg = p['gear'].get('mouse', {}).get('full', '')
    _mq = ('mouse' in _sgi and norm(_sgi['mouse'][1]) == norm(_mg)) or ('mouse' not in _sgi and bool(_qc) and bool(_mg))   # 첫 화면에 같은 마우스와 구매 버튼이 이미 있음
    cards = [c.replace('@@MBUY@@', '' if _mq else buy(_mg)) for c in cards]
    _nog_html = f"<p class='mut' style='font-size:13px;margin-top:8px'>{'·'.join(_nog) if len(_nog) < len(SLOTS) else '장비'} 기록은 없습니다.</p>" if _nog else ''
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}{GAME_SHORT[p['game']]}/">{esc(g)}</a> / {esc(p['id'])}</div>
<div class="ph">{avatar(p)}<div><h1>{(esc(_lead) + '<small class=ak>(' + esc(p['id']) + ')</small> 감도·장비') if (p['kr'] and _lead) else (esc(p['id']) + (f' <small class=ak>{esc(alt)}</small>' if alt else ''))}</h1></div></div>
{quick_html}{(f"<p class='qsrc'><a href='#latest'>→ {esc(_nw['date'][:4])}년 {_nlab} 보기({esc(PLAYER_FACTS[_pfk]['src'][_nw['src'] - 1]['outlet'])} {esc(_nw['date'])})</a></p>") if _nw and not _qc else ''}<p class="lead" style="margin:12px 0 18px">{intro}</p><div class="tags">{tags}</div><button id="favBtn" type="button" style="margin-top:14px;padding:10px 16px;border-radius:999px;border:1px solid #ff4d5a;background:transparent;color:var(--tx);font-size:14px;cursor:pointer">☆ 즐겨찾기 · 장비 바뀌면 알려 줘요</button></div></section>
<main class="wrap">{f'<section class="sec"><p class="psum">' + (('<b>' + esc(v2_first) + '</b> ') if v2_first else '') + summary + '</p></section>' if (v2_first or summary) else ''}{_fh}{f"<section class='sec' id='buy1'>{_big_after}</section>" if _big_after else ''}@@NOWHTML@@{pstory}{self_html}<section class="sec" id="gear"><div class="sec-h"><div><h2>{'과거 장비 기록 (Liquipedia)' if _nw else '사용 장비'}</h2>{'' if quick_html else f"<p>확인 날짜 {esc(p['date'] or '미상')}</p>"}</div></div>{age_note(p, _top_old)}<div class="gear">{''.join(cards)}</div>{_nog_html}
<p class="note" style="margin-top:14px">출처: <a href="{esc(p['src'])}" rel="nofollow">Liquipedia · {esc(p['title'])}</a> (<a href="https://creativecommons.org/licenses/by-sa/3.0/deed.ko" rel="license nofollow">CC BY-SA 3.0</a>, 한국어로 옮겨 표로 정리).{'' if _top_old else ' 선수는 장비를 자주 바꿉니다.'} 틀린 정보는 <a href="{ROOT}contact/">문의</a>로 알려 주시면 고칩니다.</p></section>
{change_log_html(p)}{set_html}{player_guides_html(p)}{cost_html}{deep_html}{chair_html}
{sim_html}{tm_html}{faq_html}
<section class="sec">{nav_html}<div class="chips" style="margin-top:14px"><a href="{ROOT}{GAME_SHORT[p['game']]}/mouse/">{esc(g)} 프로 마우스 순위</a>{(f"<a href='{ROOT}edpi/'>내 감도는 프로 중 몇 %?</a>" + re.sub(r"<a href='([^']+)'>[^<]*</a> ?", lambda m: '' if m.group(1) in {f"{ROOT}report/{d['slug']}/" for d in player_guides(p)} else m.group(0), sens_rep(p['game'], p['kr']).replace(' →', ''))) if "<section class='sec' id='sens'><div class='sec-h'><div><h2>" in set_html and p['game'] != 'rocketleague' else ''}<a href="{ROOT}sens/">감도 변환기</a><a href="{ROOT}mouse-size/">손 크기로 마우스 고르기</a><a href="{ROOT}new/">최근 장비 소식</a></div></section></main>
<script>(function(){{var K='pgn_fav',P=location.pathname,S={json.dumps('|'.join(norm(p['gear'][k]['full']) for k, _ in SLOTS if k in p['gear'] and p['gear'][k]['full']), ensure_ascii=False)},F={{}};try{{F=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
var b=document.getElementById('favBtn');function ui(){{var on=!!F[P];b.textContent=on?'★ 즐겨찾기 중 · 장비 바뀌면 첫 화면에 알려 드려요':'☆ 즐겨찾기 · 장비 바뀌면 알려 줘요';b.style.background=on?'rgba(255,77,90,.18)':'transparent'}}
if(F[P]){{F[P].s=S;F[P].n={json.dumps(p['id'])};try{{localStorage.setItem(K,JSON.stringify(F))}}catch(e){{}}}}
b.onclick=function(){{if(F[P])delete F[P];else F[P]={{n:{json.dumps(p['id'])},g:{json.dumps(GAMES[p['game']])},s:S,t:Date.now()}};try{{localStorage.setItem(K,JSON.stringify(F))}}catch(e){{}};ui()}};ui()}})()</script>
<script>try{{var R=JSON.parse(localStorage.getItem('pg_recent')||'[]').filter(function(x){{return x[0]!=location.pathname}});R.unshift([location.pathname,{json.dumps(p['id'])},{json.dumps(GAMES[p['game']])}]);localStorage.setItem('pg_recent',JSON.stringify(R.slice(0,12)))}}catch(e){{}}</script>"""
    _hf0 = bool(PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or PLAYER_FACTS.get(f"{p['game']}:{p['id'].lower()}"))
    # 2026-12-30 01시(Gemini 3순위 '고유 정보 적은 색인 선수의 제휴 링크 정리', 영구 원칙 '선수 페이지 버튼은 방문 기록이 있거나 유명한 선수만'): 검색 노출만 있고(클릭 0) 손글 분석도 없는 쪽은 버튼을 남기지 않는다. 손글이 생기면 자동으로 돌아온다.
    _nobtn = not _stale and url(p) not in GA_VISITED and (url(p) not in GSC_DEMAND or not _hf0) and f"{p['game']}:{p['id'].lower()}" not in FAMOUS
    if _nobtn:   # 검색 유입 기록이 없는 선수 페이지: 구매 버튼은 대표 상품 1개만(정보가 먼저 보이게, 2026-12-23)
        _nb = [0]
        def _one(m):
            _nb[0] += 1
            return ''   # 영구 원칙(2026-12-23): 선수 페이지는 정보, 구매는 제품·순위·가이드 페이지에서. 방문·클릭이 있는 선수와 유명 선수만 버튼 유지
        body = re.sub(r"<div class='bigm'>.*?</a></div>", '', body, flags=re.S)
        body = re.sub(r"<a\b[^>]*coupang\.com[^>]*>.*?</a>", _one, body, flags=re.S)
    # 2026-12-29 10시(ChatGPT 09:30 2번 '은퇴 선수·과거 장비 중심 페이지의 상품 추천 정리'): 은퇴·활동 중단·작고 상태이고 본인 발표 장비(self_gear)가 없으면
    # 표의 장비는 활동하던 때 기록이므로 oldgear 와 똑같이 버튼을 뺀다(색인 선수 13쪽, 버튼 43개). 날짜 있는 최근 출처(now)의 버튼은 아래 규칙 그대로.
    _left = _pst.lower() in ('retired', 'inactive', 'deceased') and not _sg
    _hasfacts = bool(PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or PLAYER_FACTS.get(f"{p['game']}:{p['id'].lower()}"))
    if _stale or not index_worthy(p) or _left or (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or PLAYER_FACTS.get(f"{p['game']}:{p['id'].lower()}") or {}).get('oldgear'):   # oldgear = 지금은 다른 장비를 쓰는 것이 확인됐거나 떠난 선수   # 색인에서 뺀 페이지와 오래된 기록으로 구매를 권하지 않음: 쿠팡 버튼 대신 제품 이름 → 장비 페이지 링크만
        # 2026-12-26 15시(상위 방문 쪽 점검): 첫 화면 큰 카드가 'now'(출처·날짜 있는 최근 장비, 갱신 6개월 이내) 마우스면 지금 장비이므로 남긴다. 전에는 oldgear 라는 이유로 MaKo·Rb 처럼 2026 하반기 목록의 마우스 카드까지 지워 첫 구매 버튼이 4,000px 아래에 있었다.
        _keepbig = bool(_nw and 'mouse' in _nwi and 'mouse' not in _sgi and not _stale and index_worthy(p) and _nw['date'] >= _months_ago(6))
        _bm = re.search(r"<div class='bigm'>.*?</a></div>", body, flags=re.S) if _keepbig else None
        body = re.sub(r"<div class='bigm'>.*?</a></div>", '@@BIGM@@' if _bm else '', body, count=1 if _bm else 0, flags=re.S)
        body = re.sub(r"<a\b[^>]*coupang\.com[^>]*>.*?</a>", '', body, flags=re.S)
        if _bm: body = body.replace('@@BIGM@@', _bm.group(0))
        body = re.sub(r'<div class="cpp">.*?</div>', '', body, flags=re.S)   # 버튼을 뺀 자리에 남던 쿠팡 조회가 표시도 함께 뺀다(2026-12-23 21시)
    # 2026-12-29 22시(두 AI 공통 1순위 '고유 정보가 적은 색인 페이지의 제휴 링크 정리', 영구 기준 — 심사 뒤에도 되돌리지 않음):
    # 손글 분석(player_facts)이 없고 장비 기록이 2년 넘은 색인 선수 페이지는 그 기록으로 구매를 권하지 않는다. 표 버튼을 빼고, 아래 '참고' 상품 상자도 넣지 않는다.
    _oldnohand = index_worthy(p) and not _hasfacts and p['date'] < _months_ago(24)
    if _oldnohand:
        body = re.sub(r"<div class='bigm'>.*?</a></div>", '', body, flags=re.S)
        body = re.sub(r"<a\b[^>]*coupang\.com[^>]*>.*?</a>", '', body, flags=re.S)
        body = re.sub(r'<div class="cpp">.*?</div>', '', body, flags=re.S)
        body = body.replace(' 쿠팡 값은 여기 적힌 판매점과 다를 수 있습니다. 쿠팡 링크로 사면 프로장비노트가 수수료를 받지만, 합계에 쓴 값과 대안은 수수료와 관계없이 골랐습니다.', '')   # 링크를 뺀 쪽에 남던 쿠팡 링크 안내
    # 2026-12-30 06시(두 AI 공통 '손글이 생겼다는 이유만으로 구매 버튼 복귀 금지', 영구 원칙 '선수 버튼은 방문·유명만'): 방문·검색 유입 기록이 없고 유명 선수도 아니면
    # 'now'(최근 확인 장비) 상자의 버튼도 달지 않는다. 방문이 생기면 자동으로 돌아온다.
    _nobtn_now = _nobtn and bool((PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or PLAYER_FACTS.get(f"{p['game']}:{p['id'].lower()}") or {}).get('nobtn'))   # 손글 항목에 nobtn: true — 우승 경력 등으로 널리 알려진 선수(donk·broky 등 FAMOUS 목록 밖 13명)는 그대로 둔다
    if _stale or not index_worthy(p) or _nobtn_now:   # 'now'(출처·날짜 있는 최근 장비)의 버튼은 oldgear 여도 남긴다. 색인 제외·오래된 페이지·방문 없는 비유명 선수(nobtn)에서만 뺀다.
        now_html = re.sub(r'<div class="cpp">.*?</div>', '', re.sub(r"<a\b[^>]*coupang\.com[^>]*>.*?</a>", '', now_html, flags=re.S), flags=re.S)
        if 'link.coupang.com' not in now_html: now_html = now_html.replace(' 쿠팡 버튼은 쿠팡에서 같은 상품이 확인된 제품에만 달았습니다.', ' 이 페이지에는 구매 버튼을 달지 않았습니다.')
    body = body.replace('@@NOWHTML@@', now_html)
    if index_worthy(p) and (url(p) in GA_VISITED or (url(p) in GSC_DEMAND and _hf0)) and 'link.coupang.com' not in body and 'rel="sponsored' not in body:
        # 2026-12-29 09시(두 AI 토론 합의: 상자는 유지, 선수 장비가 아님을 분명히): 최근 장비가 확인됐지만 쿠팡에 같은 상품이 없는 경우와 기록이 오래된 경우를 나눠 적는다.
        _nwhy = (f"{esc(p['id'])}의 최근 확인 장비는 쿠팡에서 같은 상품을 찾지 못해 구매 버튼을 달지 않았습니다." if (_sg or _nw)
                 else f"{esc(p['id'])}{jn(p['id'], '은', '선수')} {'' if (PLAYER_FACTS.get(f"{p['game']}:{p['slug']}") or {}).get('status') else 'Liquipedia 기준 '}{STATUS_KO.get(_pst.capitalize(), '활동 중단')} 상태라 위 장비는 활동하던 때 기록이어서 구매 버튼을 달지 않았습니다." if _left
                 else f"위 {esc(p['id'])} 장비는 기록 날짜가 지나 지금 쓰는 장비와 다를 수 있거나 쿠팡에서 같은 상품을 확인하지 못해 구매 버튼을 달지 않았습니다.")
        _nu = now_used_sec(p['game'], [('mouse', '마우스'), ('pad', '마우스패드')], f"참고: 최근 2년 {esc(g)} 프로가 가장 많이 쓴 장비", f"{_nwhy} 아래 제품은 {esc(p['id'])}{jn(p['id'], '이', '선수')} 쓰는 장비가 아닐 수 있습니다.")
        if _oldnohand: _nu = ''   # 2026-12-29 22시: 손글 없는 옛 기록 페이지에는 '참고' 상품 상자를 넣지 않는다(고유 정보가 적은 쪽의 제휴 상자 정리, 글자 수 채우기도 아님)
        _i = body.find('id="gear"'); _i = body.find('</section>', _i) if _i > 0 else -1
        if _nu and _i > 0: body = body[:_i + 10] + _nu + body[_i + 10:]
    if 'link.coupang.com' not in body:   # 2026-12-30 01시: 버튼이 하나도 남지 않은 선수 페이지(색인 21쪽)에 '쿠팡 링크로 사면 수수료' 안내와 버튼 없는 쿠팡 조회가가 남아 사실과 맞지 않던 것 — 정리한다(oldgear·옛 기록 쪽과 같은 처리)
        body = re.sub(r'<div class="cpp">.*?</div>', '', body, flags=re.S)
        body = body.replace(' 쿠팡 값은 여기 적힌 판매점과 다를 수 있습니다. 쿠팡 링크로 사면 프로장비노트가 수수료를 받지만, 합계에 쓴 값과 대안은 수수료와 관계없이 골랐습니다.', '')
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "dateModified": NOW_ISO, "mainEntity": {"@type": "Person", "name": p['id'], "alternateName": [x for x in dict.fromkeys([nick(p), p['ko'], p['name'], p['rom']]) if x and x != p['id']], "url": ORIGIN + url(p), "description": desc[:300], "sameAs": [p["src"]]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE, "item": BASE},
            {"@type": "ListItem", "position": 2, "name": g + " 프로 장비", "item": f"{ORIGIN}{ROOT}{GAME_SHORT[p['game']]}/"},
            {"@type": "ListItem", "position": 3, "name": p['id'] + " 장비", "item": ORIGIN + url(p)}]}]
    if faq_ld: ld.append(faq_ld)
    write(url(p), shell(title, desc, url(p), body, ld=ld, keywords=keys, noindex=not index_worthy(p), more=False))   # 선수 페이지: 사이트 공통 '더 둘러보기'(퀴즈·크기·비교) 대신 맨 아래 '더 보기' 한 줄

def rank_panels(ps, slots):
    tot = len(ps)
    return ''.join(f"<div class='panel'><h3>{ICON[k]}{l}</h3>{bars(gear_counts(ps, k), tot, k)}</div>" for k, l in slots)

KR_NOTE = {'pubg': f" 한국 선수는 <a href='{ROOT}report/pubg-pro-gear-list/'><b>헤븐·살루트·피오·이노닉스 등 8명의 감도 비교표</b></a>에 따로 정리했습니다."}
KR_DESC = {'pubg': ' 헤븐·살루트·피오·이노닉스 등 한국 선수 감도 비교표 연결.'}
def game_page(gk, ps):
    g = GAMES[gk]
    kr = sorted([p for p in ps if p['kr']], key=lambda p: (p['date'], p['id'].lower()), reverse=True)
    act = sorted([p for p in ps if not p['kr'] and p['status'].lower() == 'active'], key=lambda p: p['id'].lower())
    tot = len(ps)
    # 2026-12-24 21시(판매·정확성): 순위를 옛 기록까지 섞은 '페이지 있는 선수' 대신 최근 기록으로 센다(순위 페이지와 같은 기준). 최근 기록이 적은 게임은 3년까지 넓히고, 그래도 적으면 예전처럼.
    n_all = sum(1 for p in ALL_PS if p['game'] == gk) or tot
    rps, rnote = ps, f"{tot}명 기준 · 정보가 있는 선수만 집계"
    for m_, need_ in ((24, 40), (36, 15)):
        L_ = [p for p in ALL_PS if p['game'] == gk and p['date'] >= _months_ago(m_)]
        if len(L_) >= need_:
            rps, rnote = L_, f"최근 {m_ // 12}년 안에 장비가 확인된 선수 {len(L_)}명 기준 · 부위마다 기록이 있는 선수만 집계"; break
    sh_ = GAME_SEARCH.get(gk, g)
    rk_links = ''.join(f"<a href='{ROOT}{GAME_SHORT[gk]}/{k}/'>{esc(sh_)} 프로 {l} 순위</a>" for k, l in SLOTS if gsp_ok(gk, k))
    rk_links = f"<div class='chips' style='margin-top:14px'>{rk_links}</div>" if rk_links else ''
    buy_top = now_used_sec(gk, [('mouse', '마우스'), ('keyboard', '키보드'), ('pad', '마우스패드')], f"{esc(sh_)} 장비, 하나씩만 고른다면", '부위마다 가장 많이 쓰는 것부터 봤습니다.', rps, '순위는 아래 집계와 같고') if rps is not ps else ''
    kr_top = f"<section class='sec' id='krtop'><div class='sec-h'><div><h2>한국 {esc(sh_)} 선수 장비</h2><p>최근 확인된 순 · 전체 {len(kr)}명</p></div><a class='more' href='{ROOT}kr/'>한국 프로 전체 →</a></div><div class='grid'>{''.join(pcard(p) for p in kr[:6])}</div></section>" if len(kr) >= 3 else ''
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / {esc(g)}</div>
<span class="tag g {GAME_CLS[gk]}" style="margin-bottom:16px">{esc(g)}</span><h1>{esc(g)} 프로 장비</h1>
<p class="lead">{esc(g)} 프로 선수 {n_all}명의 장비 기록을 모아 마우스·키보드·마우스패드·헤드셋·모니터 순위를 냈습니다.{f' 한국 선수 {len(kr)}명은 따로 모았습니다.' if len(kr) >= 3 else ''}{KR_NOTE.get(gk, '')}{(f" 공식 무게를 확인한 마우스 기준으로 {esc(g)} 프로의 평균 마우스 무게는 2024년 이후 기록 <b>{GWR[gk][0]}g</b>({GWR[gk][1]}명), 옛 기록까지 합친 전체 기간 {GW[gk][0]}g이고, 전체 기간 무선 비율은 {GW[gk][1]}%입니다(<a href='{ROOT}guide/pro-mouse-weight-analysis/'>분석 보기</a>)." if gk in GWR else f" 공식 무게를 확인한 마우스 기준으로 {esc(g)} 프로의 평균 마우스 무게는 <b>{GW[gk][0]}g</b>, 무선 비율은 {GW[gk][1]}%입니다(기록 연도가 섞인 전체 기간 평균, <a href='{ROOT}guide/pro-mouse-weight-analysis/'>분석 보기</a>).") if gk in GW else ''}{f" <a href='{ROOT}rl/camera/'>로켓 리그 프로 카메라 설정 보기 →</a>" if gk == 'rocketleague' else ''}{f" 프로 감도(eDPI) 중앙값은 <b>{edpi_med(gk):g}</b>입니다(<a href='{ROOT}{GAME_SHORT[gk]}/sens/'>{esc(g)} 프로 감도 전체 보기</a>)." if edpi_med(gk) and len(GEDPI.get(gk) or []) >= 50 else ''}</p></div></section>
<main class="wrap">{kr_top}{buy_top}<section class="sec"><div class="sec-h"><div><h2>가장 많이 쓰는 장비</h2><p>{rnote}</p></div></div><div class="rank">{rank_panels(rps, SLOTS[:3])}</div>
<div class="rank" style="margin-top:14px;grid-template-columns:repeat(2,minmax(0,1fr))">{rank_panels(rps, SLOTS[3:])}</div>{rk_links}</section>
{game_guides(ps)}{f'<section class="sec" id="kr"><div class="sec-h"><div><h2>한국 선수</h2><p>{len(kr)}명 · 최근 확인된 순</p></div></div><div class="grid">' + ''.join(pcard(p) for p in kr) + '</div></section>' if 0 < len(kr) and not kr_top else ''}{f'<section class="sec" id="kr"><div class="sec-h"><div><h2>한국 선수 더 보기</h2><p>전체 {len(kr)}명</p></div></div><div class="grid">' + ''.join(pcard(p) for p in kr[6:]) + '</div></section>' if kr_top and len(kr) > 6 else ''}
<section class="sec"><div class="sec-h"><div><h2>활동 중인 해외 선수</h2><p>{len(act)}명</p></div></div><div class="grid">{''.join(pcard(p) for p in act)}</div></section></main>"""
    path = f"{ROOT}{GAME_SHORT[gk]}/"
    write(path, shell(f"{GAME_SEARCH.get(gk, g)} 프로 장비 모음 — 마우스·키보드·패드 순위와 선수별 감도 ({SITE})", f"{g} 프로게이머 {n_all}명의 마우스·키보드·마우스패드·헤드셋·모니터 기록과 가장 많이 쓰는 장비 순위." + (f" 한국 선수 {len(kr)}명." if len(kr) >= 3 else '') + KR_DESC.get(gk, ''), path, body))

SEARCH_SVG = '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'


def game_top_grid(all_ps):
    """무신사식 상품 격자: 부위별 프로 사용 1~3위 (사진·쿠팡 링크 있는 것만)"""
    cards = []
    for k, l in SLOTS:
        n = 0
        for name, v in gear_counts(all_ps, k).most_common(15):
            if not LINKS.get(norm(name)) or not (IMGS.get(norm(name)) or IMGS.get(_simple_key(name))):
                continue
            n += 1
            g = gear_url(name)
            cards.append(f"<div class='pcard'>{img_for(name, k, 'pi')}<div class='pb'><span class='pw'>{l} {n}위</span><b>{f'<a href={chr(39)}{g}{chr(39)}>' if g else ''}{esc(prod_ko(name))}{'</a>' if g else ''}</b><span class='pn2'>프로 {v:,}명 사용{" <span class=\'bdg hot\'>프로 100명+</span>" if v >= 100 else ""}</span>{buy(name, True)}</div></div>")
            if n == 2:
                break
    return ''.join(cards)

YAW = {'valorant': .07, 'counterstrike': .022, 'overwatch': .0066, 'apexlegends': .022, 'rainbowsix': .00572958}   # 게임 감도 1일 때 카운트당 회전(도). tools/report_sens.py 와 같은 값

def sens_year(p):
    """감도를 확인한 해. 감도 날짜가 없으면 장비 날짜"""
    for d in (p['set'].get('date') or '', p['date'] or ''):
        if re.match(r'20\d\d-(0?[1-9]|1[0-2])-', d): return int(d[:4])
    return 0

def sens_cm(p): return 360 * 2.54 / (p['set']['edpi'] * YAW[p['game']])

def sens_recent(ps, g):
    """작년 이후 확인된 감도 요약. 한 바퀴 8~150cm 를 벗어난 자릿수 오류는 뺀다(데이터 리포트와 같은 기준)"""
    y = int(TODAY[:4]) - 1
    L = [p for p in ps if p['game'] == g and p['set'].get('edpi') and sens_year(p) >= y and 8 <= sens_cm(p) <= 150] if g in YAW else []
    if len(L) < 30: return None
    e, c = sorted(p['set']['edpi'] for p in L), sorted(sens_cm(p) for p in L)
    d = collections.Counter(p['set'].get('dpi') for p in L if p['set'].get('dpi')).most_common(1)[0]
    return dict(n=len(L), y=y, med=statistics.median(e), q1=e[len(e) // 4], q3=e[len(e) * 3 // 4], cm=statistics.median(c), dpi=d[0], dpi_pct=round(d[1] / len(L) * 100))

def sens_table(ps, full=False):
    rows, tot = [], 0
    for g in YAW:
        r = sens_recent(ps, g)
        if not r: continue
        tot += r['n']; nm = {'rainbowsix': '레식'}.get(g) or GAME_SEARCH.get(g, GAMES[g])
        rows.append(f"<tr><td><a href='{ROOT}{GAME_SHORT[g]}/sens/'><b>{esc(nm)}</b></a></td><td class='c'><b>{r['med']:g}</b></td>" + (f"<td class='c'>{r['q1']:g} ~ {r['q3']:g}</td>" if full else '')
                    + f"<td class='c'>{r['cm']:.0f}cm</td><td class='c'>{r['dpi']} <span class='mut'>({r['dpi_pct']}%)</span></td><td class='c'>{r['n']}명</td></tr>")
    return (f"<div class='tw'><table class='tbl'><thead><tr><th>게임</th><th>eDPI 중앙값</th>{'<th>가운데 절반</th>' if full else ''}<th>한 바퀴</th><th>많이 쓰는 DPI</th><th>선수</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>", tot) if rows else ('', 0)

def sens_people(pages, kr, n):
    """감도 날짜가 새것인 선수부터. kr=True 는 한국 선수, False 는 많이 찾는 해외 선수"""
    L = [p for p in pages if p['set'].get('dpi') and isinstance(p['set'].get('sens'), (int, float)) and p['game'] in YAW and edpi_med(p['game']) / 3 <= p['set']['edpi'] <= edpi_med(p['game']) * 3 and sens_year(p) >= 2023
         and (p['kr'] if kr else (not p['kr'] and f"{p['game']}:{p['slug'].lower()}" in FAMOUS))]
    return sorted(L, key=lambda p: (p['set'].get('date') or p['date'] or ''), reverse=True)[:n]

def home_sens(all_ps, pages):
    t, n = sens_table(ALL_PS or all_ps)
    if not t: return ''
    chips = ''.join(f"<a href='{url(p)}#sens'>{esc(nick(p) or (p['ko'] if re.search('[가-힣]', p['ko'] or '') and p['ko'] != ko_name(p) else '') or p['id'])} 감도 {p['set']['dpi']}·{p['set']['sens']:g}</a>" for p in sens_people(pages, True, 4) + sens_people(pages, False, 4))
    return (f"<section class='sec' id='prosens'><div class='sec-h'><div><h2>게임별 프로 감도</h2><p>{int(TODAY[:4]) - 1}년 이후 확인된 프로 {n}명 기준 · 한 바퀴는 360도 돌 때 마우스를 움직이는 거리</p></div><a class='more' href='{ROOT}edpi/'>내 감도와 비교 →</a></div>{t}"
            f"<div class='chips' style='margin-top:12px'>{chips}</div><div class='chips' style='margin-top:10px'><a href='{ROOT}edpi/'><b>내 감도는 프로 중 몇 %?</b></a><a href='{ROOT}sens/'><b>다른 게임 감도로 바꾸기</b></a></div></section>")

# ---- 홈 (2026-12-23 개편: ChatGPT·Gemini 토론 합의 — 겹치는 상품 구역 통합, 최근 2년 기준, 가이드 상향, 세로 8,400 → 4,500px 안팎) ----
def home_recent(k, n):
    """최근 2년 안에 확인된 프로만 센 부위별 순위. (제품, 인원) 목록과 표본 수"""
    new, _ = RECENT.split(sys.modules[__name__], ALL_PS)
    c = gear_counts(new, k)
    m = collections.Counter(); show = {}
    for name, v in c.items():   # '로지텍 PRO X …'와 'Logitech G PRO X …'처럼 표기만 다른 같은 모델은 공식 스펙 이름으로 묶음(마우스)
        sp = MSPEC.get(skey(name)) if k == 'mouse' else None
        kk = sp['name'] if sp else name
        m[kk] += v; show.setdefault(kk, kk)
    return m.most_common(n), sum(c.values())

def home_img(name):
    return (cp(name) or {}).get('i') or IMGS.get(norm(name)) or IMGS.get(_simple_key(name))

def home_name(name):
    return PRODUCT_KO.get(norm(name), '').split(',')[0].strip() or prod_ko(name)

def home_pic(name, k, now=False):
    u = home_img(name)
    return f"<img src='{esc(u)}' alt='{esc(name)}' {'fetchpriority=high' if now else 'loading=lazy'} referrerpolicy='no-referrer'>" if u else f"<img src='{ROOT}img/{k}.svg' alt='' loading='lazy'>"

def home_hero_card():
    top, tot = home_recent('mouse', 3)
    if len(top) < 3: return ''
    n0, v0 = top[0]
    rows = ''.join(f"<a href='{gear_url(n) or ROOT + 'best/mouse/'}'><i>{r}</i>{home_pic(n, 'mouse', True)}<b>{esc(home_name(n))}</b><span>{v}명</span></a>" for r, (n, v) in enumerate(top[1:], 2))
    sp = MSPEC.get(skey(n0))
    spec = ' · '.join(t for t in [f"{sp['g']:g}g" if sp.get('g') else '', sp.get('conn', ''), sp.get('shape', '')] if t) if sp else ''
    return (f"<aside class='hx-top'><div class='hx-k'>프로 마우스 1위 <em>{RECENT.since_txt(sys.modules[__name__])} 이후 {tot:,}명 집계</em></div>"
            f"<a class='hx-main' href='{gear_url(n0) or ROOT + 'best/mouse/'}'>{home_pic(n0, 'mouse', True)}<div><b>{esc(home_name(n0))}</b><span><strong>{v0}명</strong>이 사용 · {round(v0 / tot * 100)}%</span>{f'<span>{esc(spec)}</span>' if spec else ''}</div></a>"
            f"<div class='hx-rows'>{rows}</div></aside>")

def home_banners():
    B = []
    for k, t, d, u in (('mouse', '프로 마우스 순위', '게임별 1위와 용도별 추천까지', 'best/mouse/'), ('monitor', '프로 모니터 순위', '240Hz와 360Hz, 누가 더 많이 쓸까', 'best/monitor/'), ('keyboard', '자석축 키보드', '래피드 트리거가 뭔지부터', 'best/keyboard/')):
        top, _ = home_recent(k, 8)
        name = next((n for n, v in top if home_img(n)), None)
        if name: B.append(f"<a class='hx-ban' href='{ROOT}{u}'><div><b>{esc(t)}</b><span>{esc(d)}</span></div>{home_pic(name, k)}</a>")
    return "<div class='hx-bans'>" + ''.join(B) + "</div>"

def home_top_tabs():
    tabs, pans = [], []
    for i, (k, l) in enumerate(SLOTS):
        top, tot = home_recent(k, 14)
        cards = []
        for r, (n, v) in enumerate(top, 1):
            if norm(n) in DISCONTINUED: continue
            g = gear_url(n)
            cards.append(f"<div class='hx-card'><a href='{g or ROOT + 'best/' + k + '/'}'><i>{r}</i>{home_pic(n, k)}<b>{esc(home_name(n))}</b><span><strong>프로 {v}명</strong> · {round(v / tot * 100)}%</span></a>{buy(n, True)}</div>")
            if len(cards) == 5: break
        tabs.append(f"<button type='button' role='tab' aria-selected='{'true' if i == 0 else 'false'}' data-t='{k}'>{l}</button>")
        pans.append(f"<div class='hx-pan' id='hx-{k}'{'' if i == 0 else ' hidden'}><div class='hx-grid'>{''.join(cards)}</div><p class='hx-note'>{RECENT.since_txt(sys.modules[__name__])} 이후 {l}가 확인된 프로 {tot:,}명을 직접 센 숫자입니다. 판매량 순위가 아닙니다. <a href='{ROOT}best/{k}/'>프로 {l} 순위 전체 →</a></p></div>".replace('헤드셋가', '헤드셋이'))
    return f"<div class='hx-tabs' role='tablist'>{''.join(tabs)}</div>{''.join(pans)}"

def home_guides():
    cat = {'마우스': 'mouse', '키보드': 'keyboard', '마우스패드': 'pad', '헤드셋': 'headset', '모니터': 'monitor', '모니터·화면': 'monitor'}
    used = collections.Counter(); out = []
    for g in GLIST_HOME[:6]:
        k = cat.get(g['cat'], 'mouse'); pool = [n for n, v in home_recent(k, 12)[0] if home_img(n)]
        pic = home_pic(pool[used[k] % len(pool)], k) if pool else ''; used[k] += 1
        out.append(f"<a class='hx-g' href='{ROOT}guide/{g['slug']}/'><div class='hx-gp'>{pic}</div><span>{esc(g['cat'])}</span><b>{esc(g['title'])}</b></a>")
    return "<div class='hx-gs'>" + ''.join(out) + "</div>"

def home_reports(n=6):
    """첫 화면: 프로 기록을 직접 세어 쓴 최신 리포트(2026-12-23, 두 AI 공통 권고 '자체 리포트를 첫 화면에서 보이게')"""
    _kr = lambda d: bool(re.search('한국|국내|LCK|배그|오버워치', d['title']))
    ds = sorted(REPORTS, key=lambda d: d.get('date', ''), reverse=True); ds = ([d for d in ds if _kr(d)][:4] + [d for d in ds if not _kr(d)])[:n]   # 한국 독자용 글 먼저
    if not ds: return ''
    c = ''.join(f"<a class='gpost' href='{ROOT}report/{d['slug']}/'><span class='tagx'>데이터 리포트 · {esc(d.get('date', '')[5:].replace('-', '/'))}</span><b>{esc(d['title'])}</b></a>" for d in ds)
    return (f"<section class='sec' id='hxreports'><div class='sec-h'><div><h2>직접 세어 본 데이터 리포트</h2><p>프로 기록을 세어 쓴 리포트 {len(REPORTS)}편 · 집계 방법과 한계를 본문에 함께 적었습니다</p></div>"
            f"<a class='more' href='{ROOT}guide/'>전체 글 →</a></div><div class='gposts'>{c}</div></section>")

HOME_LEAD = ['korean-streamer-gear-vs-pro', 'korean-pro-gear-vs-world', 'overwatch-korean-pro-sensitivity', 'pro-rapid-trigger-keyboard-usage', 'pro-gear-generation-shift-2026', 'pro-mousepad-shift-2020-2026', 'cs-to-valorant-pro-sensitivity']
def home_lead():
    """첫 화면을 직접 조사한 글이 이끈다(2026-12-29 회장님 지시, 세 AI 합의). 요약은 리포트 본문의 desc 를 그대로 써서 숫자가 따로 놀지 않게 한다.
    돌려주는 값: (첫 화면 오른쪽 상자, 본문 첫 구역)"""
    by = {d['slug']: d for d in REPORTS}
    L = [by[x] for x in HOME_LEAD if x in by] or sorted(REPORTS, key=lambda d: d.get('date', ''), reverse=True)[:7]
    if len(L) < 3: return '', ''
    u = lambda d: f"{ROOT}report/{d['slug']}/"
    a = L[0]
    box = (f"<aside class='hx-top hx-lead1'><div class='hx-k'>직접 세어 본 리포트 <em>{esc(a.get('date', ''))}</em></div><a class='hx-la' href='{u(a)}'><b>{esc(a['title'])}</b><p>{esc(a['desc'])}</p><span>집계 방법과 표 전체 읽기 →</span></a></aside>")
    big = ''.join(f"<a class='hx-rp' href='{u(d)}'><span>{esc(d.get('date', ''))}</span><b>{esc(d['title'])}</b><p>{esc(d['desc'])}</p></a>" for d in L[1:7])
    sec = (f"<section class='sec' id='hxlead'><div class='sec-h'><div><h2>기록을 직접 세어 알아낸 것</h2><p>데이터 리포트 {len(REPORTS)}편 · 몇 명을 어떻게 셌는지와 한계를 본문에 함께 적었습니다</p></div><a class='more' href='{ROOT}guide/'>글 전체 →</a></div><div class='hx-rps'>{big}</div></section>")
    return box, sec

def home_editor():
    """편집팀이 직접 쓴 글. 숫자는 빌드할 때 센 값만 넣는다."""
    B = sys.modules[__name__]; R = lambda s: f"{ROOT}report/{s}/"; G = lambda s: f"{ROOT}guide/{s}/"
    has = lambda s: any(d['slug'] == s for d in REPORTS); link = lambda s, t: f"<a href='{R(s)}'>{t}</a>" if has(s) else t
    M, mt = kr_first.count(B, 'mouse'); np_, npro, nst = kr_first.stat(B)
    m1 = next((x for x in M if norm(x[0]) not in DISCONTINUED), None)
    p1 = (f"국내에서 마우스를 밝힌 사람 {mt}명 가운데 가장 많이 겹친 제품도 {m1[1]}명입니다. 1위라고 해서 대부분이 쓰는 것은 아니라는 뜻입니다. " if m1 and mt else '')
    return f"""<section class="sec prose" id="hxeditor"><h2>프로 장비를 그대로 따라 사기 전에</h2>
<h3>1위 제품보다 내 감도와 손 크기가 먼저입니다</h3><p>{p1}같은 마우스를 써도 감도가 다르면 필요한 패드 크기와 재질이 달라지고, 손이 작으면 가벼운 큰 마우스보다 작은 모델이 편할 수 있습니다. 먼저 <a href="{ROOT}edpi/">내 eDPI가 프로 사이에서 어디쯤인지</a> 확인하고, <a href="{ROOT}mouse-size/">손 길이에 맞는 크기</a>를 본 다음 제품을 고르는 순서를 권합니다.</p>
<h3>기록에는 날짜가 있습니다</h3><p>프로 장비 목록 중에는 몇 년 전 기록이 그대로 남아 있는 것도 있습니다. 선수는 팀을 옮기거나 후원사가 바뀌면 장비도 바꿉니다. 그래서 이 사이트는 선수마다 확인한 날짜를 적고, 순위는 최근 2년 기록만 따로 셉니다. 오래된 기록까지 섞으면 결론이 달라지는 사례는 {link('overwatch-pro-sensitivity-gear-by-role', '오버워치 역할별 집계')}에서 볼 수 있습니다. 탱커가 무거운 마우스를 쓰는 것처럼 보였지만, 실제로는 기록 연도가 오래된 탓이었습니다.</p>
<h3>후원 장비와 고른 장비는 다릅니다</h3><p>대회에서 쓰는 헤드셋이나 의자는 주최 쪽이 정하기도 하고, 스트리머 장비에는 받은 물건이 섞여 있습니다. 본인이 받았다고 밝힌 제품은 {link('korean-streamer-gear-vs-pro', '스트리머 리포트')}에서 따로 세었고, 국내 순위({npro}명의 프로와 {nst}명의 스트리머·유튜버)에서는 빼고 계산했습니다. 어떤 기록을 싣고 빼는지는 <a href="{ROOT}editorial/">편집 원칙</a>에 적었습니다.</p></section>"""

def home(all_ps, pages):
    tot = len(all_ps)
    kr = [p for p in pages if p['kr']]
    nprod = len({norm(p['gear'][k]['full']) for p in all_ps for k, _ in SLOTS if k in p['gear']})
    picks = sorted(kr, key=lambda p: (p['status'].lower() != 'active', -(int(p['date'][:4]) if p['date'][:4].isdigit() else 0), -len(p['gear'])))[:12]
    gcount = collections.Counter(p['game'] for p in all_ps)
    H_STARS, H_TOPS, H_TODAY, H_FEED = home_extra(all_ps, pages)
    H_GUIDES = ''.join(f"<a class='gpost' href='{ROOT}guide/{g['slug']}/'><span class='tagx'>{esc(g['cat'])}</span><b>{esc(g['title'])}</b></a>" for g in GLIST_HOME[:6])
    _mc = gear_counts(all_ps, 'mouse'); HM_NAME, HM_V = _mc.most_common(1)[0]; HM_N = max(1, round(HM_V / sum(_mc.values()) * 10))
    HM_KO = (PRODUCT_KO.get(norm(HM_NAME), '').split(',')[0].strip() + ' (' + HM_NAME + ')') if PRODUCT_KO.get(norm(HM_NAME)) else HM_NAME
    H_KR = f"<section class='sec' id='hxkr'><div class='sec-h'><div><h2>한국 프로</h2><p>최근 확인된 순</p></div><a class='more' href='{ROOT}kr/'>한국 선수 {len(kr)}명 →</a></div><div class='grid'>{''.join(pcard(p) for p in sorted(kr, key=lambda p: p['date'], reverse=True)[:8])}</div></section>"
    tiles = ''.join(f"<a class='gt {GAME_CLS[g]}' href='{ROOT}{GAME_SHORT[g]}/'><i></i><b>{esc(GAMES[g])}</b><span>프로 {gcount[g]}명의 장비 →</span></a>" for g in GAMES)
    _kn = kr_first.stat(sys.modules[__name__]); _KB = sys.modules[__name__]
    H_BOX, H_LEAD = home_lead()
    body = f"""<section class="hero hx-hero hx-shot"><div class="hx-sl" id="hxsl"><div class="hx-tr"><picture><source media="(max-width:860px)" srcset="{ROOT}img/hero-gamer-m.webp" width="960" height="764"><img src="{ROOT}img/hero-gamer.webp" width="1536" height="1024" alt="검은 헤드셋을 쓰고 마우스와 키보드로 게임하는 가상 모델" fetchpriority="high" decoding="async" draggable="false"></picture><picture><source media="(max-width:860px)" data-srcset="{ROOT}img/hero-gamer2-m.webp" width="960" height="764"><img data-src="{ROOT}img/hero-gamer2.webp" width="1536" height="1024" alt="흰색 헤드셋을 쓰고 마우스와 키보드로 게임하는 가상 모델" decoding="async" draggable="false"></picture><picture><source media="(max-width:860px)" data-srcset="{ROOT}img/hero-gamer3-m.webp" width="960" height="764"><img data-src="{ROOT}img/hero-gamer3.webp" width="1536" height="1024" alt="빨간 포인트 헤드셋을 쓰고 마우스와 키보드로 게임하는 가상 모델" decoding="async" draggable="false"></picture></div></div><div class="hx-dt" id="hxdt"><button type="button" data-d="-1" aria-label="이전 사진">‹</button><i class="on"></i><i></i><i></i><button type="button" data-d="1" aria-label="다음 사진">›</button></div><div class="wrap hx-w"><div class="hx-l"><h1>한국 프로·스트리머가<br>실제로 쓰는 장비</h1>
<p class="lead on">최근 2년 안에 확인된 한국 프로 {_kn[1]}명과 국내 스트리머·유튜버 {_kn[2]}명의 장비를 먼저 보여 드립니다. 누가 언제 쓴 것인지 출처와 날짜를 함께 적었습니다. 해외 프로까지 합친 기록은 {tot:,}명입니다.</p>
<div class="search">{SEARCH_SVG}<input id="q" type="search" placeholder="선수나 장비 이름 (예: 스큐드, 지슈라2)" autocomplete="off" aria-label="선수·장비 검색"></div><div id="res"></div>
<div class="hx-go"><a href="#hxtop">국내에서 많이 쓰는 장비</a><a href="{ROOT}pad-finder/">내 감도에 맞는 마우스패드</a><a href="{ROOT}guide/gaming-mouse-guide/">마우스 고르는 법</a><a href="{ROOT}edpi/">내 감도, 프로 중 몇 %?</a><a href="{ROOT}mouse-size/">손 크기로 찾기</a></div></div>
<small class="hx-ai">사진은 AI로 만든 가상 모델이며, 특정 선수나 제품이 아닙니다</small></div></section>
<main class="wrap hx-w hx">
<div class="hx-under">{H_BOX or kr_first.hero(_KB) or home_hero_card()}</div>
{H_LEAD}
{home_editor()}
{home_sens(all_ps, pages)}
<section class="sec"><div class="sec-h"><div><h2>사기 전에 읽는 가이드</h2><p>프로 자료와 공식 스펙으로 직접 쓴 글</p></div><a class="more" href="{ROOT}guide/">가이드 전체 →</a></div>{home_guides()}</section>
<section class="sec" id="hxtop"><div class="sec-h"><div><h2>한국 프로·스트리머가 쓰는 장비</h2><p>제품을 누르면 누가 언제부터 썼는지, 스펙과 가격이 나옵니다</p></div><a class="more" href="{ROOT}kr/">한국 선수 전체 →</a></div>{kr_first.tabs(_KB)}</section>
{kr_first.banners(_KB)}
{kr_first.streamer_sec(_KB)}
{H_KR}
<section class="sec" id="favWrap" hidden><div class="sec-h"><div><h2>즐겨찾기한 선수</h2><p id="favSub">장비가 바뀌면 여기에 표시돼요</p></div></div><div class="chips" id="fav"></div></section>
<section class="sec" id="recentWrap" hidden><div class="sec-h"><div><h2>최근 본 선수</h2></div></div><div class="chips" id="recent"></div></section>
<section class="sec" id="games"><div class="sec-h"><div><h2>게임별로 보기</h2></div><a class="more" href="{ROOT}vs/">선수 1:1 비교 →</a></div><div class="hx-games"><a href='{ROOT}lol/'><b>리그 오브 레전드</b><span>LCK</span></a>{''.join(f"<a href='{ROOT}{GAME_SHORT[g]}/'><b>{esc(GAMES[g])}</b><span>{gcount[g]:,}명</span></a>" for g in kr_games())}</div></section>
{PRO_HOME}
<section class="sec"><div class="hx-two"><div><div class="sec-h"><div><h2>최근 바뀐 장비 기록</h2></div><a class="more" href="{ROOT}new/">전체 →</a></div>{H_FEED}</div><div><div class="sec-h"><div><h2>직접 해 보기</h2></div></div><div class="hx-tools"><a href="{ROOT}match/"><b>내 장비랑 같은 프로 찾기</b></a><a href="{ROOT}compare/"><b>인기 장비 1:1 비교</b></a><a href="{ROOT}sens/"><b>게임별 감도 변환기</b></a><a href="{ROOT}trend/"><b>해마다 바뀐 1위 장비</b></a><a href="{ROOT}quiz/"><b>장비 보고 프로 맞히기</b></a><a href="{ROOT}vote/"><b>이번 주 게이머 투표</b></a></div></div></div></section></main>
<script>
(()=>{{const S=document.getElementById('hxsl'),T=S.firstElementChild,D=document.getElementById('hxdt'),I=D.querySelectorAll('i'),N=I.length;let k=0,tm=0,x0=null;
const load=()=>T.querySelectorAll('[data-src],[data-srcset]').forEach(e=>{{if(e.dataset.srcset){{e.srcset=e.dataset.srcset;delete e.dataset.srcset}}if(e.dataset.src){{e.src=e.dataset.src;delete e.dataset.src}}}});
const go=n=>{{load();k=(n+N)%N;T.style.transform='translateX('+(-100*k)+'%)';I.forEach((e,i)=>e.classList.toggle('on',i===k));auto()}};
const auto=()=>{{clearTimeout(tm);if(!matchMedia('(prefers-reduced-motion: reduce)').matches)tm=setTimeout(()=>document.hidden?auto():go(k+1),4500)}};
D.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>go(k+ +b.dataset.d)));I.forEach((e,i)=>e.addEventListener('click',()=>go(i)));
S.addEventListener('pointerdown',e=>{{x0=e.clientX}});addEventListener('pointerup',e=>{{if(x0===null)return;const d=e.clientX-x0;x0=null;if(Math.abs(d)>40)go(k+(d<0?1:-1))}});addEventListener('pointercancel',()=>{{x0=null}});
addEventListener('load',()=>setTimeout(load,800));auto()}})();
document.querySelectorAll('.hx-tabs button').forEach(b=>b.addEventListener('click',()=>{{document.querySelectorAll('.hx-tabs button').forEach(x=>x.setAttribute('aria-selected',x===b));document.querySelectorAll('.hx-pan').forEach(p=>p.hidden=p.id!=='hx-'+b.dataset.t)}}));
try{{const FV=JSON.parse(localStorage.getItem('pgn_fav')||'{{}}'),FK=Object.keys(FV);if(FK.length){{document.getElementById('favWrap').hidden=false;const e_=t=>String(t).replace(/[<>&"]/g,'');
const draw_=ch=>{{document.getElementById('fav').innerHTML=FK.map(k=>'<a href="'+k+'"'+(ch[k]?' style="border-color:#ff4d5a;background:rgba(255,77,90,.15)"':'')+'>'+(ch[k]?'🔔 ':'⭐ ')+e_(FV[k].n)+' <span style=color:#8d93a0>'+e_(FV[k].g||'')+(ch[k]?' · 장비 바뀜!':'')+'</span></a>').join('');const n=Object.keys(ch).length;document.getElementById('favSub').textContent=n?('즐겨찾기한 선수 '+n+'명이 장비를 바꿨어요. 눌러서 확인하세요'):'장비가 바뀌면 여기에 표시돼요'}};draw_({{}});
fetch('{ROOT}pdata.json').then(r=>r.json()).then(D=>{{const ch={{}};const pr=D.pr||D.g||D.products||[];D.p.forEach(r=>{{const k='{ROOT}'+r[0]+'/';if(FV[k]){{const s=r[6].filter(i=>i>=0).map(i=>(pr[i]||[])[6]||'').join('|');if(s&&FV[k].s&&s!==FV[k].s)ch[k]=1}}}});draw_(ch)}}).catch(()=>{{}})}}}}catch(e){{}}
try{{const RC=JSON.parse(localStorage.getItem('pg_recent')||'[]');if(RC.length){{document.getElementById('recentWrap').hidden=false;document.getElementById('recent').innerHTML=RC.slice(0,10).map(x=>'<a href="'+x[0]+'">'+String(x[1]).replace(/[<>&"]/g,'')+' <span style=color:#8d93a0>'+String(x[2]).replace(/[<>&"]/g,'')+'</span></a>').join('')}}}}catch(e){{}}
{{const R='{ROOT}';let D=null;const q=document.getElementById('q'),out=document.getElementById('res');
const e=s=>String(s||'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
async function load(){{if(D)return D;try{{D=await (await fetch(R+'search.json')).json();}}catch(x){{D=[];}}return D;}}
q.addEventListener('input',async()=>{{const v=q.value.trim().toLowerCase();if(!v){{out.innerHTML='';return;}}const d=await load();
const m=d.filter(x=>(x[1]+' '+x[2]+' '+x[3]).toLowerCase().includes(v)).slice(0,10);
out.innerHTML=m.length?m.map(x=>`<a href="${{R+x[0]}}"><b>${{e(x[1])}}</b>${{x[3]?' <span style=color:#8d93a0>'+e(x[3])+'</span>':''}}<span class="sub" style="color:#8d93a0">${{e(x[4])}}${{x[5]?' · '+e(x[5]):''}}</span></a>`).join(''):'<a><span style="color:#8d93a0">아직 없는 선수예요</span></a>';}});}}
</script>"""
    write(ROOT, shell(f"프로게이머 장비 사이트 {SITE} — 발로란트·오버워치·배그·롤 프로 장비와 감도", f"프로게이머 {tot:,}명이 쓰는 마우스·키보드·모니터와 감도(DPI·eDPI)를 출처·날짜와 함께 모은 사이트. 게임별 프로 감도 중앙값, 장비 순위, 한국 선수 장비, 내 감도와 프로 비교.", ROOT, body,
        ld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE, "inLanguage": "ko"}))

def sens_page(ps=()):
    YG = {'valorant': 'val', 'counterstrike': 'cs', 'overwatch': 'ow', 'apexlegends': 'apex', 'quake': 'qk', 'teamfortress': 'tf2'}
    pro = {}
    for p in ps:
        st = p.get('set') or {}
        gs = YG.get(p['game'])
        if gs and page_worthy(p) and st.get('edpi') and st.get('dpi') and st.get('sens') and p['game'] in GEDPI and GEDPI[p['game']] and GEDPI[p['game']][0] <= st['edpi'] <= GEDPI[p['game']][-1]:
            pro.setdefault(gs, []).append([url(p)[len(ROOT):], disp(p), p['team'] or '', st['dpi'], st['sens'], st['edpi']])
    os.makedirs(f"{OUT}/sens", exist_ok=True)
    json.dump({'p': pro, 'e': {YG[g]: [round(x) for x in GEDPI[g]] for g in YG if len(GEDPI.get(g) or []) >= 20}, 'm': {YG[g]: [len(GEDPI[g]), edpi_med(g)] for g in YG if edpi_med(g)}}, open(f"{OUT}/sens/pros.json", 'w'), ensure_ascii=False, separators=(',', ':'))
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 감도 변환기</div><h1>FPS 감도 변환기</h1>
<p class="lead">발로란트·CS2·오버워치 2 감도를 서로 바꾸고, 마우스를 몇 cm 움직여야 한 바퀴 도는지(cm/360) 바로 계산합니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="calc"><div class="panel" style="padding:20px">
<label for="g">지금 하는 게임</label><select id="g"><option value="val">발로란트</option><option value="cs">CS2</option><option value="ow">오버워치 2</option><option value="apex">에이펙스 레전드</option><option value="qk">퀘이크</option><option value="tf2">팀 포트리스 2</option></select>
<label for="dpi">마우스 DPI</label><input id="dpi" type="number" inputmode="decimal" value="800" min="50" step="50">
<label for="sv">게임 감도</label><input id="sv" type="number" inputmode="decimal" value="0.4" min="0.001" step="0.01"></div>
<div><div class="out" id="out"></div><p class="note" style="margin-top:12px">게임별 회전 값(발로란트 0.07, CS2·에이펙스·퀘이크·TF2 0.022, 오버워치 2 0.0066)으로 계산합니다.</p></div></div></section>
<section class="sec"><div class="sec-h"><div><h2>내 감도, 프로와 비교하면</h2><p class="sub">같은 게임 프로들의 실제 eDPI 기록과 비교합니다.</p></div></div><div id="pcmp" class="panel" style="padding:18px">불러오는 중…</div></section>
<section class="sec prose"><h2>읽는 법</h2><p>cm/360은 마우스를 몇 cm 움직였을 때 캐릭터가 한 바퀴(360도) 도는지입니다. 숫자가 클수록 저감도입니다. eDPI는 DPI × 게임 감도로, 같은 게임 안에서 선수끼리 감도를 비교할 때 씁니다. 게임끼리는 cm/360으로 비교해야 합니다. <a href="{ROOT}report/pro-mouse-weight-sensitivity/">게임별 프로 감도·마우스 무게 비교</a>에서 발로란트·CS2·에이펙스·오버워치 2 프로를 나란히 볼 수 있습니다.</p></section></main>
<script>
{{const Y={{val:.07,cs:.022,ow:.0066,apex:.022,qk:.022,tf2:.022}},N={{val:'발로란트',cs:'CS2',ow:'오버워치 2',apex:'에이펙스',qk:'퀘이크',tf2:'TF2'}};let PR=null;fetch('{ROOT}sens/pros.json').then(r=>r.json()).then(j=>{{PR=j;c()}}).catch(()=>{{}});
const H=s=>String(s).replace(/[&<>"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[m]);
function pc(g,d,v){{const el=$('pcmp');if(!PR){{return}}const L=(PR.p[g]||[]);if(L.length<5||!PR.e[g]){{el.innerHTML='이 게임은 감도 기록이 있는 프로가 적어서 비교하지 않습니다.';return}}const e=d*v,E=PR.e[g],lo=E.filter(x=>x<e).length,pct=Math.round(lo/E.length*100),med=E[E.length>>1];
const near=L.map(x=>[Math.abs(Math.log(x[5]/e)),x]).sort((a,b)=>a[0]-b[0]).slice(0,6).map(a=>a[1]);
el.innerHTML=`<p>${{N[g]}} 프로 <b>${{E.length.toLocaleString()}}명</b> 중 내 감도보다 낮은 프로가 <b>${{pct}}%</b>입니다. 프로 중앙값은 eDPI <b>${{med}}</b>이고, 나는 `+(e<med*0.9?'<b>더 낮은(느린)</b> 감도':e>med*1.1?'<b>더 높은(빠른)</b> 감도':'<b>프로 평균과 비슷한</b> 감도')+`입니다.</p><div style="height:10px;background:#252a33;border-radius:6px;position:relative;margin:12px 0 18px"><div style="position:absolute;left:${{Math.min(98,pct)}}%;top:-5px;width:4px;height:20px;background:#ffd34d;border-radius:2px"></div></div><b>감도가 가장 비슷한 프로</b><div class="feed" style="margin-top:8px">`+near.map(x=>`<a href="{ROOT}${{x[0]}}"><div><b>${{H(x[1])}}</b> <span>${{x[2]?H(x[2])+' · ':''}}DPI ${{x[3]}} · 감도 ${{x[4]}} · eDPI ${{x[5]}}</span></div></a>`).join('')+`</div>`+(g!=='tf2'?`<p class="note" style="margin-top:10px"><a href="{ROOT}${{g}}/sens/">${{N[g]}} 프로 감도 전체 보기 →</a></p>`:'')}}const $=i=>document.getElementById(i);
function c(){{const g=$('g').value,d=parseFloat($('dpi').value),v=parseFloat($('sv').value);if(!(d>0&&v>0)){{$('out').innerHTML='<div><div class="k">입력 확인</div><div class="v" style="font-size:20px">DPI와 감도를 넣어 주세요</div></div>';return}}
const deg=d*v*Y[g],cm=2.54*360/deg;$('out').innerHTML=`<div><div class="k">한 바퀴 거리 (cm/360)</div><div class="v">${{cm.toFixed(1)}} cm</div></div>`+Object.keys(Y).filter(k=>k!==g).map(k=>`<div><div class="k">${{N[k]}} 감도</div><div class="v">${{(deg/(d*Y[k])).toFixed(k==='val'?3:2)}}</div></div>`).join('')+`<div><div class="k">eDPI</div><div class="v">${{Math.round(d*v)}}</div></div>`;pc(g,d,v);
try{{localStorage.setItem('pgn_sens',JSON.stringify({{g,d,v}}))}}catch(e){{}}}}
try{{const s=JSON.parse(localStorage.getItem('pgn_sens')||'null');if(s){{$('g').value=s.g;$('dpi').value=s.d;$('sv').value=s.v}}}}catch(e){{}}
['g','dpi','sv'].forEach(i=>$(i).addEventListener('input',c));c();}}
</script>"""
    write(f"{ROOT}sens/", shell(f"FPS 감도 변환기 — 발로란트 · CS2 · 오버워치 감도 변환, cm/360 계산 ({SITE})", "발로란트 감도를 CS2·오버워치 2 감도로 바꾸고 cm/360, eDPI를 바로 계산하는 무료 감도 변환기.", f"{ROOT}sens/", body))


def static_pages():
    P = {
     'about': ('사이트 소개', """<p><b>프로장비노트</b>는 프로게이머들이 실제로 쓰는 마우스, 키보드, 마우스패드, 헤드셋, 모니터와 화면 설정을 한국어로 찾아보기 쉽게 정리한 장비 정보 사이트입니다. 게임사, 대회 주최사, 팀, 선수, 장비 제조사와 관계없이 개인이 운영합니다.</p>
<h2>왜 만들었나요</h2><p>좋아하는 선수가 어떤 장비를 쓰는지 궁금해도, 관련 자료는 대부분 영어로 흩어져 있고 선수 이름도 한국에서 부르는 이름과 달라 찾기 어렵습니다. 프로장비노트는 "텐지 마우스", "마코 장비"처럼 한국 게이머가 실제로 검색하는 말로 바로 찾을 수 있게, 그리고 "그래서 나는 뭘 사야 하지?"라는 질문에 데이터로 답할 수 있게 만들었습니다.</p>
<h2>정보는 어디서 오나요</h2><p>선수 장비와 마우스 감도 정보는 e스포츠 위키 <a href="https://liquipedia.net/">Liquipedia</a>의 공개 자료(CC BY-SA 3.0)를 매일 새벽 3시에 다시 받아 정리합니다. 선수마다 원래 문서 링크와 정보 확인 날짜를 함께 표시합니다. 프로팀·대회 공식 의자처럼 Liquipedia에 없는 정보는 팀·제조사·대회의 공식 발표만 쓰고 출처를 답니다.</p>
<h2>프로장비노트가 직접 만드는 것</h2><p>장비 순위, 게임별·부위별 사용 비율, 한국 선수 모음, 해상도·주사율 통계, 비슷한 세팅 선수 찾기, 내 장비와 같은 프로 찾기, 선수 1:1 비교, 감도 변환기, 연도별 장비 트렌드, 마우스 크기·무게 비교와 손 크기 추천, 인기 장비 1:1 비교, 게임별 프로 감도 분석과 내 감도 비교, 장비 용어 사전, 오늘의 퀴즈, 주간 투표, 그리고 이 데이터를 바탕으로 직접 쓰는 <a href="GUIDE">장비 가이드</a>는 프로장비노트가 직접 계산하고 작성합니다. 장비 무게·크기·주사율 같은 스펙은 제조사 공식 페이지에서 확인한 값만 쓰고 출처를 답니다.</p>
<h2>편집 원칙</h2><p>확인된 사실만 싣고, 확인되지 않은 정보는 추측해서 채우지 않습니다. 자세한 기준은 <a href="EDITORIAL">편집 원칙</a>에 적어 두었습니다.</p>
<h2>수익과 광고</h2><p>운영비는 쿠팡 파트너스 제휴 링크와 광고로 마련합니다. 제휴 링크가 있는 페이지에는 그 사실을 표시하며, 제휴 여부는 순위와 내용에 영향을 주지 않습니다. 순위는 오직 프로들이 실제로 쓰는 인원으로 정해집니다.</p>
<h2>라이선스</h2><p>선수 장비 정보 정리본은 원 출처와 같은 <a href="https://creativecommons.org/licenses/by-sa/3.0/deed.ko" rel="license nofollow">CC BY-SA 3.0</a> 조건을 따릅니다. 원문을 그대로 옮기지 않고 한국어로 옮기며 표·요약·집계로 바꿨고(변경 사항), 원 저작자는 각 선수 페이지의 Liquipedia 문서 링크(문서 기록)에서 확인할 수 있습니다. 가이드 글은 프로장비노트가 자체 집계와 출처 확인을 거쳐 만듭니다. 만드는 방법은 <a href="/editorial/">편집 원칙</a>에 적었습니다.</p>"""),
     'editorial': ('편집 원칙', """<p>프로장비노트가 정보를 싣고 고치는 기준입니다.</p>
<h2>1. 확인된 사실만</h2><p>선수 장비는 공개 자료에 기록된 것과 선수 본인이 공개한 것(유튜브 영상 설명란, 방송, 본인 계정)만 싣습니다. 소문이나 확인되지 않은 정보는 추측해서 넣지 않습니다. 출처끼리 내용이 다르면 둘 다 적거나 싣지 않습니다. 그래서 자료가 없는 게임(예: 리그 오브 레전드 대부분 선수)은 일부러 비워 둡니다.</p>
<h2>2. 출처와 날짜 표시</h2><p>선수 페이지마다 원 자료 링크와 확인 날짜를 표시합니다. 경력, 발언, 제품 사양처럼 따로 조사한 내용에는 제조사 발표, 팀·대회 공지, 독립 리뷰, 기사 링크를 번호로 답니다. 선수는 장비를 자주 바꾸므로 날짜가 오래된 정보는 현재와 다를 수 있다는 점도 함께 알립니다.</p>
<h2>3. 순위는 숫자로만</h2><p>장비 순위와 HOT(부위별 1~3위)·인기(4~10위) 표시는 실제 프로 사용 인원으로만 정합니다. 표시는 순위 페이지와 같은 최근 2년 확인 기록으로 셉니다. 제휴나 광고 때문에 순위나 표시를 바꾸지 않습니다. "오늘 많이 보는 페이지"도 실제 조회 기록만 씁니다. 꾸며낸 조회수나 후기는 싣지 않습니다.</p>
<h2>4. 정정</h2><p>틀린 정보는 <a href="CONTACT">문의 페이지</a>로 알려 주시면 근거를 확인해 고칩니다. 원 자료(Liquipedia)가 틀린 경우에는 원 자료에도 수정이 반영되도록 안내합니다.</p>
<h2>5. 이미지</h2><p>선수 사진, 팀 로고, 게임 공식 이미지는 쓰지 않습니다. 제품 사진은 판매처(쿠팡)가 제휴 파트너에게 제공하는 상품 이미지를 쓰고, 없는 경우 프로장비노트가 직접 그린 그림을 씁니다.</p>"""),
     'privacy': ('개인정보처리방침', """<p>프로장비노트는 회원가입을 받지 않으며 이름, 연락처 같은 개인정보를 수집하지 않습니다.</p>
<h2>브라우저에 저장되는 정보</h2><p>감도 변환기·eDPI 계산기 값, 마우스 크기 추천에 넣은 손 길이, 내 장비 찾기에서 고른 장비, 최근 본 선수 목록, 즐겨찾기한 선수와 그 선수의 장비 이름(장비가 바뀌면 첫 화면에 알려 주는 용도)은 다음 방문 때 편하도록 이용자 브라우저(localStorage)에만 저장되며 서버로 보내지 않습니다. 브라우저 설정에서 언제든 지울 수 있습니다.</p>
<h2>방문 통계</h2><p>방문자 수, 유입 경로(검색엔진 이름 수준), 페이지별 조회 수, 머문 시간을 개인을 알 수 없는 숫자로만 셉니다. 이 숫자는 Google 애널리틱스에 저장되며(예전에 쓰던 별도 방문 수 집계 서비스는 지금 쓰지 않습니다), 이 사이트는 이름·IP 주소·기기 식별 정보를 저장하지 않습니다.</p>
<h2>Google 애널리틱스</h2><p>어떤 글이 도움이 되는지 알기 위해 Google 애널리틱스를 사용합니다. Google 애널리틱스는 쿠키로 방문 페이지, 머문 시간, 유입 경로, 대략적인 지역(시·도 수준), 기기·브라우저 종류, 외부 링크 클릭 같은 이용 정보를 수집하며, 이름·연락처는 수집하지 않습니다. 수집된 정보는 Google의 <a href="https://policies.google.com/privacy" rel="nofollow noopener" target="_blank">개인정보처리방침</a>에 따라 처리되며, <a href="https://tools.google.com/dlpage/gaoptout" rel="nofollow noopener" target="_blank">Google 애널리틱스 차단 부가기능</a>이나 브라우저 쿠키 설정으로 수집을 거부할 수 있습니다.</p>
<h2>광고와 쿠키</h2><p>이 사이트는 Google 애드센스 등 제3자 광고를 게재할 수 있습니다. Google을 포함한 제3자 공급업체는 쿠키를 사용해 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 게재할 수 있습니다. Google은 광고 쿠키를 사용해 이용자에게 맞춤 광고를 보여 줄 수 있으며, 이용자는 <a href="https://adssettings.google.com/" rel="nofollow noopener" target="_blank">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있습니다. 제3자 공급업체의 맞춤 광고 쿠키는 <a href="https://www.aboutads.info/choices/" rel="nofollow noopener" target="_blank">aboutads.info</a>에서도 끌 수 있습니다.</p>
<h2>제휴 링크와 상품 사진</h2><p>제품 옆의 쿠팡 버튼('쿠팡에서 가격 확인', '쿠팡 가격 보기' 등)은 쿠팡 파트너스 제휴 링크입니다. 이 링크를 통해 구매가 이루어지면 프로장비노트가 일정액의 수수료를 받으며, 구매자에게 추가 비용은 없습니다. 링크를 누르면 쿠팡의 개인정보처리방침이 적용됩니다. 상품 사진은 쿠팡 서버(coupangcdn.com 등)에서 직접 불러오므로, 사진이 있는 페이지를 열면 이용자의 브라우저가 쿠팡 서버에 접속하고 쿠팡은 일반적인 접속 정보(IP 주소·브라우저 종류 등)를 받을 수 있습니다.</p>
<h2>문의</h2><p>개인정보 관련 문의는 <a href="CONTACT">문의 페이지</a>를 이용해 주세요.</p>
<p class="sub">시행일: 2026년 12월 3일 · 개정: 2026년 12월 15일(Google 애널리틱스 추가) · 2026년 12월 28일(실제 저장 항목·버튼 이름·상품 사진 불러오기에 맞춰 고침)</p>"""),
     'terms': ('이용약관', """<p>프로장비노트는 게임사, 대회 주최사, 팀, 선수, 장비 제조사와 관계없는 비공식 팬 사이트입니다. 게임 이름과 상표는 각 권리자의 것입니다.</p>
<h2>정보의 정확성</h2><p>선수 장비 정보는 공개 자료를 정리한 것으로, 선수가 장비를 바꿨거나 원 자료가 틀렸을 수 있습니다. 구매 결정 전 제조사 정보를 함께 확인해 주세요.</p>
<h2>책임의 한계</h2><p>이 사이트의 정보를 이용해 생긴 손해에 대해 운영자는 법이 허용하는 범위에서 책임지지 않습니다.</p>"""),
     'contact': ('문의', """<p>틀린 장비 정보 제보, 빠진 선수 추가 요청, 기능 제안, 제휴 문의는 아래로 보내 주세요.</p>
<p><a class="btn" href="https://github.com/rnrwndgur124-a11y/progearnote/issues/new">문의 남기기 (GitHub)</a></p>
<p class="sub">장비 제보 때는 선수 이름과 근거(방송 화면, 선수 SNS, 공식 발표 링크)를 같이 적어 주시면 빨리 반영됩니다.</p>"""),
    }
    for k, (t, b) in P.items():
        b = b.replace('CONTACT', f'{ROOT}contact/').replace('EDITORIAL', f'{ROOT}editorial/').replace('GUIDE', f'{ROOT}guide/')
        body = f'<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / {t}</div><h1>{t}</h1></div></section><main class="wrap"><section class="sec prose">{b}</section></main>'
        write(f"{ROOT}{k}/", shell(f"{t} | {SITE}", f"{SITE} {t}", f"{ROOT}{k}/", body))

SLOT_KO = dict(SLOTS)
SLOT_OF = {}
SLOT_KW = {'mouse': '게이밍 마우스 추천, 프로게이머 마우스, 프로들이 쓰는 마우스, 무선 마우스', 'keyboard': '게이밍 키보드 추천, 프로게이머 키보드, 래피드 트리거 키보드, 텐키리스',
  'pad': '마우스패드 추천, 프로게이머 마우스패드, 게이밍 패드', 'headset': '게이밍 헤드셋 추천, 프로게이머 헤드셋, FPS 헤드셋', 'monitor': '게이밍 모니터 추천, 프로게이머 모니터, 240Hz 모니터, 360Hz 모니터'}

def faq(qas):
    html_ = "<section class='sec faq'><div class='sec-h'><div><h2>자주 묻는 질문</h2></div></div>" + ''.join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in qas) + "</section>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in qas]}
    return html_, ld

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": ORIGIN + u} for i, (n, u) in enumerate(items, 1)]}

def rank_table(c, n=30, show_ko=True, buy_n=10):
    # 구매 버튼은 순위 위쪽 buy_n개만(2026-12-23): 순위표는 정보가 먼저, 나머지는 제품 페이지에서 산다. 브랜드 페이지는 0개.
    rows = []
    for i, (name, v) in enumerate(c.most_common(n), 1):
        ko = prod_ko(name)
        rows.append(f"<tr><td class='n'>{i}</td><td><div class='rt'>{img_for(name, SLOT_OF.get(norm(name), 'mouse'), 'rimg')}<div>{glink(name)} {badge(name)}{f'<div class=sub style=color:var(--mut);font-size:12.5px>{esc(ko)}</div>' if show_ko and ko != name else ''}</div></div></td><td class='c'>{v}명</td><td>{buy(name, True) if i <= buy_n else ''}</td></tr>")
    return "<div class='tw'><table class='tbl'><thead><tr><th>순위</th><th>제품</th><th>쓰는 선수</th><th></th></tr></thead><tbody>" + ''.join(rows) + "</tbody></table></div>"

GSP_OK = set()
def gsp_ok(g, k):
    return (GAME_SHORT[g], k) in GSP_OK

def slot_chips(prefix, cur):
    sh = prefix.strip('/').split('/')[-1]
    ok = lambda k: sh == 'best' or (sh, k) in GSP_OK
    return "<div class='chips'>" + ''.join(f"<a href='{prefix}{k}/'{' class=on' if k == cur else ''}>{l}</a>" for k, l in SLOTS if ok(k)) + "</div>"

PREFER_NAME = {norm('AOC AGON AG251FZ'): 'AOC AGON AG251FZ', norm('Anne Pro 2'): 'Anne Pro 2', norm('Artisan FX Hien'): 'Artisan FX Hien', norm('Artisan FX Hien Mid'): 'Artisan FX Hien Mid', norm('Artisan FX Zero Mid'): 'Artisan FX Zero Mid', norm('Artisan FX Zero XSoft'): 'Artisan FX Zero XSoft'}   # 2026-12-27 19시: 아티산 표기 통합 뒤 대표 이름이 'Ninja FX Hien'·'Hien FX MID'·'FX Zero Mid L'(크기 L만 붙은 표기)로 정해지던 것 → 공식 줄 이름(FX)+단단함만. 옛 주소는 표기 목록(alts)으로 자동 이동   # 2026-12-27 08시: 두 표기가 16건씩 같아 먼저 나온 'AOC AG251FZ'(검색 제외 주소)로 이름이 정해지던 것 — 색인돼 있던 aoc-agon-ag251fz 주소를 지킨다
def build_products(all_ps):
    groups = collections.defaultdict(list)
    names = collections.defaultdict(collections.Counter)
    for p in all_ps:
        for k, _ in SLOTS:
            g = p['gear'].get(k)
            if g and g['full'] and g['brand'] and g['model']:
                key = (k, norm(g['full']))
                groups[key].append(p); names[key][g['full']] += 1
    used = set()
    for (k, nk), users in sorted(groups.items(), key=lambda x: -len(x[1])):
        if len(users) < 4 or nk in PRODUCTS:
            continue
        nm = PREFER_NAME.get(nk) or names[(k, nk)].most_common(1)[0][0]
        sl = slug(nm)
        while sl in used: sl += '-' + k
        used.add(sl)
        PRODUCTS[nk] = {'name': nm, 'slug': sl, 'slot': k, 'users': users, 'alts': [n for n in names[(k, nk)] if n != nm]}
    for (k, nk) in groups:
        SLOT_OF.setdefault(nk, k)

_RK = {}  # 부위별 전체 순위(제품 페이지마다 다시 세지 않게 보관)
_RV = {}
import product_story
import hardness   # 아티산 단단함·세대별 기록 표(2026-12-27 22시)
def rivals_html(nm, k, users, all_ps):
    """장비 페이지용: 이 장비를 가장 많이 쓰는 게임에서 최근 2년에 같이 겨루는 제품 TOP 10 + 그 게임 글"""
    l = SLOT_KO[k]
    for g, _ in collections.Counter(p['game'] for p in users).most_common():
        if (g, k) not in _RV:
            new = [p for p in RECENT.split(sys.modules[__name__], [p for p in all_ps if p['game'] == g])[0] if p['gear'].get(k, {}).get('full')]   # 분모 = 제품 이름이 적힌 기록(손글 [[GN]] 과 같은 셈법, 2026-12-24)
            _RV[g, k] = (gear_counts(new, k), len(new)) if len(new) >= 30 else None
        if _RV[g, k]: break
    else: return ''
    c, n = _RV[g, k]
    top = [(a, v) for a, v in c.most_common(30) if RECENT.model_like(a) and v >= 2][:10]
    if len(top) < 3: return ''
    me = norm(nm); rows = ''.join(f"<tr{' style=font-weight:800' if norm(a) == me else ''}><td class='n'>{i}</td><td>{esc(a) + ' ← 지금 보는 제품' if norm(a) == me else glink(a)}</td><td>{v}명 · {v / n * 100:.1f}%</td></tr>" for i, (a, v) in enumerate(top, 1))
    mine = next((v for a, v in c.items() if norm(a) == me), 0)
    note = f"이 제품은 {mine}명입니다." if mine else "이 제품은 최근 2년에 확인된 선수가 없습니다. 지금 새로 산다면 아래 제품과 비교해 보세요."
    more = f"<div class='chips' style='margin-top:12px'>{f'<a href={ROOT}{GAME_SHORT[g]}/{k}/>{esc(GAMES[g])} 프로 {l} 전체 순위 →</a>' if gsp_ok(g, k) else ''}<a href='{ROOT}now/'>최근 2년 장비 순위 →</a></div>"
    # 2026-12-26 20시: 같은 게임·부위 리포트 카드 전부(발로란트 마우스 3장, 약 570자)가 그 게임 제품 페이지마다 똑같이 붙어 반복 문장이 됐다 → 제품마다 1장만(slug 로 고정 배정해 리포트마다 고르게 연결)
    _rs = [d for d in REPORTS if g in d['games'] and k in d.get('slots', [d['slot']])]
    # 관련성 우선(두 AI 권고): 리포트 제목·설명·본문에 이 제품 이름이 가장 많이 나오는 1편, 언급이 없으면 브랜드가 나오는 1편, 그것도 없으면 slug 로 고정 배정
    def _rel(d, w):
        t = (d.get('title', '') + ' ' + d.get('desc', '') + ' ' + re.sub(r'<[^>]+>', ' ', str(d.get('body', '')))).lower()
        return t.count(w.lower()) if w else 0
    _r1 = None
    for _w in (nm, nm.split()[0] if nm.split() else ''):
        _sc = [(_rel(d, _w), d) for d in _rs]
        _best = max(_sc, key=lambda z: z[0], default=(0, None))
        if _best[0] > 0: _r1 = _best[1]; break
    if _r1 is None and _rs: _r1 = _rs[int(hashlib.md5(slug(nm).encode('utf-8')).hexdigest(), 16) % len(_rs)]
    rc = (f"<a class='gpost' href='{ROOT}report/{_r1['slug']}/'><span class='tagx'>데이터 리포트</span><b>{esc(_r1['title'])}</b></a>" if _r1 else report_cards(g, k))
    return (f"<section class='sec'><div class='sec-h'><div><h2>요즘 {esc(CUR_NAME.get(g, GAMES[g]))} 프로가 많이 쓰는 {l} TOP {len(top)}</h2><p>최근 2년에 확인된 {n}명 기준 · {note}</p></div></div><div class='tw'><table class='tbl'><tbody>{rows}</tbody></table></div>{more}{f'<div class=gposts style=margin-top:12px>{rc}</div>' if rc else ''}</section>")

def product_page(x, pages_set, all_ps):
    nm, k, users = x['name'], x['slot'], x['users']
    l = SLOT_KO[k]; ko = prod_ko(nm); alias = PRODUCT_KO.get(norm(nm), '')
    path = f"{ROOT}gear/{x['slug']}/"
    by_game = collections.Counter(p['game'] for p in users)
    kr = [p for p in users if p['kr'] and id(p) in pages_set]
    shown = sorted([p for p in users if id(p) in pages_set], key=lambda p: (not p['kr'], p['status'].lower() != 'active', -(int(p['date'][:4]) if p['date'][:4].isdigit() else 0)))
    tot_slot = sum(1 for p in all_ps if k in p['gear'])
    share = round(len(users) / tot_slot * 100, 1) if tot_slot else 0
    if k not in _RK: _RK[k] = {n: i for i, (n, _) in enumerate(gear_counts(all_ps, k).most_common(), 1)}
    rk = _RK[k].get(nm, 0)
    pair = {}
    for k2, l2 in SLOTS:
        if k2 == k: continue
        c = gear_counts(users, k2)   # 표기(대소문자 등)만 다른 같은 제품을 합쳐서 센다
        if c: pair[l2] = c.most_common(3)
    pair_html = ''.join(f"<div class='panel'><h3>{ICON[k2]}{l2}</h3>" + ''.join(f"<div class='ri'><span class='n'>{i}</span><span class='t'>{glink(n)}</span><span class='c'>{v}명</span></div>" for i, (n, v) in enumerate(pair[l2], 1)) + "</div>" for k2, l2 in SLOTS if l2 in pair)
    _pc = pair_buy.cards(sys.modules[__name__], users, k) if prod_index_worthy(x) else ''
    pair_sec = f"<section class='sec' id='pair'><div class='sec-h'><div><h2>{esc(nm)} 쓰는 프로들이 같이 쓰는 장비</h2>{'<p>카드는 최근 2년, 아래 표는 전체 기록입니다.</p>' if _pc else ''}</div></div>{_pc}<div class='rank'>{pair_html}</div></section>" if pair_html else ''
    games_txt = ', '.join(f"{GAMES[g]} {v}명" for g, v in by_game.most_common())
    _al = alias if alias and alias.strip() != ko.strip() else ''   # 2026-12-26: '조위 FK2 (조위 FK2)는'처럼 같은 이름이 괄호에 한 번 더 나오던 17쪽
    lead = f"{esc(ko)}{f' ({esc(_al)})' if _al else ''}{jn(_al + ')' if _al else ko, '은', '제품')} 프로게이머 {len(users)}명이 쓰는 {l}입니다. 정보가 있는 프로 {tot_slot:,}명 중 {share}%로, 프로 {l} 순위 {rk}위입니다."
    qas = [(f"{ko} 쓰는 프로게이머는 몇 명인가요?", f"프로장비노트가 모은 {len(GAMES)}개 게임 프로 선수 중 {len(users)}명입니다({games_txt})."),
           (f"{ko} 쓰는 한국 프로게이머는 누구인가요?", (', '.join(disp(p) for p in kr[:12]) + (f" 등 {len(kr)}명입니다." if len(kr) > 12 else ' 입니다.')) if kr else "지금 자료에는 이 장비를 쓰는 한국 선수가 없습니다."),
           (f"{ko}와 같이 많이 쓰는 장비는?", ' / '.join(f"{l2}: {pair[l2][0][0]}" for l2 in pair) + '.' if pair else '자료가 부족합니다.')]
    fh, fld = '', None   # 2026-12-23: 위 표를 되풀이하는 문답이라 뺌
    story_html, _short = product_story.story(sys.modules[__name__], x, all_ps, l)
    if _short: lead += f" 연도별로 보면 {esc(_short)}입니다." if not _short.endswith('없음') else f" 연도별로 보면 {esc(_short[:-2].rstrip())}가 없습니다."
    _pfh = pfacts_html(x)   # 2026-12-29 21:50(두 AI 공통 1순위, 영구): 손글 분석이 있는 제품은 구매 카드를 첫 화면에서 분석 바로 아래로 내린다(버튼 수 그대로)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}best/{k}/">프로 {l} 순위</a> / {esc(nm)}</div>
<div class="phero"><div><span class="tag" style="margin-bottom:16px">{ICON[k].replace('<svg','<svg width=16 height=16 fill=none stroke=currentColor')}{l}</span><h1>{esc(nm)}</h1>{badge(nm).replace("class='bdg", "style='font-size:14px;vertical-align:middle' class='bdg")}
<p class="lead">{lead}</p>{kr_first.gear_line(sys.modules[__name__], nm, k)}{'' if _pfh else succ_card(nm, x)}
<div class="stats"><div><b>{len(users)}명</b>쓰는 프로</div><div><b>{rk}위</b>프로 {l} 순위</div>{f"<div><b>{len(kr)}명</b>한국 선수</div>" if kr else f"<div><b>{len({p_['game'] for p_ in users})}개</b>쓰는 게임</div>"}</div></div>{img_for(nm, k, 'himg')}</div></div></section>
<main class="wrap">{_pfh}{f"<section class='sec' id='buy1'>{_sc1}</section>" if (_pfh and (_sc1 := succ_card(nm, x))) else ''}{hardness.table(sys.modules[__name__], x, all_ps)}{story_html}{spec_html(nm) if k == 'mouse' else (mon_spec_html(nm) if k == 'monitor' else (kb_spec_html(nm) if k in ('keyboard', 'pad', 'headset') else ''))}{user_sens_html(nm, users) if k == 'mouse' else ''}{cmp_links(nm)}{pair_sec}{rivals_html(nm, k, users, all_ps)}<section class="sec"><div class="sec-h"><div><h2>게임별 사용자</h2>{'' if all(gsp_ok(g, k) for g in by_game) else '<p>' + esc(games_txt) + '</p>'}</div></div>
<div class="chips">{''.join(f"<a href='{ROOT}{GAME_SHORT[g]}/{k}/'>{esc(GAMES[g])} 프로 {l} 순위 · {v}명</a>" for g, v in by_game.most_common() if gsp_ok(g, k))}{brand_chip(nm)}</div></section>
<section class="sec"><div class="sec-h"><div><h2>{esc(nm)} 쓰는 프로게이머</h2><p>한국 선수 먼저 · 최근 정보 순</p></div></div>{f'<div class="grid">' + ''.join(pcard(p, GAMES[p['game']] + (' · ' + p['team'] if p['team'] else '')) for p in shown[:12]) + '</div>' if shown else "<p class='psum'>" + esc(', '.join(f"{disp(p)}({GAMES[p['game']]}{' · ' + p['team'] if p.get('team') else ''})" for p in users[:40])) + (f" 외 {len(users)-40}명" if len(users) > 40 else '') + ". 이 선수들은 아직 장비 정보가 적어 개별 페이지를 만들지 않았습니다.</p>"}
{f"<p class='note' style='margin-top:14px'>{len(users)}명 가운데 {len(shown[:12])}명입니다. 나머지는 게임별 순위 페이지에서 볼 수 있습니다.</p>" if len(users) > 12 and shown else ''}</section>
{fh}<p class="note">선수 장비 정보 출처: Liquipedia (CC BY-SA 3.0). 제품 사양과 가격은 판매처에서 확인하세요.</p></main>"""
    _nk = skey(nm)   # 2026-12-23 17시: 같은 이름의 다른 부위(예: 'Logitech G PRO' 키보드 페이지에 마우스 무게) 스펙이 제목에 붙던 오류 → 부위별로만 찾는다
    _hasspec = bool(MSPEC.get(_nk) if k == 'mouse' else (MONSPEC.get(_nk) if k == 'monitor' else KBSPEC.get(_nk) if k in ('keyboard', 'pad', 'headset') else None))
    title = f"{nm} 쓰는 프로게이머 {len(users)}명{f' — {alias.split(chr(44))[0]}' if alias else (f' — {ko}' if ko != nm else '')}{' · 스펙' if _hasspec else ''} ({SITE})"
    _ms = MSPEC.get(_nk) if k == 'mouse' else None
    if _ms and _ms.get('g'):   # "지슈라2 무게" 같은 스펙 검색용: 무게를 제목 앞에
        _kn = alias.split(chr(44))[0].strip() if alias else (ko if ko != nm else nm)
        title = f"{_kn} 무게 {_ms['g']:g}g" + (f"·크기 {_ms['l']:g}×{_ms['w']:g}mm" if _ms.get('l') and _ms.get('w') else '') + f" — 프로 {len(users)}명 사용 ({nm})"
    desc = f"{ko}{f'({_al})' if _al else ''} 쓰는 프로 선수 {len(users)}명: {games_txt}. 프로 {l} 순위 {rk}위{f', 한국 선수 {len(kr)}명' if kr else ''}, 같이 쓰는 장비."
    keys = kw(f"{nm}, {ko}", alias, f"{ko} 프로게이머, {ko} 쓰는 프로, {nm} pro, {ko} 후기, {ko} 최저가", SLOT_KW[k])
    if prod_index_worthy(x) and path not in GA_VISITED and _body_chars('<body>' + body + '</body>') < 900: THIN_PROD.add(x['slug'])   # 내용이 얇은 제품은 색인에서 뺀다
    if not prod_index_worthy(x):   # 색인에서 뺀 제품 페이지에는 구매 버튼을 두지 않는다(두 AI 공통 지적)
        body = re.sub(r"<a\b[^>]*coupang\.com[^>]*>.*?</a>", '', body, flags=re.S)
        _vn = variant_note(x)
        if _vn: body = re.sub(r'(<main[^>]*>)', lambda m: m.group(1) + _vn, body, count=1) if '<main' in body else _vn + body
    write(path, shell(title, desc, path, body, ld=[crumbs_ld([(SITE, ROOT), (f"프로 {l} 순위", f"{ROOT}best/{k}/"), (nm, path)])], keywords=keys, noindex=not prod_index_worthy(x)))
    return path

def mouse_pick3(all_ps):
    # 판매 개선(2026-12-22 23시): /best/mouse/ GA4 28일 조회 47·제휴 클릭 2(키보드 순위는 23·16). 순위표만 있고 '그래서 뭘 사나'가 없어서
    # 첫 화면에 용도별 결론 3개(최근 2년 프로 사용 수 + 공식 스펙 + 쿠팡 조회가)를 둔다. 순위·가격은 데이터에서 계산, 지어내지 않음.
    new, _ = RECENT.split(sys.modules[__name__], all_ps)
    cnt = collections.Counter()
    for p in new:
        f_ = (p['gear'].get('mouse') or {}).get('full', '')
        sp = MSPEC.get(skey(f_))
        if sp: cnt[sp['name']] += 1
    by = {x['name']: x for x in MSPEC.values()}
    ok = lambda n: norm(n) not in DISCONTINUED and LINKS.get(norm(n))
    ranked = [(n, v) for n, v in cnt.most_common() if ok(n) and v >= 3]
    picks, used = [], set()
    def take(label, why, cond):
        for n, v in ranked:
            if n not in used and cond(by[n], n):
                used.add(n); picks.append((label, why, n, v)); return
    take('가볍고 무난한 무선 대칭형', '손 모양을 가리지 않아 처음 사는 사람에게 가장 무난합니다.', lambda x, n: '대칭' in x['shape'] and x['conn'] == '무선')
    take('오른손으로 감싸 쥐는 인체공학형', '손바닥 전체를 얹는 팜 그립이나 손이 큰 편이면 이쪽이 편합니다.', lambda x, n: '인체공학' in x['shape'])
    take('10만 원 이하로 프로 장비', '같은 순위표에서 쿠팡 조회가가 10만 원 이하인 모델 중 프로가 가장 많이 쓰는 것입니다.', lambda x, n: cp(n) and int(float(cp(n)['p'])) <= 100000)
    if len(picks) < 3: return ''
    since = RECENT.since_txt(sys.modules[__name__])
    def card(label, why, n, v):
        x = by[n]
        spec = ' · '.join(t for t in [f"{x['g']:g}g", f"길이 {x['l']:g}mm" if x.get('l') else '', x['conn'], x['shape']] if t)
        return (f"<div class='gc'><div class='gc-ic'>{esc(label)}</div><div class='m'>{glink(n)}</div>"
                f"<p class='mut' style='margin:6px 0'>{since} 이후 프로 {v}명 · {esc(spec)}</p><p style='margin:0 0 8px;font-size:14px'>{esc(why)}</p>"
                + (buy_card(n) if cp(n) else buy(n)) + "</div>")
    return (f"<section class='sec' id='pick3'><div class='sec-h'><div><h2>그래서 뭘 사면 될까 — 용도별 1개씩</h2><p>{since} 이후 마우스가 확인된 프로 {sum(1 for p in new if 'mouse' in p['gear']):,}명을 세어, 모양·연결·가격 조건마다 프로 사용 인원이 가장 많은 모델을 골랐습니다(판매량 순위가 아닌 자체 집계). 무게·길이는 제조사 공식 스펙, 가격은 쿠팡 조회일 기준이며 바뀔 수 있습니다.</p></div></div>"
            f"<div class='gear'>{''.join(card(*t) for t in picks)}</div>"
            f"<p class='mut' style='font-size:13px'>손 크기에 맞는지 먼저 보고 싶다면 <a href='{ROOT}mouse-size/'>마우스 크기 비교</a>, 게임별로 다르게 보고 싶다면 아래 게임별 TOP 5를 보세요.</p></section>")

# 2026-12-29 02:30: 순위 페이지(/best/)와 브랜드 점유율 가이드가 브랜드를 다르게 합쳐(대소문자·ZOWIE/BenQ·Asus ROG) 같은 '전체 기간' 비율이 달랐음
# (모니터 조위 45%+벤큐 8% ↔ 가이드 조위(벤큐) 55.4%) → 한 함수로 같이 셈. 분모는 브랜드가 적힌 기록 수.
def brand_key(raw):
    bn_ = (raw or '').strip().lower()
    return 'zowie' if ('zowie' in bn_ or bn_ == 'benq') else 'asus' if bn_ in ('asus rog', 'rog') else bn_

def brand_counts(L, k):
    bb = collections.Counter()
    for p in L:
        x = p['gear'].get(k)
        if x and x['brand']: bb[brand_key(x['brand'])] += 1
    return bb

def brand_ko_key(n):
    return '조위(벤큐)' if n == 'zowie' else BRAND_KO.get(n, n.title())

def best_brand_chips(brands):
    # 2026-12-29: 대소문자만 다른 표기(Artisan/ARTISAN)는 첫 표기 인원만 세던 것 → 같은 브랜드 페이지로 가는 표기를 모두 더함
    agg = collections.Counter()
    for b, v in brands.items():
        k = brand_of(b)
        if k: agg[k] += v
    ch = [f"<a href='{BRAND_LINK[k][1]}'>{esc(BRAND_LINK[k][0])} · {v:,}명</a>" for k, v in agg.most_common()]
    return f"<section class='sec'><div class='sec-h'><div><h2>브랜드별로 보기</h2><p>이 장비를 쓰는 프로 수 · 브랜드 페이지에서 부위별 모델 순위</p></div></div><div class='chips'>{''.join(ch[:20])}</div></section>" if ch else ''

def best_page(k, all_ps):
    l = SLOT_KO[k]; path = f"{ROOT}best/{k}/"
    c = gear_counts(all_ps, k); tot = sum(1 for p in all_ps if k in p['gear'])
    top = c.most_common(3)
    per = ''.join(f"<div class='panel'><h3><a href='{ROOT}{GAME_SHORT[g]}/{k}/'>{esc(GAMES[g])} 프로 {l} →</a></h3>{bars(gear_counts([p for p in all_ps if p['game'] == g], k), 0, k, 5)}</div>" for g in GAMES if gsp_ok(g, k))
    brands = brand_counts(all_ps, k); _btt = sum(brands.values())
    btxt = ', '.join(f"{brand_ko_key(b)} {v / _btt * 100:.1f}%" for b, v in brands.most_common(5))
    _rb = brand_counts(RECENT.split(sys.modules[__name__], [p for p in all_ps if not prerel(p)])[0], k); _rbt = sum(_rb.values())
    rbtxt = ', '.join(f"{brand_ko_key(b)} {v / _rbt * 100:.1f}%" for b, v in _rb.most_common(3)) if _rbt >= 100 else ''
    _B = sys.modules[__name__]; _fr, _t, _rw, _o, _p = slot_pick.picks(_B, all_ps, k); _k1 = slot_pick.kname(_B, _rw[0][0])
    # 2026-12-29 01:30: FAQ(구조화 데이터 포함)가 전체 기간 1위(지슈라)를 답해 같은 페이지 첫 문단(최근 2년 1위 지슈라2)과 어긋났음 → 최근 2년을 먼저, 전체 기간은 따로 밝힘
    qas = [(f"프로게이머가 가장 많이 쓰는 {l}는?", f"{RECENT.since_txt(_B)} 이후 {_t:,}명 기준 1위는 {_rw[0][0]}({_rw[0][1]}명), 2위 {_rw[1][0]}({_rw[1][1]}명)" + (f", 3위 {_rw[2][0]}({_rw[2][1]}명)" if len(_rw) > 2 else '') + f"입니다. 2018년 기록부터 모두 더한 {tot:,}명으로 세면 1위는 {top[0][0]}({top[0][1]}명)입니다."),
           (f"프로들이 많이 쓰는 {l} 브랜드는?", (f"{RECENT.since_txt(sys.modules[__name__])} 이후 브랜드가 적힌 {_rbt:,}명 기준으로는 {rbtxt} 순입니다. " if rbtxt else '') + f"2018년 기록부터 모두 더한 전체 기간({_btt:,}명)으로는 {btxt} 순입니다."),
           (f"게임마다 프로 {l} 순위가 다른가요?", "네. 게임별 순위는 위의 게임별 상자나 게임 페이지에서 볼 수 있습니다.")]
    fh, fld = faq(qas)
    _ld = f"{RECENT.since_txt(_B)} 이후 {l}{RECENT.josa(l, '이', '가')} 확인된 프로 {_t:,}명 가운데 {_rw[0][1]}명({_rw[0][2]:.1f}%)이 쓰는 {_k1}{RECENT.josa(_k1, '이', '가')} 1위입니다. 2위는 {slot_pick.kname(_B, _rw[1][0])}({_rw[1][1]}명)입니다."
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 프로 {l} 순위</div>
<h1>프로게이머 {l} 순위 <em>TOP 30</em></h1><p class="lead on">{esc(_ld)} 예전 기록까지 모두 더하면 {tot:,}명입니다. 매일 새벽 자료를 다시 받아 갱신합니다({TODAY} 기준).</p>{slot_chips(ROOT + 'best/', k)}{f'<p style="margin-top:10px"><a href="{ROOT}mouse-size/">📏 프로 마우스 크기·무게 비교 · 내 손에 맞는 마우스 찾기 →</a></p>' if k == 'mouse' else ''}</div></section>
<main class="wrap">{kr_first.rank_sec(sys.modules[__name__], k)}{mouse_pick3(all_ps) if k == 'mouse' else slot_pick.section(sys.modules[__name__], all_ps, k, '전체', l)}{pair_buy.pad_section(sys.modules[__name__], all_ps) if k == 'pad' else ''}{RECENT.section(sys.modules[__name__], all_ps, k, '프로 ' + l)}<section class="sec"><div class="sec-h"><div><h2>전체 순위</h2><p>전체 기간 브랜드 비율(브랜드가 적힌 {_btt:,}명 기준): {esc(btxt)}</p></div></div>{rank_table(c, 30)}</section>{best_brand_chips(collections.Counter(x['brand'] for p in all_ps for x in [p['gear'].get(k)] if x and x['brand']))}
<section class="sec"><div class="sec-h"><div><h2>게임별 프로 {l} TOP 5</h2></div></div><div class="rank">{per}</div></section>{deep_slot(k)}{report_sec(k)}{fh}</main>"""
    title = f"프로게이머 {l} 순위 TOP 30 ({TODAY[:4]}) — 게이밍 {l} 추천, 1위 {_k1} ({SITE})"
    desc = f"{_ld} 발로란트·CS2·배그·오버워치·에이펙스·레식 게임별 TOP 5."
    write(path, shell(title, desc, path, body, ld=[fld, crumbs_ld([(SITE, ROOT), (f"프로 {l} 순위", path)])], keywords=kw(SLOT_KW[k], f"프로게이머 {l} 순위, {l} 순위 {TODAY[:4]}, 프로 {l}", [prod_ko(n) for n, _ in top])))
    return path

import slot_pick, pair_buy, kr_first
def game_slot_page(gk, k, ps):
    g, l = GAMES[gk], SLOT_KO[k]; gs = GAME_SEARCH.get(gk, g); path = f"{ROOT}{GAME_SHORT[gk]}/{k}/"
    c = gear_counts(ps, k); tot = sum(1 for p in ps if k in p['gear'])
    if tot < 10: return None
    top = c.most_common(3)
    users = collections.defaultdict(list)
    for p in ps:
        x = p['gear'].get(k)
        if x and x['full']: users[norm(x['full'])].append(p)
    kr_rows = ''.join(pcard(p, p['gear'][k]['full']) for p in sorted([p for p in ps if p['kr'] and k in p['gear']], key=lambda p: p['id'].lower())[:40])
    extra = ''
    if k == 'monitor':
        rr = collections.Counter(p['refresh'] + 'Hz' for p in ps if p['refresh'].isdigit())
        extra = f"<p class='note'>{esc(g)} 프로 주사율: " + ', '.join(f"{r} {v}명" for r, v in rr.most_common(4)) + f". 해상도는 <a href='{ROOT}setup/#{GAME_SHORT[gk]}'>프로 해상도 페이지</a>에서 볼 수 있습니다.</p>"
    qas = [(f"{g} 프로들이 가장 많이 쓰는 {l}는?", f"{tot}명 기준 1위 {top[0][0]}({top[0][1]}명)" + (f", 2위 {top[1][0]}({top[1][1]}명)" if len(top) > 1 else '') + (f", 3위 {top[2][0]}({top[2][1]}명)" if len(top) > 2 else '') + "입니다.")]
    fh, fld = faq(qas)
    _rec = RECENT.section(sys.modules[__name__], ps, k, f"{esc(g)} 프로 {l}", 10, esc(g))
    _fresh, _t, _rows, _out, _pr = slot_pick.picks(sys.modules[__name__], ps, k); _B = sys.modules[__name__]
    _n1 = _rows[0] if _rows else (top[0][0], top[0][1], top[0][1] / tot * 100, 0); _k1 = slot_pick.kname(_B, _n1[0])
    _g2 = f"{g}({'발로' if gk == 'valorant' else gs})" if gk == 'valorant' or gs not in g else g
    _lead = (f"{RECENT.since_txt(_B)} 이후 {l}{RECENT.josa(l, '이', '가')} 확인된 {_g2} 프로 {_t}명 가운데" if _fresh else f"{_g2} 프로 {_t}명 가운데") + f" {_n1[1]}명({_n1[2]:.1f}%)이 쓰는 {_k1}{RECENT.josa(_k1, '이', '가')} {'공동 ' if len(_rows) > 1 and _rows[1][1] == _n1[1] else ''}1위입니다."
    if len(_rows) > 1: _lead += f" {'공동 1위' if _rows[1][1] == _n1[1] else '2위'}는 {slot_pick.kname(_B, _rows[1][0])}({_rows[1][1]}명)입니다."
    if _fresh: _lead += f" 예전 기록까지 모두 더하면 {tot}명입니다."
    # 2026-12-29 13시(12:30 두 AI 토론 합의 '표본이 부족하면 상위 허브로'): 서치콘솔 노출·방문이 없고, 이 부위 기록이 모두 합쳐 30명 미만이거나
    # 1위가 2명 이하(전체 100명 미만)인 게임별 부위 순위는 게임 허브(/{게임}/)의 '가장 많이 쓰는 장비' 위 5개와 사실상 같다 → noindex,follow, 구매 버튼 없음, 허브 안내.
    _thin = AD_SAFE and path not in GSC_KEEP and path not in GA_VISITED and (tot < 30 or (_n1[1] <= 2 and tot < 100))
    _hub = (f"<p class='note' style='margin:0 0 14px'>{esc(g)}에서 {l}{RECENT.josa(l, '이', '가')} 적힌 프로 기록은 모두 {tot}명이고 1위가 {_n1[1]}명이라, 순위라고 부르기에는 표본이 작습니다. "
            f"부위별 위 5개를 한 화면에 모은 <a href='{ROOT}{GAME_SHORT[gk]}/'>{esc(g)} 프로 장비</a>나, 모든 게임을 합친 <a href='{ROOT}best/{k}/'>프로 {l} 순위</a>를 보는 편이 정확합니다. "
            f"이 페이지는 검색에 따로 올리지 않고, 기록 목록만 남겨 둡니다.</p>") if _thin else ''
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}{GAME_SHORT[gk]}/">{esc(g)}</a> / {l} 순위</div>
<span class="tag g {GAME_CLS[gk]}" style="margin-bottom:16px">{esc(g)}</span><h1>{esc(gs)} 프로 {l} 순위</h1>
<p class="lead on">{esc(_lead)}</p>{slot_chips(ROOT + GAME_SHORT[gk] + '/', k)}</div></section>
<main class="wrap">{_hub}{'' if _thin else kr_first.rank_sec(_B, k, gk)}{'' if _thin else slot_pick.section(_B, ps, k, gs, l)}{pair_buy.pad_section(_B, ps, gs) if k == 'pad' and not _thin else ''}{'' if _thin else _rec}<section class="sec">{"<div class='sec-h'><div><h2>전체 순위</h2><p>확인 날짜와 관계없이 모은 기록 전체</p></div></div>" if _rec and not _thin else ''}{extra}{rank_table(c, 25, buy_n=0 if _thin else 10)}</section>
{f"<section class='sec'><div class='sec-h'><div><h2>한국 {esc(g)} 프로의 {l}</h2></div></div><div class='grid'>{kr_rows}</div></section>" if kr_rows else ''}{f"<section class='sec'><div class='sec-h'><div><h2>이 순위를 풀어 쓴 글</h2></div></div><div class='gposts'>{report_cards(gk, k)}</div></section>" if report_cards(gk, k) else ''}{deep_slot(k)}{fh}</main>"""
    title = f"{gs} 프로 {l} 순위·추천{" " + TODAY[:4] if _fresh else ""} — 1위 {_k1}{f" {_n1[2]:.0f}%" if _n1[2] >= 10 else ""} ({SITE})"
    desc = _lead + f" 많이 쓰는 것·값싼 것·요즘 늘고 있는 것으로 나눠 가격과 함께 보여 줍니다." 
    write(path, shell(title, desc, path, body, ld=[fld, crumbs_ld([(SITE, ROOT), (g, f"{ROOT}{GAME_SHORT[gk]}/"), (f"{l} 순위", path)])], keywords=kw(f"{g} 프로 {l}, {g} {l} 추천, {g} 프로게이머 {l}", [f"{a} {l}" for a in GAME_ALIAS[gk].split(', ')], SLOT_KW[k]), noindex=_thin))
    return None if _thin else path

def setup_page(all_ps):
    path = f"{ROOT}setup/"
    secs, qas = [], []
    for gk in GAMES:
        ps = [p for p in all_ps if p['game'] == gk and not prerel(p)]   # 출시 전 기록 제외(2026-12-27 22시)
        res = collections.Counter(p['res'] for p in ps if p['res'])
        rr = collections.Counter(p['refresh'] for p in ps if p['refresh'].isdigit())
        if not res: continue
        rt = sum(res.values()); ft = sum(rr.values())
        def ratio(r):
            try:
                w, h = map(int, r.split('x')); q = w / h
                return '4:3' if abs(q - 4 / 3) < .02 else '16:9' if abs(q - 16 / 9) < .02 else '16:10' if abs(q - 1.6) < .02 else '5:4' if abs(q - 1.25) < .02 else ''
            except Exception: return ''
        rat = collections.Counter()
        for r, v in res.items(): rat[ratio(r) or '기타'] += v
        rows = ''.join(f"<tr><td class='n'>{i}</td><td>{esc(r)}</td><td>{ratio(r)}</td><td class='c'>{v}명 · {round(v / rt * 100)}%</td></tr>" for i, (r, v) in enumerate(res.most_common(8), 1))
        rrr = ' · '.join(f"{r}Hz {round(v / ft * 100)}%" for r, v in rr.most_common(5)) if ft else ''
        g = GAMES[gk]
        secs.append(f"<section class='sec' id='{GAME_SHORT[gk]}'><div class='sec-h'><div><h2>{esc(g)} 프로 해상도·주사율</h2><p>{rt}명 기준 · 비율 " + ', '.join(f"{a} {round(v / rt * 100)}%" for a, v in rat.most_common(3)) + f"</p></div>" + (f"<a class='more' href='{ROOT}{GAME_SHORT[gk]}/monitor/'>{esc(g)} 프로 모니터 →</a>" if gsp_ok(gk, 'monitor') else '') + "</div>"
                    f"<div class='tw'><table class='tbl'><thead><tr><th>순위</th><th>해상도</th><th>비율</th><th>선수</th></tr></thead><tbody>{rows}</tbody></table></div>{f'<p class=note style=margin-top:12px>주사율: {rrr}</p>' if rrr else ''}</section>")
        top = res.most_common(1)[0]
        qas.append((f"{g} 프로들은 해상도를 뭘 쓰나요?", f"{rt}명 중 {round(top[1] / rt * 100)}%가 {top[0]}{jn(top[0], '을', '해상도')} 씁니다. 4:3 비율은 {round(rat['4:3'] / rt * 100)}%입니다."))
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 프로 해상도·주사율</div><h1>프로게이머 <em>해상도·주사율</em></h1>
<p class="lead">CS2 4:3 늘린 화면(1280x960), 발로란트 1920x1080 같은 프로 선수 화면 설정을 게임별로 모았습니다. 몇 %가 어떤 해상도와 주사율을 쓰는지 바로 볼 수 있습니다.</p>
<div class="chips">{''.join(f"<a href='#{GAME_SHORT[g]}'>{esc(GAMES[g])}</a>" for g in GAMES)}</div></div></section><main class="wrap">{report_sec('monitor')}{''.join(secs)}{fh}</main>"""
    write(path, shell(f"프로게이머 해상도·주사율 — CS2 4:3, 발로란트, 배그, 오버워치 프로 화면 설정 ({SITE})", "CS2 프로 해상도(4:3 1280x960 등), 발로란트·배그·오버워치·에이펙스·레식 프로 선수 해상도와 모니터 주사율(240Hz·360Hz) 비율.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("프로 해상도·주사율", path)])], keywords="CS2 프로 해상도, 카스 4:3, CS2 4:3 해상도, 1280x960, 발로란트 프로 해상도, 배그 프로 해상도, 오버워치 프로 해상도, 프로게이머 해상도, 프로게이머 주사율, 240Hz, 360Hz, 늘린 해상도"))
    return path

def kr_sens_html(kr):
    ks = sorted([p for p in kr if (p.get('set') or {}).get('edpi') and isinstance(p['set'].get('sens'), (int, float))], key=lambda p: (p['game'], p['set']['edpi']))
    if len(ks) < 10: return ''
    tr = ''.join(f"<tr><td><a href='{url(p)}'>{esc(p['id'])}</a>{(' <span class=mut>' + esc(ko_name(p)) + '</span>') if ko_name(p) else ''}</td><td>{esc(GAMES[p['game']])}</td><td class='c'>{p['set'].get('dpi', '-')}</td><td class='c'>{p['set']['sens']:g}</td><td class='c'><b>{p['set']['edpi']:g}</b></td></tr>" for p in ks[:120])
    links = ''.join(f"<a href='{ROOT}{GAME_SHORT[g]}/sens/'>{esc(GAMES[g])} 프로 감도</a>" for g in GAMES if len(GEDPI.get(g) or []) >= 50)
    return f"<section class='sec'><div class='sec-h'><div><h2>한국 프로 감도</h2><p>{len(ks)}명 · 게임별로 eDPI 낮은 순</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>선수</th><th>게임</th><th>DPI</th><th>감도</th><th>eDPI</th></tr></thead><tbody>{tr}</tbody></table></div><div class='chips' style='margin-top:10px'>{links}</div></section>"

def kr_page(pages):
    path = f"{ROOT}kr/"
    kr = [p for p in pages if p['kr']]
    secs = []
    for gk in GAMES:
        xs = sorted([p for p in kr if p['game'] == gk], key=lambda p: (p['status'].lower() != 'active', p['id'].lower()))
        if not xs: continue
        c = gear_counts(xs, 'mouse').most_common(1)
        secs.append(f"<section class='sec'><div class='sec-h'><div><h2>한국 {esc(GAMES[gk])} 프로 장비</h2><p>{len(xs)}명{f' · 가장 많이 쓰는 마우스 {esc(c[0][0])}' if c else ''}</p></div></div><div class='grid'>{''.join(pcard(p, (ko_name(p) + ' · ' if ko_name(p) else '') + p['gear'].get('mouse', {}).get('full', '')) for p in xs)}</div></section>")
    mc = gear_counts(kr, 'mouse').most_common(10)
    # 2026-12-21 개선: 최근 기록(2025년 이후) 기준 부위별 1위 + 쿠팡 카드, 게임별 인원, 한국 선수 글 연결, FAQ
    rec = [p for p in kr if (p.get('date') or '') >= '2025-01-01']
    base = rec if len(rec) >= 60 else kr
    by_g = collections.Counter(p['game'] for p in kr)
    g_txt = ', '.join(f"{GAMES[g]} {v}명" for g, v in by_g.most_common(4))
    tops = []
    for k, l in SLOTS:
        cc = gear_counts(base, k); n_ = sum(1 for p in base if k in p['gear'])
        if not cc or n_ < 15: continue
        nm, v = cc.most_common(1)[0]
        n2 = cc.most_common(2)[1] if len(cc) > 1 else None
        tops.append((k, l, nm, v, n_, n2))
    lab = '2025년 이후 장비 기록' if base is rec else '전체 장비 기록'
    _rm = gear_counts(rec, 'mouse').most_common(2) if base is not rec else []
    _rn = sum(1 for p in rec if 'mouse' in p['gear'])
    _tie = len(_rm) > 1 and _rm[0][1] == _rm[1][1]
    rec_txt = (f" 선수마다 기록 날짜가 달라 오래된 기록도 섞여 있습니다. 2025년 이후 마우스 기록이 있는 {_rn}명으로 좁히면 " + (f"{esc(_rm[0][0])}와 {esc(_rm[1][0])}가 {_rm[0][1]}명씩 공동 1위입니다." if _tie else f"마우스 1위는 {esc(_rm[0][0])}({_rm[0][1]}명)입니다.")) if _rm and _rn >= 15 else ''
    def _card(full):
        return buy_card(full) if cp(full) and norm(full) not in DISCONTINUED else buy(full)
    top_html = ''.join(f"<div class='gc'><div class='gc-ic'>{ICON[k]} 한국 프로 {l} 1위</div><div class='m'>{glink(nm)}</div><p class='mut' style='margin:6px 0'>{lab}이 있는 한국 선수 {n_}명 중 <b>{v}명({round(v * 100 / n_)}%)</b>"
                       + (f" · 2위 {esc(n2[0])} {n2[1]}명" if n2 else '') + f"</p>{_card(nm)}</div>" for k, l, nm, v, n_, n2 in tops)
    top_sec = f"<section class='sec'><div class='sec-h'><div><h2>한국 프로가 가장 많이 쓰는 장비</h2><p>{lab} 한국 선수 {len(base)}명 · 프로장비노트 집계 · 쿠팡 값은 조회일 기준</p></div></div><div class='gear'>{top_html}</div><p class='mut' style='font-size:13px;margin-top:8px'>선수 기록은 <a href='https://liquipedia.net/' rel='nofollow noopener' target='_blank'>Liquipedia</a>(CC BY-SA 3.0)를 프로장비노트가 직접 센 것입니다.{rec_txt} 팀 후원사 장비가 많아서, 사용자가 많다고 꼭 더 좋은 제품이라는 뜻은 아닙니다.</p></section>" if tops else ''
    _rep = {d['slug']: d for d in REPORTS}
    rl = [s_ for s_ in ('overwatch-korean-pro-sensitivity', 'pubg-pro-gear-list', 'lck-pro-headset-mouse', 'pro-gamer-mousepad-guide', 'valorant-mousepad-by-sensitivity', 'pro-mouse-weight-sensitivity') if s_ in _rep]
    rcards = ''.join(f"<a class='gpost' href='{ROOT}report/{s_}/'><span class='tagx'>데이터 리포트</span><b>{esc(_rep[s_]['title'])}</b></a>" for s_ in rl)
    rcards += f"<a class='gpost' href='{ROOT}pro/streamer/'><span class='tagx'>스트리머</span><b>한국 게임 스트리머·유튜버 장비 — 본인 영상·방송에서 확인한 목록</b></a>"
    rsec = f"<section class='sec'><div class='sec-h'><div><h2>한국 선수 장비를 풀어 쓴 글</h2><p>감도 모음·팀 후원사·마우스패드 고르기</p></div></div><div class='gposts'>{rcards}</div></section>"
    qas = []
    if tops:
        t0 = tops[0]
        qas.append(("한국 프로게이머가 가장 많이 쓰는 마우스는?", f"{lab}이 있는 한국 프로 {t0[4]}명 중 {esc(t0[2])}{jn(t0[2], '을', '제품')} 쓰는 선수가 {t0[3]}명({round(t0[3] * 100 / t0[4])}%)으로 가장 많습니다." + (f" 2위는 {esc(t0[5][0])}({t0[5][1]}명)입니다." if t0[5] else '') + rec_txt))
        _pd = [t for t in tops if t[0] == 'pad']
        if _pd: qas.append(("한국 프로는 어떤 마우스패드를 쓰나요?", f"{lab}이 있는 한국 프로 {_pd[0][4]}명 중 {esc(_pd[0][2])}{jn(_pd[0][2], '을', '제품')} 쓰는 선수가 {_pd[0][3]}명으로 가장 많습니다. 감도에 맞는 크기 고르는 법은 <a href='{ROOT}report/pro-gamer-mousepad-guide/'>프로게이머 마우스패드 TOP 10</a>에 있습니다."))
    qas.append(("이 목록은 언제 기준인가요?", f"선수마다 장비 기록 날짜가 다르며, 선수 페이지마다 확인 날짜를 적었습니다. 이 페이지의 한국 선수 {len(kr)}명 중 {len(rec)}명이 2025년 이후 기록입니다. 선수 본인이 유튜브·방송에서 더 최근 장비를 밝힌 경우는 선수 페이지 첫 화면에 그 값을 씁니다."))
    fh, fld = faq(qas)
    m1 = f" 가장 많이 쓰는 마우스는 {esc(tops[0][2])}입니다." if tops else ''
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 한국 선수</div><h1>한국 프로게이머 <em>장비·감도 모음</em></h1>
<p class="lead on">한국 프로 선수 {len(kr)}명({esc(g_txt)} 등)의 마우스·키보드·패드·헤드셋·모니터와 감도. 닉네임이나 본명으로 찾을 수 있습니다.{m1}</p></div></section>
<main class="wrap">{top_sec}<section class="sec"><div class="sec-h"><div><h2>한국 프로가 많이 쓰는 마우스 TOP 10</h2><p>전체 기록 {len(kr)}명 기준</p></div></div>{rank_table(collections.Counter(dict(mc)), 10)}</section>{rsec}{kr_sens_html(kr)}{''.join(secs)}{fh}</main>"""
    t1 = f" — 마우스 1위 {tops[0][2]}" if tops else ''
    write(path, shell(f"한국 프로게이머 장비·감도 모음 {TODAY[:4]}{t1} ({SITE})", f"한국 프로게이머 {len(kr)}명 장비·감도. {g_txt}. " + (f"{lab} 기준 마우스 1위 {tops[0][2]}({tops[0][3]}명)" if tops else '') + ". 선수별 마우스·키보드·패드·헤드셋·모니터와 DPI·감도.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("한국 선수", path)])], keywords=kw("한국 프로게이머 장비, 한국 프로게이머 마우스, 한국 프로게이머 감도, 발로란트 한국 선수 장비, 오버워치 한국 선수 마우스, 프로게이머 세팅", [f"{ko_name(p)} 마우스" for p in kr if ko_name(p)][:12])))
    return path

_BSLOT = {}
def _brand_slot_rank(all_ps, k, b):
    """그 부위에서 브랜드별 사용자 수 순위 (브랜드 이름 앞부분 기준)"""
    if k not in _BSLOT:
        c = collections.Counter()
        for p in all_ps:
            x = p['gear'].get(k)
            if x and x.get('full') and x.get('brand'):
                c[re.sub(r'(?i)zowie by benq|benq zowie', 'zowie', x['brand']).strip().lower()] += 1
        _BSLOT[k] = (c, sum(c.values()))
    c, tot = _BSLOT[k]
    n = c.get(b.lower(), 0)
    if not n: return None
    rk = 1 + sum(1 for v in c.values() if v > n)
    return rk, n, tot

def _bstat(b, ul, all_ps):
    out = []
    for k, l in SLOTS:
        cc = collections.Counter({n: v for n, v in gear_counts(ul, k).items() if n.lower().startswith(b.lower())})
        if not cc: continue
        r = _brand_slot_rank(all_ps, k, b)
        out.append((k, l, cc, r))
    return out

def brand_summary(b, bk, ul, all_ps, pages_set):
    st = _bstat(b, ul, all_ps)
    if not ul: return ''
    by_game = collections.Counter(GAMES[p['game']] for p in ul)
    kr = [p for p in ul if p['kr']]
    share = round(100 * len(ul) / max(1, len(all_ps)), 1)
    lines = [f"프로장비노트가 모은 {len(GAMES)}개 게임 프로 {len(all_ps):,}명 가운데 {len(ul):,}명({share}%)이 {esc(bk)} 장비를 씁니다."]
    for k, l, cc, r in st:
        top, v = cc.most_common(1)[0]
        _j = '은' if (ord(l[-1]) - 0xAC00) % 28 else '는'
        t = f"{l}{_j} {sum(cc.values())}명이 쓰고, 가장 많이 쓰는 모델은 {glink(top)}({v}명)입니다."
        if r and r[1] >= 5 and 100 * r[1] / max(1, r[2]) >= 0.5: t += f" 정보가 있는 프로 {l} 사용자 {r[2]:,}명 중 {round(100*r[1]/max(1,r[2]),1)}%로 브랜드 순위 {r[0]}위입니다."
        lines.append(t)
    g = ', '.join(f"{n} {v}명" for n, v in by_game.most_common(5))
    lines.append(f"게임별로는 {esc(g)} 순으로 많습니다.")
    if kr:
        names = ', '.join(esc(disp(p)) for p in kr[:10])
        lines.append(f"한국 선수는 {len(kr)}명으로 {names}{' 등' if len(kr) > 10 else ''}이 있습니다.")
    else:
        lines.append("지금 자료에서는 이 브랜드를 쓰는 한국 선수가 확인되지 않습니다.")
    linked = [p for p in ul if id(p) in pages_set][:12]
    chips = ''.join(f"<a href='{url(p)}'>{esc(disp(p))} · {esc(GAMES[p['game']])}</a>" for p in linked)
    return (f"<section class='sec'><div class='sec-h'><div><h2>숫자로 보는 {esc(bk)}</h2><p>선수 장비 자료 기준 · 매일 갱신</p></div></div>"
            f"<p class='psum'>{' '.join(lines)}</p>"
            + (f"<h3 style='margin:18px 0 8px;font-size:16px'>{esc(bk)} 쓰는 선수 페이지</h3><div class='chips'>{chips}</div>" if chips else '')
            + "</section>")

def brand_faq(b, bk, ul, all_ps):
    st = _bstat(b, ul, all_ps)
    if not st: return ''
    k, l, cc, r = max(st, key=lambda x: sum(x[2].values()))
    top, v = cc.most_common(1)[0]
    kr = [p for p in ul if p['kr']]
    qas = [(f"{bk} 장비를 쓰는 프로게이머는 몇 명인가요?", f"프로장비노트 자료 기준 {len(ul):,}명입니다. 선수마다 장비가 바뀔 수 있어 매일 자료를 다시 모읍니다."),
           (f"프로가 가장 많이 쓰는 {bk} 제품은?", f"{l} 부문의 {top}로 {v}명이 씁니다."),
           (f"{bk}를 쓰는 한국 프로게이머가 있나요?", (f"{len(kr)}명입니다: " + ', '.join(disp(p) for p in kr[:8]) + (' 등.' if len(kr) > 8 else '.')) if kr else "지금 자료에는 없습니다.")]
    fh, _ = faq(qas)
    return fh + "<p class='note'>선수 장비 정보 출처: Liquipedia (CC BY-SA 3.0). 확인 날짜는 선수 페이지에 표시합니다.</p>"

BRAND_LINK = {}   # 브랜드 키(소문자) -> (한글 이름, 페이지 주소, 원래 표기) — 브랜드 페이지가 있는 것만

def brand_of(nm):
    n = (nm or '').lower()
    return next((x for x in sorted(BRAND_LINK, key=len, reverse=True) if n.startswith(x)), None)

def brand_chip(nm):
    b = brand_of(nm)
    if not b: return ''
    ko, u = BRAND_LINK[b][:2]
    return f"<a href='{u}'>{esc(ko)} 브랜드 프로 사용 순위 →</a>"

def other_brands(b):
    me = b.lower()
    # 토론 반영(12/23 00시, ChatGPT·Gemini): 44곳 전부 서로 잇지 않고 기록 많은 8곳만(나머지는 장비·순위 페이지와 점유율 글에서 들어옴)
    ch = ''.join([f"<a href='{v[1]}'>{esc(v[0])} · 장비 기록 {v[3]:,}건</a>" for k, v in sorted(BRAND_LINK.items(), key=lambda x: -x[1][3]) if k != me][:8])
    return (f"<section class='sec'><div class='sec-h'><div><h2>다른 브랜드와 비교</h2><p>기록이 많은 브랜드 8곳 · 전체 {len(BRAND_LINK)}곳은 <a href='{ROOT}guide/pro-gear-brand-share/'>브랜드 점유율 정리 글</a></p></div></div><div class='chips'>{ch}</div></section>") if ch else ''

def brand_page(b, all_ps, pages_set):
    path = f"{ROOT}brand/{slug(b)}/"
    bk = BRAND_KO.get(b.lower(), b)
    rows = []
    for k, l in SLOTS:
        c = collections.Counter({n: v for n, v in gear_counts(all_ps, k).items() if n.lower().startswith(b.lower())})
        if c: rows.append(f"<section class='sec'><div class='sec-h'><div><h2>프로가 쓰는 {esc(bk)} {l}</h2><p>{sum(c.values())}명</p></div></div>{rank_table(c, 15, False, 0)}</section>")
    ul = [p for p in all_ps if any(p['gear'][k]['full'].lower().startswith(b.lower()) for k in p['gear'] if p['gear'][k] and p['gear'][k].get('full'))]
    users = len(ul)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}guide/pro-gear-brand-share/">브랜드 점유율</a> / {esc(bk)}</div><h1>{esc(bk)} <small class=ak>{esc(b)}</small></h1>
<p class="lead">프로게이머 {users:,}명이 {esc(bk)} 장비를 하나 이상 씁니다. 프로가 많이 쓰는 {esc(bk)} 마우스·키보드·패드·헤드셋·모니터 순위입니다.</p></div></section><main class="wrap">{brand_summary(b, bk, ul, all_ps, pages_set)}{''.join(rows)}{brand_faq(b, bk, ul, all_ps)}{other_brands(b)}</main>"""
    write(path, shell(f"{bk}({b}) 쓰는 프로게이머 — 프로가 많이 쓰는 {bk} 마우스·키보드 순위 ({SITE})", f"{bk} 장비를 쓰는 프로 선수 {users:,}명. 프로게이머가 많이 쓰는 {bk} 마우스, 키보드, 마우스패드, 헤드셋, 모니터 순위.", path, body,
        ld=crumbs_ld([(SITE, ROOT), (bk, path)]), keywords=kw(f"{bk} 프로게이머, {bk} 마우스 추천, {bk} 키보드, {b} pro, {bk} 게이밍")))
    return path


FAMOUS = ['valorant:tenz', 'valorant:aspas', 'valorant:demon1', 'valorant:mako', 'valorant:stax', 'valorant:zest', 'valorant:t3xture', 'valorant:yay', 'valorant:chronicle', 'valorant:derke',
          'counterstrike:s1mple', 'counterstrike:zywoo', 'counterstrike:niko', 'counterstrike:m0nesy', 'counterstrike:ropz', 'counterstrike:twistzz', 'counterstrike:sh1ro',
          'overwatch:carpe', 'overwatch:profit', 'overwatch:lip', 'overwatch:jjonak', 'overwatch:gesture', 'apexlegends:imperialhal', 'pubg:shroud']

def write_pdata(pages):
    prods, pidx = [], {}
    rows = []
    for p in PAGES_LIST:
        g = []
        for k, _ in SLOTS:
            x = p['gear'].get(k)
            if x and x['full']:
                nk = norm(x['full'])
                if nk not in pidx:
                    pidx[nk] = len(prods)
                    pr = PRODUCTS.get(nk)
                    prods.append([x['full'], pr['slug'] if pr else '', k, prod_ko(x['full']) if prod_ko(x['full']) != x['full'] else '', PRODUCT_KO.get(nk, '')])
                g.append(pidx[nk])
            else:
                g.append(-1)
        st_ = p.get('set') or {}
        rows.append([url(p)[len(ROOT):-1], p['id'], ' '.join(x for x in [nick(p), ko_name(p)] if x), GAME_SHORT[p['game']], p['team'], 1 if p['kr'] else 0, g, p['date'], [st_.get('dpi', ''), st_.get('sens', ''), st_.get('edpi', '')] if st_.get('edpi') else 0])
    # 쓰는 선수 수
    cnt = collections.Counter(i for r in rows for i in r[6] if i >= 0)
    for i, pr in enumerate(prods): pr.append(cnt[i]); pr.append(norm(pr[0]))
    json.dump({'p': rows, 'g': prods, 'gn': {GAME_SHORT[k]: v for k, v in GAMES.items()}}, open(os.path.join(OUT, 'pdata.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

PICKER_JS = r"""
const R='/';let PD=null;const E=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function pd(){if(PD)return PD;PD=await (await fetch(R+'pdata.json')).json();return PD}
const SL=['mouse','keyboard','pad','headset','monitor'],SLK={mouse:'마우스',keyboard:'키보드',pad:'마우스패드',headset:'헤드셋',monitor:'모니터'};
function picker(inp,list,onPick){inp.addEventListener('input',()=>{const v=inp.value.trim().toLowerCase();if(!v){list.innerHTML='';list.hidden=true;return}
 const m=list._src().filter(x=>x._s.includes(v)).slice(0,30);list.hidden=!m.length;list.innerHTML=m.map((x,i)=>`<div data-i="${i}">${E(x._t)}<small>${E(x._sub||'')}</small></div>`).join('');list._m=m});
 list.addEventListener('mousedown',e=>{const d=e.target.closest('[data-i]');if(!d)return;e.preventDefault();const x=list._m[+d.dataset.i];inp.value=x._t;list.hidden=true;onPick(x)});inp.addEventListener('blur',()=>setTimeout(()=>list.hidden=true,150))}
function av(id,g){return `<span class="av g-${g}">${E((id||'?')[0].toUpperCase())}</span>`}
"""

def match_page():
    path = f"{ROOT}match/"
    fields = ''.join(f"<div class='dl'><label for='m_{k}'>{ICON[k]} 내 {l}</label><input id='m_{k}' placeholder='예: {ex}' autocomplete='off'><div class='opts' id='o_{k}' hidden></div></div>" for (k, l), ex in zip(SLOTS, ['지슈라, 바이퍼, EC2', '우팅, 헌츠맨', 'G640, 아티산', '클라우드2, 블랙샤크', '2546, 360Hz']))
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 내 장비 = 어떤 프로?</div><h1>내 장비랑 <em>같은 프로</em> 찾기</h1>
<p class="lead">지금 쓰는 마우스·키보드·패드·헤드셋·모니터를 골라 보세요. 프로 선수 {len(PAGES_LIST):,}명 중 나랑 장비가 가장 많이 겹치는 선수를 찾아 드립니다. 하나만 골라도 됩니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="tool">{fields}<p class="mut" style="margin-top:14px">고른 장비는 이 기기에만 저장돼서 다음에 와도 그대로 있어요.</p></div></section>
<section class="sec"><div class="sec-h"><div><h2 id="mh">결과</h2><p id="ms">장비를 하나 이상 고르면 바로 나와요</p></div><div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn" id="card" hidden>🖼 내 세팅 카드 만들기</button><button class="btn" id="share" hidden>결과 공유하기</button></div></div><div id="cardOut" style="margin:12px 0"></div><div class="grid" id="mr"></div></section></main>
<script>{PICKER_JS}
(async()=>{{const D=await pd();const G=D.g.map((x,i)=>({{i,_t:x[0],_sub:(x[3]&&x[3]!==x[0]?x[3]+' · ':'')+'프로 '+x[5]+'명',_s:(x[0]+' '+x[3]+' '+x[4]).toLowerCase(),slot:x[2],n:x[5]}})).sort((a,b)=>b.n-a.n);
let MY={{}};try{{MY=JSON.parse(localStorage.getItem('pg_mine')||'{{}}')}}catch(e){{}}
SL.forEach(k=>{{const inp=document.getElementById('m_'+k),l=document.getElementById('o_'+k);l._src=()=>G.filter(x=>x.slot===k);picker(inp,l,x=>{{MY[k]=x.i;save();run()}});
 if(MY[k]!=null&&D.g[MY[k]])inp.value=D.g[MY[k]][0];inp.addEventListener('change',()=>{{if(!inp.value.trim()){{delete MY[k];save();run()}}}})}});
function save(){{try{{localStorage.setItem('pg_mine',JSON.stringify(MY))}}catch(e){{}}}}
function run(){{const ks=Object.keys(MY).filter(k=>MY[k]!=null);const out=document.getElementById('mr');if(!ks.length){{out.innerHTML='';return}}
 const si=SL.reduce((o,k,i)=>(o[k]=i,o),{{}});
 const r=D.p.map(p=>({{p,m:ks.filter(k=>p[6][si[k]]===MY[k])}})).filter(x=>x.m.length).sort((a,b)=>b.m.length-a.m.length||b.p[5]-a.p[5]||(b.p[7]||'').localeCompare(a.p[7]||''));
 const best=r.length?r[0].m.length:0;document.getElementById('mh').textContent=r.length?`나랑 장비가 같은 프로 ${{r.length}}명`:'아직 같은 장비 쓰는 프로가 없어요';
 document.getElementById('ms').textContent=r.length?`최대 ${{best}}개까지 겹쳐요 (고른 ${{ks.length}}개 중)`:'다른 장비도 골라 보세요';
 out.innerHTML=r.slice(0,60).map(x=>`<a class="pc" href="${{R+x.p[0]}}/">${{av(x.p[1],x.p[3])}}<div><b>${{E(x.p[1])}}${{x.p[2]?' <small style=color:#8d93a0>'+E(x.p[2])+'</small>':''}}</b><span>${{x.m.length}}개 같음 · ${{x.m.map(k=>SLK[k]).join('·')}} · ${{E(D.gn[x.p[3]])}}</span></div></a>`).join('');
 const sh=document.getElementById('share');sh.hidden=!r.length;sh.onclick=()=>{{const t=`내 장비랑 똑같은 프로: ${{r.slice(0,3).map(x=>x.p[1]).join(', ')}} 외 ${{Math.max(0,r.length-3)}}명 🎯 너도 찾아봐`;const u=location.origin+'/match/';if(navigator.share)navigator.share({{title:'내 장비 = 어떤 프로?',text:t,url:u}}).catch(()=>{{}});else{{navigator.clipboard&&navigator.clipboard.writeText(t+' '+u);sh.textContent='복사했어요!'}}}}}}
run()}})();
(function(){{const cb=document.getElementById('card');const obs=new MutationObserver(()=>{{cb.hidden=document.getElementById('share').hidden}});obs.observe(document.getElementById('share'),{{attributes:true}});
cb.onclick=async()=>{{const D=await pd();let MY={{}};try{{MY=JSON.parse(localStorage.getItem('pg_mine')||'{{}}')}}catch(e){{}}
const SLN={{mouse:'마우스',keyboard:'키보드',pad:'마우스패드',headset:'헤드셋',monitor:'모니터'}};const ks=['mouse','keyboard','pad','headset','monitor'].filter(k=>MY[k]!=null&&D.g[MY[k]]);
const si={{mouse:0,keyboard:1,pad:2,headset:3,monitor:4}};const r=D.p.map(p=>({{p,m:ks.filter(k=>p[6][si[k]]===MY[k])}})).filter(x=>x.m.length).sort((a,b)=>b.m.length-a.m.length||b.p[5]-a.p[5]);
const tot={{}};D.p.forEach(p=>ks.forEach(k=>{{if(p[6][si[k]]>=0)tot[k]=(tot[k]||0)+1}}));
const sc=ks.length?Math.round(ks.reduce((a,k)=>a+Math.min(1,D.g[MY[k]][5]/Math.max(1,tot[k])*4),0)/ks.length*100):0;
const c=document.createElement('canvas');c.width=1080;c.height=1350;const x=c.getContext('2d');const gr=x.createLinearGradient(0,0,1080,1350);gr.addColorStop(0,'#16181f');gr.addColorStop(1,'#0a0b0e');x.fillStyle=gr;x.fillRect(0,0,1080,1350);
x.fillStyle='#ff4d5a';x.fillRect(80,90,12,70);x.fillStyle='#eceef2';x.font='bold 64px sans-serif';x.fillText('내 게이밍 세팅',120,150);
x.font='30px sans-serif';x.fillStyle='#8d93a0';x.fillText('프로 '+D.p.length.toLocaleString()+'명 장비 데이터로 분석',120,205);
let y=300;ks.forEach(k=>{{const g=D.g[MY[k]];x.fillStyle='#1d2029';x.fillRect(80,y-60,920,130);x.fillStyle='#8d93a0';x.font='28px sans-serif';x.fillText(SLN[k],120,y-15);
x.fillStyle='#eceef2';x.font='bold 40px sans-serif';let t=g[0];while(x.measureText(t).width>620&&t.length>4)t=t.slice(0,-2);x.fillText(t===g[0]?t:t+'…',120,y+38);
x.fillStyle='#7de0a8';x.font='bold 30px sans-serif';x.textAlign='right';x.fillText('프로 '+g[5]+'명 사용',970,y+38);x.textAlign='left';y+=150}});
x.fillStyle='#ff4d5a';x.font='bold 120px sans-serif';x.fillText(sc+'점',80,y+90);x.fillStyle='#eceef2';x.font='34px sans-serif';x.fillText('프로 인기 장비 점수',80,y+145);
if(r.length){{x.fillStyle='#eceef2';x.font='bold 38px sans-serif';x.fillText('가장 비슷한 프로: '+r[0].p[1]+' ('+r[0].m.length+'개 같음)',80,y+225);x.fillStyle='#8d93a0';x.font='30px sans-serif';x.fillText('나랑 장비 겹치는 프로 '+r.length.toLocaleString()+'명',80,y+275)}}
x.fillStyle='#8d93a0';x.font='30px sans-serif';x.fillText('progearnote.com/match — 너도 찾아봐',80,1290);
c.toBlob(b=>{{const u=URL.createObjectURL(b);document.getElementById('cardOut').innerHTML='<img src="'+u+'" alt="내 세팅 카드" style="max-width:100%;width:420px;border-radius:14px;display:block"><a class="btn" style="display:inline-block;margin-top:10px" download="my-setup.png" href="'+u+'">이미지 저장</a> <button class="btn" id="cardShare">공유</button>';
document.getElementById('cardShare').onclick=()=>{{const f=new File([b],'my-setup.png',{{type:'image/png'}});if(navigator.canShare&&navigator.canShare({{files:[f]}}))navigator.share({{files:[f],text:'내 게이밍 세팅 '+sc+'점 🎯 progearnote.com/match'}}).catch(()=>{{}});else{{navigator.clipboard&&navigator.clipboard.writeText('내 게이밍 세팅 '+sc+'점 🎯 https://progearnote.com/match/');document.getElementById('cardShare').textContent='링크 복사됨'}}}}}},'image/png')}}}})();</script>"""
    write(path, shell(f"내 장비랑 같은 프로게이머 찾기 — 내 마우스 쓰는 프로는? ({SITE})", "내가 쓰는 마우스·키보드·마우스패드·헤드셋·모니터를 고르면 똑같은 장비를 쓰는 프로게이머를 찾아 줍니다. 발로란트·CS2·오버워치·배그 등 프로 " + f"{len(PAGES_LIST):,}명.", path, body,
        ld=crumbs_ld([(SITE, ROOT), ("내 장비 = 어떤 프로?", path)]), keywords="내 마우스 쓰는 프로, 같은 장비 프로게이머, 프로게이머 장비 찾기, 지슈라 쓰는 프로, 바이퍼 쓰는 프로"))
    return path

def vs_page():
    path = f"{ROOT}vs/"
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 장비 비교</div><h1>프로 장비 <em>1:1 비교</em></h1>
<p class="lead">선수 두 명을 골라 마우스부터 모니터까지 나란히 비교하세요. 마코 vs 스택스, 카르페 vs 프로핏, 텐지 vs 아스파스처럼요.</p></div></section>
<main class="wrap"><section class="sec"><div class="tool vs"><div class="dl"><label for="va">선수 1</label><input id="va" placeholder="예: 마코, 카르페" autocomplete="off"><div class="opts" id="oa" hidden></div></div>
<div class="dl"><label for="vb">선수 2</label><input id="vb" placeholder="예: 스택스, 텐지" autocomplete="off"><div class="opts" id="ob" hidden></div></div></div></section>
<section class="sec"><div id="vr"></div></section>
<section class="sec"><div class="sec-h"><div><h2>많이 보는 비교</h2></div></div><div class="chips" id="pop"></div></section></main>
<script>{PICKER_JS}
(async()=>{{const D=await pd();const P=D.p.map((p,i)=>({{i,_t:p[1],_sub:(p[2]?p[2]+' · ':'')+D.gn[p[3]]+(p[4]?' · '+p[4]:''),_s:(p[1]+' '+p[2]+' '+p[4]).toLowerCase()}}));
const by=Object.fromEntries(D.p.map((p,i)=>[p[0],i]));let A=null,B=null;const q=new URLSearchParams(location.search);if(by[q.get('a')]!=null)A=by[q.get('a')];if(by[q.get('b')]!=null)B=by[q.get('b')];
const ia=document.getElementById('va'),ib=document.getElementById('vb'),oa=document.getElementById('oa'),ob=document.getElementById('ob');oa._src=ob._src=()=>P;
picker(ia,oa,x=>{{A=x.i;run()}});picker(ib,ob,x=>{{B=x.i;run()}});
const POP=[['val/mako','val/stax'],['ow/carpe','ow/profit'],['ow/lip','ow/profit'],['val/buzz','val/mako'],['val/tenz','val/aspas'],['cs/s1mple','cs/zywoo'],['cs/niko','cs/m0nesy']].filter(x=>by[x[0]]!=null&&by[x[1]]!=null);
document.getElementById('pop').innerHTML=POP.map(x=>`<a href="?a=${{x[0]}}&b=${{x[1]}}">${{E(D.p[by[x[0]]][1])}} vs ${{E(D.p[by[x[1]]][1])}}</a>`).join('');
function gl(i){{if(i<0)return '<span style=color:#5c616c>정보 없음</span>';const g=D.g[i];return g[1]?`<a href="${{R}}gear/${{g[1]}}/">${{E(g[0])}}</a>`:E(g[0])}}
function run(){{if(A!=null)ia.value=D.p[A][1];if(B!=null)ib.value=D.p[B][1];const o=document.getElementById('vr');if(A==null||B==null){{o.innerHTML='<p class=mut>두 선수를 고르면 바로 비교해 드려요.</p>';return}}
 const a=D.p[A],b=D.p[B];let same=0;const rows=SL.map((k,j)=>{{const s=a[6][j]>=0&&a[6][j]===b[6][j];if(s)same++;return `<div class="vsrow"><div class="k">${{SLK[k]}}</div><div class="${{s?'same':''}}">${{gl(a[6][j])}}</div><div class="${{s?'same':''}}">${{gl(b[6][j])}}</div></div>`}}).join('');const sv=x=>x[8]?('DPI '+x[8][0]+' · '+x[8][1]+'<div class=mut>eDPI '+x[8][2]+'</div>'):'<span class=mut>정보 없음</span>';const srow=(a[8]||b[8])?`<div class="vsrow"><div class="k">감도</div><div>${{sv(a)}}</div><div>${{sv(b)}}</div></div>`:'';
 o.innerHTML=`<div class="panel" style="padding:0"><div class="vsrow" style="background:var(--s2)"><div class="k">선수</div><div><a href="${{R+a[0]}}/"><b>${{E(a[1])}}</b></a><div class=mut>${{E(D.gn[a[3]])}}${{a[4]?' · '+E(a[4]):''}}</div></div><div><a href="${{R+b[0]}}/"><b>${{E(b[1])}}</b></a><div class=mut>${{E(D.gn[b[3]])}}${{b[4]?' · '+E(b[4]):''}}</div></div></div>${{rows}}${{srow}}</div><p class="mut" style="margin-top:12px">초록색은 두 선수가 똑같이 쓰는 장비예요. 5개 중 <b>${{same}}개</b> 같아요.</p>`;
 history.replaceState(null,'','?a='+a[0]+'&b='+b[0]);document.title=a[1]+' vs '+b[1]+' 장비 비교 ({SITE})'}}
run()}})();</script>"""
    write(path, shell(f"프로게이머 장비 비교 — 두 선수 마우스·키보드·모니터 1:1 비교 ({SITE})", "프로 선수 두 명의 마우스, 키보드, 마우스패드, 헤드셋, 모니터를 나란히 비교. 마코 vs 스택스, 카르페 vs 프로핏 등.", path, body,
        ld=crumbs_ld([(SITE, ROOT), ("장비 비교", path)]), keywords="프로게이머 장비 비교, 마코 스택스 장비, 카르페 프로핏 장비, 프로 마우스 비교"))
    return path

def recent_people(pages, n=40):
    out, seen = [], set()
    byt = {(p['game'], p['title']): p for p in pages}
    for c in CHANGES:
        p = byt.get((c['g'], c['t']))
        if p and id(p) not in seen:
            seen.add(id(p)); out.append((c['d'], p, f"{SLOT_KO[c['s']]}{jo(SLOT_KO[c['s']], '을')} {c['to']}{jn(c['to'], '로', '제품')} 바꿈"))
    dated = sorted([p for p in pages if re.match(r'^\d{4}-\d{2}-\d{2}$', p['date']) and p['date'] <= TODAY], key=lambda p: p['date'], reverse=True)
    for p in dated:
        if len(out) >= n: break
        if id(p) in seen: continue
        gk = next((k for k in ('mouse', 'keyboard', 'monitor', 'headset', 'pad') if p['gear'].get(k, {}).get('full')), None)
        if not gk: continue
        st = p.get('set') or {}
        extra = f" · eDPI {st['edpi']:g}" if st.get('edpi') and edpi_med(p['game']) else ''
        seen.add(id(p)); out.append((p['date'], p, f"장비 정보 확인 · {SLOT_KO[gk]} {p['gear'][gk]['full']}{extra}"))
    return out

def feed_html(items):
    return "<div class='feed'>" + ''.join(f"<a href='{url(p)}'>{avatar(p)}<div><b>{esc(disp(p))}</b> <span>{esc(GAMES[p['game']])}{(' · ' + esc(p['team'])) if p['team'] else ''} · {esc(t)}</span></div><time>{esc(d[5:].replace('-', '/') if d[:4] == TODAY[:4] else d[2:7].replace('-', '년 ') + '월')}</time></a>" for d, p, t in items) + "</div>"

def new_page(pages):
    path = f"{ROOT}new/"
    items = recent_people(pages, 80); _ki = recent_people([p for p in pages if p['kr']], 14)
    _kr = f"<section class='sec' id='krnew'><div class='sec-h'><div><h2>한국 선수 최근 소식</h2><p>장비를 바꿨거나 최근 정보가 확인된 한국 선수</p></div><a class='more' href='{ROOT}kr/'>한국 선수 전체 →</a></div>{feed_html(_ki)}</section>" if len(_ki) >= 5 else ''
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 최근 장비 소식</div><h1>프로들 <em>최근 장비</em> 소식</h1>
<p class="lead">장비를 바꾼 선수와 최근 장비 정보가 확인된 선수입니다. 매일 새벽 새로 확인해서 바뀐 게 있으면 맨 위에 올립니다.</p></div></section>
<main class="wrap">{_kr}<section class="sec">{"<div class='sec-h'><div><h2>전체 소식</h2><p>해외 선수까지 날짜순</p></div></div>" if _kr else ""}{feed_html([x for x in items if not x[1]['kr']] if _kr else items)}</section>{report_sec()}</main>"""
    write(path, shell(f"프로게이머 최근 장비 변경 소식 — 누가 마우스를 바꿨나 ({SITE})", "프로게이머가 최근 바꾼 마우스·키보드·모니터와 최근 확인된 장비 정보를 날짜순으로. 매일 갱신.", path, body,
        ld=crumbs_ld([(SITE, ROOT), ("최근 장비 소식", path)]), keywords="프로게이머 장비 변경, 프로 마우스 바꿈, 프로게이머 최근 장비, 장비 교체"))
    return path

def home_extra(all_ps, pages):
    byk = {f"{p['game']}:{p['id'].lower()}": p for p in pages}
    stars = [byk[k] for k in FAMOUS if k in byk]
    stars_html = "<div class='stars'>" + ''.join(f"<a href='{url(p)}'>{avatar(p)}<b>{esc(p['id'])}</b><span>{esc(nick(p) or GAMES[p['game']])}</span></a>" for p in stars) + "</div>"
    tops = []
    for k, l in SLOTS:
        c = gear_counts(all_ps, k); tot = sum(c.values()); top = c.most_common(4)
        n0, v0 = top[0]
        tops.append(f"<div class='top1'>{img_for(n0, k, 'timg')}<div class='k'>{ICON[k]}프로 {l} 1위</div><div class='n'>{glink(n0)} <span class='bdg hot'>🔥 HOT</span></div><div class='p'>{round(v0 / tot * 100)}%<small>{v0}명 사용</small></div><ol start='2'>" + ''.join(f"<li>{glink(n)} <span style='color:var(--mut2)'>{v}</span></li>" for n, v in top[1:]) + f"</ol>{buy(n0)}</div>")
    tops_html = "<div class='tops'>" + ''.join(tops) + "</div>"
    day_i = int(datetime.date.fromisoformat(TODAY).toordinal())
    pool = [p for p in pages if len(p['gear']) >= 4 and p['status'].lower() == 'active']
    tp = pool[(day_i * 7919) % len(pool)]
    today_html = f"<div class='today'>{avatar(tp)}<div><div class='mut'>오늘의 프로 · {TODAY[5:].replace('-', '/')}</div><h3><a href='{url(tp)}'>{esc(disp(tp))}</a></h3><div class='mut'>{esc(GAMES[tp['game']])}{(' · ' + esc(tp['team'])) if tp['team'] else ''}</div><ul>" + ''.join(f"<li>{ICON[k].replace('<svg', '<svg width=14 height=14')} {glink(tp['gear'][k]['full'])}</li>" for k, _ in SLOTS if k in tp['gear']) + "</ul></div></div>"
    return stars_html, tops_html, today_html, feed_html(recent_people([p for p in pages if p['kr']], 8))

def chair_page(pages):
    path = f"{ROOT}chair/"
    P = FURN['products']
    ev = ''.join(f"<div class='top1'>{fimg(e['p'], 'timg')}<div class='k'>🏆 대회 무대 의자</div><div class='n'>{esc(e['name'])}</div><div class='mut'>{esc(P[e['p']]['ko'])}</div><a class='mut' href='{esc(e['src'])}' rel='nofollow noopener' target='_blank'>공식 발표 보기 ↗</a>{fbuy(e['p'], True)}</div>" for e in FURN['events'])
    cards = []
    for k, pr in P.items():
        teams = [t for t in FURN['teams'] if t['p'] == k]
        cards.append(f"<div class='gc'>{fimg(k, 'gimg')}<div class='gc-ic'>{'🖥 책상' if pr['kind'] == 'desk' else '🪑 의자'}</div><div class='m'>{esc(pr['ko'])}</div><div class='d'>{esc(pr['name'])}</div><p class='mut' style='margin:8px 0'>{esc(pr['note'])}</p>"
                     + (f"<div class='chips' style='margin:6px 0 8px'>{''.join(f'<span class=tagx>{esc(t[chr(116)+chr(101)+chr(97)+chr(109)])}</span>' for t in teams)}</div>" if teams else '') + f"{fbuy(k)}</div>")
    byteam = {}
    for p in pages:
        t = TEAM_CHAIR.get((p['team'] or '').lower())
        if t: byteam.setdefault(t['team'], []).append(p)
    rows = ''.join(f"<tr><td><b>{esc(t['team'])}</b></td><td>{esc(P[t['p']]['ko'])}</td><td class='c'>{esc(t['year'] or '-')}</td><td><a href='{esc(t['src'])}' rel='nofollow noopener' target='_blank'>출처 ↗</a></td><td>{''.join(f'<a href={url(q)}>{esc(q[chr(105)+chr(100)])}</a> ' for q in byteam.get(t['team'], [])[:6])}</td></tr>" for t in FURN['teams'])
    qas = [("프로게이머들은 어떤 의자를 쓰나요?", "LoL 월즈·MSI·LCK와 발로란트 VCT, e스포츠 월드컵 무대에는 시크릿랩 타이탄 에보가 공식 의자로 놓입니다. 팀별로는 T1·Vitality는 시크릿랩, G2는 허먼밀러, Fnatic·NAVI·디플러스 기아는 앤다시트, 젠지·KT는 시디즈 GC PRO(2023년 발표 기준)입니다."),
           ("T1(페이커) 의자는 뭔가요?", "시크릿랩 타이탄 에보입니다. T1은 2019년부터 시크릿랩과 공식 의자 파트너이고, 2026년판 T1 에디션이 한국 공식몰에서 769,000원(2026-12-16 할인가)입니다. 크기는 레귤러와 XL 두 가지입니다."),
           ("젠지 의자는 뭔가요?", "시디즈 GC PRO입니다. 젠지와 4년 동안 함께 만들었고, 2022년부터 선수 전원이 훈련 때 썼다고 시디즈가 2023년 10월 발표했습니다. 2026년에도 후원이 이어지는지는 공개 자료로 확인하지 못했습니다."),
           ("한국 e스포츠 국가대표 의자는?", "시디즈 GC PRO입니다. 항저우 아시안게임 국가대표 연습실에 들어갔고, 2026 나고야 아시안게임용으로 GC PRO 리뉴얼이 나왔습니다."),
           ("프로들이 가장 많이 쓰는 의자 1위는?", "레이저는 2026년 4월 자사 블로그에서 이스커 V2가 ProSettings에 등록된 프로 사용 1위라고 밝혔습니다. 제조사 발표이고 인원수는 공개하지 않았습니다. 대회 무대 공식 의자로는 시크릿랩 타이탄 에보가 가장 많이 쓰입니다.")]
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 프로 의자·책상</div><h1>젠지·T1 의자와 <em>프로게이머 의자·책상</em></h1>
<p class="lead">LCK 팀과 세계 대회가 쓰는 의자를 공식 발표로 확인한 것만 적었습니다. 가격·치수 비교와 체격 계산기, 앉아 볼 수 있는 곳까지 담았습니다.</p><p class="mut">가격·후원 확인 2026-12-16</p></div></section>
<main class="wrap"><article class="guide">{CHAIR_LCK.replace('{GC}', fbuy('sidizgcpro'))}</article>{__import__('pros').kr_section(ROOT, r'^의자|책상', '국내 스트리머·유튜버의 의자·책상', '본인 영상에서 밝힌 것 · 받은 물건은 뺐어요', 8, f"<a class='more' href='{ROOT}pro/desk/'>데스크 셋업 전체 →</a>")}<section class="sec"><div class="sec-h"><div><h2>세계 대회 무대 의자</h2><p>대회 주최 쪽이 발표한 공식 의자</p></div></div><div class="tops">{ev}</div></section>
<section class="sec"><div class="sec-h"><div><h2>프로팀이 쓰는 의자·책상</h2><p>브랜드별로 어떤 팀이 쓰는지</p></div></div><div class="gear">{''.join(cards)}</div></section>
<section class="sec"><div class="sec-h"><div><h2>팀별 공식 의자 파트너</h2><p>발표 연도 기준. 후원은 해마다 바뀔 수 있어요.</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>팀</th><th>의자</th><th>발표</th><th>출처</th><th>우리 사이트 선수</th></tr></thead><tbody>{rows}</tbody></table></div></section>
{fh}<p class="note">팀 공식 의자는 팀이 후원사에게서 받아 쓰는 의자로, 선수 개인이 집에서 쓰는 의자와 다를 수 있습니다.</p><section class="sec"><div class="chips"><a href="{ROOT}pro/desk/herman-miller-aeron-vs-sidiz-t50/">허먼밀러 에어론 vs 시디즈 T50 비교</a><a href="{ROOT}pro/desk/office-chair-guide/">사무용 의자 고르는 법(발받침 계산기)</a><a href="{ROOT}pro/desk/desk-size-guide/">책상 크기 고르는 법</a></div></section></main>"""
    write(path, shell(f"젠지·T1(페이커) 의자는? LCK 팀 게이밍 의자 가격·크기 비교 ({SITE})", "젠지는 시디즈 GC PRO(회원가 71만 원부터), T1은 시크릿랩 타이탄 에보(할인가 71만 9천 원부터). 2026년 12월 공식몰 가격과 좌판 치수 비교, 키·몸무게 계산기, 앉아 볼 수 있는 PC방, LCK 10개 팀과 해외 팀 공식 의자를 출처와 함께 정리했습니다.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("프로 의자·책상", path)])], keywords="젠지 의자, LCK 의자, 시디즈 GC PRO 가격, 프로게이머 의자, 게이밍 의자 추천, 페이커 의자, T1 의자, 시크릿랩 타이탄 에보, 허먼밀러 엠바디 게이밍, 시디즈 GC PRO, 앤다시트, 레이저 이스커 V2, 프로게이머 책상, 모션 데스크, 롤드컵 의자"))
    return path

ADSENSE_PUB = 'ca-pub-7676256918707971'

def guide_stats(ps):
    S = {}
    for k, _ in SLOTS:
        c = gear_counts(ps, k); t = sum(c.values())
        S[k] = [(n, v, round(v / t * 100, 1)) for n, v in c.most_common(10)]
        S[k + '_total'] = t
    b = collections.Counter()
    for p in ps:
        x = p['gear'].get('mouse')
        if x and x['brand']: b[re.sub(r'(?i)zowie by benq|benq zowie', 'zowie', x['brand']).lower()] += 1
    t = sum(b.values()); S['mouse_brand'] = [(k, round(v / t * 100, 1)) for k, v in b.most_common(6)]
    S['edpi_meds'] = [(GAMES[g], GAME_SHORT[g], len(L), L[len(L) // 2], L[len(L) // 4], L[len(L) * 3 // 4]) for g, L in GEDPI.items() if len(L) >= 50]
    _by = collections.defaultdict(collections.Counter); _hz = collections.defaultdict(collections.Counter)
    for p in ps:
        st = p.get('set') or {}; y = (st.get('date') or '')[:4]
        if st.get('dpi') and y.isdigit() and 2018 <= int(y) <= int(TODAY[:4]):
            d = st['dpi']; _by[int(y)]['400' if d <= 450 else '800' if d <= 900 else '1600' if 1400 <= d <= 1700 else 'etc'] += 1
            h = re.sub(r'\D', '', st.get('hz', ''))
            if h: _hz[int(y)]['1000' if h == '1000' else 'hi' if h.isdigit() and int(h) > 1000 else 'lo'] += 1
    S['dpi_years'] = [(y, sum(_by[y].values()), {k: round(v / sum(_by[y].values()) * 100) for k, v in _by[y].items()}, round(_hz[y]['hi'] / max(1, sum(_hz[y].values())) * 100)) for y in sorted(_by) if sum(_by[y].values()) >= 80]
    S['zoom'] = {}
    for _g in ('valorant', 'counterstrike', 'overwatch'):
        _zc = collections.Counter()
        for p in ps:
            if p['game'] != _g: continue
            _z = _num((p.get('set') or {}).get('zoom'))
            if _z is not None and 0 < _z < 200: _zc[round(_z, 2)] += 1
        _n = sum(_zc.values())
        if _n >= 50:
            _L = sorted(v for v, c in _zc.items() for _ in range(c))
            S['zoom'][_g] = dict(name=GAMES[_g], short=GAME_SHORT[_g], n=_n, med=_L[_n // 2], q1=_L[_n // 4], q3=_L[_n * 3 // 4], top=[(v, round(c / _n * 100)) for v, c in _zc.most_common(5)])
    S['brand'] = {}
    for k, _ in SLOTS:
        bb = collections.Counter()
        for p in ps:
            x = p['gear'].get(k)
            if x and x['brand']:
                bn_ = x['brand'].strip().lower()
                bb['zowie' if ('zowie' in bn_ or bn_ == 'benq') else bn_] += 1
        tt = sum(bb.values()); S['brand'][k] = [('조위(벤큐)' if n == 'zowie' else BRAND_KO.get(n, n.title()), round(v / tt * 100, 1)) for n, v in bb.most_common(5)] if tt else []
    import datetime as _dt
    wg = collections.defaultdict(list); wy = collections.defaultdict(list); wl = collections.defaultdict(lambda: [0, 0]); wly = collections.defaultdict(lambda: [0, 0]); cov = [0, 0]
    for p in ps:
        g = p['gear'].get('mouse')
        if not (g and g['full']): continue
        cov[1] += 1
        x = MSPEC.get(skey(g['full']))
        if not x: continue
        cov[0] += 1
        y = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
        wg[p['game']].append(x['g'])
        if 2018 <= y <= int(TODAY[:4]): wy[y].append(x['g'])
        wi = 1 if x.get('conn', '').startswith('무선') else 0
        wl[p['game']][0] += wi; wl[p['game']][1] += 1
        if 2018 <= y <= int(TODAY[:4]): wly[y][0] += wi; wly[y][1] += 1
    S['mw_cov'] = round(cov[0] / max(1, cov[1]) * 100)
    for _g, _v in wg.items():
        if len(_v) >= 30: GW[_g] = (round(sum(_v) / len(_v), 1), round(wl[_g][0] / wl[_g][1] * 100), len(_v))
    S['mw_game'] = sorted([(GAMES[g], round(sum(v) / len(v), 1), len(v), round(wl[g][0] / wl[g][1] * 100)) for g, v in wg.items() if len(v) >= 30], key=lambda x: x[1])
    S['mw_year'] = [(y, round(sum(wy[y]) / len(wy[y]), 1), len(wy[y]), round(wly[y][0] / max(1, wly[y][1]) * 100)) for y in sorted(wy) if len(wy[y]) >= 30]
    # 2026-12-28 23:30: 게임별 전체 기간 평균은 기록 연도가 섞여(R6 2022년 이전 64%, 크로스파이어 1%) '최근 기록이 많은 게임이 가볍게' 나옴 → 2024년 이후 기록 평균·2022년 이전 비율을 같이 셈
    wr = collections.defaultdict(list); wo = collections.Counter(); wt = collections.Counter()
    for p in ps:
        g = p['gear'].get('mouse')
        if not (g and g['full']): continue
        x = MSPEC.get(skey(g['full']))
        if not x: continue
        y = int(p['date'][:4]) if p['date'][:4].isdigit() else 0
        wt[p['game']] += 1
        if y and y < 2022: wo[p['game']] += 1
        if y >= 2024: wr[GAMES[p['game']]].append(x['g']); GWR.setdefault(p['game'], []).append(x['g'])
    for _g in list(GWR):
        _v = GWR.pop(_g)
        if len(_v) >= 30: GWR[_g] = (round(sum(_v) / len(_v), 1), len(_v))
    S['mw_recent'] = {n: (round(sum(v) / len(v), 1), len(v)) for n, v in wr.items() if len(v) >= 30}
    S['mw_old'] = {GAMES[g]: round(wo[g] / wt[g] * 100) for g in wt if wt[g] >= 30}
    _dg = collections.defaultdict(collections.Counter)
    for p in ps:
        st = p.get('set') or {}
        if st.get('dpi') and (st.get('date') or '') >= '2025':
            d = st['dpi']; _dg[p['game']]['400' if d <= 450 else '800' if d <= 900 else '1600' if 1400 <= d <= 1700 else 'etc'] += 1
    S['dpi_game_recent'] = sorted([(GAMES[g], sum(v.values()), max((k for k in v if k != 'etc'), key=lambda k: v[k])) for g, v in _dg.items() if sum(v.values()) >= 50], key=lambda x: -x[1])
    yrs = collections.Counter(int(p['date'][:4]) for p in ps if p['date'][:4].isdigit())
    S['recent_share'] = round(sum(v for y, v in yrs.items() if y >= 2024) / max(1, sum(yrs.values())) * 100)
    kb = [p['gear']['keyboard']['full'].lower() for p in ps if 'keyboard' in p['gear']]
    S['rt_share'] = round(sum(1 for x in kb if rtkb.is_rt(x)) / len(kb) * 100)
    S['wooting_rank'] = next((i for i, (n, _, _) in enumerate(S['keyboard'], 1) if 'wooting' in n.lower()), 0)
    def res(g, r):
        c = collections.Counter(p['res'] for p in ps if p['game'] == g and p['res']); t = sum(c.values()) or 1
        return round(sum(v for k, v in c.items() if k in r) / t * 100)
    def hz(g, h):
        c = collections.Counter(p['refresh'] for p in ps if p['game'] == g and p['refresh'].isdigit()); t = sum(c.values()) or 1
        return round(sum(v for k, v in c.items() if (int(k) >= 360 if h == '360+' else k == h)) / t * 100)
    S.update(cs_43=res('counterstrike', {'1280x960', '1024x768', '1440x1080', '1600x1200', '800x600'}), cs_1280=res('counterstrike', {'1280x960'}), cs_1080=res('counterstrike', {'1920x1080'}),
             val_1080=res('valorant', {'1920x1080'}), ow_1080=res('overwatch', {'1920x1080'}), val_240=hz('valorant', '240'), cs_240=hz('counterstrike', '240'),
             val_360=hz('valorant', '360+'), cs_360=hz('counterstrike', '360+'), pubg_144=hz('pubg', '144'))
    # 2026-12-29 01:30: 고르는 법 가이드 7편이 2018~2026 전체 기간 집계만 써서 '지슈라2는 3위'·'모니터 1위 XL2546'·'키보드 브랜드 1위 로지텍'처럼
    # 순위 페이지(최근 2년)와 다른 말을 함 → 순위 페이지와 같은 사람 수(RECENT.split + 공개 전 기록 제외)로 최근 2년 값을 같이 둔다.
    gr = RECENT.split(sys.modules[__name__], [p for p in ps if not prerel(p)])[0]
    S['since_ko'] = (lambda d: f'{d.year}년 {d.month}월')(RECENT.cutoff(sys.modules[__name__]))
    for k, _ in SLOTS:
        _dn = {norm(n): n for n in gear_counts(ps, k)}   # 표기만 다른 이름은 전체 기간과 같은 이름으로
        c = collections.Counter()
        for n, v in gear_counts(gr, k).items(): c[_dn.get(norm(n), n)] += v
        t = sum(c.values())
        S[k + '_r'] = [(n, v, round(v / t * 100, 1)) for n, v in c.most_common(10)] if t >= 100 else []
        S[k + '_rt'] = t
        S[k + '_rd'] = {n: (v, round(v / t * 100, 1)) for n, v in c.items()} if t else {}
        _fc = gear_counts(ps, k); _ft = sum(_fc.values())
        S[k + '_fd'] = {n: (v, round(v / _ft * 100, 1)) for n, v in _fc.items()} if _ft else {}
    def _brands(L, k):
        bb = brand_counts(L, k); tt = sum(bb.values()); ko = brand_ko_key
        return ([(ko(n), round(v / tt * 100, 1)) for n, v in bb.most_common(8)] if tt else []), tt, {ko(n): round(v / tt * 100, 1) for n, v in bb.items()} if tt else {}
    S['brand_r'] = {}; S['brand_rt'] = {}; S['brand_ft'] = {}; S['brand_rall'] = {}; S['brand_fall'] = {}
    for k, _ in SLOTS:
        S['brand_r'][k], S['brand_rt'][k], S['brand_rall'][k] = _brands(gr, k)
        _f = _brands(ps, k); S['brand'][k] = _f[0][:5]; S['brand_ft'][k] = _f[1]; S['brand_fall'][k] = _f[2]
    S['rt_n_r'] = len([p for p in gr if 'keyboard' in p['gear']])
    kbr = [p['gear']['keyboard']['full'].lower() for p in gr if 'keyboard' in p['gear']]
    S['rt_share_r'] = round(sum(1 for x in kbr if rtkb.is_rt(x)) / len(kbr) * 100) if len(kbr) >= 100 else None
    def hz_r(g, h):
        c = collections.Counter(p['refresh'] for p in gr if p['game'] == g and p['refresh'].isdigit()); t = sum(c.values())
        return (round(sum(v for k, v in c.items() if (int(k) >= 360 if h == '360+' else k == h)) / t * 100), t) if t >= 50 else (None, t)
    S['hz_r'] = {f'{g}_{h}': hz_r(g, h) for g in ('valorant', 'counterstrike') for h in ('240', '360+')}
    return S

PICK_KIND = {norm('Secretlab MAGNUS Pro'): '책상'}   # 프로 기록 밖 데스크 제품: 종류 표시가 기본값 '마우스'로 나오던 것(2026-12-29)
def guide_pick_box(names):
    """판매 개선(2026-12-23 00시): 가이드 글의 상품이 글·FAQ 맨 아래에만 있었음 → 첫 소제목 앞에 '먼저 결론' 상자.
    라벨은 데이터로만 정한다: 프로 사용 인원(PRODUCTS users, 자체 집계)이 가장 많은 것, 쿠팡 조회가가 가장 낮은 것. 지어낸 평가·할인 문구 없음."""
    # 2026-12-29 03:30: (1) 'G PRO Wireless'·'G Pro Wireless'처럼 대소문자만 다른 같은 제품이 카드 두 장으로 나오던 것 → norm 으로 한 번만
    # (2) '이 글 장비 중 프로 사용 최다'를 2018년부터 전체 기간 인원으로 골라, 최근 2년엔 더 적게 쓰는 옛 모델(첫 지슈라 1,110명 vs 지슈라2 최근 2년 163명 > 101명)에
    #     붙던 것 → 순위 페이지와 같은 최근 2년 인원(공개 전 기록 제외)으로 고르고 두 기준을 같이 적는다. 최근 2년 최다가 10명 미만이면 전체 기간 기준이라고 밝힌다.
    items, seen = [], set()
    for n in names or []:
        if norm(n) in DISCONTINUED or norm(n) in seen: continue
        seen.add(norm(n))
        pr = PRODUCTS.get(norm(n)); c = cp(n)
        rc = len(RECENT.split(sys.modules[__name__], [u for u in pr['users'] if not prerel(u)])[0]) if pr else 0
        items.append((n, len(pr['users']) if pr else 0, int(float(c['p'])) if c and c.get('p') else None, rc))
    if not items: return ''
    since = RECENT.since_txt(sys.modules[__name__])
    use_r = max(x[3] for x in items) >= 10
    # '최다'는 같은 종류 장비가 2개 이상일 때만(마우스 인원과 키보드 인원을 견주는 건 '무엇부터 살지'에 뜻이 없음, 카드 1장이면 비교 대상이 없음)
    same = len(items) >= 2 and len({SLOT_OF.get(norm(x[0]), 'mouse') for x in items}) == 1
    most = (max(items, key=lambda x: (x[3], x[1])) if use_r else max(items, key=lambda x: x[1])) if same and any(x[1] for x in items) else None
    rcnt = {x[0]: x[3] for x in items}
    priced = [x for x in items if x[2]]
    # 토론 반영: 종류가 다른 장비(마우스 vs 패드) 가격 비교는 뜻이 없어 같은 종류끼리일 때만 '가장 낮은 조회가'
    cheap = min(priced, key=lambda x: x[2]) if len(priced) >= 2 and len({SLOT_OF.get(norm(x[0]), 'mouse') for x in priced}) == 1 else None
    cards = []
    for n, u, p, _r in items:
        k = SLOT_OF.get(norm(n), 'mouse'); l = PICK_KIND.get(norm(n)) or SLOT_KO.get(k, '')
        rtxt = f' · {since} 이후 {rcnt[n]:,}명' if u else ''
        if most and n == most[0] and u:
            tag = (f'이 글 장비 중 {since} 이후 프로 사용 최다 · {_r:,}명(2018년부터 전체 {u:,}명)' if use_r
                   else f'이 글 장비 중 프로 사용 최다(2018년부터 전체 기간) · {u:,}명')
            why = '무엇을 살지 모르겠다면 지금 프로가 가장 많이 쓰는 쪽부터 보세요.' if use_r else f'{since} 이후 기록은 이 글 장비 모두 10명 미만이라 전체 기간으로 셌습니다.'
        elif cheap and n == cheap[0]:
            tag, why = f'이 글의 {SLOT_KO.get(SLOT_OF.get(norm(n), "mouse"), "")} 중 가장 낮은 쿠팡 조회가', '예산을 아끼고 싶다면 이쪽부터 비교해 보세요(구성·크기는 상품 페이지에서 확인).'
        else:
            tag, why = (f'프로 {u:,}명 사용{rtxt}' if u else f'{l}'), ''
        cards.append(f"<div class='gc'><div class='gc-ic'>{esc(tag)}</div><div class='m'>{glink(n)} {badge(n)}</div>"
                     + (f"<p style='margin:6px 0 8px;font-size:14px'>{esc(why)}</p>" if why else '')
                     + (buy_card(n) if cp(n) else img_for(n, k, 'gimg') + buy(n)) + "</div>")
    return (f"<section class='sec' id='pick'><div class='sec-h'><div><h2>먼저 결론 — 이 글에 나온 장비</h2><p>프로 사용 인원은 프로장비노트 자체 집계(판매량 아님), 가격은 쿠팡 조회일 기준이며 바뀔 수 있습니다.</p></div></div>"
            f"<div class='gear'>{''.join(cards)}</div></section>")

def guide_body_with_box(body, box):
    if not box: return body
    i = body.find('<h2', 1)
    return body[:i] + box + body[i:] if i > 0 else body + box

def guide_pages(ps):
    S = guide_stats(ps)
    L = {'g': lambda n: glink(n), 'root': ROOT, 'brands': sorted(BRAND_LINK.values(), key=lambda v: -v[3]), 'spec': lambda n: MSPEC.get(skey(n)) or {}}
    kr = [p for p in ps if p['kr']]
    S['kr_n'] = len([p for p in kr if page_worthy(p)])
    km = gear_counts(kr, 'mouse').most_common(1)
    S['kr_mouse'] = km[0] if km else None
    S['kr_top_game'] = GAMES[collections.Counter(p['game'] for p in kr).most_common(1)[0][0]]
    allm = gear_counts(ps, 'mouse'); allt = sum(allm.values())
    GS = {}; _GS_DISP = {}
    for g in GAMES:
        gp = [p for p in ps if p['game'] == g]
        st = {'n': len(gp), 'short': GAME_SHORT[g], 'name': NAV_NAME.get(g, GAMES[g])}
        for k, _ in SLOTS:
            c = gear_counts(gp, k); t = sum(c.values())
            st[k] = [(n, v, round(v / t * 100, 1)) for n, v in c.most_common(5)] if t else []
            st[k + '_total'] = t
        if st['mouse']:
            n0 = st['mouse'][0][0]; st['mouse_vs'] = (n0, round(st['mouse'][0][2] - allm[n0] / allt * 100, 1))
        # 2026-12-29: 전체 기간 1위는 2018~2020 기록이 섞여 옛 모델이 나옴(OW 키보드 G PRO ↔ 최근 2년 Wooting 60HE) → 순위 페이지와 같은 최근 2년 기준을 같이 셈
        st['since'] = RECENT.cutoff(sys.modules[__name__]).isoformat(); gr = RECENT.split(sys.modules[__name__], [p for p in gp if not prerel(p)])[0]   # 게임 순위 페이지(RECENT.section)와 같은 사람 수
        for k, _ in SLOTS:
            c = gear_counts(gr, k); t = sum(c.values())
            _dn = _GS_DISP.setdefault(k, {norm(n): n for n in gear_counts(ps, k)})   # 표기만 다른 이름(HyperX Cloud 2 ↔ II)을 전체 기간과 같은 이름으로
            c = collections.Counter({_dn.get(norm(n), n): v for n, v in c.items()})
            st[k + '_r'] = [(n, v, round(v / t * 100, 1)) for n, v in c.most_common(3)] if t >= 30 else []
            st[k + '_rt'] = t
        rr = collections.Counter(p['refresh'] for p in gr if p['refresh'].isdigit()); rt = sum(rr.values())
        st['refresh_r'] = [(h, round(v / rt * 100)) for h, v in rr.most_common(3)] if rt >= 30 else []; st['refresh_rt'] = rt
        _kb = [rtkb.is_rt(p['gear']['keyboard']['full']) for p in gr if p['gear'].get('keyboard', {}).get('full')]
        _kn = [x for x in _kb if x is not None]
        st['kb_rt_r'] = (round(sum(_kn) / len(_kn) * 100), len(_kn)) if len(_kn) >= 30 else None
        rr = collections.Counter(p['refresh'] for p in gp if p['refresh'].isdigit()); rt = sum(rr.values())
        rs = collections.Counter(p['res'] for p in gp if p['res']); st_ = sum(rs.values())
        st['refresh'] = [(h, round(v / rt * 100)) for h, v in rr.most_common(3)] if rt else []
        st['res'] = [(r, round(v / st_ * 100)) for r, v in rs.most_common(3)] if st_ else []
        gk = [p for p in gp if p['kr']]
        st['kr'] = len([p for p in gk if page_worthy(p)])
        kmm = gear_counts(gk, 'mouse').most_common(1); st['kr_mouse'] = kmm[0] if kmm else None
        if not st['kr_mouse']: st['kr'] = 0
        GS[g] = st
    gs = GUIDES.guides(S, L) + GUIDES.mmo_guides(L) + GUIDES.audio_guides(L) + GUIDES.extra_guides(S, L) + GUIDES.game_guides(GS, L) + GUIDES.compare_guide(GS, L) + GUIDES.more_guides(S, GS, L) + GUIDES.weight_guide(S, L) + GUIDES.howto_guides(S, L) + GUIDES.copy_pro_guide(S, L) + GUIDES.dpi_guide(S, L) + GUIDES.zoom_guide(S, L)
    urls = []
    for g in gs:
        path = f"{ROOT}guide/{g['slug']}/"
        fq_html, fq_ld = faq(g['faq']) if g.get('faq') else ('', None)
        prods = guide_pick_box(g['products'])
        others = ''.join(f"<a href='{ROOT}guide/{o['slug']}/'>{esc(o['title'])}</a>" for o in gs if o is not g)
        body = f"""<section class="hero"><div class="wrap" style="max-width:820px"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}guide/">가이드</a> / {esc(g['cat'])}</div>
<h1 style="font-size:clamp(28px,4.4vw,44px)">{esc(g['title'])}</h1><p class="mut">프로장비노트 편집부 · {g['date'].replace('-', '.')} · 프로 {S['mouse_total']:,}명 장비 데이터 기준</p></div></section>
<main class="wrap"><article class="post">{guide_body_with_box(g['body'], prods)}</article><div class="post">{fq_html}</div>
<section class="sec post"><h2>다른 가이드</h2><div class="glist">{others}</div></section>
<p class="note">숫자는 Liquipedia(CC BY-SA 3.0)에 기록된 프로 장비를 프로장비노트가 집계한 것으로, 매일 갱신되어 글을 쓴 시점과 조금 다를 수 있습니다.</p></main>"""
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['desc'], "datePublished": g['date'] + "T09:00:00+09:00", "dateModified": NOW_ISO,
               "author": {"@type": "Organization", "name": "프로장비노트 편집부", "url": ORIGIN + ROOT + "about/"}, "publisher": {"@type": "Organization", "name": SITE, "logo": {"@type": "ImageObject", "url": ORIGIN + "/favicon.svg"}},
               "mainEntityOfPage": ORIGIN + path, "image": ORIGIN + "/og.png"}] + ([fq_ld] if fq_ld else []) + [crumbs_ld([(SITE, ROOT), ("가이드", f"{ROOT}guide/"), (g['title'], path)])]
        write(path, shell(f"{g['title']} ({SITE})", g['desc'], path, body, ld=ld, keywords=g['kw']))
        urls.append(path)
    path = f"{ROOT}guide/"
    cards = ''.join(f"<a class='gpost' href='{ROOT}guide/{g['slug']}/'><span class='tagx'>{esc(g['cat'])}</span><b>{esc(g['title'])}</b><span class='mut'>{esc(g['desc'])}</span></a>" for g in gs)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 가이드</div><h1>장비 <em>가이드</em></h1>
<p class="lead">프로 {S['mouse_total']:,}명의 실제 장비 데이터로 쓴 장비 고르는 법. 마우스·키보드·모니터·패드·헤드셋·의자까지.</p><div class="chips" style="margin-top:14px"><a href="{ROOT}glossary/">📖 장비 용어 사전</a><a href="{ROOT}mouse-size/">📏 마우스 크기 비교</a><a href="{ROOT}compare/">🆚 인기 장비 1:1 비교</a><a href="{ROOT}trend/">📈 장비 트렌드</a></div></div></section><main class="wrap"><section class="sec"><div class="gposts">{cards}</div></section></main>"""
    write(path, shell(f"게이밍 장비 가이드 — 마우스·키보드·모니터 고르는 법 ({SITE})", "프로게이머 장비 데이터로 쓴 게이밍 마우스·키보드·모니터·마우스패드·헤드셋·의자 고르는 법.", path, body, ld=crumbs_ld([(SITE, ROOT), ("가이드", path)]), keywords="게이밍 장비 추천, 게이밍 마우스 고르는 법, 게이밍 키보드 추천, 게이밍 모니터 추천, 프로게이머 장비"))
    return urls + [path], gs

def dpi_trend_html(ps):
    by = collections.defaultdict(collections.Counter)
    for p in ps:
        st = p.get('set') or {}
        y = (st.get('date') or '')[:4]
        if st.get('dpi') and y.isdigit() and 2018 <= int(y) <= int(TODAY[:4]):
            d = st['dpi']; by[int(y)]['400' if d <= 450 else '800' if d <= 900 else '1600' if 1400 <= d <= 1700 else 'etc'] += 1
    yrs = [y for y in sorted(by) if sum(by[y].values()) >= 80]
    if len(yrs) < 3: return ''
    tr = ''.join(f"<tr><td><b>{y}</b></td><td class='c'>{sum(by[y].values()):,}</td>" + ''.join(f"<td class='c'>{round(by[y][k] / sum(by[y].values()) * 100)}%</td>" for k in ('400', '800', '1600')) + "</tr>" for y in yrs)
    f, l = by[yrs[0]], by[yrs[-1]]; ft, lt = sum(f.values()), sum(l.values())
    return (f"<section class='sec'><div class='sec-h'><div><h2>프로 DPI는 어떻게 바뀌었나</h2><p>감도 설정이 확인된 연도 기준 · 1600 DPI {round(f['1600'] / ft * 100)}% → {round(l['1600'] / lt * 100)}%</p></div></div>"
            f"<div class='tw'><table class='tbl'><thead><tr><th>연도</th><th>선수</th><th>400</th><th>800</th><th>1600</th></tr></thead><tbody>{tr}</tbody></table></div>"
            f"<p class='mut' style='font-size:13px;margin-top:8px'>게임별 감도는 <a href='{ROOT}edpi/'>내 감도는 프로 중 몇 %?</a>에서 비교할 수 있습니다.</p></section>")

def trend_page(ps):
    path = f"{ROOT}trend/"
    by = collections.defaultdict(list)
    for p in ps:
        y = p['date'][:4]
        if y.isdigit() and 2018 <= int(y) <= int(TODAY[:4]): by[int(y)].append(p)
    yrs = [y for y in sorted(by) if len(by[y]) >= 100]
    if len(yrs) < 4: return None
    rows = []; series = {}
    best = {}
    for y in yrs:
        mc_ = gear_counts(by[y], 'mouse'); mt_ = sum(mc_.values()) or 1
        for n, v in mc_.most_common(5):
            if ' ' in n: best[norm(n)] = max(best.get(norm(n), (0, n))[0], v / mt_), n
    fams = [n for _, (sc, n) in sorted(best.items(), key=lambda kv: -kv[1][0])[:5]]
    for y in yrs:
        gp = by[y]
        mc = gear_counts(gp, 'mouse'); mt = sum(mc.values())
        top = [(n, round(v / mt * 100, 1)) for n, v in mc.most_common(6) if ' ' in n][:3]
        hz = [int(p['refresh']) for p in gp if p['refresh'].isdigit()]
        h240 = round(sum(1 for h in hz if h >= 240) / len(hz) * 100) if hz else 0
        h360 = round(sum(1 for h in hz if h >= 360) / len(hz) * 100) if hz else 0
        kb = [p['gear']['keyboard']['full'] for p in gp if 'keyboard' in p['gear']]
        rt = round(sum(1 for x in kb if rtkb.is_rt(x)) / len(kb) * 100) if kb else 0
        lg = round(sum(1 for p in gp if 'mouse' in p['gear'] and p['gear']['mouse']['full'].lower().startswith('logitech')) / max(1, mt) * 100)
        for f in fams:
            series.setdefault(f, []).append(round(sum(v for n, v in mc.items() if norm(n) == norm(f)) / mt * 100, 1) if mt else 0)
        rows.append((y, len(gp), top, h240, h360, rt, lg))
    tr = ''.join(f"<tr><td><b>{y}</b></td><td class='c'>{n:,}</td><td>{'<br>'.join(f'{glink(a)} <span class=mut>{b}%</span>' for a, b in top)}</td><td class='c'>{h240}%</td><td class='c'>{h360}%</td><td class='c'>{rt}%</td><td class='c'>{lg}%</td></tr>" for y, n, top, h240, h360, rt, lg in rows)
    # 간단한 선 그래프(SVG)
    W, H, P_ = 760, 260, 36
    mx = max([v for vs in series.values() for v in vs] + [1])
    xs = lambda i: P_ + i * (W - 2 * P_) / max(1, len(yrs) - 1)
    ys = lambda v: H - P_ - v / mx * (H - 2 * P_)
    cols = ['#ff4d5a', '#7de0a8', '#6aa8ff', '#f5c451', '#c38bff']
    lines = ''.join(f"<polyline fill='none' stroke='{cols[i]}' stroke-width='3' points='{' '.join(f'{xs(j):.0f},{ys(v):.0f}' for j, v in enumerate(vs))}'/>" for i, (f, vs) in enumerate(series.items()))
    axis = ''.join(f"<text x='{xs(j):.0f}' y='{H - 10}' fill='#8d93a0' font-size='12' text-anchor='middle'>{y}</text>" for j, y in enumerate(yrs))
    grid = ''.join(f"<line x1='{P_}' x2='{W - P_}' y1='{ys(v):.0f}' y2='{ys(v):.0f}' stroke='#2a2e37'/><text x='4' y='{ys(v) + 4:.0f}' fill='#8d93a0' font-size='11'>{v:.0f}%</text>" for v in [0, mx / 2, mx])
    legend = ''.join(f"<span style='display:inline-flex;align-items:center;gap:6px;margin:0 14px 6px 0'><i style='width:14px;height:4px;background:{cols[i]};display:inline-block;border-radius:2px'></i>{esc(f)}</span>" for i, f in enumerate(series))
    svg = f"<div class='panel' style='overflow-x:auto'><svg viewBox='0 0 {W} {H}' style='width:100%;min-width:520px' role='img' aria-label='연도별 프로 마우스 점유율'>{grid}{lines}{axis}</svg><div class='mut' style='font-size:13px;margin-top:8px'>{legend}</div></div>"
    f, l = rows[0], rows[-1]
    ref_ = -2 if len(yrs) > 2 else -1
    rise = max(series.items(), key=lambda kv: kv[1][ref_] - kv[1][max(0, len(yrs) + ref_ - 3)])
    qas = [("연도는 무엇을 기준으로 나눴나요?", "선수 장비 정보가 마지막으로 확인된 날짜의 연도입니다. 그해에 그 장비를 쓰고 있었다는 기록이라, 연도별로 묶으면 프로 장비 흐름을 볼 수 있습니다."),
           ("최근 연도 선수 수가 적은 이유는?", "올해 자료는 아직 확인이 진행 중이라 지난해보다 기록 수가 적습니다. 매일 새벽 새 자료를 받아 다시 계산하므로 연말로 갈수록 늘어납니다."),
           ("자석축 키보드 비율은 어떻게 셌나요?", "키보드 이름에 자석축(HE)·아날로그축 계열 모델명(우팅, 스틸시리즈 에이펙스 프로, 레이저 헌츠맨 V3 등)이 들어간 경우를 셌습니다. 이런 키보드는 대부분 래피드 트리거 기능을 지원합니다. 모델명만으로 판단하므로 실제와 조금 다를 수 있습니다.")]
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 장비 트렌드</div><h1>프로 장비 <em>트렌드</em> {yrs[0]}–{yrs[-1]}</h1>
<p class="lead">프로 선수 장비 기록을 확인된 연도별로 나눠, 해마다 무엇이 1위였고 무엇이 뜨고 졌는지 정리했습니다. {yrs[0]}년 기록 {f[1]:,}명부터 {yrs[-1]}년 {l[1]:,}명까지, 매일 새 자료로 다시 계산합니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>인기 마우스 점유율 변화</h2><p>그해 마우스 기록 중 해당 모델 비율</p></div></div>{svg}</section>
<section class="sec"><div class="sec-h"><div><h2>한눈에 보는 변화</h2></div></div><div class="gear">
<div class="gc"><div class="mut">240Hz 이상 모니터</div><div class="m" style="font-size:28px">{f[3]}% → {l[3]}%</div><p class="mut">{yrs[0]}년 → {yrs[-1]}년</p></div>
<div class="gc"><div class="mut">360Hz 이상 모니터</div><div class="m" style="font-size:28px">{f[4]}% → {l[4]}%</div><p class="mut">고주사율 경쟁이 빨라졌습니다</p></div>
<div class="gc"><div class="mut">자석·아날로그축 키보드</div><div class="m" style="font-size:28px">{f[5]}% → {l[5]}%</div><p class="mut"><a href="{ROOT}guide/rapid-trigger-keyboard/">래피드 트리거가 뭐예요?</a></p></div>
<div class="gc"><div class="mut">로지텍 마우스 비율</div><div class="m" style="font-size:28px">{f[6]}% → {l[6]}%</div><p class="mut">마우스 1위 브랜드의 흐름</p></div></div></section>
<section class="sec"><div class="sec-h"><div><h2>연도별 표</h2><p>최근 3년 사이 가장 크게 오른 마우스는 {glink(rise[0])}입니다</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>연도</th><th>선수</th><th>마우스 TOP 3</th><th>240Hz+</th><th>360Hz+</th><th>자석축 키보드</th><th>로지텍</th></tr></thead><tbody>{tr}</tbody></table></div></section>
{now_used_sec(None, [('mouse', '마우스'), ('keyboard', '키보드'), ('pad', '마우스패드')], '지금 프로가 많이 쓰는 장비', '변화를 봤다면, 지금은 이렇습니다.')}{dpi_trend_html(ps)}{report_sec()}{fh}<section class="sec"><div class="chips"><a href="{ROOT}best/mouse/">지금 프로 마우스 순위</a><a href="{ROOT}guide/240hz-vs-360hz/">240Hz vs 360Hz</a><a href="{ROOT}guide/pro-gear-brand-share/">브랜드 점유율</a><a href="{ROOT}new/">최근 장비 변경</a></div></section></main>"""
    write(path, shell(f"프로게이머 장비 트렌드 {yrs[0]}–{yrs[-1]} — 연도별 마우스 1위·360Hz·래피드 트리거 변화 ({SITE})",
        f"프로 선수 장비 기록을 연도별로 나눈 트렌드. 해마다 1위 마우스, 240Hz·360Hz 모니터 비율, 래피드 트리거 키보드 비율 변화를 {yrs[-1]}년까지 정리.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("장비 트렌드", path)])], keywords="프로게이머 장비 트렌드, 게이밍 마우스 트렌드, 360Hz 모니터 비율, 래피드 트리거 유행, 지슈라 점유율, 프로 마우스 변화"))
    return path

def mouse_size_page(ps):
    if not MSPEC: return None
    path = f"{ROOT}mouse-size/"
    seen, items = set(), []
    mc = collections.Counter()
    for p in ps:
        g = p['gear'].get('mouse')
        if g and g['full']:
            x = MSPEC.get(skey(g['full']))
            if x: mc[x['name']] += 1
    for x in MSPEC.values():
        if x['name'] in seen: continue
        seen.add(x['name']); items.append(dict(x, users=mc.get(x['name'], 0)))
    items.sort(key=lambda x: -x['users'])
    rows = ''.join(f"<tr data-l='{x.get('l', 0)}' data-w='{x.get('w', 0)}' data-g='{x['g']}'><td>{glink(x['name'])}<div class='mut' style='font-size:12px'>{esc(x.get('shape', ''))} · {esc(x.get('conn', ''))}</div></td><td class='c'>{x['users']:,}명</td><td class='c'><b>{x['g']}g</b></td><td class='c'>{x.get('l') or '-'}</td><td class='c'>{x.get('w') or '-'}</td><td class='c'>{x.get('h') or '-'}</td><td>{buy(x['name'], True)}</td></tr>" for x in items)
    sized = [x for x in items if x.get('l')]
    data = json.dumps([[x['name'], x['l'], x['w'], x['g'], x.get('shape', ''), f"{ROOT}gear/{PRODUCTS[norm(x['name'])]['slug']}/" if norm(x['name']) in PRODUCTS else ''] for x in sized], ensure_ascii=False)
    # 지금 쓰는 마우스와 크기가 가까운 순서. wn=1 은 제조사가 가장 잘록한 곳 너비를 적은 제품이라 너비를 빼고 길이·높이만 본다
    kn_ = lambda x: {'Logitech G305': '로지텍 G304(G305)'}.get(x['name']) or (PRODUCT_KO.get(norm(x['name']), '') or '').split(',')[0].strip() or prod_ko(x['name'])
    near = json.dumps([[kn_(x), x['l'], x['w'], x['h'], x['g'], x.get('shape', ''), gear_url(x['name']) or '', x.get('wn', 0), x['users']] for x in sized if x.get('h')], ensure_ascii=False)
    band = lambda f: ', '.join(f"{glink(x['name'])} {x['l']:g}mm" for x in sorted((y for y in sized if f(y['l'])), key=lambda y: -y['users'])[:5])
    size_rows = ''.join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in (('작은 편 · 120mm 이하', band(lambda v: v <= 120)), ('중간 · 121~126mm', band(lambda v: 120 < v <= 126)), ('큰 편 · 126mm 넘음', band(lambda v: v > 126))) if b)
    hot = [MSPEC[q] for q in ('logitechgproxsuperlight2', 'logitechproxsuperlight2dex', 'razerviperv3pro', 'razerviperv4pro', 'razerdeathadderv3pro', 'logitechproxsuperlight2c') if q in MSPEC]
    # 2025년 이후 프로 마우스 기록 중 스펙을 아는 마우스만 모아 실제 크기·무게 분포(2026-12-20)
    _all25 = [p for p in ps if (p['gear'].get('mouse') or {}).get('full') and p['date'][:4] >= '2025']
    _R = [(p['game'], MSPEC[skey(p['gear']['mouse']['full'])]) for p in _all25 if skey(p['gear']['mouse']['full']) in MSPEC]
    pro_sec = ''; _faq_size = None
    if len(_R) >= 100:
        _n = len(_R); _pc = lambda c: round(c * 100 / _n)
        _Ls = [x for _, x in _R if x.get('l')]; _nl = len(_Ls)
        _lb = collections.Counter('s' if x['l'] <= 120 else 'm' if x['l'] <= 126 else 'l' for x in _Ls)
        _wb = collections.Counter('a' if x['g'] <= 55 else 'b' if x['g'] <= 65 else 'c' if x['g'] <= 80 else 'd' for _, x in _R)
        _ergo = sum(1 for _, x in _R if '인체공학' in x.get('shape', ''))
        _gs = sorted(x['g'] for _, x in _R); _ls = sorted(x['l'] for x in _Ls)
        _gm = []
        for _g, _c in collections.Counter(g for g, _ in _R).most_common():
            if _c < 25: continue
            _w = sorted(x['g'] for g, x in _R if g == _g)
            _gm.append(f"<tr><td>{esc(GAMES.get(_g, _g))}</td><td class='c'>{_c}명</td><td class='c'><b>{_w[len(_w) // 2]:g}g</b></td><td class='c'>{round(sum(1 for g, x in _R if g == _g and '인체공학' in x.get('shape', '')) * 100 / _c)}%</td></tr>")
        pro_sec = f"""<section class="sec"><div class="sec-h"><div><h2>프로는 실제로 어떤 크기를 쓰나</h2><p>2025년 이후 장비 기록 · 프로장비노트 집계</p></div></div>
<p>2025년 이후 마우스 기록이 있는 프로 {len(_all25):,}명 가운데, 이 표에 공식 크기가 있는 마우스를 쓰는 <b>{_n}명</b>({round(_n * 100 / len(_all25))}%)을 셌습니다. 가운데 값은 <b>길이 {_ls[len(_ls) // 2]:g}mm · 무게 {_gs[len(_gs) // 2]:g}g</b>입니다. 길이 121~126mm 중간 크기가 {round(_lb['m'] * 100 / _nl)}%로 가장 많고, 126mm 넘는 큰 마우스 {round(_lb['l'] * 100 / _nl)}%, 120mm 이하 작은 마우스는 {round(_lb['s'] * 100 / _nl)}%뿐입니다. 모양은 좌우 대칭이 {_pc(_n - _ergo)}%, 오른손 인체공학이 {_pc(_ergo)}%입니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th>무게</th><th>55g 이하</th><th>56~65g</th><th>66~80g</th><th>81g 이상</th></tr></thead><tbody><tr><td>프로 비율</td><td class='c'>{_pc(_wb['a'])}%</td><td class='c'><b>{_pc(_wb['b'])}%</b></td><td class='c'>{_pc(_wb['c'])}%</td><td class='c'>{_pc(_wb['d'])}%</td></tr></tbody></table></div>
<div class="tw" style="margin-top:10px"><table class="tbl"><thead><tr><th>게임 (25명 이상)</th><th>인원</th><th>무게 가운데 값</th><th>인체공학 비율</th></tr></thead><tbody>{''.join(_gm)}</tbody></table></div>
<p class="mut" style="font-size:13px">주의: 줌·벤큐(ZOWIE)·펄사·람주 일부처럼 공식 숫자 크기를 찾지 못한 마우스를 쓰는 선수는 빠져 있어, 실제보다 로지텍·레이저 쪽으로 기울어 있습니다. 손 크기는 기록에 없어 "손이 큰 프로가 큰 마우스를 쓴다"는 확인할 수 없습니다. 선수 기록: <a href="https://liquipedia.net/" rel="nofollow noopener" target="_blank">Liquipedia</a>(CC BY-SA 3.0).</p></section>"""
        _faq_size = ("프로게이머는 어떤 크기 마우스를 가장 많이 쓰나요?", f"2025년 이후 기록에서 공식 크기를 아는 마우스를 쓰는 프로 {_n}명을 세면, 가운데 값이 길이 {_ls[len(_ls) // 2]:g}mm·무게 {_gs[len(_gs) // 2]:g}g입니다. 121~126mm 중간 크기가 {round(_lb['m'] * 100 / _nl)}%, 좌우 대칭 모양이 {_pc(_n - _ergo)}%입니다. 다만 크기를 모르는 마우스를 쓰는 선수는 빠진 숫자입니다.")
    def _rc(full, alt):
        c = buy_card(full) if cp(full) and norm(full) not in DISCONTINUED else buy(full)
        a = f"<p class='mut' style='font-size:13px;margin:6px 0 0'>품절이거나 값이 오르면: {glink(alt)}</p>" if alt else ''
        return c + a
    rec_sec = ''
    if all(q in MSPEC for q in ('logitechproxsuperlight2c', 'logitechgproxsuperlight2', 'razerdeathadderv3pro')):
        _a, _b, _c = MSPEC['logitechproxsuperlight2c'], MSPEC['logitechgproxsuperlight2'], MSPEC['razerdeathadderv3pro']
        rec_sec = f"""<section class="sec"><div class="sec-h"><div><h2>손 크기별 먼저 볼 마우스 3개</h2><p>손 길이 = 손목 주름부터 가운뎃손가락 끝 · 쿠팡 값은 조회일 기준</p></div></div><div class="gear">
<div class="gc"><div class="gc-ic">✋ 손 17cm 이하 · 작은 손</div><div class="m">{glink(_a['name'])}</div><p class="mut" style="margin:6px 0">{_a['l']:g}×{_a['w']:g}×{_a['h']:g}mm · {_a['g']:g}g. 지슈라2를 줄인 모양입니다. 단점: 손이 18cm를 넘으면 손바닥을 얹어 잡기에 짧습니다.</p>{_rc(_a['name'], 'Razer Viper V3 Pro')}</div>
<div class="gc"><div class="gc-ic">🖐 손 17~19cm · 보통</div><div class="m">{glink(_b['name'])}</div><p class="mut" style="margin:6px 0">{_b['l']:g}×{_b['w']:g}×{_b['h']:g}mm · {_b['g']:g}g. 2025년 이후 프로 기록 1위 마우스입니다. 단점: 등이 낮아 손바닥 전체로 덮어 잡으면 허전합니다.</p>{_rc(_b['name'], 'Razer Viper V3 Pro')}</div>
<div class="gc"><div class="gc-ic">🤚 손 19cm 이상 · 손바닥 얹기</div><div class="m">{glink(_c['name'])}</div><p class="mut" style="margin:6px 0">{_c['l']:g}×{_c['w']:g}×{_c['h']:g}mm · {_c['g']:g}g. 오른손 인체공학 모양입니다. 단점: 왼손잡이는 못 쓰고, 손끝으로만 잡기엔 큽니다.</p>{_rc(_c['name'], 'Logitech PRO X SUPERLIGHT 2 DEX')}</div>
</div><p class="mut" style="font-size:13px;margin-top:8px">손 길이 구간은 아래 계산기와 같은 클로 그립 비율(손 길이×0.66)을 쓴 출발점입니다. 같은 손이라도 잡는 법에 따라 맞는 크기가 달라서, 가능하면 매장에서 먼저 쥐어 보세요.</p></section>"""

    hot_rows = ''.join(f"<tr><td><b>{glink(x['name'])}</b><div class='mut' style='font-size:12px'>{esc(kn_(x))}</div></td><td class='c'><b>{x['g']:g}g</b></td><td class='c'>{x['l']:g}×{x['w']:g}×{x['h']:g}</td></tr>" for x in hot)
    cmp_l = ''.join(f"<a href='{ROOT}compare/{d['slug']}/'>{esc(d['ko'][0])} vs {esc(d['ko'][1])}</a>" for d in DEEP if d.get('slot') == 'mouse' and d.get('kind') == 'compare')
    lightest = min(items, key=lambda x: x['g']); heaviest = max(items, key=lambda x: x['g'])
    qas = [("손 크기는 어떻게 재나요?", "손바닥을 펴고 손목의 가장 아래 주름에서 가운뎃손가락 끝까지 잰 길이가 손 길이, 엄지를 뺀 네 손가락이 시작되는 손바닥 가장 넓은 곳을 가로로 잰 길이가 손 너비입니다. 자 하나면 1분이면 잴 수 있습니다."),
           ("추천 마우스 길이 계산은 정확한가요?", "손 길이에 잡는 방식별 비율(팜 약 0.7, 클로 약 0.66, 핑거팁 약 0.62)을 곱한 대략적인 기준입니다. 같은 손이라도 취향 차이가 크므로 출발점으로만 쓰고, 가능하면 매장에서 직접 잡아 보세요."),
           ("무게가 가벼울수록 좋은가요?", "가벼우면 빠르게 움직이고 멈추기 쉬워 FPS에서 유리하다고 느끼는 사람이 많습니다. 다만 너무 가벼우면 미세 조준이 불안하다는 사람도 있습니다. 프로들 사이에서는 50~65g대 무선 마우스가 대세입니다."),
           ("스펙은 어디서 가져왔나요?", "각 제조사 공식 제품 페이지와 고객지원 페이지의 수치입니다. 무게는 케이블·수신기를 뺀 값이며, 색상에 따라 1g 정도 차이가 나기도 합니다.")]
    if _faq_size: qas.insert(0, _faq_size)
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}best/mouse/">프로 마우스 순위</a> / 크기·무게 비교</div><h1>프로 마우스 <em>크기·무게</em> 비교</h1>
<p class="lead">프로들이 많이 쓰는 마우스 {len(items)}종의 무게와 크기를 제조사 공식 스펙으로 모았습니다. 내 손 크기를 넣으면 맞을 만한 마우스를 골라 드립니다. 가장 가벼운 건 {esc(lightest['name'])}({lightest['g']}g), 가장 무거운 건 {esc(heaviest['name'])}({heaviest['g']}g)입니다.</p></div></section>
<main class="wrap">{rec_sec}<section class="sec"><div class="sec-h"><div><h2>많이 찾는 마우스 크기</h2><p>길이×너비×높이(mm) · 제조사 공식</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>마우스</th><th>무게</th><th>크기</th></tr></thead><tbody>{hot_rows}</tbody></table></div><div class="chips" style="margin-top:10px">{cmp_l}</div></section>
{pro_sec}<section class="sec"><div class="panel"><h2 style="margin-top:0">지금 쓰는 마우스와 비슷한 크기 찾기</h2><label>지금 쓰는 마우스<br><select id="nb" style="font-size:16px;padding:9px;max-width:100%;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2"></select></label><div id="nb_out" aria-live="polite" style="margin-top:12px"></div>
<p class="mut" style="font-size:13px">길이·너비·높이 차이를 더해 작은 순서로 보여 줍니다. 크기가 같아도 등이 솟은 자리는 다를 수 있습니다.</p></div></section>
<section class="sec"><div class="panel"><h2 style="margin-top:0">내 손에 맞는 마우스 찾기</h2>
<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end">
<label>손 길이(cm)<br><input id="hl" type="number" step="0.1" min="12" max="25" value="18.5" style="width:110px;font-size:18px;padding:8px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2"></label>
<label>잡는 방식<br><select id="gp" style="font-size:16px;padding:9px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2"><option value="0.7">팜 (손바닥 전체)</option><option value="0.66" selected>클로 (손가락 세움)</option><option value="0.62">핑거팁 (손끝만)</option></select></label></div>
<div id="ms_out" style="margin-top:14px"></div></div></section>
<section class="sec"><div class="sec-h"><div><h2>길이로 나눠 보기</h2><p>프로가 많이 쓰는 순서로 다섯 개까지</p></div></div><div class="tw"><table class="tbl"><tbody>{size_rows}</tbody></table></div></section>
<section class="sec"><div class="sec-h"><div><h2>스펙 비교표</h2><p>프로 사용자 수 순 · 크기는 mm</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>마우스</th><th>프로 사용</th><th>무게</th><th>길이</th><th>너비</th><th>높이</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="mut" style="font-size:13px">각 마우스 이름을 누르면 쓰는 프로 선수와 제조사 출처를 볼 수 있습니다. ZOWIE는 제조사가 크기를 도면 이미지로만 공개해 숫자를 비워 두었습니다. 바이퍼 V2 프로의 공식 너비 57.6mm는 가장 잘록한 곳에 가까운 값입니다. <a href='https://techpowerup.com/review/razer-viper-v2-pro/3.html' rel='nofollow noopener' target='_blank'>테크파워업</a>이 재니 잘록한 곳은 57.9mm, 뒤쪽은 65.9mm였습니다. 바이퍼 미니와 데스에더 V2도 공식 너비가 유난히 좁아, 세 제품은 비슷한 크기를 찾을 때 길이와 높이만 비교합니다.</p></section>
{fh}<section class="sec"><div class="chips">{W_REP}<a href="{ROOT}guide/gaming-mouse-guide/">게이밍 마우스 고르는 법</a><a href="{ROOT}match/">내 장비 찾기</a><a href="{ROOT}trend/">장비 트렌드</a><a href="{ROOT}best/mouse/">프로 마우스 순위</a></div></section></main>
<script>(function(){{var D={data};function $(i){{return document.getElementById(i)}}
function run(){{var hl=parseFloat($('hl').value),r=parseFloat($('gp').value);if(!(hl>10&&hl<30)){{$('ms_out').innerHTML='손 길이를 cm로 넣어 주세요';return}}
var t=hl*10*r,lo=t-6,hi=t+6;var m=D.filter(function(x){{return x[1]>=lo&&x[1]<=hi}}).sort(function(a,b){{return Math.abs(a[1]-t)-Math.abs(b[1]-t)}});
$('ms_out').innerHTML='<div style="font-size:15px">추천 마우스 길이 <b style="font-size:22px;color:#ff4d5a">약 '+Math.round(t)+'mm</b> <span style="color:#8d93a0">('+Math.round(lo)+'~'+Math.round(hi)+'mm)</span></div>'+(m.length?'<div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:8px">'+m.map(function(x){{return '<a class="chip" style="padding:8px 12px;border:1px solid #2a2e37;border-radius:999px" href="'+(x[5]||'#')+'">'+x[0]+' · '+x[1]+'mm · '+x[3]+'g</a>'}}).join('')+'</div>':'<div style="margin-top:8px;color:#8d93a0">목록 안에는 딱 맞는 길이가 없어요. 범위를 조금 넓혀 표에서 골라 보세요.</div>');
try{{localStorage.setItem('pgn_hand',JSON.stringify([hl,r]))}}catch(e){{}}}}
try{{var s=JSON.parse(localStorage.getItem('pgn_hand')||'null');if(s){{$('hl').value=s[0];$('gp').value=String(s[1])}}}}catch(e){{}}
var N={near},nb=$('nb');N.forEach(function(x,i){{var o=document.createElement('option');o.value=i;o.textContent=x[0];nb.appendChild(o)}});
function sg(n){{n=Math.round(n*10)/10;return n>0?'+'+n:n<0?'−'+(-n):'0'}}
function nr(){{var c=N[+nb.value];var m=N.filter(function(x){{return x!==c}}).map(function(x){{var nw=x[7]||c[7];return [(Math.abs(x[1]-c[1])+Math.abs(x[3]-c[3])+(nw?0:Math.abs(x[2]-c[2])))/(nw?2:3),x,nw]}}).sort(function(a,b){{return a[0]-b[0]||b[1][8]-a[1][8]}}).slice(0,5);
$('nb_out').innerHTML='<div class="tw"><table class="tbl"><thead><tr><th>가까운 순서</th><th>길이</th><th>너비</th><th>높이</th><th>무게</th></tr></thead><tbody>'+m.map(function(a){{var x=a[1];return '<tr><td>'+(x[6]?'<a href="'+x[6]+'"><b>'+x[0]+'</b></a>':'<b>'+x[0]+'</b>')+'<div class="mut" style="font-size:12px">'+x[5]+'</div></td><td class="c">'+sg(x[1]-c[1])+'</td><td class="c">'+(a[2]?'-':sg(x[2]-c[2]))+'</td><td class="c">'+sg(x[3]-c[3])+'</td><td class="c">'+sg(x[4]-c[4])+'g</td></tr>'}}).join('')+'</tbody></table></div>'}}
nb.addEventListener('change',nr);nr();
$('hl').addEventListener('input',run);$('gp').addEventListener('change',run);run()}})()</script>"""
    write(path, shell(f"마우스 무게·크기 비교표 — " + ' · '.join(f"{n} {MSPEC[q]['g']}g" for n, q in (('지슈라2', 'logitechgproxsuperlight2'), ('바이퍼 V3 프로', 'razerviperv3pro'), ('데스에더 V3 프로', 'razerdeathadderv3pro')) if q in MSPEC) + ", 손 크기별 추천",
        f"프로게이머가 많이 쓰는 마우스 {len(items)}종의 무게·길이·너비·높이를 제조사 공식 스펙으로 비교. 2025년 이후 프로 {len(_R)}명이 실제로 쓰는 크기 분포, 손 크기별 추천 3개, 손 길이 계산기까지.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("프로 마우스 순위", f"{ROOT}best/mouse/"), ("크기·무게 비교", path)])], keywords="마우스 크기 비교, 마우스 무게 비교, 손 크기 마우스 추천, 지슈라2 무게, 바이퍼 V3 프로 무게, 바이퍼 V4 프로 무게, 손 작은 사람 마우스, 손 큰 사람 마우스, 데스애더 V3 프로 크기, 게이밍 마우스 사이즈, 손 작은 마우스"))
    return path

CMP_PAIRS = [('mouse', 'Logitech G PRO X SUPERLIGHT 2', 'Razer Viper V3 Pro'), ('mouse', 'Razer Viper V3 Pro', 'Razer Viper V4 Pro'), ('mouse', 'Logitech G PRO X SUPERLIGHT', 'Logitech G PRO X SUPERLIGHT 2'),
             ('mouse', 'Razer DeathAdder V3 Pro', 'Razer DeathAdder V4 Pro'), ('mouse', 'Logitech G PRO X SUPERLIGHT 2', 'Razer DeathAdder V3 Pro'),
             ('mouse', 'Razer Viper V2 Pro', 'Razer Viper V3 Pro'), ('mouse', 'Logitech G PRO Wireless', 'Logitech G PRO X SUPERLIGHT'),
             ('mouse', 'Logitech G PRO X SUPERLIGHT 2', 'Lamzu Maya X'), ('mouse', 'ZOWIE EC2-A', 'Razer DeathAdder V3 Pro'),
             ('monitor', 'ZOWIE XL2546K', 'ZOWIE XL2566K'), ('monitor', 'ZOWIE XL2540K', 'ZOWIE XL2546K'),
             ('mouse', 'Razer Viper V3 Pro', 'Razer DeathAdder V4 Pro'), ('mouse', 'Logitech G PRO X SUPERLIGHT 2', 'Razer DeathAdder V4 Pro'),
             ('mouse', 'ZOWIE EC2-A', 'ZOWIE FK2'), ('mouse', 'Logitech G PRO Wireless', 'Razer Viper Ultimate'),
             ('mouse', 'Logitech G PRO X SUPERLIGHT 2', 'Logitech PRO X SUPERLIGHT 2 DEX'), ('mouse', 'Razer Viper V3 Pro', 'Lamzu Maya X'),
             ('monitor', 'ZOWIE XL2566K', 'ZOWIE XL2566X+'), ('monitor', 'ZOWIE XL2566X+', 'ZOWIE XL2586X+'),
             ('keyboard', 'Wooting 60HE', 'Logitech PRO X TKL RAPID'), ('keyboard', 'Wooting 60HE', 'Razer Huntsman V3 Pro TKL'), ('keyboard', 'Wooting 60HE', 'Wooting 80HE')]

def _body_chars(h, cards=False):
    b = h[h.find('<body'):]
    # cards=True(2026-12-30 07시): 선수 페이지 '○○ 세팅 따라 하기 전에 읽어 볼 글'(다른 글 제목 카드)은 그 페이지의 글이 아니라서 800자 관문에서 세지 않는다.
    # 워3 리포트 카드 하나가 붙자 한국 워3 선수 3쪽(포커스·소인·라비린스, 686~702자)이 800자를 넘어 새로 색인될 뻔했다. 서치콘솔 노출이 있던 주소는 예전 셈법 그대로(색인 유지).
    if cards: b = re.sub(r"<section class='sec'><div class='sec-h'><div><h2>[^<]*읽어 볼 글</h2>.*?</section>", '', b, flags=re.S)
    for t in ('header', 'footer', 'script', 'style'):
        b = re.sub(rf'<{t}\b.*?</{t}>', '', b, flags=re.S)
    b = re.sub(r'<div class="subnav">.*?</nav></div></div>', '', b, flags=re.S)
    b = re.sub(r'<div class="disc">.*?</div></div>', '', b, flags=re.S)
    b = re.sub(r'<section class="sec"><div class="sec-h"><div><h2>더 둘러보기</h2>.*?</section>', '', b, flags=re.S)
    return len(re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', '', b))))

THIN_GATE = []
THIN_NOBUY = []
def promo_gate():
    # 홍보가 본문보다 많아 보이지 않게(구글 게시자 정책 '본문보다 많은 광고·홍보물'): 구매 링크는 본문 200자당 1개까지, 최소 3개.
    # 홈·전체 순위(/best/)·제품·가이드는 방문과 클릭이 있는 구매 페이지라 뺀다. 심사용이 아니라 계속 유지하는 기준(2026-12-23 18시).
    skip = ('gear', 'best', 'guide', 'compare', 'report', 'brand'); n = cut = 0
    for d, _, fs in os.walk(OUT):
        if 'index.html' not in fs: continue
        rel = os.path.relpath(d, OUT).split(os.sep)
        if rel[0] == '.' or rel[0] in skip: continue
        f = os.path.join(d, 'index.html'); h = open(f, encoding='utf-8').read()
        L = re.findall(r'<a\b[^>]*coupang\.com[^>]*>.*?</a>', h, flags=re.S)
        if len(L) <= 3 or 'content="noindex' in h: continue
        cap = max(3, (_body_chars(h) - sum(len(re.sub(r'\s|<[^>]+>', '', x)) for x in L)) // 200)
        if len(L) <= cap: continue
        i = [0]
        def one(m):
            i[0] += 1
            return m.group(0) if i[0] <= cap else ''
        open(f, 'w', encoding='utf-8').write(re.sub(r'<a\b[^>]*coupang\.com[^>]*>.*?</a>', one, h, flags=re.S)); n += 1; cut += len(L) - cap
    print('promo_gate', n, 'pages', cut, 'links removed')

def thin_player_gate(pages, limit=800):
    # 애드센스 관문(2026-12-22): 색인 중인 선수 페이지의 본문(메뉴·푸터 제외)이 800자 미만이면 noindex,follow + 사이트맵 제외.
    # 서치콘솔 노출이 있었던 주소(GSC_KEEP)는 지키고 글을 보강한다. 글이 늘면 다음 빌드에서 자동으로 풀린다.
    out = set()
    for p in pages:
        u = url(p)
        if not index_worthy(p): continue
        f = os.path.join(OUT, u[len(ROOT):], 'index.html')
        try: h = open(f, encoding='utf-8').read()
        except OSError: continue
        if u in GA_VISITED:   # 2026-12-23 17시(16시 두 AI 토론): 방문 기록이 있어 색인은 지키지만 본문이 800자 미만인 선수 페이지는 구매 버튼을 두지 않는다(영구 기준, 글이 늘면 자동으로 돌아옴)
            if 'name="robots"' not in h and _body_chars(h) < limit and 'coupang.com' in h:
                h2 = re.sub(r'<div class="cpp">.*?</div>', '', h, flags=re.S)
                h2 = re.sub(r'<a\b[^>]*coupang\.com[^>]*>.*?</a>', '', h2, flags=re.S)
                if h2 != h: open(f, 'w', encoding='utf-8').write(h2); THIN_NOBUY.append(u)
            continue
        if 'name="robots"' in h or _body_chars(h, cards=u not in GSC_KEEP) >= limit: continue
        h = h.replace('<meta name="google-adsense-account"', '<meta name="robots" content="noindex,follow" data-qg="1"><meta name="google-adsense-account"', 1)
        open(f, 'w', encoding='utf-8').write(h); out.add(u); THIN_GATE.append(u)
    print('thin_gate', len(out), sorted(out)[:10], 'thin_nobuy', THIN_NOBUY)
    return out

def compare_pages(ps):
    out = []
    def users_of(name, k):
        n = skey(name); S_ = MSPEC if k == 'mouse' else (MONSPEC if k == 'monitor' else KBSPEC)
        sp = S_.get(n); keys = {skey(a) for a in ([sp['name']] + sp.get('alias', []))} if sp else {n}
        us = [p for p in ps if k in p['gear'] and skey(p['gear'][k]['full']) in keys]
        return sp, us
    links = []
    for k, a, b in CMP_PAIRS:
        sa, ua = users_of(a, k); sb, ub = users_of(b, k)
        if not (sa and sb): continue
        nick_ = lambda n: (PRODUCT_KO.get(norm(n), '') or '').split(',')[0].strip() or prod_ko(n)
        ka, kb = nick_(a), nick_(b)
        sl = f"{slug(a)}-vs-{slug(b)}"; path = f"{ROOT}compare/{sl}/"
        if sl in {d['slug'] for d in DEEP}: continue   # 심층 비교 글(pro_guides.py)이 대신 나간다
        ga = collections.Counter(GAMES[p['game']] for p in ua); gb = collections.Counter(GAMES[p['game']] for p in ub)
        ya = [int(p['date'][:4]) for p in ua if p['date'][:4].isdigit()]; yb = [int(p['date'][:4]) for p in ub if p['date'][:4].isdigit()]
        ra = sum(1 for y in ya if y >= int(TODAY[:4]) - 1); rb = sum(1 for y in yb if y >= int(TODAY[:4]) - 1)
        if k == 'mouse':
            spec_rows = [('무게', f"{sa['g']}g", f"{sb['g']}g"), ('길이', f"{sa.get('l', '-')}mm", f"{sb.get('l', '-')}mm"), ('너비', f"{sa.get('w', '-')}mm", f"{sb.get('w', '-')}mm"),
                         ('높이', f"{sa.get('h', '-')}mm", f"{sb.get('h', '-')}mm"), ('센서', sa.get('sensor', '-'), sb.get('sensor', '-')), ('연결', sa.get('conn', '-'), sb.get('conn', '-')),
                         ('모양', sa.get('shape', '-'), sb.get('shape', '-')), ('출시', f"{sa['year']}년" if sa.get('year') else '-', f"{sb['year']}년" if sb.get('year') else '-')]
        elif k == 'monitor':
            spec_rows = [('크기', sa.get('size', '-'), sb.get('size', '-')), ('최대 주사율', f"{sa['hz']}Hz", f"{sb['hz']}Hz"), ('패널', sa.get('panel', '-'), sb.get('panel', '-')), ('특징', sa.get('extra', '-'), sb.get('extra', '-'))]
        else:
            da, db = dict(sa['rows']), dict(sb['rows'])
            labs = list(dict.fromkeys([r[0] for r in sa['rows']] + [r[0] for r in sb['rows']]))
            spec_rows = [(x, da.get(x, '-'), db.get(x, '-')) for x in labs]
        spec_rows += [('프로 사용자', f"{len(ua):,}명", f"{len(ub):,}명"), (f"최근 2년 기록", f"{ra:,}명", f"{rb:,}명"),
                      ('많이 쓰는 게임', ', '.join(f'{g} {v}' for g, v in ga.most_common(3)) or '-', ', '.join(f'{g} {v}' for g, v in gb.most_common(3)) or '-')]
        tr = ''.join(f"<tr><td class='mut'>{x}</td><td>{esc(str(y))}</td><td>{esc(str(z))}</td></tr>" for x, y, z in spec_rows)
        pts = []
        if k == 'mouse':
            dg = sa['g'] - sb['g']
            if dg: pts.append(f"더 가벼운 쪽은 {esc(ka if dg < 0 else kb)}입니다({abs(dg)}g 차이).")
            if sa.get('l') and sb.get('l'):
                dl = round(sa['l'] - sb['l'], 1); dw = round(sa['w'] - sb['w'], 1); dh = round(sa['h'] - sb['h'], 1)
                pts.append(f"크기는 길이 {abs(dl)}mm, 너비 {abs(dw)}mm, 높이 {abs(dh)}mm 차이로, " + ("손에 쥐었을 때 거의 같은 크기로 느껴질 만한 차이입니다." if max(abs(dl), abs(dw), abs(dh)) < 3 else f"{esc(ka if sa['l'] * sa['w'] > sb['l'] * sb['w'] else kb)} 쪽이 더 큰 편입니다."))
            if sa.get('shape', '').split('(')[0].strip() != sb.get('shape', '').split('(')[0].strip(): pts.append(f"모양이 다릅니다: {esc(ka)}는 {esc(sa.get('shape', ''))}, {esc(kb)}는 {esc(sb.get('shape', ''))}입니다. 대칭형은 손끝·클로 그립에, 인체공학형은 손바닥을 얹는 팜 그립에 많이 쓰입니다.")
        elif k == 'monitor':
            if sa['hz'] != sb['hz']: pts.append(f"주사율이 더 높은 쪽은 {esc(ka if sa['hz'] > sb['hz'] else kb)}입니다({abs(sa['hz'] - sb['hz'])}Hz 차이). 높은 주사율을 제대로 쓰려면 게임에서 그만큼 프레임이 나와야 합니다.")
        if k == 'keyboard':
            pts.append(f"두 키보드 모두 래피드 트리거를 지원합니다. 가장 큰 차이는 배열(크기)과 스위치 방식입니다. 작은 배열일수록 마우스를 움직일 공간이 넓어집니다.")
        pts.append(f"프로 사용자는 {esc(ka)} {len(ua):,}명, {esc(kb)} {len(ub):,}명이고, 최근 2년 기록만 보면 {esc(ka)} {ra:,}명, {esc(kb)} {rb:,}명입니다." + (f" 요즘 프로들 사이에서는 {esc(ka if ra > rb else kb)} 쪽이 더 많이 보입니다." if ra != rb else ''))
        # 페이지마다 다른 실제 기록: 연도별 사용자 수 · 쓰는 한국 선수 (애드센스 얇은 비교 페이지 보강, 2026-12-22)
        _y0 = int(TODAY[:4]); _yrs = list(range(_y0 - 4, _y0 + 1))
        _ca = collections.Counter(ya); _cb = collections.Counter(yb)
        yr_tr = ''.join(f"<tr><td><b>{y}</b></td><td class='c'>{_ca[y]:,}명</td><td class='c'>{_cb[y]:,}명</td></tr>" for y in _yrs)
        _tot_a = sum(_ca[y] for y in _yrs); _tot_b = sum(_cb[y] for y in _yrs)
        _peak = lambda c_: max(_yrs, key=lambda y: (c_[y], y)) if any(c_[y] for y in _yrs) else None
        yr_txt = (f"<p>장비 기록이 마지막으로 확인된 해를 기준으로 셌습니다. 최근 5년 기록은 {esc(ka)} {_tot_a:,}명, {esc(kb)} {_tot_b:,}명이고, "
                  + (f"가장 많이 확인된 해는 {esc(ka)} {_peak(_ca)}년, {esc(kb)} {_peak(_cb)}년입니다. " if _peak(_ca) and _peak(_cb) else '')
                  + "선수는 장비를 바꿔도 기록이 늦게 고쳐질 수 있어, 올해 숫자는 실제보다 적게 보일 수 있습니다.</p>")
        def _kr(us):
            L = sorted([p for p in us if p['kr']], key=lambda p: p['date'] or '', reverse=True)
            return L, ', '.join(f"<a href='{url(p)}'>{esc(disp(p))}</a> <span class='mut'>({esc(GAMES[p['game']])}{' · ' + esc(p['date'][:4]) if p['date'][:4].isdigit() else ''})</span>" for p in L[:8])
        kra, kla = _kr(ua); krb, klb = _kr(ub)
        kr_html = ''.join(f"<p><b>{esc(n_)}</b> — 한국 선수 {len(L_):,}명" + (f": {t_}" + (' 외' if len(L_) > 8 else '') if L_ else ' (기록 없음)') + "</p>" for n_, L_, t_ in ((ka, kra, kla), (kb, krb, klb)))
        rec_html = f"""<section class="sec"><div class="sec-h"><div><h2>연도별 프로 기록</h2></div></div><div class="tw"><table class="tbl"><thead><tr><th>확인된 해</th><th>{esc(ka)}</th><th>{esc(kb)}</th></tr></thead><tbody>{yr_tr}</tbody></table></div><div class="panel">{yr_txt}</div></section>
<section class="sec"><div class="sec-h"><div><h2>쓰는 한국 선수</h2><p>최근 기록 순, 선수 이름을 누르면 감도·전체 장비와 출처</p></div></div><div class="panel">{kr_html}</div></section>"""
        qas = [(f"{ka}, {kb} 중 뭘 사야 하나요?", "손 크기와 잡는 방식이 가장 중요합니다. 무게와 크기 차이를 위 표로 비교하고, 지금 쓰는 마우스와 비슷한 크기를 고르면 실패가 적습니다. 프로 사용자 수는 검증된 정도를 보여줄 뿐 정답은 아닙니다." if k == 'mouse' else ("내 컴퓨터가 게임에서 낼 수 있는 프레임을 먼저 확인하세요. 프레임이 높은 주사율만큼 나오지 않으면 비싼 모니터의 장점을 다 쓰지 못합니다." if k == 'monitor' else "책상 공간과 쓰는 키를 먼저 생각하세요. 숫자키·방향키를 자주 쓰면 텐키리스, 마우스 공간이 가장 중요하면 60%가 맞습니다. 래피드 트리거 감도는 두 제품 모두 프로그램에서 조절할 수 있습니다.")),
               ("스펙은 어디서 가져왔나요?", "제조사 공식 제품·고객지원 페이지의 수치입니다. 각 장비 페이지에서 출처 링크를 볼 수 있습니다."),
               ("프로 사용자 수는 어떻게 셌나요?", "공개 위키의 프로 선수 장비 기록 중 해당 제품을 쓰는 선수를 셌습니다. 같은 제품의 다른 표기(대소문자 등)는 하나로 묶었습니다.")]
        fh, fld = faq(qas)
        card = lambda n, sp: f"<div class='gc'>{img_for(n, k, 'gimg')}<div class='m'>{glink(n)}</div>{buy(n)}</div>"
        body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}compare/">장비 비교</a> / {esc(ka)} vs {esc(kb)}</div><h1>{esc(ka)} <em>vs</em> {esc(kb)}</h1>
<p class="lead">{esc(a)}{jn(a, '와', '제품')} {esc(b)}{jn(b, '을', '제품')} 제조사 공식 스펙과 실제 프로 사용 기록으로 비교했습니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="gear">{card(a, sa)}{card(b, sb)}</div></section>
<section class="sec"><div class="sec-h"><div><h2>한눈에 비교</h2></div></div><div class="tw"><table class="tbl"><thead><tr><th></th><th>{esc(ka)}</th><th>{esc(kb)}</th></tr></thead><tbody>{tr}</tbody></table></div></section>
<section class="sec"><div class="sec-h"><div><h2>차이 정리</h2></div></div><div class="panel">{''.join(f'<p>{x}</p>' for x in pts)}</div></section>
{rec_html}{fh}<section class="sec"><div class="chips"><a href="{ROOT}compare/">다른 장비 비교</a>{W_REP if k == 'mouse' else ''}<a href="{ROOT}mouse-size/">마우스 크기·무게 비교</a><a href="{ROOT}best/{k}/">프로 {SLOT_KO[k]} 순위</a></div></section></main>"""
        write(path, shell((f"{ka} {sa['g']}g vs {kb} {sb['g']}g — 무게·크기 차이" if k == 'mouse' else f"{ka} vs {kb} 비교 — " + ("주사율·패널·스펙" if k == 'monitor' else "배열·스위치·래피드 트리거")) + f"·프로 사용자 수 ({SITE})", f"{a}, {b} 비교. 공식 스펙(" + ("무게·크기·센서" if k == 'mouse' else ("주사율·패널" if k == 'monitor' else "배열·스위치·래피드 트리거")) + f")과 프로 사용자 {len(ua):,}명 vs {len(ub):,}명 기록으로 차이를 정리했습니다.", path, body,
            ld=[fld, crumbs_ld([(SITE, ROOT), ("장비 비교", f"{ROOT}compare/"), (f"{ka} vs {kb}", path)])], keywords=f"{ka} vs {kb}, {ka} {kb} 비교, {a} vs {b}, {ka} 차이, {kb} 차이"))
        out.append(path); links.append((path, ka, kb, k))
    if links:
        path = f"{ROOT}compare/"
        deep = ''.join(f"<a class='gpost' href='{ROOT}compare/{d['slug']}/'><span class='tagx'>{SLOT_KO[d['slot']]}</span><b>{esc(d['title'])}</b><span class='mut'>{esc(d['desc'])}</span></a>" for d in DEEP)
        lis = ''.join(f"<a class='gc' href='{u}' style='display:block'><div class='mut'>{SLOT_KO[k]}</div><div class='m'>{esc(x)} <span style='color:#ff4d5a'>vs</span> {esc(y)}</div></a>" for u, x, y, k in links)
        body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 장비 비교</div><h1>인기 장비 <em>1:1 비교</em></h1><p class="lead">많이 고민하는 장비 두 개를 공식 스펙과 프로 사용 기록으로 나란히 비교했습니다. 원하는 두 제품을 직접 고르려면 <a href="{ROOT}vs/">장비 비교 도구</a>를 쓰세요.</p></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>자세히 비교한 글</h2><p>프로 사용률·실제 가격·단점까지</p></div></div><div class="gposts">{deep}</div></section>
<section class="sec"><div class="sec-h"><div><h2>스펙으로 빠르게 비교</h2></div></div><div class="gear">{lis}</div></section></main>"""
        write(path, shell(f"인기 게이밍 장비 1:1 비교 — 지슈라2 vs 바이퍼 V3 프로 등 ({SITE})", "지슈라2 vs 바이퍼 V3 프로, 데스애더 V3 프로 vs V4 프로, XL2546K vs XL2566K 등 인기 게이밍 장비를 공식 스펙과 프로 사용자 수로 비교.", path, body, ld=[crumbs_ld([(SITE, ROOT), ("장비 비교", path)])], keywords="게이밍 마우스 비교, 지슈라2 바이퍼 비교, 데스애더 비교, 조위 모니터 비교"))
        out.append(path)
    return out

GLOSSARY = [
 ('마우스', [
  ('DPI (CPI)', 'dpi', '마우스를 1인치(2.54cm) 움직일 때 커서가 몇 화소 움직이는지를 나타내는 값입니다. 높다고 조준이 좋아지는 것은 아니며, 프로들은 대부분 400~1600 사이를 씁니다.', 'guide/gaming-mouse-guide/'),
  ('eDPI', 'edpi', 'DPI에 게임 안 감도를 곱한 값으로, 실제로 얼마나 민감한지를 게임끼리·사람끼리 비교할 때 씁니다. 예를 들어 800 DPI에 감도 0.4면 eDPI는 320입니다.', 'guide/edpi-sensitivity-guide/'),
  ('폴링 레이트', 'polling', '마우스가 1초에 컴퓨터로 위치를 몇 번 보내는지입니다. 1000Hz는 1ms마다 한 번입니다. 최근에는 4000Hz·8000Hz를 지원하는 무선 마우스도 많지만, 높을수록 배터리와 컴퓨터 부담이 커집니다.', 'report/pro-mouse-polling-rate/'),
  ('센서', 'sensor', '마우스 바닥에서 움직임을 읽는 부품입니다. 요즘 게이밍 마우스 센서는 대부분 프로 수준으로 충분히 정확해서, 센서보다 모양과 무게가 선택에 더 중요합니다.', 'mouse-size/'),
  ('리프트 오프 거리 (LOD)', 'lod', '마우스를 패드에서 들어 올렸을 때 센서가 움직임을 더 이상 읽지 않는 높이입니다. 낮을수록 마우스를 들어 옮길 때 커서가 덜 튑니다. 저감도로 마우스를 자주 드는 FPS 유저에게 중요합니다.', None),
  ('그립 (팜·클로·핑거팁)', 'grip', '마우스를 잡는 방식입니다. 팜은 손바닥 전체를 얹고, 클로는 손가락을 세워 손바닥 뒤쪽만 닿게 하며, 핑거팁은 손끝만 닿게 잡습니다. 같은 손이라도 그립에 따라 맞는 마우스 크기가 달라집니다.', 'mouse-size/'),
  ('대칭형 / 인체공학형', 'shape', '대칭형은 좌우가 같은 모양이라 다양한 그립에 무난하고, 인체공학형은 오른손 모양에 맞춰 오른쪽으로 기울어져 손바닥을 얹는 팜 그립에 편합니다.', 'compare/'),
  ('PTFE 피트', 'ptfe', '마우스 바닥에 붙은 미끄럼 패드 재질입니다. 순수 PTFE일수록 부드럽게 미끄러지며, 닳으면 교체할 수 있습니다.', 'guide/gear-cleaning-care/'),
 ]),
 ('키보드', [
  ('래피드 트리거', 'rapid-trigger', '키를 아주 조금만 떼도 곧바로 입력이 끊기고, 다시 조금만 눌러도 곧바로 입력되게 하는 기능입니다. 멈췄다 움직이는 동작이 빨라져 발로란트·CS2 같은 FPS에서 인기입니다.', 'guide/rapid-trigger-keyboard/'),
  ('자석축 (홀 이펙트)', 'hall-effect', '키 안의 자석과 센서로 키가 얼마나 눌렸는지를 연속적으로 읽는 스위치입니다. 입력 지점을 바꿀 수 있고 래피드 트리거를 쓸 수 있습니다.', 'guide/rapid-trigger-keyboard/'),
  ('입력 지점 (액추에이션 포인트)', 'actuation', '키를 얼마나 깊이 눌러야 입력되는지입니다. 짧을수록 빨리 입력되지만 실수로 눌리기도 쉬워집니다. 자석축 키보드는 이 값을 키마다 바꿀 수 있습니다.', None),
  ('텐키리스 (TKL) / 60%', 'layout', '텐키리스는 오른쪽 숫자 키패드를 뺀 배열, 60%는 숫자 키패드·방향키·기능키 줄까지 뺀 작은 배열입니다. 키보드가 작을수록 마우스를 움직일 공간이 넓어져 프로들이 선호합니다.', 'best/keyboard/'),
  ('SOCD', 'socd', '반대 방향 키(예: A와 D)를 동시에 눌렀을 때 어느 쪽을 입력으로 칠지 정하는 기능입니다. 게임에 따라 대회 규정으로 금지되기도 하니 공지를 확인하세요.', None),
 ]),
 ('모니터', [
  ('주사율 (Hz)', 'hz', '화면이 1초에 몇 번 새 그림으로 바뀌는지입니다. 240Hz는 1초에 240번입니다. 높을수록 움직임이 부드럽지만, 게임 프레임이 그만큼 나와야 효과를 봅니다.', 'guide/240hz-vs-360hz/'),
  ('응답 속도', 'response', '화소가 한 색에서 다른 색으로 바뀌는 데 걸리는 시간입니다. 느리면 빠르게 움직이는 물체 뒤에 잔상이 남습니다.', None),
  ('TN / IPS / OLED 패널', 'panel', 'TN은 빠르지만 색이 덜 선명하고, IPS는 색이 좋고 충분히 빠르며, OLED는 화소가 스스로 빛나 응답이 매우 빠르고 명암비가 뛰어납니다. 대회용 모니터는 오랫동안 빠른 TN이 주류였습니다.', 'best/monitor/'),
  ('DyAc (잔상 감소)', 'dyac', '조위 모니터의 백라이트를 짧게 깜빡여 움직임 잔상을 줄이는 기술입니다. 총을 쏠 때 화면 흔들림이 또렷하게 보이는 효과가 있습니다. 화면이 조금 어두워질 수 있습니다.', 'compare/'),
  ('4:3 늘리기 해상도', 'stretched', '4:3 비율 해상도(예: 1280x960)를 와이드 모니터에 가로로 늘려 쓰는 방식입니다. CS2에서 캐릭터가 넓게 보여 프로들이 많이 씁니다.', 'guide/cs2-stretched-4-3/'),
 ]),
 ('헤드셋·마우스패드', [
  ('오픈형 / 밀폐형', 'open-closed', '오픈형은 이어컵 뒤가 뚫려 있어 소리가 넓게 퍼지고 방향을 잡기 쉽지만 소리가 밖으로 샙니다. 밀폐형은 외부 소음을 막아 대회장이나 시끄러운 곳에 맞습니다.', 'guide/headphones-vs-gaming-headset/'),
  ('가상 7.1 서라운드', 'surround', '스테레오 헤드셋으로 여러 방향 스피커가 있는 것처럼 들리게 하는 소프트웨어 효과입니다. 게임에 따라 오히려 방향이 흐려진다는 사람도 많아, 프로들은 꺼 두는 경우가 많습니다.', 'guide/fps-headset-guide/'),
  ('컨트롤 / 스피드 패드', 'pad-speed', '컨트롤 패드는 마찰이 커서 마우스를 멈추기 쉽고, 스피드 패드는 잘 미끄러져 빠르게 움직이기 좋습니다. 프로들은 천 재질의 컨트롤 성향 패드를 많이 씁니다.', 'guide/mousepad-guide/'),
 ]),
]

def glossary_page():
    path = f"{ROOT}glossary/"
    secs = ''
    terms = []
    for cat, items in GLOSSARY:
        secs += f"<section class='sec'><div class='sec-h'><div><h2>{esc(cat)}</h2></div></div><div class='panel'>"
        for t, aid, d, link in items:
            terms.append({"@type": "DefinedTerm", "name": t, "description": d})
            secs += f"<div id='{aid}' style='padding:12px 0;border-bottom:1px solid #22262e'><h3 style='margin:0 0 6px;font-size:18px'>{esc(t)}</h3><p style='margin:0'>{esc(d)}</p>" + (f"<p style='margin:6px 0 0'><a href='{ROOT}{link}'>더 알아보기 →</a></p>" if link else '') + "</div>"
        secs += "</div></section>"
    toc = ''.join(f"<a href='#{aid}'>{esc(t.split(' (')[0])}</a>" for _, items in GLOSSARY for t, aid, _, _ in items)
    ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "게이밍 장비 용어 사전", "hasDefinedTerm": terms}
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}guide/">가이드</a> / 용어 사전</div><h1>게이밍 장비 <em>용어 사전</em></h1>
<p class="lead">DPI, eDPI, 래피드 트리거, 주사율, DyAc… 장비를 고를 때 자주 보는 말 {len(terms)}개를 쉬운 말로 풀었습니다.</p><div class="chips" style="margin-top:14px">{toc}</div></div></section>
<main class="wrap">{secs}</main>"""
    write(path, shell(f"게이밍 장비 용어 사전 — DPI·eDPI·폴링레이트·래피드 트리거·주사율 뜻 ({SITE})", "게이밍 마우스·키보드·모니터·헤드셋 용어를 쉽게 정리. DPI, eDPI, 폴링 레이트, 리프트 오프 거리, 래피드 트리거, 자석축, 주사율, DyAc, 4:3 늘리기 뜻.", path, body,
        ld=[ld, crumbs_ld([(SITE, ROOT), ("가이드", f"{ROOT}guide/"), ("용어 사전", path)])], keywords="DPI 뜻, eDPI 뜻, 폴링레이트 뜻, 래피드 트리거 뜻, 홀 이펙트 키보드, 주사율 뜻, DyAc 뜻, LOD 뜻, 게이밍 용어"))
    return path

def quiz_page(pages):
    path = f"{ROOT}quiz/"
    byk = {f"{p['game']}:{p['slug'].lower()}": p for p in pages}
    pool = [byk[k] for k in FAMOUS if k in byk] + sorted([p for p in pages if p['kr'] and len(p['gear']) >= 4], key=lambda p: -(int(p['date'][:4]) if p['date'][:4].isdigit() else 0))[:40]
    seen, Q = set(), []
    for p in pool:
        if id(p) in seen or len(p['gear']) < 3: continue
        seen.add(id(p))
        Q.append([p['id'], nick(p) or ko_name(p) or '', GAMES[p['game']], p['team'] or '', [[SLOT_KO[k], p['gear'][k]['full']] for k, _ in SLOTS if k in p['gear']] + ([['감도', f"DPI {p['set'].get('dpi', '-')} · 감도 {p['set'].get('sens', '-')} (eDPI {p['set']['edpi']:g})"]] if (p.get('set') or {}).get('edpi') else []), url(p)])
    if len(Q) < 12: return None
    data = json.dumps(Q, ensure_ascii=False)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 오늘의 퀴즈</div><h1>장비만 보고 <em>프로 맞히기</em></h1>
<p class="lead">매일 5문제. 마우스·키보드·모니터 세팅만 보고 누구의 장비인지 맞혀 보세요. 날마다 문제가 바뀌고, 연속 기록이 쌓입니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="panel" id="qz" style="min-height:320px"></div></section>
<section class="sec"><div class="chips"><a href="{ROOT}match/">내 장비랑 같은 프로 찾기</a><a href="{ROOT}best/mouse/">프로 마우스 순위</a><a href="{ROOT}kr/">한국 선수 장비</a></div></section></main>
<script>(function(){{var Q={data};var $=function(i){{return document.getElementById(i)}};
var d=Math.floor((Date.now()+9*3600e3)/864e5),seed=d*9301+49297;function rnd(){{seed=(seed*9301+49297)%233280;return seed/233280}}
var idx=Q.map(function(_,i){{return i}});for(var i=idx.length-1;i>0;i--){{var j=Math.floor(rnd()*(i+1));var t=idx[i];idx[i]=idx[j];idx[j]=t}}
var qs=idx.slice(0,5).map(function(a){{var o=[a],tr=0;while(o.length<4){{var b=Math.floor(rnd()*Q.length);tr++;if(o.indexOf(b)<0&&(Q[b][2]===Q[a][2]||tr>60))o.push(b)}}for(var i=3;i>0;i--){{var j=Math.floor(rnd()*(i+1));var t=o[i];o[i]=o[j];o[j]=t}}return {{a:a,o:o}}}});
var K='pgn_quiz',S={{}};try{{S=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
var cur=0,res=[];if(S.day===d&&S.res){{res=S.res;cur=5}}
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function nm(q){{return esc(q[0])+(q[1]?' <span style="color:#8d93a0">('+esc(q[1])+')</span>':'')}}
function draw(){{if(cur>=5)return done();var q=qs[cur],p=Q[q.a];
$('qz').innerHTML='<div style="color:#8d93a0;font-size:13px">문제 '+(cur+1)+' / 5 · '+esc(p[2])+' 프로</div><h2 style="margin:6px 0 14px">이 장비를 쓰는 선수는?</h2>'+p[4].map(function(g){{return '<div style="padding:8px 12px;margin:6px 0;border:1px solid #2a2e37;border-radius:10px"><span style="color:#8d93a0;font-size:13px">'+esc(g[0])+'</span><br><b>'+esc(g[1])+'</b></div>'}}).join('')+'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px">'+q.o.map(function(o){{return '<button data-o="'+o+'" style="padding:14px;font-size:16px;border-radius:12px;border:1px solid #2a2e37;background:#15181f;color:#eceef2;cursor:pointer">'+nm(Q[o])+'</button>'}}).join('')+'</div>';
[].forEach.call($('qz').querySelectorAll('button'),function(b){{b.onclick=function(){{var ok=+b.dataset.o===q.a;res.push(ok?1:0);b.style.background=ok?'#1f6f4a':'#7a2530';
[].forEach.call($('qz').querySelectorAll('button'),function(x){{x.disabled=true;if(+x.dataset.o===q.a)x.style.background='#1f6f4a'}});
var nx=document.createElement('div');nx.style.marginTop='12px';nx.innerHTML=(ok?'<b style="color:#7de0a8">정답!</b> ':'<b style="color:#ff7a84">아쉬워요.</b> 정답은 '+nm(p)+' ')+' · <a href="'+p[5]+'" target="_blank">장비 전체 보기</a><br><button style="margin-top:10px;padding:12px 18px;border-radius:12px;border:0;background:#ff4d5a;color:#fff;font-size:16px;cursor:pointer">'+(cur<4?'다음 문제 →':'결과 보기')+'</button>';
$('qz').appendChild(nx);nx.querySelector('button').onclick=function(){{cur++;draw()}};
if(res.length===5)save()}}}})}}
function save(){{var st=S.last===d-1?(S.streak||0)+1:(S.last===d?(S.streak||1):1);S={{day:d,res:res,last:d,streak:st,best:Math.max(S.best||0,st)}};try{{localStorage.setItem(K,JSON.stringify(S))}}catch(e){{}}}}
function done(){{var sc=res.reduce(function(a,b){{return a+b}},0),em=res.map(function(x){{return x?'🟩':'🟥'}}).join('');
var txt='프로장비노트 오늘의 퀴즈 '+sc+'/5\\n'+em+'\\nhttps://progearnote.com/quiz/';
$('qz').innerHTML='<h2 style="margin-top:0">오늘의 결과 <span style="color:#ff4d5a">'+sc+' / 5</span></h2><div style="font-size:32px;letter-spacing:4px">'+em+'</div><p>연속 참여 <b>'+(S.streak||1)+'일</b> · 최고 '+(S.best||1)+'일</p><p style="color:#8d93a0">내일 새 문제가 나옵니다.</p><button id="qs" style="padding:12px 18px;border-radius:12px;border:0;background:#ff4d5a;color:#fff;font-size:16px;cursor:pointer">결과 공유하기</button> <a href="{ROOT}match/" style="margin-left:10px">내 장비랑 같은 프로 찾기 →</a>';
$('qs').onclick=function(){{if(navigator.share){{navigator.share({{text:txt}}).catch(function(){{}})}}else if(navigator.clipboard){{navigator.clipboard.writeText(txt);$('qs').textContent='복사됐어요!'}}}}}}
draw()}})()</script>"""
    write(path, shell(f"오늘의 퀴즈 — 장비만 보고 프로게이머 맞히기 ({SITE})", "매일 바뀌는 5문제. 마우스·키보드·모니터 세팅만 보고 텐지·심플·카르페 같은 프로게이머를 맞혀 보세요. 결과 공유와 연속 기록 지원.", path, body,
        ld=[crumbs_ld([(SITE, ROOT), ("오늘의 퀴즈", path)])], keywords="프로게이머 퀴즈, 게이밍 장비 퀴즈, 발로란트 퀴즈, CS2 퀴즈, 프로 장비 맞히기"))
    return path

import pad_finder
def edpi_page(ps):
    path = f"{ROOT}edpi/"
    games = [(g, GEDPI[g]) for g in GAMES if len(GEDPI.get(g) or []) >= 20]
    if not games: return None
    D = {}
    for g, L in games:
        pl = sorted([[p['set']['edpi'], p['id'], url(p)] for p in ps if p['game'] == g and p['set'].get('edpi') and page_worthy(p)], key=lambda x: x[0])
        D[GAME_SHORT[g]] = {'n': GAMES[g], 'L': L, 'p': pl}
    opts = ''.join(f"<option value='{GAME_SHORT[g]}'>{esc(GAMES[g])} (프로 {len(L):,}명)</option>" for g, L in games)
    rows = ''.join(f"<tr><td>" + (f"<a href='{ROOT}{GAME_SHORT[g]}/sens/'>{esc(GAMES[g])}</a>" if len(L) >= 50 else esc(GAMES[g])) + f"</td><td class='c'>{len(L):,}명</td><td class='c'><b>{L[len(L)//2]:g}</b></td><td class='c'>{L[len(L)//4]:g} ~ {L[len(L)*3//4]:g}</td></tr>" for g, L in games)
    now_t, now_n = sens_table(ps, full=True); R_ = {g: sens_recent(ps, g) for g in YAW}; Y_ = int(TODAY[:4]) - 1
    pg_ = [p for p in ps if page_worthy(p)]
    def ptab(L): return ("<div class='tw'><table class='tbl'><thead><tr><th>선수</th><th>게임</th><th>DPI</th><th>감도</th><th>eDPI</th><th>한 바퀴</th><th>기록</th></tr></thead><tbody>"
        + ''.join(f"<tr><td><a href='{url(p)}'>{esc(disp(p))}</a></td><td>{esc(GAME_SEARCH.get(p['game'], GAMES[p['game']]))}</td><td class='c'>{p['set']['dpi']}</td><td class='c'>{p['set']['sens']:g}</td><td class='c'><b>{p['set']['edpi']:g}</b></td><td class='c'>{sens_cm(p):.0f}cm</td><td class='c'>{esc((p['set'].get('date') or p['date'])[:7])}</td></tr>" for p in L) + "</tbody></table></div>")
    lead_ = ' · '.join(f"{GAME_SEARCH.get(g, GAMES[g])} <b>{R_[g]['med']:g}</b>" for g in YAW if R_[g])
    now_html = (f"<section class='sec'><div class='sec-h'><div><h2>{Y_}년 이후 프로 감도 — 게임별 중앙값</h2><p>최근 기록 {now_n}명 · 게임 이름을 누르면 선수별 전체 표</p></div></div>{now_t}"
                "<p class='note'>eDPI는 DPI×게임 감도입니다. 게임마다 감도 단위가 달라 eDPI끼리는 비교할 수 없고, 게임끼리 비교할 때는 한 바퀴 거리를 봅니다. 레인보우 식스는 게임 안 감도 배수를 기본값으로 놓고 환산한 값이라 배수를 바꾼 선수는 실제와 다릅니다. 한 바퀴 환산이 8~150cm를 벗어난 기록은 입력 오류로 보고 뺐습니다.</p></section>"
                f"<section class='sec'><div class='sec-h'><div><h2>한국 프로 감도</h2><p>2023년 이후 기록, 최근 확인 순</p></div><a class='more' href='{ROOT}kr/'>한국 선수 전체 →</a></div>{ptab(sens_people(pg_, True, 15))}</section>"
                f"<section class='sec'><div class='sec-h'><div><h2>많이 찾는 해외 프로 감도</h2><p>2023년 이후 기록, 최근 확인 순</p></div></div>{ptab(sens_people(pg_, False, 15))}</section>") if now_t else ''
    use_html = ""
    if R_.get('valorant') and R_.get('counterstrike') and R_.get('overwatch'):
        v_, c_, o_ = R_['valorant'], R_['counterstrike'], R_['overwatch']
        use_html = (f"<section class='sec prose'><h2>프로 감도, 이렇게 쓰세요</h2><p>감도를 처음 정한다면 프로 중앙값을 출발점으로 참고하세요. 누구에게나 맞는 정답은 아닙니다. DPI를 800으로 놓으면 발로란트는 게임 감도 <b>{v_['med'] / 800:.2f}</b>, CS2는 <b>{c_['med'] / 800:.2f}</b>, 오버워치는 <b>{o_['med'] / 800:.1f}</b>이 최근 프로의 한가운데입니다. "
                    f"발로란트 프로의 절반은 eDPI {v_['q1']:g}~{v_['q3']:g} 안에 있습니다.</p><p>마우스패드가 작다면 그대로 따라 하기 어렵습니다. 발로란트 중앙값은 한 바퀴에 {v_['cm']:.0f}cm를 움직이므로, 반 바퀴만 돌아도 {v_['cm'] / 2:.0f}cm가 필요합니다. 가로 {v_['cm'] / 2:.0f}cm보다 좁은 패드를 쓴다면 감도를 조금 높이거나 "
                    f"<a href='{ROOT}report/pro-gamer-mousepad-guide/'>감도에 맞는 마우스패드 크기</a>부터 보세요.</p><p>유명 선수 한 명의 값보다 중앙값과 가운데 절반 범위를 보면 프로들이 주로 쓰는 구간을 알 수 있습니다. 같은 게임에서도 선수끼리 감도가 두 배 넘게 차이 납니다. 값을 정했다면 며칠은 바꾸지 말고 써 보세요. 여러 날 연습해도 조준이 계속 목표를 지나치면 조금 낮추고, 계속 못 미치면 조금 높여 보세요.</p></section>")
    qas = [("eDPI는 어떻게 계산하나요?", "마우스 DPI에 게임 안 감도를 곱하면 됩니다. 예를 들어 800 DPI에 감도 0.4면 eDPI는 320입니다. 같은 게임 안에서는 eDPI가 같으면 체감 감도도 같습니다."),
           ("다른 게임끼리 eDPI를 비교해도 되나요?", "아니요. 게임마다 감도 단위가 달라서 eDPI 숫자를 게임끼리 직접 비교할 수 없습니다. 다른 게임 감도로 옮기려면 감도 변환기를 쓰세요."),
           ("프로 감도 자료는 어디서 왔나요?", "공개 e스포츠 위키 리퀴피디아의 선수 문서에 기록된 마우스 설정을 매일 새벽 받아 계산합니다. 선수가 설정을 바꾸면 반영까지 시간이 걸릴 수 있습니다.")]
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 프로 감도</div><h1>프로 감도 비교 — <em>나는 프로 중 몇 %?</em></h1>
<p class="lead on">{f'{Y_}년 이후 기록된 프로 {now_n}명의 eDPI 중앙값은 {lead_}입니다. 게임마다 감도 단위가 달라 이 숫자는 같은 게임 안에서만 비교하세요. ' if now_n else ''}게임을 고르고 DPI와 감도를 넣으면, 같은 게임 프로들 사이에서 내 감도가 어디쯤인지와 나랑 감도가 가장 비슷한 프로를 알려 드립니다.</p></div></section>
<main class="wrap"><section class="sec"><div class="panel"><div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end">
<label>게임<br><select id="eg" style="font-size:16px;padding:9px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2">{opts}</select></label>
<label>DPI<br><input id="ed" type="number" value="800" style="width:110px;font-size:18px;padding:8px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2"></label>
<label>게임 감도<br><input id="es" type="number" step="0.01" value="0.4" style="width:110px;font-size:18px;padding:8px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2"></label></div>
<div id="eo" style="margin-top:16px"></div></div></section>
{now_html}{use_html}<section class="sec"><div class="sec-h"><div><h2>예전 기록까지 모두 넣은 프로 eDPI</h2><p>날짜와 관계없이 모은 기록 · 위 계산기가 비교하는 자료</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>게임</th><th>프로</th><th>중앙값</th><th>가운데 50%</th></tr></thead><tbody>{rows}</tbody></table></div></section>
{fh}<section class="sec"><div class="chips"><a href="{ROOT}sens/">감도 변환기</a><a href="{ROOT}guide/edpi-sensitivity-guide/">eDPI 가이드</a><a href="{ROOT}guide/windows-mouse-settings/">윈도우 마우스 설정</a><a href="{ROOT}report/pro-mouse-weight-sensitivity/">📊 게임별 프로 감도·무게 비교</a></div></section></main>
<script>(function(){{var D={json.dumps(D, ensure_ascii=False, separators=(',', ':'))};var $=function(i){{return document.getElementById(i)}};
function E(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function run(){{var g=D[$('eg').value],d=parseFloat($('ed').value),s=parseFloat($('es').value);if(!(d>0&&s>0)){{$('eo').innerHTML='DPI와 감도를 넣어 주세요';return}}
var e=Math.round(d*s*100)/100,L=g.L,i=0;while(i<L.length&&L[i]<e)i++;var pc=Math.round(i/L.length*100);
var near=g.p.slice().sort(function(a,b){{return Math.abs(a[0]-e)-Math.abs(b[0]-e)}}).slice(0,6);
$('eo').innerHTML='<div style="font-size:15px">내 eDPI <b style="font-size:26px;color:#ff4d5a">'+e+'</b></div><p>'+E(g.n)+' 프로 '+L.length+'명 중 감도가 낮은 쪽에서 <b>'+pc+'%</b>입니다. '+(pc<35?'프로들보다 느린(낮은) 감도예요.':pc>65?'프로들보다 빠른(높은) 감도예요.':'프로들과 비슷한 감도예요.')+' 중앙값은 '+L[Math.floor(L.length/2)]+'입니다.</p><div style="margin-top:8px;color:#8d93a0;font-size:13px">나랑 감도가 가장 비슷한 프로</div><div class="chips" style="margin-top:6px">'+near.map(function(x){{return '<a href="'+x[2]+'">'+E(x[1])+' · eDPI '+x[0]+'</a>'}}).join('')+'</div>';
try{{localStorage.setItem('pgn_edpi',JSON.stringify([$('eg').value,d,s]))}}catch(e){{}}}}
try{{var v=JSON.parse(localStorage.getItem('pgn_edpi')||'null');if(v&&D[v[0]]){{$('eg').value=v[0];$('ed').value=v[1];$('es').value=v[2]}}}}catch(e){{}}
['eg','ed','es'].forEach(function(i){{$(i).addEventListener('input',run)}});run()}})()</script>"""
    write(path, shell(f"프로 감도 비교 {TODAY[:4]} — 발로란트·오버워치·CS2 프로게이머 DPI·eDPI, 나는 몇 %? ({SITE})", re.sub('<[^>]+>', '', f"프로 eDPI 중앙값: {lead_}. " if now_n else '') + "게임과 DPI·감도를 넣으면 같은 게임 프로들 중 내 감도 위치(%)와 감도가 가장 비슷한 프로를 알려 줍니다. 게임별 프로 eDPI 중앙값 포함.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("프로 감도 비교", path)])], keywords="프로 감도, 프로게이머 감도,발로란트 프로 감도, CS2 프로 감도, eDPI 계산, 감도 비교, 프로게이머 감도 평균, 오버워치 프로 감도"))
    return path

def game_sens_page(gk, ps):
    L = GEDPI.get(gk) or []
    if len(L) < 50: return None
    g = GAME_SEARCH.get(gk, GAMES[gk]); path = f"{ROOT}{GAME_SHORT[gk]}/sens/"; rc = sens_recent(ps, gk)
    sp = [p for p in ps if p['game'] == gk and p['set'].get('edpi')]
    dc = collections.Counter(p['set']['dpi'] for p in sp if p['set'].get('dpi')); dt = sum(dc.values())
    dpi_rows = ''.join(f"<tr><td><b>{d}</b> DPI</td><td class='c'>{v:,}명</td><td><div class='share'><i style='width:{round(v / dt * 100)}%'></i><span>{round(v / dt * 100)}%</span></div></td></tr>" for d, v in dc.most_common(6))
    hz = collections.Counter(re.sub(r'\D', '', p['set'].get('hz', '')) for p in sp if re.sub(r'\D', '', p['set'].get('hz', ''))); ht = sum(hz.values())
    hz_txt = ', '.join(f"{h}Hz {round(v / ht * 100)}%" for h, v in hz.most_common(4)) if ht >= 20 else ''
    med = L[len(L) // 2]; q1, q3 = L[len(L) // 4], L[len(L) * 3 // 4]
    # 히스토그램
    lo, hi = L[int(len(L) * .03)], L[int(len(L) * .97) - 1]
    nb = 12; w = (hi - lo) / nb or 1
    bins = [0] * nb
    for e in L:
        if lo <= e <= hi: bins[min(nb - 1, int((e - lo) / w))] += 1
    mx = max(bins) or 1
    hist = ''.join(f"<div style='flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center'><div style='width:80%;height:{max(2, round(b / mx * 150))}px;background:#ff4d5a;border-radius:4px 4px 0 0'></div><div style='font-size:10px;color:#8d93a0;margin-top:4px'>{round(lo + w * i):g}</div></div>" for i, b in enumerate(bins))
    hist_html = f"<div class='panel'><div style='display:flex;align-items:flex-end;gap:2px;height:180px'>{hist}</div><p class='mut' style='font-size:12px;margin-top:8px'>가로: eDPI · 세로: 프로 수 (양 끝 3%는 제외)</p></div>"
    famous = [p for p in sp if ((f"{p['game']}:{p['slug'].lower()}" in FAMOUS) or p['kr']) and page_worthy(p)]
    rest = sorted([p for p in sp if p not in famous and page_worthy(p)], key=lambda p: (-(int(p['date'][:4]) if p['date'][:4].isdigit() else 0)))
    famous.sort(key=lambda p: not p['kr'])   # 한국 선수 먼저
    show = [p for p in (famous + rest) if isinstance(p['set'].get('sens'), (int, float))]
    def gm(p, k):
        x = p['gear'].get(k); return x['full'] if x and x['full'] else ''
    trs = ''.join(f"<tr data-e='{p['set']['edpi']:g}' data-d='{p['set'].get('dpi', 0)}'><td><a href='{url(p)}'>{esc(p['id'])}</a>{' 🇰🇷' if p['kr'] else ''}<div class='mut' style='font-size:12px'>{esc(p['team'] or '')}</div></td><td class='c'>{p['set'].get('dpi', '-')}</td><td class='c'>{p['set']['sens']:g}</td><td class='c'><b>{p['set']['edpi']:g}</b></td><td style='font-size:13px'>{esc(gm(p, 'mouse'))}</td><td style='font-size:13px'>{esc(gm(p, 'monitor'))}</td></tr>" for p in show)
    qas = [(f"{g} 프로 평균 감도는 얼마인가요?", f"프로장비노트가 모은 {g} 프로 {len(L):,}명의 eDPI(DPI×감도) 중앙값은 {med:g}이고, 가운데 50%는 {q1:g}~{q3:g} 사이입니다. 평균은 극단값에 흔들리기 쉬워 중앙값을 기준으로 봅니다."),
           (f"{g} 프로들은 DPI를 몇으로 쓰나요?", f"가장 많이 쓰는 DPI는 {dc.most_common(1)[0][0]}으로 {round(dc.most_common(1)[0][1] / dt * 100)}%입니다. DPI 자체보다 DPI×감도인 eDPI가 실제 감도를 결정합니다."),
           ("프로 감도를 그대로 따라 해도 되나요?", "출발점으로는 좋지만, 마우스패드 크기와 팔 움직임 습관에 따라 맞는 감도가 다릅니다. 프로 중앙값 근처에서 시작해 며칠씩 써 보며 조금씩 조절하세요.")]
    ow_html, title_ = '', f"{g} 프로 감도 모음 {TODAY[:4]} — 선수 {len(L):,}명 DPI·eDPI 표, 중앙값 {med:g} ({SITE})"
    if gk == 'overwatch' and rc:   # 감도 추천 본문(sens_ow.py)
        import sens_ow
        near = [p for p in sp if sens_year(p) >= rc['y'] and 8 <= sens_cm(p) <= 150]
        ow_html = sens_ow.html(sp, rc, near, ROOT); title_ = f"{sens_ow.TITLE(len(L), rc['med'])} ({SITE})"
        qas.insert(0, ("오버워치 감도 추천 값은 얼마인가요?", f"DPI 800에 게임 감도 {rc['med'] / 800:g}에서 시작하세요. {rc['y']}년 이후 설정이 확인된 프로 {rc['n']}명의 중앙값입니다. 절반은 {rc['q1'] / 800:.2f}~{rc['q3'] / 800:.2f} 사이를 씁니다."))
    if gk == 'valorant' and rc:   # 감도 추천 본문(sens_val.py)
        import sens_val
        near = [p for p in sp if sens_year(p) >= rc['y'] and 8 <= sens_cm(p) <= 150]
        ow_html = sens_val.html(sp, rc, near, ROOT, sens_year, sens_cm, {k: r['cm'] for k, r in (('CS2', sens_recent(ps, 'counterstrike')), ('오버워치', sens_recent(ps, 'overwatch')), ('에이펙스', sens_recent(ps, 'apexlegends'))) if r}, len(L)); title_ = f"{sens_val.TITLE(len(L), rc['med'])} ({SITE})"
        qas.insert(0, ("발로란트 감도 추천 값은 얼마인가요?", f"DPI 800에 게임 감도 {rc['med'] / 800:.2f}(eDPI {rc['med']:g})에서 시작하세요. {rc['y']}년 이후 설정이 확인된 프로 {rc['n']}명의 중앙값입니다. 절반은 DPI 800 기준 {rc['q1'] / 800:.3f}~{rc['q3'] / 800:.3f} 사이를 씁니다."))
        qas.insert(1, ("발로란트 프로들은 DPI 800과 1600 중 무엇을 쓰나요?", f"{rc['y']}년 이후 기록 {rc['n']}명 중 가장 많은 DPI는 {rc['dpi']}({rc['dpi_pct']}%)입니다. eDPI(DPI×감도)가 같으면 게임 안 속도는 같으니, 지금 쓰는 DPI에 맞춰 감도만 바꾸면 됩니다."))
    fh, fld = faq(qas)
    # 판매 개선(2026-12-22): GA4 28일 /ow/sens/ 조회 19·평균 1분 50초인데 쿠팡 버튼 0개 → 감도 요약(추천 본문) 바로 다음에 '감도 기록이 있는 프로가 많이 쓰는 마우스 3개'(ChatGPT 지적: 감도를 보러 온 사람에게 상품을 먼저 보이지 않음)
    _y = rc['y'] if rc else int(TODAY[:4]) - 2
    _mc = collections.Counter(); _nm = {}
    for p in sp:
        f_ = (p['gear'].get('mouse') or {}).get('full') or ''
        if f_ and sens_year(p) >= _y:
            _sp = MSPEC.get(skey(f_))   # 표기만 다른 같은 모델은 공식 스펙 이름으로 묶는다
            k_ = norm(_sp['name']) if _sp else norm(f_)
            _mc[k_] += 1; _nm.setdefault(k_, _sp['name'] if _sp and LINKS.get(norm(_sp['name'])) else f_)
    _top = [(k, v) for k, v in _mc.most_common(12) if LINKS.get(norm(_nm[k])) and norm(_nm[k]) not in DISCONTINUED][:3]
    mouse_sec = ''
    if len(_top) == 3 and sum(_mc.values()) >= 20:
        def _mcard(k, v, i):
            f_ = _nm[k]; sp_ = MSPEC.get(skey(f_)) or {}
            spec = ' · '.join(x for x in [f"{sp_['g']:g}g" if sp_.get('g') else '', sp_.get('shape', '').split('(')[0].strip(), sp_.get('conn', '')] if x)
            c = buy_card(f_) if cp(f_) else buy(f_)
            return (f"<div class='gc'><div class='gc-ic'>{i}위 · {_y}년 이후 {v}명</div><div class='m'>{glink(f_)}</div>"
                    + (f"<p class='mut' style='margin:6px 0'>{esc(spec)}</p>" if spec else '') + c + "</div>")
        # 판매 개선(2026-12-23 03시): 상위 3개가 모두 10만 원 넘으면 '10만 원 이하 중 가장 많이 쓰는 것' 1개를 따로(같은 집계, 2명 이상, 쿠팡 공식 API 조회가 기준)
        _cheap = ''
        _pr = lambda k: int(float(cp(_nm[k])['p'])) if cp(_nm[k]) else None
        if all((_pr(k) or 10**9) > 100000 for k, _ in _top):
            # 최근 2년엔 10만 원 이하 모델이 거의 없어 이 카드만 전체 기록으로 센다(라벨에 '전체 기록' 명시)
            _ma = collections.Counter()
            for p in sp:
                f_ = (p['gear'].get('mouse') or {}).get('full') or ''
                if f_:
                    _sp = MSPEC.get(skey(f_))
                    k_ = norm(_sp['name']) if _sp else norm(f_)
                    _ma[k_] += 1; _nm.setdefault(k_, _sp['name'] if _sp and LINKS.get(norm(_sp['name'])) else f_)
            _tk = {k for k, _ in _top}
            _c = [(k, v) for k, v in _ma.most_common(40) if k not in _tk and v >= 3 and LINKS.get(norm(_nm[k])) and norm(_nm[k]) not in DISCONTINUED and _pr(k) and _pr(k) <= 100000]
            if _c:
                k_, v_ = _c[0]
                _cheap = _mcard(k_, v_, 0).replace(f"0위 · {_y}년 이후 {v_}명", f"10만 원 이하 중 1위 · 전체 기록 {v_}명", 1)
        mouse_sec = (f"<section class='sec'><div class='sec-h'><div><h2>{esc(g)} 프로가 많이 쓰는 마우스 3개{' + 10만 원 이하 1개' if _cheap else ''}</h2><p>{_y}년 이후 감도가 확인된 {esc(g)} 프로 {sum(_mc.values()):,}명의 마우스를 센 순위 · 쿠팡 값은 조회일 기준이며 바뀔 수 있음</p></div></div>"
                     f"<div class='gear'>{''.join(_mcard(k, v, i) for i, (k, v) in enumerate(_top, 1))}{_cheap}</div>"
                     f"<p class='mut' style='font-size:13px'>감도는 마우스보다 패드 크기와 더 관계가 깊습니다. 한 바퀴 거리가 긴 저감도라면 <a href='{ROOT}best/pad/'>프로 마우스패드 순위</a>, 손에 맞는 크기는 <a href='{ROOT}mouse-size/'>마우스 크기 비교</a>에서 보세요.</p></section>")
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}{GAME_SHORT[gk]}/">{esc(g)}</a> / 프로 감도</div><h1>{esc(g)} 프로 <em>감도</em>{' · 감도 추천' if ow_html else ''}</h1>
<p class="lead on">{esc(g)} 프로 {len(L):,}명의 DPI·감도·eDPI를 모았습니다. eDPI 중앙값은 <b>{med:g}</b>, 가운데 50%는 {q1:g}~{q3:g}입니다{('. 폴링 레이트는 ' + hz_txt) if hz_txt else ''}.{f" {rc['y']}년 이후 기록 {rc['n']}명만 보면 중앙값 <b>{rc['med']:g}</b>, 한 바퀴 {rc['cm']:.0f}cm이고, 가장 많이 쓰는 DPI는 {rc['dpi']}({rc['dpi_pct']}%)입니다." if rc else ''}</p>
<div class="chips" style="margin-top:12px"><a href="{ROOT}edpi/">🎯 내 감도는 프로 중 몇 %?</a><a href="{ROOT}sens/">🔁 다른 게임 감도로 바꾸기</a><a href="{ROOT}report/pro-mouse-weight-sensitivity/">📊 게임별 프로 감도·무게 비교</a></div></div></section>
<main class="wrap">{ow_html}{mouse_sec}<section class="sec"><div class="sec-h"><div><h2>eDPI 분포</h2><p>프로들이 몰려 있는 감도 구간</p></div></div>{hist_html}</section>
<section class="sec"><div class="sec-h"><div><h2>DPI 순위</h2></div></div><div class="tw"><table class="tbl"><tbody>{dpi_rows}</tbody></table></div></section>
<section class="sec"><div class="sec-h"><div><h2>{esc(g)} 프로 감도·장비 전체 표</h2><p>{len(show):,}명 · 유명·한국 선수 먼저 · 머리글을 누르면 정렬</p></div></div>
<input id="sq" type="search" placeholder="선수·팀·마우스 검색" style="width:100%;max-width:420px;font-size:16px;padding:10px 12px;border-radius:10px;border:1px solid #2a2e37;background:#0e1015;color:#eceef2;margin-bottom:10px">
<div class="tw"><table class="tbl" id="st"><thead><tr><th>선수</th><th data-s="d" style="cursor:pointer">DPI ↕</th><th>감도</th><th data-s="e" style="cursor:pointer">eDPI ↕</th><th>마우스</th><th>모니터</th></tr></thead><tbody>{trs}</tbody></table></div>
<script>(function(){{var tb=document.querySelector('#st tbody'),rows=[].slice.call(tb.rows),dir={{}};document.getElementById('sq').addEventListener('input',function(){{var q=this.value.toLowerCase();rows.forEach(function(r){{r.style.display=r.textContent.toLowerCase().indexOf(q)>=0?'':'none'}})}});
[].forEach.call(document.querySelectorAll('#st th[data-s]'),function(th){{th.onclick=function(){{var k=th.dataset.s;dir[k]=!dir[k];rows.sort(function(a,b){{return (parseFloat(a.dataset[k])-parseFloat(b.dataset[k]))*(dir[k]?1:-1)}});rows.forEach(function(r){{tb.appendChild(r)}})}}}})}})()</script>
<p class="note">출처: Liquipedia 선수 문서의 마우스 설정(CC BY-SA 3.0). 선수마다 확인 날짜가 다르며 지금 설정과 다를 수 있습니다.</p></section>
{fh}</main>"""
    write(path, shell(title_, f"{g} 프로 {len(L):,}명 감도 분석. eDPI 중앙값 {med:g}, 가장 많이 쓰는 DPI {dc.most_common(1)[0][0]}.{f" {rc['y']}년 이후 기록 중앙값 {rc['med']:g}." if rc else ''} {'·'.join(nick(p) or p['id'] for p in ((lambda W: sens_people(W, True, 4) + sens_people(W, False, 4))([p for p in sp if page_worthy(p)]) or show)[:5])} 등 선수별 DPI·감도·마우스 표.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), (g, f"{ROOT}{GAME_SHORT[gk]}/"), ("프로 감도", path)])], keywords=f"{g} 감도 추천, {g} 프로 감도, {g} 감도 설정, {g} 프로 DPI, {g} eDPI, {g} 세팅, " + ', '.join(f"{a} 감도" for a in GAME_ALIAS[gk].split(', ')[:3])))
    return path

VOTE_QS = [
 ('지금 쓰는 마우스 브랜드는?', [('logi', '로지텍'), ('razer', '레이저'), ('zowie', '조위'), ('steel', '스틸시리즈'), ('pulsar', '펄사·람주 등'), ('etc', '기타')], 'brand'),
 ('마우스 무게는?', [('w50', '50g 이하'), ('w60', '50~60g'), ('w70', '60~70g'), ('w80', '70~80g'), ('w90', '80g 이상'), ('wno', '잘 몰라요')], None),
 ('주로 하는 게임은?', [('val', '발로란트'), ('cs', 'CS2'), ('ow', '오버워치'), ('pubg', '배그'), ('lol', '롤'), ('mmo', 'MMORPG'), ('etc', '기타')], None),
 ('모니터 주사율은?', [('h60', '60~75Hz'), ('h144', '144~165Hz'), ('h240', '240Hz'), ('h360', '360Hz 이상'), ('hno', '잘 몰라요')], 'hz'),
 ('키보드 크기는?', [('full', '풀배열'), ('tkl', '텐키리스'), ('k75', '75%'), ('k65', '65%·60% 이하')], None),
 ('마우스 연결은?', [('wl', '무선'), ('wd', '유선')], None),
]

def vote_page(ps):
    path = f"{ROOT}vote/"
    bc = collections.Counter()
    for p in ps:
        g = p['gear'].get('mouse')
        if g and g['brand']:
            b = g['brand'].lower()
            bc['logi' if 'logitech' in b else 'razer' if 'razer' in b else 'zowie' if ('zowie' in b or 'benq' in b) else 'steel' if 'steelseries' in b else 'pulsar' if any(x in b for x in ('pulsar', 'lamzu', 'vaxee', 'finalmouse')) else 'etc'] += 1
    bt = sum(bc.values()) or 1
    hz = collections.Counter()
    for p in ps:
        if p['refresh'].isdigit():
            h = int(p['refresh']); hz['h60' if h < 100 else 'h144' if h < 200 else 'h240' if h < 300 else 'h360'] += 1
    ht = sum(hz.values()) or 1
    PRO = {'brand': {k: round(v / bt * 100) for k, v in bc.items()}, 'hz': {k: round(v / ht * 100) for k, v in hz.items()}}
    Q = [[q, o, PRO.get(pk) if pk else None] for q, o, pk in VOTE_QS]
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 이번 주 투표</div><h1>이번 주 <em>게이머 투표</em></h1>
<p class="lead">매주 질문이 바뀝니다. 투표하면 다른 방문자들 결과와, 가능한 질문은 실제 프로 {len(ps):,}명 자료와 나란히 보여 드려요. 이름·로그인 없이 숫자만 셉니다.</p></div></section>
<main class="wrap"><section class="sec"><div id="vq"></div></section>
<section class="sec"><div class="chips"><a href="{ROOT}quiz/">오늘의 퀴즈</a><a href="{ROOT}edpi/">내 감도는 프로 중 몇 %?</a><a href="{ROOT}match/">내 장비랑 같은 프로</a></div></section></main>
<script>(function(){{var Q={json.dumps(Q, ensure_ascii=False)};var K='AIzaSyCDIjNyGscJBDEGk2r6dCKgC8d2xFibeiA',P='projects/tempalnote/databases/(default)/documents';
var wn=Math.floor((Date.now()+32400000+259200000)/604800000),wk='w'+wn;var pick=[wn%Q.length,(wn+3)%Q.length];var LS='pgn_vote_'+wk,V={{}};try{{V=JSON.parse(localStorage.getItem(LS)||'{{}}')}}catch(e){{}}
function E(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function get(qi){{return Promise.all(Q[qi][1].map(function(o){{return fetch('https://firestore.googleapis.com/v1/'+P+'/pg_vote/'+wk+'/o/q'+qi+'_'+o[0]+'?key='+K).then(function(r){{return r.ok?r.json():null}}).then(function(j){{return j&&j.fields&&j.fields.n?+j.fields.n.integerValue:0}}).catch(function(){{return 0}})}}))}}
function vote(qi,oid){{V[qi]=oid;try{{localStorage.setItem(LS,JSON.stringify(V))}}catch(e){{}};return fetch('https://firestore.googleapis.com/v1/'+P.split('/documents')[0]+'/documents:commit?key='+K,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{writes:[{{transform:{{document:P+'/pg_vote/'+wk+'/o/q'+qi+'_'+oid,fieldTransforms:[{{fieldPath:'n',increment:{{integerValue:'1'}}}}]}}}}]}})}}).catch(function(){{}})}}
function card(qi){{var q=Q[qi],el=document.createElement('div');el.className='panel';el.style.marginBottom='14px';document.getElementById('vq').appendChild(el);
function show(){{get(qi).then(function(n){{var tot=n.reduce(function(a,b){{return a+b}},0),t=tot||1,pro=q[2];
el.innerHTML='<h2 style="margin-top:0">'+E(q[0])+'</h2><p class="mut" style="margin-top:-6px">이번 주 '+(t===1&&!n[0]?0:t)+'명 참여'+(pro?' · <span style="color:#7de0a8">초록 막대 = 실제 프로 비율</span>':'')+'</p>'+q[1].map(function(o,i){{var p=Math.round(n[i]/t*100),pp=pro&&pro[o[0]]!=null?pro[o[0]]:null,me=V[qi]===o[0];
return '<div style="margin:10px 0"><div style="display:flex;justify-content:space-between"><b>'+(me?'✔ ':'')+E(o[1])+'</b><span>'+p+'%'+(pp!=null?' <span style="color:#7de0a8">· 프로 '+pp+'%</span>':'')+'</span></div><div style="height:10px;background:#1d2029;border-radius:6px;margin-top:4px"><div style="height:10px;width:'+p+'%;background:#ff4d5a;border-radius:6px"></div></div>'+(pp!=null?'<div style="height:6px;background:#1d2029;border-radius:6px;margin-top:3px"><div style="height:6px;width:'+pp+'%;background:#7de0a8;border-radius:6px"></div></div>':'')+'</div>'}}).join('')+'<p class="mut" style="font-size:12px">다음 주 월요일에 새 질문이 나와요.</p>'}})}}
if(V[qi]){{show();return}}
el.innerHTML='<h2 style="margin-top:0">'+E(q[0])+'</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">'+q[1].map(function(o){{return '<button data-o="'+o[0]+'" style="padding:14px;font-size:16px;border-radius:12px;border:1px solid #2a2e37;background:#15181f;color:#eceef2;cursor:pointer">'+E(o[1])+'</button>'}}).join('')+'</div>';
[].forEach.call(el.querySelectorAll('button'),function(b){{b.onclick=function(){{vote(qi,b.dataset.o).then(show)}}}})}}
pick.forEach(card)}})()</script>"""
    write(path, shell(f"이번 주 게이머 투표 — 마우스 브랜드·주사율, 나 vs 프로 ({SITE})", "매주 바뀌는 게이밍 장비 투표. 다른 게이머들과 실제 프로게이머 자료를 나란히 비교해 보세요. 로그인 없이 익명 숫자만 집계합니다.", path, body,
        ld=[crumbs_ld([(SITE, ROOT), ("이번 주 투표", path)])], keywords="게이밍 마우스 투표, 게이머 설문, 마우스 브랜드 순위, 모니터 주사율 투표"))
    return path

def rl_camera_page(ps):
    rl = [p for p in ps if p['game'] == 'rocketleague' and p.get('cam')]
    if len(rl) < 100 or 'rocketleague' not in GAMES: return None
    path = f"{ROOT}{GAME_SHORT['rocketleague']}/camera/"
    F = [('fov', '시야각(FOV)'), ('height', '높이'), ('angle', '각도'), ('distance', '거리'), ('stiffness', '강성'), ('swivelspeed', '회전 속도'), ('transitionspeed', '전환 속도')]
    def num(v):
        try: return float(str(v).replace(',', '.'))
        except Exception: return None
    rows = ''
    for k, ko in F:
        vs = collections.Counter(num(p['cam'].get(k)) for p in rl if num(p['cam'].get(k)) is not None)
        if not vs: continue
        tot = sum(vs.values()); top = vs.most_common(3)
        L = sorted(v for v, c in vs.items() for _ in range(c)); med = L[len(L) // 2]
        rows += f"<tr><td><b>{ko}</b></td><td class='c'><b>{med:g}</b></td><td>{', '.join(f'{v:g} ({round(c / tot * 100)}%)' for v, c in top)}</td></tr>"
    shake = collections.Counter(p['cam'].get('camerashake', '').lower() for p in rl if p['cam'].get('camerashake'))
    bc = collections.Counter(p['cam'].get('ballcam', '').lower() for p in rl if p['cam'].get('ballcam'))
    ctl = collections.Counter(p['ctl'].get('controller', '').lower() for p in rl if p.get('ctl') and p['ctl'].get('controller'))
    ct = sum(ctl.values()) or 1
    CK = {'playstation': '플레이스테이션 패드', 'xbox': '엑스박스 패드', 'keyboard': '키보드·마우스', 'kbm': '키보드·마우스'}
    ctl_txt = ', '.join(f"{CK.get(k, k)} {round(v / ct * 100)}%" for k, v in ctl.most_common(3))
    DZ = [('deadzone', '데드존'), ('dodge_deadzone', '닷지 데드존'), ('aerial_sens', '공중 감도'), ('steering_sens', '조향 감도')]
    dzr = ''
    for k, ko in DZ:
        vs = collections.Counter(num(p['dz'].get(k)) for p in rl if p.get('dz') and num(p['dz'].get(k)) is not None)
        if not vs: continue
        tot = sum(vs.values()); top = vs.most_common(3)
        L = sorted(v for v, c in vs.items() for _ in range(c)); med = L[len(L) // 2]
        dzr += f"<tr><td><b>{ko}</b></td><td class='c'><b>{med:g}</b></td><td>{', '.join(f'{v:g} ({round(c / tot * 100)}%)' for v, c in top)}</td></tr>"
    shp = collections.Counter(p['dz'].get('shape', '').strip().lower() for p in rl if p.get('dz') and p['dz'].get('shape'))
    SK = {'cross': '크로스', 'circle': '원형', 'square': '사각형'}
    dz_sec = (f"<section class='sec'><div class='sec-h'><div><h2>프로 데드존·감도</h2><p>패드 조작 설정의 중앙값과 많이 쓰는 값</p></div></div><div class='tw'><table class='tbl'><thead><tr><th>항목</th><th>중앙값</th><th>많이 쓰는 값</th></tr></thead><tbody>{dzr}</tbody></table></div>"
              f"<p class='note'>데드존 모양: {', '.join(f'{SK.get(k, k)} {round(v / max(1, sum(shp.values())) * 100)}%' for k, v in shp.most_common(3))}.</p></section>") if dzr else ''
    ws = [p for p in rl if page_worthy(p)]
    pl = ''.join(f"<tr><td><a href='{url(p)}'>{esc(p['id'])}</a></td>" + ''.join(f"<td class='c'>{esc(str(p['cam'].get(k, '-')))}</td>" for k, _ in F[:4]) + "</tr>" for p in ws[:40])
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / <a href="{ROOT}{GAME_SHORT['rocketleague']}/">로켓 리그</a> / 프로 카메라 설정</div><h1>로켓 리그 프로 <em>카메라 설정</em></h1>
<p class="lead">로켓 리그 프로 {len(rl):,}명의 카메라 설정을 모았습니다. 항목마다 가장 많이 쓰는 값과 중앙값을 보면 그대로 따라 하기 좋습니다. 카메라 흔들림은 {round(shake.get('no', 0) / max(1, sum(shake.values())) * 100)}%가 끄고 씁니다.{(' 조작 장치는 ' + ctl_txt + '입니다.') if ctl_txt else ''}</p></div></section>
<main class="wrap"><section class="sec"><div class="sec-h"><div><h2>항목별 프로 카메라 값</h2><p>중앙값과 가장 많이 쓰는 값 TOP 3</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>항목</th><th>중앙값</th><th>많이 쓰는 값</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">볼 카메라 방식: {', '.join(f"{'토글' if k == 'toggle' else '누르고 있기' if k == 'hold' else k} {round(v / max(1, sum(bc.values())) * 100)}%" for k, v in bc.most_common(2))}. 출처: Liquipedia 선수 문서(CC BY-SA 3.0) · 기록 확인 날짜 {min((p['date'] for p in rl if p.get('date')), default='미상')}~{max((p['date'] for p in rl if p.get('date')), default='미상')} · 날짜 없는 기록 {sum(1 for p in rl if not p.get('date'))}명 · 지금 설정과 다를 수 있습니다.</p></section>
{dz_sec}{(f"<section class='sec'><div class='sec-h'><div><h2>선수별 카메라</h2></div></div><div class='tw'><table class='tbl'><thead><tr><th>선수</th>" + ''.join(f'<th>{ko}</th>' for _, ko in F[:4]) + f"</tr></thead><tbody>{pl}</tbody></table></div></section>") if pl else ''}</main>"""
    write(path, shell(f"로켓 리그 프로 카메라·데드존 설정 — FOV·높이·거리·강성 추천값 ({SITE})", f"로켓 리그 프로 {len(rl):,}명의 카메라·데드존 설정 분석. FOV·높이·각도·거리·강성·회전 속도·데드존의 중앙값과 가장 많이 쓰는 값.", path, body,
        ld=[crumbs_ld([(SITE, ROOT), ("로켓 리그", f"{ROOT}{GAME_SHORT['rocketleague']}/"), ("프로 카메라 설정", path)])], keywords="로켓리그 카메라 설정, 로켓리그 프로 세팅, 로켓리그 FOV, rocket league camera settings 한국어"))
    return path

def lol_page():
    try:
        D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lol.json'), encoding='utf-8'))
    except Exception:
        return None
    path = f"{ROOT}lol/"
    def card(x, head, sub):
        return (f"<div class='gc'>{img_for(x['p'], 'headset' if 'Arctis' in x['p'] or 'PRO X 2 L' in x['p'] or 'Void' in x['p'] else ('chair' if 'TITAN' in x['p'] or 'GC PRO' in x['p'] else 'mouse'), 'gimg')}"
                f"<div class='mut'>{esc(sub)}</div><div class='m'>{esc(head)}</div><p class='mut' style='margin:8px 0'>{esc(x['note'])}</p>"
                f"<a class='mut' href='{esc(x['src'])}' rel='nofollow noopener' target='_blank'>공식 발표·기사 보기 ↗</a><div style='margin-top:10px'>{buy(x['p'])}</div></div>")
    league = ''.join(card(x, x['brand'], x['what']) for x in D['league'])
    fk = D.get('faker')
    faker_html = (f"<section class='sec'><div class='sec-h'><div><h2>페이커 마우스? 페이커 에디션</h2><p>검색이 가장 많은 질문</p></div></div><div class='chairbox'>{img_for(fk['p'], 'mouse', 'gimg')}<div><h3>레이저 데스애더 V3 프로 · 바이퍼 V3 프로 페이커 에디션</h3><p class='mut'>{esc(fk['note'])}</p>"
                  f"<p><a href='{esc(fk['src'])}' rel='nofollow noopener' target='_blank'>데스애더 V3 프로 공식 스펙 ↗</a> · <a href='{esc(fk['src2'])}' rel='nofollow noopener' target='_blank'>바이퍼 V3 프로 공식 스펙 ↗</a></p>{buy(fk['p'])} {buy('Razer Viper V3 Pro')}</div></div></section>") if fk else ''
    teams = ''.join(card(t, t['team'], f"{t['brand']} · {t['since']}") for t in D['teams'])
    try: LG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lck_gear.json'), encoding='utf-8'))['players']
    except Exception: LG = []
    ms_ = collections.Counter(x[5].split()[0] for x in LG if x[5]); mn_ = sum(ms_.values())
    ms_txt = ', '.join(f"{b} {n}명" for b, n in ms_.most_common())
    LCK_EN = {'로지텍 PRO X2 SUPERSTRIKE': 'Logitech PRO X2 SUPERSTRIKE', '로지텍 지슈라2': 'Logitech G PRO X SUPERLIGHT 2', '로지텍 지슈라 1세대': 'Logitech G PRO X SUPERLIGHT',
              '로지텍 G PRO 무선': 'Logitech G Pro Wireless', '로지텍 G305': 'Logitech G305', '로지텍 G703': 'Logitech G703', '레이저 바이퍼 V3 프로': 'Razer Viper V3 Pro'}
    lckm = lambda ko: (glink(LCK_EN[ko]) if ko in LCK_EN and gear_url(LCK_EN[ko]) else esc(ko))
    rows = ''.join(f"<tr><td><b>{esc(t['team'])}</b></td><td>{esc(t['brand'])}<div class='mut' style='font-size:12px'>{esc(t['since'])} · <a href='{esc(t['src'])}' rel='nofollow noopener' target='_blank'>출처 ↗</a></div></td><td style='font-size:13px'>" + ('<br>'.join(f"<b>{esc(x[1])}</b> {lckm(x[5])}" for x in LG if t['team'].startswith(x[0]) and x[5]) or "<span class='mut'>확인된 기록 없음</span>") + "</td></tr>" for t in D['teams'])
    glance = (f"<section class='sec'><div class='sec-h'><div><h2>LCK 팀별 장비 한눈에</h2><p>선수 마우스는 확인 날짜가 없는 기록이라 지금과 다를 수 있어요</p></div><a class='more' href='{ROOT}report/lck-pro-headset-mouse/'>헤드셋·DPI까지 보기 →</a></div><div class='tw'><table class='tbl'><thead><tr><th>팀</th><th>구단 후원 기어</th><th>선수 마우스 기록</th></tr></thead><tbody>{rows}</tbody></table></div>"
              "<p class='note'>선수는 2027 LCK 로스터 기준이고, 마우스는 장비 집계 사이트 <a href='https://prosettings.net/lists/league-of-legends/' rel='nofollow noopener' target='_blank'>ProSettings 롤 목록</a>을 2026-12-16에 읽은 값입니다. 목록에 선수별 확인 날짜가 없어 몇 년 전 기록이 섞여 있을 수 있습니다. 팀 공식 기어와 선수 마우스가 다른 것은 이적이나 오래된 기록 때문일 수 있습니다.</p></section>")
    # 판매 개선(2026-12-23 02시): /lol/ 표의 선수 마우스가 글자뿐이라 살 곳이 없었음(GA4 28일 조회 16·제휴 클릭 0) →
    # 표 바로 아래 '많이 쓰는 마우스' 카드. 숫자는 위 표(lck_gear.json) 그대로 센 값, 쿠팡 공식 API 캐시에 맞는 상품이 있는 것만.
    mc = collections.Counter(x[5] for x in LG if x[5])
    who = collections.defaultdict(list)
    for x in LG:
        if x[5]: who[x[5]].append(x[1])
    top = [(ko, LCK_EN.get(ko), n) for ko, n in mc.most_common() if n >= 2][:4]
    def lck_card(ko, en, n, rank):
        ok = en and cp(en) and norm(en) not in DISCONTINUED
        name = glink(en) if en and gear_url(en) else esc(ko)
        return (f"<div class='gc'><div class='gc-ic'>{rank}위 · LCK 선수 {n}명 · {esc(', '.join(who[ko]))}</div><div class='m'>{name}</div>"
                + (buy_card(en) if ok else "<p class='mut' style='margin:8px 0 0;font-size:14px'>쿠팡 공식 상품 검색에서 같은 모델을 확인하지 못해 구매 버튼을 달지 않았습니다.</p>") + "</div>")
    rk, prev, cards_ = 0, None, []
    for idx_, (ko, en, n) in enumerate(top, 1):
        if n != prev: rk, prev = idx_, n
        cards_.append(lck_card(ko, en, n, rk))
    lck_cards = ''.join(cards_)
    lck_pick = (f"<section class='sec'><div class='sec-h'><div><h2>LCK 선수가 많이 쓰는 마우스</h2><p>위 표 {mn_}명의 기록을 센 자체 집계(판매량 아님, 2명 이상만) · 가격은 쿠팡 조회일 기준이며 바뀔 수 있어요</p></div></div><div class='gear'>{lck_cards}</div></section>") if lck_cards else ''
    qas = [("페이커가 쓰는 마우스는 뭔가요?", "레이저 페이커 에디션입니다. 모델은 자료마다 달라서 ProSettings(2026년 2월 23일)는 데스애더 V3 프로, specs.gg(2026년 12월)는 바이퍼 V3 프로로 적습니다. 두 모델을 번갈아 쓴 기록이 있습니다. 소속팀 T1의 공식 헤드셋 파트너는 스틸시리즈입니다."),
           ("LCK 경기에서 쓰는 장비는?", "2026 LCK 공식 규정집에 따르면 PC·모니터·헤드셋은 리그 사무국이 제공하고, 마우스·키보드·마우스패드는 선수나 팀이 직접 준비합니다. 로지텍이 2018년 서머부터 LCK 공식 파트너이고, 게이밍 의자는 시크릿랩이 공식 파트너입니다. 다만 선수들은 팀 후원사 장비를 쓰는 경우가 많아 팀마다 마우스·키보드 브랜드가 다릅니다."),
           ("롤 프로들은 왜 선수별 장비 정보가 적나요?", "FPS 게임과 달리 롤 프로 선수의 개인 장비는 공개 위키에 거의 기록되지 않습니다. 이 페이지는 팀·리그의 공식 발표를 중심으로 정리하고, 공개 기록이 있는 LCK 선수 25명의 헤드셋·마우스는 데이터 리포트에 따로 모았습니다."),
           ("롤에 맞는 마우스는 어떻게 고르나요?", "롤은 클릭이 많고 오래 하는 게임이라 가벼움보다 손에 편한 모양과 정확한 클릭감이 중요합니다. 자세한 기준은 게이밍 마우스 고르는 법 가이드를 참고하세요.")]
    fh, fld = faq(qas)
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{ROOT}">홈</a> / 리그 오브 레전드</div><h1>롤 프로 <em>장비 모음</em></h1>
<p class="lead on">{f'공개된 마우스 기록이 있는 LCK 선수 {mn_}명 중 {ms_txt}입니다. ' if mn_ else ''}LCK {len(D['teams'])}개 팀의 후원 장비와 선수 개인 마우스를 출처와 함께 정리했습니다. 헤드셋과 DPI는 <a href="{ROOT}report/lck-pro-headset-mouse/">LCK 선수 장비 리포트</a>에 있습니다.</p></div></section>
<main class="wrap">{glance}{lck_pick}{faker_html}<section class="sec"><div class="gposts">{report_cards('lol')}</div></section><section class="sec"><div class="sec-h"><div><h2>LCK 리그 공식 장비</h2></div></div><div class="gear">{league}</div></section>
<section class="sec"><div class="sec-h"><div><h2>LCK 팀별 공식 게이밍 기어</h2><p>후원 계약은 해마다 바뀔 수 있어요</p></div></div><div class="gear">{teams}</div></section>
{fh}<section class="sec"><div class="chips"><a href="{ROOT}chair/">젠지·T1 의자 비교</a><a href="{ROOT}guide/gaming-mouse-guide/">게이밍 마우스 고르는 법</a><a href="{ROOT}best/mouse/">프로 마우스 순위</a></div></section>
<p class="note">팀 공식 기어는 후원 계약에 따른 것으로, 선수 개인이 고른 장비와 다를 수 있습니다.</p></main>"""
    write(path, shell(f"롤 프로 장비 모음 — 페이커·쵸비 마우스, LCK 팀별 키보드·헤드셋 ({SITE})", (f"LCK 선수 {mn_}명 마우스 기록: {ms_txt}. " if mn_ else '') + "2026 시즌 T1·젠지·한화생명·디플러스 기아·KT·농심·DRX·BNK 등 LCK 팀별 공식 게이밍 기어 브랜드와 출처. 페이커 에디션 마우스와 선수 25명 장비 모음 연결.", path, body,
        ld=[fld, crumbs_ld([(SITE, ROOT), ("리그 오브 레전드", path)])], keywords="롤 프로게이머 마우스, 페이커 마우스, 페이커 에디션, 데스애더 V3 프로 페이커, T1 장비, 젠지 장비, LCK 장비, 한화생명 레이저, 롤 프로 장비, LCK 로지텍, 롤 마우스 추천"))
    return path

def main():
    os.makedirs(OUT, exist_ok=True)
    ps = load()
    have = collections.Counter(p['game'] for p in ps if page_worthy(p))
    for g in list(GAMES):
        if have[g] < 10:
            del GAMES[g]
    ps = [p for p in ps if p['game'] in GAMES]
    pages = [p for p in ps if page_worthy(p)]
    # 출력 폴더 정리(.git 보존)
    for n in os.listdir(OUT):
        if n in ('.git', 'CNAME', 'README.md', '.nojekyll'):
            continue
        fp = os.path.join(OUT, n)
        shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
    open(os.path.join(OUT, 'style.css'), 'w').write(CSS + COST.CSS)
    open(os.path.join(OUT, 'cost.js'), 'w', encoding='utf-8').write(COST.JS)
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, 'CNAME'), 'w').write('progearnote.com\n')
    open(os.path.join(OUT, 'favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff4d5a"/><stop offset="1" stop-color="#b8202d"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="url(#g)"/><rect x="22" y="12" width="20" height="40" rx="10" fill="none" stroke="#fff" stroke-width="4"/><line x1="32" y1="12" x2="32" y2="26" stroke="#fff" stroke-width="4"/></svg>')
    by_mouse, by_team = collections.defaultdict(list), collections.defaultdict(list)
    for p in pages:
        m = p['gear'].get('mouse', {}).get('full')
        if m: by_mouse[norm(m)].append(p)
        if p['team']: by_team[(p['game'], p['team'])].append(p)
    build_products(ps)
    for _v in PRODUCTS.values():
        _s = (PRODUCT_FACTS.get(_v['slug']) or {}).get('succ')
        if _s: SUCC_OF[norm(_v['name'])] = _s
    global PAGES_LIST, CHANGES, ALL_PS
    ALL_PS = ps
    PAGES_LIST = sorted(pages, key=lambda p: (p['game'], p['id'].lower()))
    INTRO_N.update(pages=len(pages), all=len(ps))
    for gk in GAMES:
        gp = [p for p in ps if p['game'] == gk and not prerel(p)]   # 출시 전 기록 제외(2026-12-27 22시)
        for k, _ in SLOTS:
            c = collections.Counter(norm(p['gear'][k]['full']) for p in gp if k in p['gear'] and p['gear'][k]['full'])
            GSTAT[(gk, k)] = (c, sum(c.values()))
            if sum(1 for p in gp if k in p['gear']) >= 10: GSP_OK.add((GAME_SHORT[gk], k))
    try:
        CHANGES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'changes.json'), encoding='utf-8'))
    except Exception:
        CHANGES = []
    # 2026-12-29 03:30: '🔥 HOT'(부위 1~3위)·'인기'(4~10위) 표시가 2018년부터 전체 기간 순위라 최근 2년엔 드문 옛 모델(G640 최근 2년 22명·G Pro Wireless 14명)에도
    # 붙던 것 → 순위 페이지와 같은 최근 2년 기록(공개 전 기록 제외)으로 정한다. 그 부위 최근 기록이 100명 미만이면 전체 기간.
    _gr = RECENT.split(sys.modules[__name__], [p for p in ps if not prerel(p)])[0]
    for k, _ in SLOTS:
        _c = gear_counts(_gr, k)
        for i, (n, v) in enumerate((_c if sum(_c.values()) >= 100 else gear_counts(ps, k)).most_common(10), 1):
            RANK[norm(n)] = (i, v)
    for p in ps:
        if p['set'].get('edpi') and p['game'] not in ('osu', 'rocketleague', 'trackmania', 'simracing'): GEDPI.setdefault(p['game'], []).append(p['set']['edpi'])
    for g_ in list(GEDPI):
        L_ = sorted(GEDPI[g_]); m_ = L_[len(L_) // 2]
        GEDPI[g_] = [e for e in L_ if m_ / 6 <= e <= m_ * 6]
        for p in ps:
            if p['game'] == g_ and p['set'].get('edpi') and not (m_ / 6 <= p['set']['edpi'] <= m_ * 6):
                p['set'] = {}
    write_pdata(pages)
    for p in pages:
        player_page(p, by_mouse, by_team.get((p['game'], p['team']), []))
    pages_set = {id(p) for p in pages}
    bc, bn = collections.Counter(), collections.defaultdict(collections.Counter)
    for p in ps:
        for k in p['gear']:
            f = p['gear'][k]['full']
            key = next((x for x in sorted(BRAND_KO, key=len, reverse=True) if f.lower().startswith(x)), None)
            if key:
                bc[key] += 1; bn[key][f[:len(key)]] += 1
    BRAND_LINK.clear()
    for b, v in bc.most_common():
        if v >= 30:
            _bn = bn[b].most_common(1)[0][0]
            BRAND_LINK[b] = (BRAND_KO.get(b, _bn), f"{ROOT}brand/{slug(_bn)}/", _bn, v)
    extra_urls = [u for x in PRODUCTS.values() for u in [product_page(x, pages_set, ps)] if prod_index_worthy(x)]
    used_sl = {x['slug'] for x in PRODUCTS.values()}
    for x in PRODUCTS.values():
        for a in x.get('alts', []):
            sa = slug(a)
            if sa and sa not in used_sl:
                used_sl.add(sa)
                to = f"{ROOT}gear/{x['slug']}/"
                write(f"{ROOT}gear/{sa}/", f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{esc(x["name"])}</title><meta name="robots" content="noindex"><link rel="canonical" href="{ORIGIN}{to}"><meta http-equiv="refresh" content="0;url={to}"></head><body><a href="{to}">{esc(x["name"])} 페이지로 이동</a></body></html>')
    for sa, nk in OLD_SLUG.items():   # 합친 뒤 주소가 사라진 옛 제품 페이지 → 합친 페이지로 이동
        x = PRODUCTS.get(nk)
        if x and sa not in used_sl:
            used_sl.add(sa); to = f"{ROOT}gear/{x['slug']}/"
            write(f"{ROOT}gear/{sa}/", f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{esc(x["name"])}</title><meta name="robots" content="noindex"><link rel="canonical" href="{ORIGIN}{to}"><meta http-equiv="refresh" content="0;url={to}"></head><body><a href="{to}">{esc(x["name"])} 페이지로 이동</a></body></html>')
    extra_urls += [best_page(k, ps) for k, _ in SLOTS]
    extra_urls += [u for gk in GAMES for k, _ in SLOTS for u in [game_slot_page(gk, k, [p for p in ps if p['game'] == gk and not prerel(p)])] if u]
    extra_urls += [u for gk in GAMES for u in [game_sens_page(gk, ps)] if u]
    extra_urls += [setup_page(ps), kr_page(pages), match_page(), vs_page(), new_page(pages), chair_page(pages)] + [u for u in [lol_page(), RECENT.now_page(sys.modules[__name__], ps), trend_page(ps), mouse_size_page(ps), glossary_page(), quiz_page(pages), edpi_page(ps), pad_finder.page(sys.modules[__name__], ps), vote_page(ps), rl_camera_page(ps)] if u] + compare_pages(ps)
    _gu, GLIST = guide_pages(ps); extra_urls += _gu
    GLIST_HOME[:] = GLIST
    extra_urls += [brand_page(v[2], ps, pages_set) for b, v in BRAND_LINK.items()]
    for gk in GAMES:
        game_page(gk, [p for p in pages if p['game'] == gk])
    import pros as _pros
    global PRO_HOME
    _pu, _prow, PRO_HOME = _pros.pages(shell, write, ROOT, ORIGIN)
    extra_urls += _pu
    home(pages, pages)
    sens_page(ps)
    static_pages()
    search = [[url(p)[len(ROOT):], p['id'], ' '.join(x for x in [p['ko'], nick(p)] if x), p['name'], GAMES[p['game']], p['team']] for p in pages]
    search += [[f"gear/{x['slug']}/", x['name'], ' '.join(t for t in [prod_ko(x['name']), PRODUCT_KO.get(norm(x['name']), '')] if t != x['name']), '', f"{SLOT_KO[x['slot']]} · 프로 {len(x['users'])}명", ''] for x in sorted(PRODUCTS.values(), key=lambda x: -len(x['users']))]
    search += [[f"{GAME_SHORT[g]}/sens/", f"{GAMES[g]} 프로 감도", f"{GAMES[g]} 감도 DPI eDPI 세팅 " + GAME_ALIAS[g], '', '감도 표', ''] for g in GAMES if len(GEDPI.get(g) or []) >= 50]
    search += [['edpi/', '내 감도는 프로 중 몇 %?', '감도 eDPI DPI 비교 계산', '', '도구', ''], ['sens/', '감도 변환기', '감도 변환 계산기', '', '도구', ''], ['mouse-size/', '마우스 크기·무게 비교', '손 크기 마우스 추천 무게', '', '도구', ''],
               ['compare/', '인기 장비 1:1 비교', 'vs 비교', '', '비교', ''], ['quiz/', '오늘의 퀴즈', '퀴즈', '', '퀴즈', ''], ['vote/', '이번 주 투표', '투표', '', '투표', ''], ['now/', '최근 2년 프로 장비 순위', '요즘 프로 마우스 키보드 모니터 순위 세대교체', '', '데이터', ''], ['trend/', '장비 트렌드', '트렌드 연도별', '', '데이터', ''], ['lol/', '롤 프로 장비', '롤 페이커 LCK T1 젠지', '', '롤', ''], ['rl/camera/', '로켓 리그 프로 카메라 설정', '로켓리그 카메라 세팅 fov', '', '로켓 리그', '']]
    search = _prow + search
    json.dump(search, open(os.path.join(OUT, 'search.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    urls = [ROOT, f'{ROOT}sens/'] + [f'{ROOT}{GAME_SHORT[g]}/' for g in GAMES] + extra_urls + [url(p) for p in pages if index_worthy(p)] + [f'{ROOT}{k}/' for k in ('about', 'editorial', 'privacy', 'terms', 'contact')]
    _thin = thin_player_gate(pages); urls = [u for u in urls if u not in _thin]
    promo_gate()
    LM = lastmods()
    _seen = set(); urls = [u for u in urls if not (u in _seen or _seen.add(u))]
    # 사이트맵 분리: 글·도구 / 장비·순위 / 선수 (서치콘솔에서 종류별 색인 상태를 따로 본다)
    def _grp(u):
        r = u[len(ROOT):]
        if r.startswith(('guide/', 'pro/', 'report/', 'compare/', 'chair/')) or r.count('/') <= 1: return 'pages'
        a = r.split('/')
        if a[0] in set(GAME_SHORT.values()) and a[1] not in {k for k, _ in SLOTS} and not a[1].startswith(('best', 'worst', 'sens', 'setup')): return 'players'
        return 'gear'
    groups = collections.OrderedDict((g, []) for g in ('pages', 'gear', 'players'))
    for u in urls: groups[_grp(u)].append(u)
    idx = []
    for g, us in groups.items():
        if not us: continue
        sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{ORIGIN}{u}</loc><lastmod>{(LM.get(u) or [0, TODAY])[1]}</lastmod></url>\n' for u in us) + '</urlset>\n'
        open(os.path.join(OUT, f'sitemap-{g}.xml'), 'w').write(sm)
        idx.append(f'<sitemap><loc>{BASE}sitemap-{g}.xml</loc><lastmod>{max((LM.get(u) or [0, TODAY])[1] for u in us)}</lastmod></sitemap>')
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(idx) + '\n</sitemapindex>\n')
    print('sitemaps', {g: len(us) for g, us in groups.items()})
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'og.png'), os.path.join(OUT, 'og.png'))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'stat.js'), os.path.join(OUT, 'stat.js'))
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'img'), os.path.join(OUT, 'img'), dirs_exist_ok=True)
    items = [(f'{ROOT}{GAME_SHORT[g]}/', f'{GAMES[g]} 프로 선수 장비 모음', f'{GAMES[g]} 프로게이머가 쓰는 마우스·키보드·모니터와 많이 쓰는 장비 순위') for g in GAMES]
    recent = sorted([p for p in pages if p['date'][:4].isdigit()], key=lambda p: p['date'], reverse=True)[:60]
    try:
        import pro_guides as _pg
        items = [(ROOT + ('report/' if g.get('kind') == 'report' else 'compare/' if g['field'] == 'game' else f"pro/{g['field']}/") + g['slug'] + '/', g['title'], g['desc']) for g in reversed(_pg.GUIDES)] + items
    except Exception as e:
        print('rss guides skip', e)
    items += [(url(p), f"{p['id']} 장비 — {GAMES[p['game']]}", ', '.join(p['gear'][k]['full'] for k, _ in SLOTS if k in p['gear'])) for p in recent]
    rss = '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>' + SITE + '</title><link>' + BASE + '</link><description>프로게이머 마우스·키보드·모니터 장비 모음</description><language>ko</language>\n' + ''.join(f'<item><title>{esc(t)}</title><link>{ORIGIN}{u}</link><description>{esc(d)}</description></item>\n' for u, t, d in items) + '</channel></rss>\n'
    open(os.path.join(OUT, 'rss.xml'), 'w', encoding='utf-8').write(rss)
    open(os.path.join(OUT, INDEXNOW_KEY + '.txt'), 'w').write(INDEXNOW_KEY)
    open(os.path.join(OUT, 'ads.txt'), 'w').write('google.com, ' + ADSENSE_PUB.replace('ca-', '') + ', DIRECT, f08c47fec0942fa0\n')
    # 바뀐 페이지만 알림 (매 배포마다 전체 주소를 보내면 스팸처럼 보임)
    open(os.path.join(OUT, 'indexnow-urls.txt'), 'w').write('\n'.join(ORIGIN + u for u in urls if u in CHANGED) + '\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    nf = shell(f'페이지를 찾을 수 없어요 | {SITE}', '없는 페이지', f'{ROOT}404.html', f'<section class="hero"><div class="wrap"><h1>페이지를 찾을 수 없어요</h1><p class="lead">주소가 바뀌었거나 없는 선수일 수 있어요.</p><a class="btn" href="{ROOT}">첫 화면으로 가기 →</a></div></section>', noindex=True)
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
    print(f'players={len(ps)} pages={len(pages)} kr={sum(p["kr"] for p in pages)} urls={len(urls)}')
    print('dedupe', dict(DEDUP_STAT))

if __name__ == '__main__':
    main()
