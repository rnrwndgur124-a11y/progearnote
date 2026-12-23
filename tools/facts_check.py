"""손글 분석(data/product_facts.json) record 문장의 '2024년 12월 이후 N명 중 M명 R위' 숫자를 사이트 기준(사이트에 실제로 있는 게임만)으로 다시 세어 비교한다.
2026-12-23 23시: 빌드에서 빠진 게임(포트나이트 등) 기록이 분모에 섞여 몇 명씩 어긋난 것을 찾으려고 만듦. 사용: python3 tools/facts_check.py"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build as b
ps = b.load()
have = collections.Counter(p['game'] for p in ps if b.page_worthy(p))
G = {g for g in b.GAMES if have[g] >= 10}
ps = [p for p in ps if p['game'] in G]
rec = [p for p in ps if p['date'] >= '2024-12-01']
SLOTS = [k for k, _ in b.SLOTS]
tot = {k: sum(1 for p in rec if p['gear'].get(k)) for k in SLOTS}
cnt = {k: b.gear_counts(rec, k) for k in SLOTS}
by_slug = {}
for k in SLOTS:
    for i, (n, v) in enumerate(cnt[k].most_common(), 1):
        by_slug.setdefault((b.slug(n), k), (n, v, i))
d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'product_facts.json'), encoding='utf-8'))
bad = 0
print('사이트 기준 분모:', tot)
for s, v in d.items():
    if not isinstance(v, dict): continue
    txt = re.sub('<[^>]+>', '', ' '.join(v['record']))
    for m in re.finditer(r'(\d[\d,]*)명 (?:중|가운데)', txt):
        n = int(m.group(1).replace(',', ''))
        if n > 500 and n not in tot.values():
            bad += 1
            hit = [(k, by_slug.get((s, k))) for k in SLOTS if by_slug.get((s, k))]
            print(f'{s}: 문장 분모 {n} → 사이트 기준 {[(k, tot[k], h) for k, h in hit]}')
print('어긋난 분모', bad)
