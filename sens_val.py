# /val/sens/ 위쪽에 들어가는 「발로란트 프로 감도·감도 추천」 본문 (2026-12-22, 노릴 말: 발로란트 프로 감도, 발로란트 감도 추천)
# 서치콘솔 12/14~12/20: '발로란트 프로 감도' 36회 노출이 /edpi/(9위)로만 들어가고 /val/sens/는 1회 → 이 주소를 그 검색어 답으로 만든다.
# 프로 숫자는 players.json 에서 빌드할 때마다 다시 센다(확인: tools/report_valsens.py).
# 한국 선수·스트리머 값은 우리 인물 페이지에 출처와 함께 실린 본인 공개 값만(2년 안).
import re, json, statistics, collections


def _jn(x, k):   # 2026-12-28: 숫자 뒤 조사를 우리말 읽기로(build.jo 와 같은 규칙: 4800 → '으로'·'과', 248 → '로'·'과')
    t = format(x, 'g')
    b = 'b' if ('.' not in t and t.rstrip('0') != t) else {'1': 'l', '7': 'l', '8': 'l', '0': 'b', '3': 'b', '6': 'b'}.get(t[-1], 'v')
    if k == '로': return '로' if b in 'vl' else '으로'
    return {'와': ('와', '과'), '은': ('는', '은'), '이': ('가', '이'), '을': ('를', '을')}[k][b != 'v']
Y = .07   # 발로란트 감도 1, 1카운트에 도는 각도 (build.YAW 와 같음)
TITLE = lambda n, med: f"발로란트 프로 감도 모음·감도 추천 — DPI 800이면 {med / 800:.2f}부터, 선수 {n}명 표"
# (이름, 주소, DPI, 감도, 줌 감도, 출처 날짜, 출처 설명)
# 구분은 출처 날짜 기준
KR = [('텍스쳐 (t3xture)', 'val/t3xture/', 800, .45, '', '2026-12-09', '본인 유튜브 설명란 · 현역 프로'),
      ('재능충 아재', 'pro/streamer/jaeneungchung-ajae/', 1600, .5, '', '2026-12-06', '밴쿠버 장비 영상 본인 출연 · 유튜버'),
      ('얼곰', 'pro/streamer/eolgom/', 800, .33, '1.2', '2026-10-31', '밴쿠버 장비 영상 본인 출연·설명란 · 전 프로'),
      ('구칠이', 'pro/streamer/guchili/', 400, .786, '', '2026-10-01', '본인 유튜브 장비 영상·설명란 · 스트리머'),
      ('얌찌 (Gen.G GC)', 'pro/streamer/yamzzi/', 800, .24, '', '2026-06-06', '밴쿠버 장비 영상 본인 출연 · 현역 프로(GC)'),
      ('밴쿠버', 'pro/streamer/vancouver/', 800, .22, '', '2026-03-22', '본인 유튜브 셋업 영상 · 유튜버'),
      ('김규태', 'pro/streamer/kim-gyutae/', 1600, .1, '1.1', '2025-11-29', '본인 유튜브 설명란 · 전 프로'),
      ('갓데드', 'pro/streamer/goddead/', 800, .25, '1', '2025-09-13', '본인 유튜브 장비 영상 · 전 프로')]

def zoom(p):
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*', str(p['set'].get('zoom') or '')); return float(m.group(1)) if m else None

