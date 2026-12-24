"""헤드셋 칸에 이어폰(인이어)이 적힌 프로 비율·모델 다시 세기: python3 tools/report_iem.py
사이트 기준(recent.split, 10명 미만 게임 제외). 이어폰 판정은 아래 IEM() 규칙(브랜드·모델 이름)으로만 한다."""
import sys, os, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facts_env import B, ps
import recent as R
IEM_BRAND = re.compile(r'^(moondrop|kz|linsoul|truthear|fanmusic|simgot|tangzu|thieaudio|ziigaat|aful|dunu|hifigo|tekkusai|7hz|kiwi|salnotes|tin|cca|letshuoer|kefine|etymotic|westone|campfire|azla|bgvp|hörluchs|tripowin|celest|kinera)\b', re.I)
def IEM(full):
    f = (full or '').strip(); l = f.lower()
    if not f or 'max' in l.split(): return False          # 에어팟 맥스 = 머리띠형
    if IEM_BRAND.match(l): return True
    if re.search(r'earbud|earpod|in-ear|\biems?\b|airpods?\b|ergofit', l): return True
    if re.match(r'sennheiser ie ?\d', l): return True
    if re.match(r'shure (se ?\d|215|aonic 215)', l): return True
    if re.match(r'bose (qc ?20|quietcomfort ?20)', l): return True
    if re.match(r'jbl endurance', l): return True
    if re.match(r'final (vr|e)\d', l) or re.match(r'sennheiser cx', l) or re.match(r'jbl quantum 50', l) or re.match(r'razer (moray|hammerhead)', l): return True
    if 'g fits' in l or 'g333' in l: return True          # 로지텍 G FITS·G333 = 인이어
    return False
def fam(full):
    """같은 모델 표기를 하나로(대소문자·판매처 접두어)."""
    l = re.sub(r'^(linsoul|fanmusic|hifigo)\s+', '', (full or '').lower()); l = re.sub(r'[^a-z0-9]+', ' ', l).strip()
    if '7hz' in l and 'zero' in l: return '7Hz x Crinacle Zero:2'
    if 'salnotes zero' in l: return '7Hz Salnotes Zero'
    for k, v in (('zero', 'Truthear x Crinacle Zero 계열'),
                 ('cloud earbuds', 'HyperX Cloud Earbuds 계열'), ('hyperx earbuds', 'HyperX Cloud Earbuds 계열'), ('cloud ii earbuds', 'HyperX Cloud Earbuds 계열'),
                 ('se215', 'Shure SE215 계열'), ('shure 215', 'Shure SE215 계열'), ('aonic 215', 'Shure SE215 계열'),
                 ('quietcomfort 20', 'Bose QC20'), ('qc20', 'Bose QC20'), ('ew300', 'Simgot EW300'), ('em6l', 'Simgot EM6L'), ('supermix', 'Simgot SuperMix 4'),
                 ('zs10', 'KZ ZS10 Pro 계열'), ('edx', 'KZ EDX Pro 계열'), ('earpods', 'Apple EarPods'), ('apple earbuds', 'Apple EarPods'), ('ie 100', 'Sennheiser IE 100 PRO'), ('ie200', 'Sennheiser IE 200'), ('ie 200', 'Sennheiser IE 200'),
                 ('wan er', 'Tangzu Wan\'er 계열'), ('blessing 3', 'Moondrop Blessing 3'), ('aria 2', 'Moondrop Aria 2'), ('hexa', 'Truthear Hexa'), ('nova', 'Truthear Nova')):
        if k in l: return v
    return full.strip()
new, old = R.split(B, ps)
H = [p for p in new if (p['gear'].get('headset') or {}).get('full')]
I = [p for p in H if IEM(p['gear']['headset']['full'])]
print('기준', R.since_txt(B), '헤드셋 칸 기록', len(H), '이어폰', len(I), round(len(I) / len(H) * 100, 1))
print('모델(묶음)', collections.Counter(fam(p['gear']['headset']['full']) for p in I).most_common(25))
print('브랜드', collections.Counter(re.sub(r'^(linsoul|fanmusic|hifigo)\s+', '', p['gear']['headset']['full'].lower()).split()[0] for p in I).most_common(12))
print('게임별')
for g, v in collections.Counter(p['game'] for p in H).most_common(30):
    L = [p for p in H if p['game'] == g]; s = [p for p in L if p in I]
    if len(L) >= 15: print(f'  {g} {len(L)} 이어폰 {len(s)} ({len(s)/len(L)*100:.1f}%)', collections.Counter(fam(p["gear"]["headset"]["full"]) for p in s).most_common(3))
kr = [p for p in H if p.get('country') in ('South Korea', 'Korea')]; kri = [p for p in kr if p in I]
print('한국', len(kr), len(kri), collections.Counter(fam(p['gear']['headset']['full']) for p in kri).most_common(5))
grp = collections.defaultdict(list)
for p in I: grp[(p['date'], B.norm(p['gear']['headset']['full']))].append(p)
print('같은 날 같은 이어폰 3명 이상', [(k, [(p['game'], p['id']) for p in v]) for k, v in grp.items() if len(v) >= 3])
print('연도별(전체 기록)')
A = [p for p in ps if re.match(r'20\d\d', p.get('date') or '') and (p['gear'].get('headset') or {}).get('full')]
for y in range(2019, 2027):
    L = [p for p in A if p['date'][:4] == str(y)]; s = [p for p in L if IEM(p['gear']['headset']['full'])]
    if L: print(f'  {y} {len(L)} 이어폰 {len(s)} ({len(s)/len(L)*100:.1f}%)', collections.Counter(fam(p["gear"]["headset"]["full"]) for p in s).most_common(3))
ZR = [p for p in I if fam(p['gear']['headset']['full']) == 'Truthear x Crinacle Zero 계열']
print('제로 계열 표기', collections.Counter(p['gear']['headset']['full'] for p in ZR), collections.Counter(p['game'] for p in ZR))
print('묶음(크파 6명) 빼면', len(I) - 6, len(H) - 6, round((len(I) - 6) / (len(H) - 6) * 100, 1))
print('헤드셋 순위 상위(같은 기간)', B.gear_counts(H, 'headset').most_common(6))
print('미분류 확인용(이어폰 아님으로 본 것 중 earbud류 단어 없는 소수 표기)', [k for k, v in B.gear_counts(H, 'headset').items() if v == 1 and not IEM(k)])
print('모델 줄기 수', len({fam(p['gear']['headset']['full']) for p in I}), '한국 이어폰 표기', [p['gear']['headset']['full'] for p in kri])
