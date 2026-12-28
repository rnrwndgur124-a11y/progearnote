"""손글 분석(data/product_facts.json) record 점검(2026-12-24 다시 씀). 사용: python3 tools/facts_check.py
1) [[...]] 표시마다 이름이 우리 기록에 실제로 있는지(없으면 0으로 찍혀 틀린 문장이 됨) 2) 표시 없이 손으로 적은 큰 숫자(분모처럼 보이는 'N명 중')가 남았는지.
숫자는 facts_stats.py 가 빌드 때 사이트 기준(build.gear_counts · recent.split · 10명 미만 게임 제외)으로 채운다."""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts_env import B, BY_SLUG
import facts_stats as F
d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'product_facts.json'), encoding='utf-8'))
bad = 0
allnames = {}
for p in B.ALL_PS:
    for k, g in p['gear'].items():
        if g.get('full'): allnames.setdefault(k, set()).add(B.norm(g['full']))
for s, v in d.items():
    if not isinstance(v, dict) or s.startswith('_'): continue   # '_' 로 시작 = 합친 뒤 보관한 옛 손글(빌드는 안 씀)
    x = BY_SLUG.get(s)
    if not x:
        print('제품 페이지 없음:', s); bad += 1; continue
    for r in v.get('record', []):
        for tok in re.findall(r'\[\[([^\]]+)\]\]', r):
            a = tok.split(':'); op = a[0]
            if op == 'X':   # 브랜드·나라 묶음(player_stats._x): 계산만 확인
                try: F.value(B, x, tok)
                except Exception as e: print(f'{s}: 계산 오류 [[{tok}]] {e!r}'); bad += 1
                continue
            if op in ('since', 'today', 'N'): continue
            rest = a[3:] if op in ('GYN', 'GYC', 'GYP') else a[2:] if op in ('GN', 'GC', 'GR', 'GP', 'AGN', 'AGC', 'AGR', 'AGP', 'KGN', 'KGC', 'KAGN', 'KAGC', 'Y', 'YN', 'YC') else a[1:]
            if not rest: continue
            nm = ':'.join(rest); S = allnames.get(x['slot'], set())
            if nm.startswith('~'):
                ok = any(re.search(nm[1:], k) for k in S)
            else:
                ok = all(B.norm(n) in S for n in nm.split('|'))
            if not ok:
                print(f'{s}: 기록에 없는 이름 [[{tok}]]'); bad += 1
            try: F.value(B, x, tok)
            except Exception as e: print(f'{s}: 계산 오류 [[{tok}]] {e!r}'); bad += 1
        t = re.sub(r'\[\[[^\]]+\]\]', '#', re.sub('<[^>]+>', '', r))
        for m in re.finditer(r'(\d[\d,]{2,})(명|건) (중|가운데)', t):
            if '확인)' in t[m.end():m.end() + 30]: continue   # 조합 집계처럼 표시로 못 쓰는 숫자는 확인 날짜를 붙여 둔다
            print(f'{s}: 손으로 적은 분모 {m.group(0)} — 표시로 바꿀 것'); bad += 1
# 선수 손글(data/player_facts.json, 2026-12-25 추가): 표시가 계산되는지 + 감도 집계 숫자를 손으로 적은 곳이 남았는지
import player_stats as PS
pf = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'player_facts.json'), encoding='utf-8'))
PBY = {f"{p['game']}:{p['slug']}": p for p in B.ALL_PS}
for k, v in pf.items():
    if not isinstance(v, dict): continue
    p = PBY.get(k) or next((q for q in B.ALL_PS if f"{q['game']}:{q['id'].lower()}" == k), None)
    texts = [t[0] if isinstance(t, list) else t for part in ('facts', 'take') for t in v.get(part, [])]
    for t in texts:
        for tok in re.findall(r'\[\[([^\]]+)\]\]', t):
            if not p: print(f'{k}: 선수 데이터 없음(표시 계산 불가) [[{tok}]]'); bad += 1; continue
            try: PS.value(B, p, tok)
            except Exception as e: print(f'{k}: 계산 오류 [[{tok}]] {e!r}'); bad += 1
            if tok.startswith('@'):   # 장비 표시의 제품 이름이 그 부위 기록에 실제로 있는지(오타면 0명으로 찍혀 틀린 문장이 됨)
                slot, rest = tok[1:].split(':', 1); a = rest.split(':')
                nm = ':'.join(a[3:]) if a[0] in ('GYC', 'GYR') else ':'.join(a[2:]) if a[0] in ('GC', 'GR', 'GP', 'AGC', 'AGR', 'AGP') else ':'.join(a[1:]) if a[0] in ('C', 'R', 'P', 'AC', 'AR', 'AP') else ''
                if nm and not nm.startswith('~'):
                    S_ = allnames.get(slot, set())
                    if not all(B.norm(n) in S_ for n in nm.split('|')):
                        print(f'{k}: 기록에 없는 이름 [[{tok}]]'); bad += 1
        plain = re.sub(r'\[\[[^\]]+\]\]', '#', re.sub('<[^>]+>', '', t))
        for m in re.finditer(r'(감도 기록|감도가 (확인|기록)된 [^ ]+ 프로|해상도 기록|화면 기록) (\d[\d,]*)명', plain):
            if '한국' in plain[max(0, m.start() - 12):m.start()]: continue   # 한국 선수 묶음은 아직 표시가 없다
            print(f'{k}: 손으로 적은 집계 {m.group(0)} — [[E:…]]·[[R:…]] 표시로 바꿀 것'); bad += 1
        for m in re.finditer(r'20\d\d년[^.]{0,30}(감도|기록)[^.]{0,30}중앙값[^.#]{0,6}?(\d[\d,.]*)', plain):
            print(f'{k}: 연도별 중앙값을 손으로 적음 {m.group(0)[:50]} — [[E:med:y….]] 표시로'); bad += 1
        # 장비 개수 문장(2026-12-25 15시 추가): '마우스 221명 중 42명' 같은 손 숫자는 [[@부위:GN/GC/GR…]] 표시로.
        # 표시로 셀 수 없는 숫자(한국 선수 묶음·주사율 등)는 문장 안에 '… 확인)' 날짜를 붙여 둔다.
        for m in re.finditer(r'(\d[\d,]*)명 (중|가운데)(에는|에도)? (\d[\d,]*)명', plain):
            end = plain.find('.', m.end()); seg = plain[m.end(): end if end > 0 else len(plain)]
            if '확인)' in seg or '확인)' in plain[m.end():m.end() + 40]: continue
            print(f'{k}: 손으로 적은 장비 개수 {m.group(0)} — [[@부위:GN:…]]·[[@부위:GC:…]] 표시로 바꿀 것'); bad += 1
