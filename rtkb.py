"""키보드 이름으로 '키가 눌린 깊이를 재는(자석축·아날로그 광축)' 모델인지 가른다. build.py·recent.py·tools 가 같은 기준을 쓴다.
True = 깊이를 잼(래피드 트리거 지원 계열), False = 아님, None = 확인 못 함"""
import re
# 제품 자료로 확인한 모델
DEEP = re.compile(r'wooting|nzxtfunctionelite|huntsmanv2analog|huntsmanv3|rapid$|rapidtkl|apexpro|falchionace(75)?h|pcmk2he|drunkde[ae]r|atkrs|atk68|wlmouse|x82prohe|rainy75rt|mchose|polar[67]5|kb65he|magnetic|aulahero68he|mad60he'
                  r'|\dhe|he$|he\+|he\d|hemax|hemomo|hepcb|hergb|heyear|made68|centauri|singularity80|iqunixe[vz]6|mars68pro|mercury68|nd63pro|hm66|castlehm80|iyxmu68pro|fun60|k70protkl|k70max|ak680max|mad68r|sayo(device|bot)o3c')
# 같은 이름에 일반 축과 자석축이 함께 있거나 자료를 찾지 못한 모델
MAYBE = re.compile(r'raven68|nape|vgna75|ace60$|zirnex|su68$|kn85|sk71|wk68|basecamp|100thieves|glacier80|cm51|corsairk70pro$')

def norm(name): return re.sub(r'[^a-z0-9+]', '', re.sub(r'<!--.*', '', name).lower())
def is_rt(name):
    n = norm(name)
    if 'quickfire' in n: return False   # 쿨러마스터 QuickFire Rapid 는 이름만 Rapid 인 일반 기계식
    if MAYBE.search(n) and not re.search(r'mchose|he$', n): return None
    return bool(DEEP.search(n))
