# 디자인 고정 규칙 점검(회장님 지시 2026-12-26): python3 tools/theme_check.py — 문제가 있으면 1로 끝난다. 배포 전에 돌린다.
import os, re, sys
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build.py'), encoding='utf-8').read()
need = {'구매 버튼 빨강': 'a.buy{background:#e0242f}', '사진 카드 버튼 빨강': '.cpc .cpb{background:#e0242f!important;color:#fff!important',
        '홈 상품 버튼 빨강': '.hx-card a.buy{margin-top:9px;background:#e0242f;color:#fff', '홈 선수 버튼 빨강': '.hx-ppl .buy{background:#e0242f!important;color:#fff!important', '강조색 빨강': '--ac:#ff2d3d;--ac2:#e0242f'}
bad = [k for k, v in need.items() if v not in s]
bad += ['버튼 흰/검정 배경: ' + m[:80] for m in re.findall(r'[^{}]*(?:\.buy|\.cpb)[^{},]*\{[^}]*background:(?:#fff|#000|white|black)[^}]*\}', s) if ':hover' not in m.split('{')[0]]
print('테마 문제', len(bad), bad); sys.exit(bool(bad))