# 경고(실패로 치지 않음, 2026-12-28 02시 ChatGPT 권고 '통계 오류 자동 검사'): 표시 없이 손으로 적은 'N명/N건'(1명·1건 제외,
# 문장에 '… 확인)' 날짜가 붙은 것 제외). 이 숫자는 매일 데이터가 바뀌면 어긋날 수 있으니 표시로 옮길 후보다. 숫자가 늘면 새 손 숫자가 생긴 것.
warn = []
for src, d_, part in ((pf, 'player', 'take'), (d, 'product', 'record')):
    for k, v in src.items():
        if not isinstance(v, dict) or k.startswith('_'): continue
        for t in v.get(part, []):
            plain = re.sub(r'\[\[[^\]]+\]\]', '#', re.sub('<[^>]+>', '', t))
            for sent in re.split(r'(?<=[.다])\s', plain):
                if '확인)' in sent: continue
                for m in re.finditer(r'(?<![\d.#,])(\d[\d,]*)\s?(명|건)', sent):
                    if m.group(1) in ('1', '0'): continue
                    warn.append(f'{k}: {m.group(0)}')
print('손 숫자 경고(표시로 옮길 후보)', len(warn))
if '-v' in sys.argv:
    for w in warn: print('  ', w)
# 회귀 검사(2026-12-28 04시, ChatGPT 권고 '회귀 테스트'): 기준 목록(tools/facts_warn_base.txt)에 없던 손 숫자가 새로 생기면 이름을 찍는다.
# 손글을 새로 쓸 때 숫자를 표시 없이 적으면 여기서 바로 보인다. 기준을 다시 잡을 때만 --base 로 덮어쓴다(늘어난 걸 확인한 뒤).
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'facts_warn_base.txt')
if '--base' in sys.argv:
    open(BASE, 'w', encoding='utf-8').write('\n'.join(sorted(warn)) + '\n'); print('기준 저장', len(warn))
elif os.path.exists(BASE):
    old = collections.Counter(l for l in open(BASE, encoding='utf-8').read().splitlines() if l)
    newc = collections.Counter(warn) - old
    if newc:
        print(f'::warning::새 손 숫자 {sum(newc.values())}곳(기준 {sum(old.values())}곳에 없던 것) — 표시로 바꾸거나 확인 날짜를 붙일 것')
        for w in sorted(newc): print('   +', w)
    else:
        print('회귀 검사: 새 손 숫자 0곳')
# 감도 기록 오류 감지(build.sens_guard, 2026-12-28 12:30) 회귀 검사(2026-12-28 13시, Gemini 12:30 권고): 걸린 수가 기준보다 갑자기 늘면
# 데이터 수집(fetch.py)이나 단위 변환이 깨졌을 수 있다 → 경고. 기준(tools/sens_err_base.json)은 --base 때만 다시 잡는다.
SBASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sens_err_base.json')
se = {g: n for g, n in B.SENS_ERR.items() if n}
print('감도 기록 오류로 뺀 기록', sum(se.values()), dict(se))
if '--base' in sys.argv:
    json.dump(se, open(SBASE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('감도 오류 기준 저장', sum(se.values()))
elif os.path.exists(SBASE):
    sb = json.load(open(SBASE, encoding='utf-8'))
    jump = [f'{g} {sb.get(g, 0)}→{n}' for g, n in se.items() if n > max(2 * sb.get(g, 0), sb.get(g, 0) + 5)]
    print(f'::warning::감도 오류 감지 급증 {", ".join(jump)} — fetch.py 수집·단위를 확인할 것' if jump else '회귀 검사: 감도 오류 감지 수 정상(기준 ' + str(sum(sb.values())) + '건)')
print('문제', bad)
sys.exit(1 if bad else 0)
