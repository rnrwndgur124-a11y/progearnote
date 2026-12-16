# 데이터 리포트용 모니터 주사율·크기 집계: python3 tools/report_monitor.py  (이 파일이 세는 숫자만 리포트 글에 쓴다)
import sys, os, re
from collections import Counter
sys.argv = ['x', '/tmp/_report']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
G = {'valorant': '발로란트', 'counterstrike': 'CS2', 'apexlegends': '에이펙스', 'overwatch': '오버워치 2', 'rainbowsix': '레인보우 식스'}
YEARS = [('2021', ['2021']), ('2023', ['2023']), ('2024', ['2024']), ('2025', ['2025']), ('2026', ['2026']), ('25~26', ['2025', '2026'])]

def hz(p):
    """240hz·360.00·SAMSUNG G40 240HZ 같은 표기를 숫자로. 60~1000 밖이거나 실제 모니터에 없는 1000은 버린다"""
    m = re.search(r'(\d{2,3})(?:\.\d+)?\s*hz', p['refresh'], re.I) or re.fullmatch(r'\s*(\d{2,4})(?:\.\d+)?\s*', p['refresh'])
    v = int(m.group(1)) if m else 0
    return v if 60 <= v <= 750 else 0
def band(v): return '200 미만' if v < 200 else '200~359' if v < 360 else '360~399' if v < 400 else '400 이상'
def size(p):
    """모델명에 적힌 크기로 화면을 가른다. 이름에 크기가 없으면 '모름'"""
    n = re.sub(r'<!--.*', '', p['gear'].get('monitor', {}).get('full', '')).upper()
    if not n: return ''
    if re.search(r'M10S|G60SD|XL27|2[67]\d{2}|[A-Z](27)|\b27|AG27|M27|FI27', n) and not re.search(r'XL25|AW25', n): return '27'
    if re.search(r'XL2[45]|X2546|2546|2566|AW25|[A-Z]25|\b25|24[.]?|AG25|25G|VG24|VG25|FI25|MAG25|X25|[A-Z]{1,3}24|\b24|S2522|E255', n): return '24~25'
    if re.search(r'34|49', n): return '울트라와이드'
    if re.search(r'32|G8\b', n): return '32'
    return '모름'
def qhd(p):
    m = re.match(r'(\d+)x(\d+)', p['res']); return bool(m) and int(m.group(2)) >= 1440
ALL = [p for p in B.load() if p['game'] in G]
if __name__ == '__main__':
    for g in list(G) + ['합계']:
        print('\n##', G.get(g, g))
        for lab, ys in YEARS:
            R = [p for p in ALL if (g == '합계' or p['game'] == g) and p['date'][:4] in ys]
            H = [hz(p) for p in R if hz(p)]; c = Counter(map(band, H)); n = len(H)
            if n: print(f'  {lab}: 주사율 {n}명', {k: f'{v}명 {v / n * 100:.1f}%' for k, v in sorted(c.items())}, '평균', round(sum(H) / n), '중앙', sorted(H)[n // 2])
        R = [p for p in ALL if (g == '합계' or p['game'] == g) and p['date'][:4] in ('2025', '2026')]
        s = Counter(size(p) for p in R if size(p)); t = sum(v for k, v in s.items() if k != '모름')
        print('  크기(25~26):', {k: f'{v} {v / t * 100:.1f}%' for k, v in s.most_common()}, '크기 아는 수', t)
        q = [p for p in R if p['res']]; print('  QHD 이상:', sum(map(qhd, q)), '/', len(q))
        print('  정확한 값:', Counter(hz(p) for p in R if hz(p)).most_common(12))
    print('\n모름', Counter(p['gear']['monitor']['full'] for p in ALL if p['date'][:4] in ('2025', '2026') and size(p) == '모름'))
    for s in ('27', '24~25', '32', '울트라와이드'):
        R = [p for p in ALL if p['date'][:4] in ('2025', '2026') and size(p) == s]
        print('\n', s, Counter(band(hz(p)) for p in R if hz(p)), Counter(p['gear']['monitor']['full'] for p in R).most_common(400 if s == '27' else 100 if s != '24~25' else 250))
    print('QHD 선수 모니터', [(p['game'], p['id'], p['refresh'], p['gear'].get('monitor', {}).get('full')) for p in ALL if p['date'][:4] in ('2025', '2026') and qhd(p)])
    print('이상한 주사율', [(p['game'], p['id'], p['refresh'], p['date']) for p in ALL if p['refresh'] and not hz(p) and p['date'] >= '2024'])
    sys.argv = ['x']; import report_shift as RS
    for ys in (['2024'], ['2025'], ['2026'], ['2025', '2026']):
        R = [p for p in ALL if p['date'][:4] in ys and p['gear'].get('monitor', {}).get('model')]
        print('\n모델', ys, len(R), [(k, v, round(v / len(R) * 100, 1)) for k, v in Counter(RS.fam(p, 'monitor') for p in R).most_common(12)])
        print('  조위', sum(RS.brand(p, 'monitor') == 'zowie' for p in R))
        for b in ('360~399', '400 이상'):
            print('  ', b, Counter(RS.fam(p, 'monitor') for p in R if hz(p) and band(hz(p)) == b).most_common(6))
    w = Counter(p['game'] for p in ALL if p['date'][:4] == '2026' and hz(p)); t = sum(w.values())
    for y in ('2021', '2023', '2024', '2025', '2026'):
        o = 0
        for g in G:
            H = [hz(p) for p in ALL if p['date'][:4] == y and p['game'] == g and hz(p)]; o += w[g] / t * sum(h >= 360 for h in H) / len(H) * 100
        print('2026년 게임 비율로 맞춘 360Hz 이상 비중', y, round(o, 1))
    for ys in (['2024'], ['2026'], ['2025', '2026']):
        for g in list(G):
            R = [p for p in ALL if p['date'][:4] in ys and p['game'] == g]; z = [size(p) for p in R if size(p) not in ('', '모름')]
            q = [p for p in R if re.match(r'\d+x\d+', p['res'])]
            print(ys, G[g], '27인치', z.count('27'), '/', len(z), ' QHD', sum(map(qhd, q)), '/', len(q))
    print('27인치인데 FHD', sum(1 for p in ALL if p['date'][:4] in ('2025', '2026') and size(p) == '27' and p['res'] and not qhd(p)))
    print('한국', Counter(band(hz(p)) for p in ALL if p['kr'] and p['date'][:4] in ('2025', '2026') and hz(p)))
    print('360Hz 모델인데 240 이하로 적힌 사람', sum(1 for p in ALL if p['date'][:4] in ('2025', '2026') and re.search('XL2566K', p['gear'].get('monitor', {}).get('full', ''), re.I) and 0 < hz(p) <= 300))
    print('두 게임에 다 있는 id', [k for k, v in Counter(p['id'] for p in ALL if p['date'][:4] in ('2025', '2026') and hz(p)).items() if v > 1])
