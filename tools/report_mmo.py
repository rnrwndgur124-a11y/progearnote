# 엄지 다버튼 마우스(나가·G600·시미터·G604)를 쓰는 선수 집계 — /report/mmo-mouse-guide/
import json, os
P = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'players.json'), encoding='utf-8'))
n, hit = 0, []
for g, v in P.items():
    for x in (v if isinstance(v, list) else v.values()):
        h = x.get('hw', {})
        if not h.get('mouse-model'):
            continue
        n += 1
        s = h.get('mouse-brand', '') + ' ' + h['mouse-model']
        if any(k in s for k in ('Naga', 'G600', 'Scimitar', 'G604', 'Aerox 9')):
            hit.append((g, x['id'], s, h.get('date')))
print('마우스 기록', n, '/ 다버튼', len(hit), '/ 12버튼 계열', sum('G604' not in x[2] for x in hit))
for x in hit:
    print(x)
