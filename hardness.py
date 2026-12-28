"""아티산 패드 단단함별 우리 기록 표(2026-12-27 22시).
왜: 아티산 제로·히엔·라이덴·하야테 오츠는 같은 이름에 단단함(XSOFT·SOFT·MID)과 세대(클래식·FX)가 갈려 제품 페이지가 여러 개다.
단단함별 페이지마다 같은 제조사 설명을 복제하지 않고, 우리 장비 기록을 단단함·세대로 나눠 센 표 하나만 같은 계열 페이지에 붙인다
(ChatGPT 21:30 권고 '아티산 중복 정리 — 단단함은 유지하고 비교표'). 숫자는 build.gear_counts 와 recent.split 으로 센다.
"""
import re

FAM = [('zero', r'zero', '제로'), ('hien', r'hien', '히엔'), ('raiden', r'raiden', '라이덴'), ('otsu', r'hayate ?otsu', '하야테 오츠')]
HARD = [('', '표기 없음'), ('xsoft', 'XSOFT'), ('soft', 'SOFT'), ('mid', 'MID')]


def parse(name):
    """'Artisan FX Zero Soft' → ('zero', 'FX', 'soft'). 아티산 계열 패드가 아니면 None."""
    n = name.lower().replace('-', ' ')
    if 'artisan' not in n:
        return None
    fam = next((k for k, rx, _ in FAM if re.search(rx, n)), None)
    if not fam:
        return None
    if fam == 'otsu' and re.search(r'\bv2\b', n):
        return None   # V2 는 다른 세대 제품이라 표에 섞지 않는다
    gen = 'FX' if re.search(r'\bfx\b', n) else 'noFX'
    if re.search(r'x ?soft', n):
        h = 'xsoft'
    elif re.search(r'\bsoft\b', n):
        h = 'soft'
    elif re.search(r'\bmid\b', n):
        h = 'mid'
    else:
        h = ''
    return fam, gen, h


def table(B, x, all_ps):
    me = parse(x['name'])
    if not me or x['slot'] != 'pad':
        return ''
    fam = me[0]
    new, _ = B.RECENT.split(B, all_ps)
    ca, cn = B.gear_counts(all_ps, 'pad'), B.gear_counts(new, 'pad')
    # 2026-12-29 06:30: 최근 기록은 이름 대표 표기가 전체 기간과 달라질 수 있어(대소문자 등) norm 으로 맞춘다.
    # 예전엔 cn.get(n) 이라 'Ninja FX Zero Soft' 최근 25명이 0으로 빠져 FX SOFT '최근 4'로 적혔다.
    cnn = {}
    for n, v in cn.items():
        cnn[B.norm(n)] = cnn.get(B.norm(n), 0) + v
    cell, names, used = {}, {}, set()
    for n, v in ca.items():
        q = parse(n)
        if not q or q[0] != fam:
            continue
        k = B.norm(n); rv = 0 if k in used else cnn.get(k, 0); used.add(k)
        a, r = cell.get(q[1:], (0, 0))
        cell[q[1:]] = (a + v, r + rv)
        names.setdefault(q[1:], []).append((v, n))
    gens = [g for g in ('noFX', 'FX') if any(k[0] == g for k in cell)]
    GL = {'noFX': '이름에 FX 없음', 'FX': '이름에 FX 있음'}   # FX 없이 적힌 기록이 클래식판인지는 기록만으로 알 수 없다(하야테 오츠는 FX 줄 제품)
    if len(cell) < 2:
        return ''
    def td(k):
        if k not in cell:
            return "<td class='mut'>-</td>"
        a, r = cell[k]
        top = max(names[k])[1]
        u = B.gear_url(top, 'pad')
        mark = " style='font-weight:700'" if k == me[1:] else ''
        t = f"{a}명 <span class='mut'>(최근 {r})</span>"
        return f"<td{mark}>" + (f"<a href='{u}'>{t}</a>" if u and k != me[1:] else t) + "</td>"
    head = ''.join(f"<th>{h}</th>" for _, h in HARD)
    rows = ''.join(f"<tr><th>{GL[g]}</th>" + ''.join(td((g, h)) for h, _ in HARD) + "</tr>" for g in gens)
    tot = sum(a for a, _ in cell.values())
    tr = sum(r for _, r in cell.values())
    none_a = sum(a for (g, h), (a, r) in cell.items() if h == '')
    best = max(((r, h) for (g, h), (a, r) in cell.items() if h), default=(0, ''))
    fko = next(f for k, _, f in FAM if k == fam)
    line = f"{fko} 기록 {tot}명 중 단단함을 적지 않은 기록이 {none_a}명({none_a * 100 // tot}%)입니다."
    if best[0]:
        line += f" 최근 2년({B.RECENT.since_txt(B)} 이후) {tr}명 가운데 단단함이 적힌 것은 {dict(HARD)[best[1]]}가 가장 많습니다({sum(r for (g, h), (a, r) in cell.items() if h == best[1])}명)."
    return (f"<section class='sec' id='hard'><div class='sec-h'><div><h2>아티산 {fko} 단단함·세대별 프로 기록</h2>"
            f"<p>굵은 칸이 이 페이지 · 괄호는 {B.RECENT.since_txt(B)} 이후 확인 · {B.TODAY} 집계</p></div></div>"
            f"<div class='panel' style='overflow-x:auto'><table class='tbl'><tr><th></th>{head}</tr>{rows}</table>"
            f"<p class='note' style='margin-top:10px'>{line} 크기(M·L·XL)는 합쳐 셌고, 표기만 다른 같은 제품은 하나로 묶었습니다.</p></div></section>")
