# /ow/sens/ 위쪽에 들어가는 「오버워치 감도 추천」 본문 (2026-12-17, 노릴 말: 오버워치 감도 추천, 옵치 감도 추천)
# 숫자는 players.json 에서 빌드할 때마다 다시 센다. 조준경 값(37.89·51.47)은 이용자 계산이라 그대로 적고 출처를 단다.
import re, json
Y = .0066   # 오버워치 감도 1, 1카운트에 도는 각도
TITLE = lambda n, med: f"오버워치 프로 감도·감도 추천 — DPI 800이면 {med / 800:g}부터, 선수 {n}명 표"
# 한국 선수·스트리머가 본인 영상·설명란에서 직접 밝힌 2년 안의 값(인물 페이지·data/self_gear.json 에 출처와 함께 실린 것만). 2026-12-22
# (이름, 주소, DPI, 감도, 줌 감도, 출처 날짜, 출처 설명)
KR = [('쪼낙 (JJoNak)', 'ow/jjonak/', 1600, 1.6, '40', '2026-12-18', '본인 유튜브 설명란(11-18 「2년 만에 감도 바꿨습니다」에도 같은 값)'),
      ('립 (LIP)', 'ow/lip/', 800, 5.4, '위도우메이커 33 · 애쉬 60', '2026-05-13', '본인 유튜브 설명란(2024-12-30 영상에도 같은 목록)'),
      ('화이트', 'pro/streamer/wh1te/', 800, 5, '위도우메이커·아나 38 · 애쉬·캐서디 51.65', '2026-07-11', '본인 유튜브 세팅 영상·설명란 · 챔피언 티어 스트리머')]
