# 디자인 고정 규칙 점검(회장님 지시 2026-12-26, 12월 초 검정+빨강 디자인): python3 tools/theme_check.py — 문제가 있으면 1로 끝난다. 배포 전에 돌린다(audit.py 가 자동 실행).
import os, re, sys
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build.py'), encoding='utf-8').read()
need = {'바탕 검정': ':root{color-scheme:dark;--bg:#0a0b0e;', '강조색 빨강': '--ac:#ff4d5a;--ac2:#ff7a84', '구매 버튼 빨강': 'a.buy{background:linear-gradient(135deg,#ff4d5a,#e0242f)',
        '사진 카드 버튼 빨강': '.cpc .cpb{background:linear-gradient(135deg,#ff4d5a,#e0242f)!important', '버튼 움직임': '@keyframes buyPulse{'}
bad = [k + ' 없음' for k, v in need.items() if v not in s]
if 'color-scheme:light' in s or re.search(r'(?:^|[}\s])body\{[^}]*background:#f', s): bad.append('흰 바탕 테마가 들어옴')
bad += ['버튼 색 바뀜: ' + m[:80].strip() for m in re.findall(r'[^{}]*(?:\.buy|\.cpb)[^{},]*\{[^}]*background:(?:#fff|#000|white|black|#eee|#111)[^}]*\}', s)]
if re.search(r'a\.buy[^{}]*\{animation:none!important', s): bad.append('버튼 움직임이 꺼짐')
print('테마 문제', len(bad), bad); sys.exit(bool(bad))
