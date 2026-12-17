"""심레이싱 휠 글의 트랙매니아 조작 장치 숫자 다시 세기: python3 tools/report_sim.py"""
import json, os, collections
A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'players.json'), encoding='utf-8'))['trackmania']
c = collections.Counter()
for p in A:
    t = (p.get('set') or {}).get('Controls settings table') or {}
    v = (t.get('controller') or '').lower()
    c[v or '기록 없음'] += 1
n = len(A) - c['기록 없음']
print('트랙매니아 선수', len(A), '/ 조작 장치 기록', n, dict(c))