def zoom(p):
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*%?\s*', str(p['set'].get('zoom') or '')); return float(m.group(1)) if m else None
def html(ps, rc, recent, root):
    """rc = build.sens_recent() 결과, recent = 같은 기준으로 고른 선수들"""
    f = lambda v: f"{v:.2f}".rstrip('0').rstrip('.'); cm = lambda e: 360 * 2.54 / (e * Y)
    Z = [z for z in map(zoom, ps) if z]; z38 = sum(37.5 <= z <= 38.5 for z in Z); z30 = sum(z == 30 for z in Z); z40 = sum(z == 40 for z in Z)
    rows = ''.join(f"<tr><td><b>{lab}</b><br><span class='mut'>{why}</span></td>" + ''.join(f"<td class='c'>{f(e / d)}</td>" for d in (400, 800, 1600)) + f"<td class='c'>{e:g}</td><td class='c'>{cm(e):.0f}cm</td></tr>"
        for lab, why, e in (('천천히', '최근 프로 아래쪽 25% 경계', rc['q1']), ('여기서 시작', '최근 프로의 한가운데', rc['med']), ('빠르게', '최근 프로 위쪽 25% 경계', rc['q3'])))
    E = json.dumps(sorted(round(p['set']['edpi']) for p in recent))
    kr_rows = ''.join(f"<tr><td><a href='{root}{u}'><b>{n}</b></a></td><td class='c'>{d:,}</td><td class='c'>{s:g}</td><td class='c'><b>{d * s:g}</b></td><td class='c'>{cm(d * s):.0f}cm</td><td style='font-size:13px'>{z}</td><td style='font-size:13px'>{dt}<br><span class='mut'>{src}</span></td></tr>"
                      for n, u, d, s, z, dt, src in sorted(KR, key=lambda x: x[2] * x[3]))
    return f"""<section class="sec"><div class="sec-h"><div><h2>오버워치 감도 추천: 처음이라면 이 값부터</h2><p>{rc['y']}년 이후 설정이 확인된 프로 {rc['n']}명 기준</p></div></div>
<p><b>DPI 800에 게임 감도 {f(rc['med'] / 800)}에서 시작하세요.</b> 최근 프로 {rc['n']}명의 한가운데 값입니다. 절반은 DPI 800 기준 {f(rc['q1'] / 800)}~{f(rc['q3'] / 800)} 사이에 모여 있으니, 이 안에서 움직이면 크게 벗어나지 않습니다. 모두에게 맞는 정답이 아니라 출발점입니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th></th><th>DPI 400</th><th>DPI 800</th><th>DPI 1600</th><th>eDPI</th><th>한 바퀴</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">한 바퀴는 마우스를 밀어 제자리에서 360도 도는 거리입니다. eDPI는 DPI×게임 감도입니다. DPI만 바꾸고 감도를 그대로 두면 속도가 달라지니 표에서 자기 DPI 칸을 보세요.</p>
<h3>내 감도 확인하고 다음에 시험할 값 찾기</h3>
<div class="armchk"><label>DPI <input id="od" type="number" min="100" max="6400" step="50" value="800" inputmode="numeric" style="width:90px;font-size:16px"></label> <label>게임 감도 <input id="os" type="number" min="0.1" max="100" step="0.1" value="{f(rc['med'] / 800)}" inputmode="decimal" style="width:90px;font-size:16px"></label> <label>요즘 이런 일이 많다 <select id="ow" style="font-size:16px"><option value="0">특별히 없다</option><option value="-1">적을 자꾸 지나친다</option><option value="1">적을 못 따라가고 뒤처진다</option><option value="2">뒤에서 온 적에게 늦게 돈다</option></select></label><div id="oo" aria-live="polite"></div></div>
<script>(function(){{var E={E},g=function(i){{return document.getElementById(i)}};function k(){{var d=+g('od').value,s=+g('os').value,w=g('ow').value,o=g('oo');if(!(d>=100&&d<=6400&&s>0&&s<=100)){{o.innerHTML='<p>DPI는 100~6400, 감도는 0보다 크고 100 이하로 넣어 주세요.</p>';return}}var e=d*s,c=360*2.54/(e*{Y}),n=E.filter(function(x){{return x<e}}).length,t=E.length,h='<p>eDPI <b>'+Math.round(e).toLocaleString()+'</b>, 한 바퀴 <b>'+c.toFixed(1)+'cm</b>입니다. 최근 프로 '+t+'명 중 <b>'+n+'명</b>이 이보다 느리게 씁니다.</p>';if(c<8||c>150)h+='<p>프로에게서 거의 안 보이는 값입니다. DPI 숫자가 맞는지 먼저 확인하세요.</p>';else if(w=='0')h+='<p>불편이 없으면 그대로 두세요. 중앙값과 다르다는 것만으로 바꿀 이유는 없습니다.</p>';else{{var m=w=='-1'?.9:1.1,v=(s*m).toFixed(2).replace(/\\.?0+$/,'');h+='<p>다음에 시험할 값은 <b>'+v+'</b>입니다(지금에서 10% '+(m<1?'낮춤':'올림')+', 한 바퀴 '+(c/m).toFixed(1)+'cm). 사흘은 그대로 써 보고 판단하세요.'+(w=='2'?' 늦게 도는 것은 소리를 놓쳤기 때문일 때도 많으니 감도만 올리지는 마세요.':'')+'</p>'}}o.innerHTML=h}}['od','os','ow'].forEach(function(i){{g(i).addEventListener('input',k);g(i).addEventListener('change',k)}});k()}})()</script>
<p class="note">10%씩 바꾸는 것은 저희가 권하는 시험 방법이고, 실력이 오른다는 측정 결과는 아닙니다.</p>
<h3>한국 선수·스트리머가 직접 밝힌 최신 감도</h3>
<p>이 페이지 아래의 전체 선수 표는 Liquipedia 기록이라, 한국 선수 값이 몇 년 전에 멈춰 있는 경우가 있습니다. 그래서 <b>본인이 영상·설명란에서 직접 밝힌 2년 안의 값</b>만 따로 모았습니다. 지금까지 출처를 확인한 사람은 {len(KR)}명뿐이라 대표값으로 쓰기보다 예시로 보세요. 이름을 누르면 출처 영상과 장비 목록이 있습니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th>이름</th><th>DPI</th><th>감도</th><th>eDPI</th><th>한 바퀴</th><th>줌 감도(본인 표기)</th><th>출처 날짜·구분</th></tr></thead><tbody>{kr_rows}</tbody></table></div>
<p class="note">날짜는 영상 올린 날입니다. 설명란은 나중에 고쳐질 수 있어 2026년 12월 20~22일에 다시 확인했습니다.</p>
<p>립과 화이트는 eDPI 4,000 안팎으로 위의 최근 프로 한가운데 값({rc['med']:g})과 가깝습니다. 쪼낙은 Liquipedia에 남은 마지막 기록이 2019년 DPI 1,000·감도 2(eDPI 2,000)이고 그 사이 값은 기록이 없습니다. 2026년 11월 「2년 만에 감도 바꿨습니다」 영상에서 저감도는 팔을 많이 휘둘러 체력이 빠진다며 DPI 1,600·감도 1.6(eDPI 2,560)으로 올렸다고 밝혔습니다. 그래도 한 바퀴 54cm로 최근 프로 대부분보다 느린 편입니다. 화이트가 적은 줌 감도(위도우메이커·아나 38, 애쉬·캐서디 51.65)는 아래 표의 1:1 값(37.89·51.47, 화면 가운데 근처의 작은 움직임을 맞춘 계산값)과 거의 같고, 립의 애쉬 60은 처음 들어 있는 값으로 알려진 숫자와 같습니다.</p>
<h3>위도우메이커·아나·애쉬·프레야 줌 감도는 따로 있습니다</h3>
<p>평소 감도를 맞췄는데 조준경만 켜면 어색하다면 <b>줌 감도</b>(영어 메뉴 이름 Relative Aim Sensitivity While Zoomed)를 보세요. 조작 설정에서 위쪽 영웅 목록을 '전체'에서 해당 영웅으로 바꿔야 나오고, 영웅마다 따로 저장됩니다.</p>
<div class="tw"><table class="tbl"><thead><tr><th>영웅</th><th>평소와 비슷한 느낌(1:1)</th><th>크게 휘두를 때 맞춘 값</th></tr></thead><tbody><tr><td><b>위도우메이커 · 아나</b></td><td class='c'><b>37.89</b></td><td class='c'>49.46</td></tr><tr><td><b>애쉬 · 캐서디</b><br><span class='mut'>캐서디는 '은탄환' 특전을 골랐을 때만</span></td><td class='c'><b>51.47</b></td><td class='c'>63.89</td></tr><tr><td><b>엠레</b></td><td class='c'><b>54.99</b></td><td class='c'>-</td></tr><tr><td><b>프레야</b></td><td class='c'><b>62.22</b></td><td class='c'>-</td></tr></tbody></table></div>
<p>이 값은 블리자드가 정한 정답이 아니라 이용자들이 줌했을 때의 시야각으로 계산한 값입니다. 처음 들어 있는 값은 위도우메이커·아나 30, 애쉬 60으로 알려져 있어 1:1과 다릅니다. 시야각 103, 16:9 화면이 기준이라 시야각을 줄여 쓰면 맞지 않습니다. 1:1은 <b>화면 가운데 근처에서 조금씩 움직일 때</b>의 느낌을 맞춘 값입니다. 크게 휘두를 때까지 한 숫자로 똑같이 만들 수는 없어서 두 칸으로 나눴습니다. 처음에는 1:1 칸에서 시작하고, 패치로 영웅의 줌 배율이 바뀌면 다시 확인하세요.</p>
<p>우리 기록에 조준경 값이 남은 오버워치 선수는 {len(Z)}명입니다. <b>38 안팎이 {z38}명으로 가장 많고</b>, 30이 {z30}명, 40이 {z40}명입니다. 어느 영웅의 값인지까지는 적혀 있지 않습니다.</p>
<h3>영웅마다 감도를 다르게 써도 될까</h3>
<p>됩니다. 다만 프로 기록에는 선수마다 값이 하나씩만 있어서, 돌격·공격·지원 역할별 평균은 <b>저희도 낼 수 없습니다.</b> 다른 곳에서 '돌격 추천 감도'를 숫자로 본다면 근거를 확인해 보세요. 블리자드 포럼에서도 루시우처럼 시점을 크게 돌리는 영웅만 올려 쓴다는 사람과, 하나로 통일했다는 사람이 갈립니다. 처음에는 전부 하나로 맞추고, 한 영웅에서만 계속 불편할 때 그 영웅만 바꾸는 순서를 권합니다.</p>
<h3>감도를 정하는 순서</h3>
<ol><li><b>마우스 가속을 끕니다.</b> 윈도우의 '포인터 정확도 향상'을 끄세요. <a href="{root}guide/windows-mouse-settings/">설정 방법</a></li><li><b>DPI를 800으로 고정합니다.</b> 최근 선수의 {rc['dpi_pct']}%가 {rc['dpi']}을 씁니다.</li><li><b>감도를 {f(rc['med'] / 800)}에 두고 훈련장에서 15분.</b> 걸어 다니는 로봇의 머리를 따라가 봅니다.</li><li><b>지나치면 10% 내리고, 뒤처지면 10% 올립니다.</b> 한두 번 빗나간 것 말고 <b>같은 실수가 계속될 때만</b>, 한 번에 하나만 바꿉니다. 원인이 감도가 아니라 자세나 긴장일 때도 있습니다.</li><li><b>사흘 뒤에 결정합니다.</b> 한 판 졌다고 바꾸면 기준이 사라집니다.</li></ol>
<p>마우스패드 걱정은 덜어도 됩니다. DPI 800에 감도 {f(rc['med'] / 800)} 기준으로 뒤를 돌아보는 데 약 {cm(rc['med']) / 2:.0f}cm면 되니 가로 32cm 패드로도 한 번에 됩니다. 발로란트를 같이 한다면 <a href="{root}sens/">감도 변환기</a>로 값을 옮기세요. 한국 선수의 최신 값은 <a href="{root}report/overwatch-korean-pro-sensitivity/">한국 오버워치 프로 감도 모음</a>에 있습니다.</p>
<p class="note">조준경 값 출처: 블리자드 포럼 이용자 계산 <a href="https://us.forums.blizzard.com/en/overwatch/t/best-scope-sensitivity-for-ashe/247136" rel="noopener nofollow" target="_blank">2018-11</a> · <a href="https://us.forums.blizzard.com/en/overwatch/t/sensitivity-for-support-vs-dps/586811" rel="noopener nofollow" target="_blank">2021-02</a>, 캐서디·엠레·프레야는 <a href="https://gall.dcinside.com/mgallery/board/view/?id=overwatch2&no=1117272" rel="noopener nofollow" target="_blank">오버워치2 갤러리 계산 글(2026-02-17)</a>, 기본값과 설정 위치는 <a href="https://www.exitlag.com/blog/how-to-change-scoped-sens-overwatch-2/" rel="noopener nofollow" target="_blank">엑시트랙 블로그(2026-12-12)</a>. 2026년 12월 17일 확인. 1:1 값 네 개는 세로 시야각(30·40·42.5·47.5도)의 절반에 탄젠트를 씌워 평소 시야각과 나누는 식으로 저희가 다시 계산해 같은 숫자가 나오는 것을 확인했습니다. 시야각 숫자 자체는 이용자 자료입니다.</p></section>
"""