def html(ps, rc, recent, root, sens_year, sens_cm, other=None, total=0):
    """rc = build.sens_recent() 결과, recent = 같은 기준으로 고른 선수들, ps = 감도 있는 발로란트 선수 전부"""
    f = lambda v: f"{v:.3f}".rstrip('0').rstrip('.'); cm = lambda e: 360 * 2.54 / (e * Y)
    rows = ''.join(f"<tr><td><b>{lab}</b><br><span class='mut'>{why}</span></td>" + ''.join(f"<td class='c'>{f(e / d)}</td>" for d in (400, 800, 1600)) + f"<td class='c'>{e:g}</td><td class='c'>{cm(e):.0f}cm</td></tr>"
        for lab, why, e in (('천천히', '최근 프로 아래쪽 25% 경계', rc['q1']), ('여기서 시작', '최근 프로의 한가운데', rc['med']), ('빠르게', '최근 프로 위쪽 25% 경계', rc['q3'])))
    E = json.dumps(sorted(round(p['set']['edpi']) for p in recent))
    # 한국 선수·스트리머 본인 공개 값
    kr_e = sorted(d * s for _, _, d, s, *_ in KR); kr_med = statistics.median(kr_e)
    kr_rows = ''.join(f"<tr><td><a href='{root}{u}'><b>{n}</b></a></td><td class='c'>{d:,}</td><td class='c'>{s:g}</td><td class='c'><b>{d * s:g}</b></td><td class='c'>{z or '-'}</td><td style='font-size:13px'>{dt}<br><span class='mut'>{src}</span></td></tr>"
                      for n, u, d, s, z, dt, src in sorted(KR, key=lambda x: x[2] * x[3]))
    # 해마다(그해 기록된 선수가 달라서 같은 사람의 변화는 아님)
    yr = collections.defaultdict(list)
    for p in ps:
        if 8 <= sens_cm(p) <= 150: yr[sens_year(p)].append(p['set']['edpi'])
    ys = [(k, len(v), statistics.median(v)) for k, v in sorted(yr.items()) if k >= 2020 and len(v) >= 20]
    y_rows = ''.join(f"<tr><td>{k}년</td><td class='c'>{n}명</td><td class='c'><b>{m:g}</b></td><td class='c'>{f(m / 800)}</td><td class='c'>{cm(m):.0f}cm</td></tr>" for k, n, m in ys)
    # DPI·줌·폴링(최근 기록)
    n = len(recent); dc = collections.Counter(p['set'].get('dpi') for p in recent)
    pc = lambda x, t: round(x / t * 100) if t else 0
    Z = [z for z in map(zoom, recent) if z is not None]; z1 = sum(z == 1 for z in Z); zlo = sum(z < 1 for z in Z); zhi = sum(z > 1 for z in Z)
    hz = collections.Counter(re.sub(r'\D', '', p['set'].get('hz', '')) for p in recent if re.sub(r'\D', '', p['set'].get('hz', ''))); ht = sum(hz.values())
    first, last = (ys[0], ys[-1]) if ys else ((0, 0, 0), (0, 0, 0))
    dy = collections.defaultdict(collections.Counter)
    for p in ps:
        if p['set'].get('dpi'): dy[sens_year(p)][p['set']['dpi']] += 1
    dys = [(k, sum(v.values()), pc(v[1600], sum(v.values()))) for k, v in sorted(dy.items()) if k >= 2020 and sum(v.values()) >= 20]
    oth = ', '.join(f"{k} {v:.0f}cm" for k, v in (other or {}).items())
    return f"""<section class="sec"><div class="sec-h"><div><h2>발로란트 감도 추천: 처음이라면 이 값부터</h2><p>{rc['y']}년 이후 설정이 확인된 프로 {rc['n']}명 기준</p></div></div>
<p><b>DPI 800에 게임 감도 {f(rc['med'] / 800)}(eDPI {rc['med']:g})에서 시작하세요.</b> 최근 프로 {rc['n']}명의 한가운데 값입니다. 절반은 DPI 800 기준 {f(rc['q1'] / 800)}~{f(rc['q3'] / 800)} 사이에 모여 있으니, 이 안에서 움직이면 크게 벗어나지 않습니다. 발로란트는 머리 높이에 조준을 두고 작은 움직임으로 맞히는 게임이라 다른 FPS보다 감도가 낮은 편입니다{f'(최근 프로 한 바퀴 중앙값 발로란트 {rc["cm"]:.0f}cm, ' + oth + ')' if oth else ''}. 이 값은 정답이 아니라 출발점입니다. 아래 세 줄은 프로들이 실제로 쓰는 분포(아래쪽 25%·가운데·위쪽 25%)이지, 실력별로 정한 권장 감도는 아닙니다. 맨 아래 전체 표는 감도 기록이 있는 선수 모두({total:,}명)이고, 이 추천 값은 그중 {rc['y']}년 이후 기록 {rc['n']}명으로만 계산했습니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th></th><th>DPI 400</th><th>DPI 800</th><th>DPI 1600</th><th>eDPI</th><th>한 바퀴</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">eDPI는 DPI×게임 감도입니다. 한 바퀴는 마우스를 밀어 제자리에서 360도 도는 거리입니다. DPI를 바꾸면 게임 감도도 같이 바꿔야 속도가 그대로이니, 표에서 내 DPI 칸을 보세요.</p>
<h3>내 감도는 프로 중 어디쯤일까</h3>
<div class="armchk"><label>DPI <input id="vd" type="number" min="100" max="6400" step="50" value="800" inputmode="numeric" style="width:90px;font-size:16px"></label> <label>게임 감도 <input id="vs" type="number" min="0.01" max="10" step="0.01" value="{f(rc['med'] / 800)}" inputmode="decimal" style="width:90px;font-size:16px"></label> <label>요즘 이런 일이 많다 <select id="vw" style="font-size:16px"><option value="0">특별히 없다</option><option value="-1">머리를 자꾸 지나친다</option><option value="1">옆으로 뛰는 적을 못 따라간다</option><option value="2">뒤·옆에서 쏘면 늦게 돈다</option></select></label><div id="vo" aria-live="polite"></div></div>
<script>(function(){{var E={E},g=function(i){{return document.getElementById(i)}};function k(){{var d=+g('vd').value,s=+g('vs').value,w=g('vw').value,o=g('vo');if(!(d>=100&&d<=6400&&s>0&&s<=10)){{o.innerHTML='<p>DPI는 100~6400, 감도는 0보다 크고 10 이하로 넣어 주세요.</p>';return}}var e=d*s,c=360*2.54/(e*{Y}),n=E.filter(function(x){{return x<e}}).length,t=E.length,h='<p>eDPI <b>'+Math.round(e).toLocaleString()+'</b>, 한 바퀴 <b>'+c.toFixed(1)+'cm</b>입니다. 최근 프로 '+t+'명 중 <b>'+n+'명</b>이 이보다 느리게 씁니다.</p>';if(c<8||c>150)h+='<p>프로에게서 거의 안 보이는 값입니다. DPI 숫자가 맞는지 먼저 확인하세요.</p>';else if(w=='0')h+='<p>불편이 없으면 그대로 두세요. 프로 중앙값과 다르다는 것만으로 바꿀 이유는 없습니다.</p>';else{{var m=w=='-1'?.9:1.1,v=(s*m).toFixed(3).replace(/\\.?0+$/,'');h+='<p>다음에 시험할 값은 <b>'+v+'</b>입니다(지금에서 10% '+(m<1?'낮춤':'올림')+', 한 바퀴 '+(c/m).toFixed(1)+'cm). 사흘은 그대로 써 보고 판단하세요.'+(w=='2'?' 늦게 도는 것은 감도보다 소리·위치 선정 문제일 때가 많으니 감도만 올리지는 마세요.':'')+'</p>'}}o.innerHTML=h}}['vd','vs','vw'].forEach(function(i){{g(i).addEventListener('input',k);g(i).addEventListener('change',k)}});k()}})()</script>
<p class="note">10%씩 바꾸는 것은 저희가 권하는 시험 방법이고, 실력이 오른다는 측정 결과는 아닙니다.</p>

<h3>한국 선수·스트리머가 직접 밝힌 최신 감도</h3>
<p>이 페이지 아래의 전체 선수 표는 Liquipedia 기록이라 한국 선수 값이 2023~2024년에 멈춰 있는 경우가 많습니다. 그래서 <b>본인이 영상·설명란에서 직접 밝힌 2년 안의 값</b>만 따로 모았습니다. 각 이름을 누르면 출처 영상과 장비 목록이 있습니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th>이름</th><th>DPI</th><th>감도</th><th>eDPI</th><th>줌 감도</th><th>출처 날짜·구분</th></tr></thead><tbody>{kr_rows}</tbody></table></div>
<p>{len(KR)}명의 eDPI 중앙값은 <b>{kr_med:g}</b>{_jn(kr_med, '로')}, 위의 최근 프로 중앙값 {rc['med']:g}{_jn(rc['med'], '와')} 거의 같습니다. 다만 현역 프로는 2명뿐이고 나머지는 전 프로·스트리머·유튜버라, 한국 프로 전체의 대표값으로 보지는 마세요. 눈에 띄는 예외는 재능충 아재(eDPI {1600 * .5:g})입니다. 서든어택에서 넘어오며 '뒤돌기' 키가 없어 감도를 크게 올렸다고 말했습니다. 높은 감도로도 높은 티어에 갈 수 있다는 예이지만, 처음 정할 때는 가운데 값에서 시작하는 편이 안전합니다.</p>

<h3>프로 감도는 해마다 낮아졌다</h3>
<p>감도를 확인한 해로 나눠 보면 중앙값이 {first[0]}년 <b>{first[2]:g}</b>에서 {last[0]}년 <b>{last[2]:g}</b>{_jn(last[2], '로')} 내려왔습니다. DPI 800 기준 게임 감도로 바꾸면 {f(first[2] / 800)} → {f(last[2] / 800)}입니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th>감도 확인 해</th><th>선수</th><th>eDPI 중앙값</th><th>DPI 800이면</th><th>한 바퀴</th></tr></thead><tbody>{y_rows}</tbody></table></div>
<p class="note">해마다 기록된 선수가 달라서 같은 선수가 감도를 내린 것은 아닙니다. {last[0]}년은 아직 기록이 {last[1]}명이라 숫자가 더 움직일 수 있습니다. 그래도 여러 해에 걸쳐 같은 방향이라, 요즘 프로가 예전보다 느린 감도를 쓴다고 보는 것은 무리가 없습니다.</p>

<h3>DPI 800과 1600, 어느 쪽이 좋을까</h3>
<p>최근 프로 {n}명 중 DPI 1,600이 {dc.get(1600, 0)}명({pc(dc.get(1600, 0), n)}%), 800이 {dc.get(800, 0)}명({pc(dc.get(800, 0), n)}%), 400이 {dc.get(400, 0)}명({pc(dc.get(400, 0), n)}%)입니다. {f'감도를 확인한 해로 보면 1,600을 쓰는 선수 비율이 {dys[0][0]}년 {dys[0][2]}%에서 {dys[-1][0]}년 {dys[-1][2]}%로 늘었습니다. ' if dys else ''}예전에는 800이 기본이었지만 지금은 1,600이 가장 많습니다. <b>eDPI가 같으면 게임 안에서 도는 속도는 같습니다.</b> DPI 1,600에 감도 {f(rc['med'] / 1600)}, DPI 800에 감도 {f(rc['med'] / 800)} — 둘은 같은 속도입니다. 차이는 바탕화면 커서 속도인데, 1,600에서 커서가 너무 빠르면 윈도우 포인터 속도를 낮추면 됩니다(게임 안에는 영향이 없습니다). 지금 800이 편하다면 바꿀 이유는 없습니다.</p>

<h3>줌 감도와 폴링 레이트</h3>
<p>줌(정조준) 감도는 오퍼레이터·마샬처럼 확대하는 무기를 쓸 때 곱해지는 값입니다(영어 이름 Scoped Sensitivity). 최근 기록에 이 값이 적힌 선수 {len(Z)}명 중 <b>{z1}명({pc(z1, len(Z))}%)이 1</b>을 쓰고, 1보다 낮은 값이 {zlo}명, 높은 값이 {zhi}명입니다. 평소 감도에 익숙해졌다면 1로 두고, 확대했을 때만 유독 지나치면 0.9쯤으로 낮춰 보세요.</p>
<p>폴링 레이트가 적힌 {ht}명 중 1,000Hz가 {hz.get('1000', 0)}명({pc(hz.get('1000', 0), ht)}%), 4,000Hz {hz.get('4000', 0)}명, 2,000Hz {hz.get('2000', 0)}명, 8,000Hz {hz.get('8000', 0)}명입니다. 높을수록 좋다는 말이 많지만 프로의 절반 이상은 1,000Hz입니다. 예전 글에는 '원시 입력 버퍼'(Raw Input Buffer)를 켜라고 나오지만, 2025년 9월 16일 11.06 패치부터 이 설정이 없어지고 항상 켜져 따로 할 일이 없습니다. 자세한 집계는 <a href="{root}report/pro-mouse-polling-rate/">마우스 폴링레이트 1000 vs 8000Hz</a>에 있습니다.</p>

<h3>감도를 정하는 순서</h3>
<ol><li><b>마우스 가속을 끕니다.</b> 윈도우의 '포인터 정확도 향상'을 끄세요. <a href="{root}guide/windows-mouse-settings/">설정 방법</a></li><li><b>DPI를 800이나 1,600으로 고정합니다.</b> 최근 선수의 {pc(dc.get(800, 0) + dc.get(1600, 0), n)}%가 둘 중 하나입니다.</li><li><b>DPI 800 기준 {f(rc['med'] / 800)}로 두고 사격 연습장에서 15분.</b> 좌우로 움직이는 봇의 머리를 따라가 봅니다.</li><li><b>머리를 지나치면 10% 내리고, 못 따라가면 10% 올립니다.</b> 한두 번 빗나간 것 말고 같은 실수가 계속될 때만, 한 번에 하나만 바꿉니다.</li><li><b>사흘 뒤에 결정합니다.</b> 한 판 졌다고 바꾸면 기준이 사라집니다.</li></ol>
<p>오버워치나 CS2 감도를 옮겨 오려면 계산이 필요합니다. 같은 손 움직임이 되려면 <b>CS2 감도 = 발로란트 감도 × 3.18</b>, <b>오버워치 감도 = 발로란트 감도 × 10.61</b>입니다. DPI가 같을 때 마우스를 미는 거리(회전 속도)를 맞춘 값이고, 줌(정조준) 감도와 화면 시야각에서 오는 체감까지 같아지지는 않습니다. 다른 게임은 <a href="{root}sens/">감도 변환기</a>를 쓰세요.</p>
<p>마우스패드 크기도 감도로 정해집니다. DPI 800·감도 {f(rc['med'] / 800)}이면 한 바퀴 {cm(rc['med']):.0f}cm, 뒤를 돌아보는 데 약 {cm(rc['med']) / 2:.0f}cm가 필요합니다. 마우스 폭까지 더하면 가로 42~45cm 패드에서, <b>패드 한쪽 끝에서 반대쪽 끝까지 다 쓸 때</b> 한 번에 돌아볼 수 있습니다. 가운데서 출발해 들지 않고 돌려면 그보다 넓어야 합니다. 감도별 크기는 <a href="{root}report/valorant-mousepad-by-sensitivity/">발로란트 마우스패드: 감도별 크기</a>, 프로가 많이 쓰는 마우스는 <a href="{root}report/valorant-pro-mouse-top10/">발로란트 프로 마우스 TOP 10</a>에서 볼 수 있습니다.</p>
<p class="note">출처: 프로 숫자는 프로장비노트가 <a href="https://liquipedia.net/valorant/" rel="noopener nofollow" target="_blank">Liquipedia</a>(CC BY-SA 3.0) 선수 설정 기록을 직접 집계했습니다(빌드할 때마다 다시 계산, 한 바퀴 8~150cm를 벗어난 자릿수 오류는 제외). 한국 선수·스트리머 값은 각 인물 페이지에 적힌 본인 영상·설명란(날짜 표시). 원시 입력 버퍼는 라이엇 11.06 패치 노트. 감도 1에서 1카운트당 0.07도(발로란트)·0.022도(CS2)·0.0066도(오버워치)로 계산했습니다. 2026년 12월 22일 확인.</p></section>
"""
