"""모바일 게임 장비 글의 유선 이어폰 숫자 다시 세기: python3 tools/report_mobile.py"""
import json, os, collections
A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'players.json'), encoding='utf-8'))
n = 0; c = collections.Counter(); m = collections.Counter()
for g, ps in A.items():
    for p in ps:
        h = p.get('hw') or {}
        b, s = (h.get('headset-brand') or '').strip().lower(), (h.get('headset-model') or '').strip().lower()
        if not s: continue
        n += 1
        if 'shure' in b and not any(x in s for x in ('srh',)):
            c['슈어 이어폰'] += 1; m[s] += 1
            if '215' in s: c['그중 215 계열'] += 1
        if 'azla' in b: c['아즈라 이어폰'] += 1
print('헤드셋·이어폰 기록', n, dict(c)); print(m.most_common())
