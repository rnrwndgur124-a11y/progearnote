"""내 감도에 맞는 마우스패드 찾기(/pad-finder/, 2026-12-23): 12월 주문 절반이 마우스패드라 만든 계산기.
크기는 제품 분석(product_facts)·리포트에서 원문으로 확인한 값만. 느낌(feel)은 1 멈추기 쉬움 / 2 중간 / 3 빠름 / 0 확인 안 됨 — 아티산 공식 설명·ProSettings 분류를 옮긴 것."""
import json, re, html
E = html.escape
# 이름, 가로cm, 세로cm, 두께mm, 느낌, 제품 페이지 slug(없으면 ''), 우리 기록에서 찾을 말(모두 포함), 쿠팡 키('' = 제품 페이지에서만)
PADS = [
 ('아티산 제로 L', 42, 33, 4, 1, 'artisan-zero-soft', ('artisan', 'zero'), '', '시작도 멈춤도 쉬운 만능형. 프로가 가장 많이 쓰는 표면입니다.'),
 ('아티산 제로 XL', 49, 42, 4, 1, 'artisan-zero-soft', ('artisan', 'zero'), '', '같은 제로에서 가로만 넓은 크기입니다. 단단함은 처음이라면 소프트가 무난합니다.'),
 ('조위 G-SR-SE', 47, 39, 3.5, 1, 'zowie-g-sr-se', ('zowie', 'gsrse'), 'ZOWIE G-SR-SE', '컨트롤 패드로 분류됩니다. 바닥이 푹 들어가지 않는 편입니다.'),
 ('조위 G-SR', 47, 39, 3.5, 1, 'zowie-g-sr', ('zowie', 'gsr'), '', '멈춤이 강한 천 패드입니다. 땀과 기름에 민감해 세탁이 필요합니다.'),
 ('로지텍 G740', 46, 40, 5, 1, 'logitech-g740', ('logitech', 'g740'), 'Logitech G740', '두꺼워서 책상 굴곡을 덮어 줍니다. 컨트롤 쪽으로 분류됩니다.'),
 ('스틸시리즈 QcK Heavy L', 45, 40, 6, 2, 'steelseries-qck-heavy', ('steelseries', 'qckheavy'), 'SteelSeries QcK Heavy', '6mm로 두껍습니다. 세게 누르면 가라앉는 느낌이 날 수 있습니다.'),
 ('스틸시리즈 QcK Heavy XXL', 90, 40, 4, 2, 'steelseries-qck-heavy', ('steelseries', 'qckheavy'), '', '키보드까지 올리는 장패드입니다. L과 두께가 다릅니다.'),
 ('로지텍 G640', 46, 40, 3, 2, 'logitech-g640', ('logitech', 'g640'), '', '미끄러짐과 두께가 모두 중간입니다. 리뷰에서는 생각보다 빠르다고 했습니다.'),
 ('아티산 히엔 L', 42, 33, 4, 2, 'artisan-hien', ('artisan', 'hien'), 'ARTISAN HIEN', '표면이 아주 거칩니다. 맨팔로 쓰면 쓸릴 수 있습니다.'),
 ('아티산 하야테 오츠 XL', 49, 42, 4, 2, 'artisan-hayate-otsu-soft', ('artisan', 'otsu'), '', '빠르게 출발하면서 멈춤도 남긴 균형형입니다.'),
 ('아티산 라이덴 XXL', 50, 49, 3, 3, 'artisan-raiden-mid', ('artisan', 'raiden'), 'ARTISAN RAIDEN', '아티산 천 패드 중 가장 빠릅니다. 감도가 높은 분에게 맞습니다.'),
 ('레이저 아틀라스 (유리)', 45, 40, 5, 3, '', ('razer', 'atlas'), 'Razer Atlas', '잘 닳지 않지만 소리가 나고 마우스 피트가 빨리 닳을 수 있습니다.'),
 ('펄사 슈퍼글라이드3 XL (유리)', 49, 42, 2.5, 3, '', ('pulsar', 'superglide'), '', '유리 패드 중 넓은 편입니다.'),
 ('레이저 기간투스 V2 L', 45, 40, 3, 2, 'razer-gigantus-v2', ('razer', 'gigantus'), 'Razer Gigantus V2', '미끄러짐 중간·멈춤 충분(프로세팅스). 미끄러운 책상에서는 조금 밀릴 수 있습니다.'),
 ('월핵 SP-004 (유리)', 49, 43, 3.6, 3, 'wallhack-sp-004', ('wallhack', 'sp004'), '', '리뷰어가 써 본 패드 중 두 번째로 빠르다고 했습니다. 땀이 많으면 토시가 필요하고 먼지에 약합니다.'),
 ('레이저 기간투스 V2 XXL', 94, 41, 4, 2, 'razer-gigantus-v2', ('razer', 'gigantus'), '', 'L보다 1mm 두꺼운 장패드입니다. 리뷰에서는 밀리지 않았다고 했습니다.'),
]
FEEL = {1: '멈추기 쉬움', 2: '중간', 3: '빠름', 0: '확인 안 됨'}
MW = 6.5   # 마우스 폭

def page(B, ps):
    R = B.ROOT; path = R + 'pad-finder/'; k_ = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    GS = [g for g in B.YAW if g in B.GAMES]; D = {}; since = '2024-12'
    def has(p, need):
        f = p['gear'].get('pad', {}).get('full')
        if not f: return False
        n = k_(f)
        if need == ('zowie', 'gsr') and 'gsrse' in n: return False
        return all(w in n for w in need)
    rec = {g: [p for p in ps if p['game'] == g and p['date'] >= since and p['gear'].get('pad', {}).get('full')] for g in GS}
    for g in GS:
        W = sorted(round(B.sens_cm(p), 1) for p in ps if p['game'] == g and p.get('set', {}).get('edpi') and B.sens_year(p) >= int(B.TODAY[:4]) - 1 and 8 <= B.sens_cm(p) <= 150)
        if len(W) < 15: continue
        D[g] = {'n': B.GAMES[g], 'y': B.YAW[g], 'w': W, 'r': len(rec[g]), 'u': [sum(has(p, x[6]) for p in rec[g]) for x in PADS]}
    GS = [g for g in GS if g in D]; ex = lambda s: bool(s) and s in {v['slug'] for v in B.PRODUCTS.values()}
    P = [dict(b=x[6][-1], n=x[0], w=x[1], d=x[2], t=x[3], f=x[4], s=(f"{R}gear/{x[5]}/" if ex(x[5]) else ''), m=x[8]) for x in PADS]
    med = lambda L: L[len(L) // 2]; need = lambda cm: cm / 2 + MW
    dsens = {'valorant': .28, 'counterstrike': 1, 'overwatch': 5, 'apexlegends': 1.2, 'rainbowsix': 8}
    opts = ''.join(f"<option value='{g}'>{E(D[g]['n'])}</option>" for g in GS)
    rows = ''.join(f"<tr><td>{E(D[g]['n'])}</td><td class='c'>{len(D[g]['w'])}명</td><td class='c'>{med(D[g]['w']):.0f}cm</td><td class='c'><b>{need(med(D[g]['w'])):.0f}cm</b></td><td class='c'>{sum(need(c) <= 45 for c in D[g]['w']) / len(D[g]['w']) * 100:.0f}%</td><td class='c'>{sum(need(c) <= 49 for c in D[g]['w']) / len(D[g]['w']) * 100:.0f}%</td></tr>" for g in GS)
    prow = ''
    for i, x in enumerate(PADS):
        nm = f"<a href='{P[i]['s']}' style='text-decoration:underline'>{E(x[0])}</a>" if P[i]['s'] else E(x[0])
        tot = sum(D[g]['u'][i] for g in GS)
        prow += f"<tr><td>{nm}</td><td class='c'>{x[1]}×{x[2]}cm</td><td class='c'>{x[3]:g}mm</td><td class='c'>{FEEL[x[4]]}</td><td class='c'>{tot}명</td><td>{B.buy(x[7], True) if x[7] else ''}</td></tr>"
    allr = sum(D[g]['r'] for g in GS); st = 'font-size:17px;padding:9px;border-radius:10px;border:1px solid var(--ln2);background:var(--s2);color:inherit'
    slow = max(GS, key=lambda g: med(D[g]['w'])); fast = min(GS, key=lambda g: med(D[g]['w']))
    body = f"""<section class="hero"><div class="wrap"><div class="crumb"><a href="{R}">홈</a> / 마우스패드 찾기</div><h1>내 감도에 맞는 마우스패드 찾기</h1>
<p class="lead on">게임과 DPI, 감도를 넣으면 뒤를 한 번에 돌아보는 데 필요한 <b>가로 폭</b>을 계산하고, 그 폭에 맞는 패드를 골라 드립니다. 패드는 좁으면 아무리 비싸도 불편하니 크기를 먼저, 느낌을 나중에 고르세요.</p></div></section>
<main class="wrap"><section class="sec"><div class="panel"><div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end">
<label>게임<br><select id="pg" style="{st}">{opts}</select></label>
<label>DPI<br><input id="pd" type="number" inputmode="numeric" value="800" style="width:100px;{st}"></label>
<label>게임 감도<br><input id="ps" type="number" inputmode="decimal" step="0.01" value="{dsens.get(GS[0], 1)}" style="width:100px;{st}"></label>
<label>책상 가로(cm)<br><input id="pw" type="number" inputmode="numeric" value="120" style="width:110px;{st}"></label>
<label>느낌<br><select id="pf" style="{st}"><option value="">상관없음</option><option value="1">멈추기 쉬움</option><option value="2">중간</option><option value="3">빠름</option></select></label></div>
<div id="po" style="margin-top:18px" aria-live="polite"></div></div></section>
<section class="sec"><div class="sec-h"><div><h2>프로에게는 얼마나 넓은 패드가 필요할까</h2><p>{int(B.TODAY[:4]) - 1}년 이후 감도가 확인된 프로를 직접 계산했습니다</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>게임</th><th>프로</th><th>한 바퀴(중앙값)</th><th>필요한 폭</th><th>45cm로 충분</th><th>49cm로 충분</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>가장 넓은 패드가 필요한 게임은 {E(D[slow]['n'])}입니다. 중앙값 감도로도 뒤를 돌아보려면 {need(med(D[slow]['w'])):.0f}cm가 필요합니다. 반대로 {E(D[fast]['n'])}는 {need(med(D[fast]['w'])):.0f}cm면 됩니다. 여러 게임을 한다면 더 넓은 쪽에 맞추는 편이 편합니다.</p></section>
<section class="sec"><div class="sec-h"><div><h2>계산에 쓴 패드 {len(PADS)}종의 크기</h2><p>제조사와 리뷰 원문에서 크기를 확인한 제품만 넣었습니다</p></div></div><div class="tw"><table class="tbl"><thead><tr><th>제품</th><th>크기</th><th>두께</th><th>느낌</th><th>최근 프로</th><th></th></tr></thead><tbody>{prow}</tbody></table></div>
<p class="note">최근 프로는 {since[:4]}년 {int(since[5:])}월 이후 패드가 확인된 다섯 게임 프로 {allr:,}명 가운데 그 제품을 쓰는 사람입니다. 크기까지 적힌 기록은 드물어, 크기만 다른 같은 제품은 인원을 합쳐 셌습니다. 팀 후원으로 쓰는 경우도 섞여 있습니다.</p></section>
<section class="sec prose"><h2>어떻게 계산하나요</h2><p>먼저 화면이 한 바퀴(360도) 도는 데 마우스를 몇 cm 밀어야 하는지 구합니다. 뒤를 보려면 그 절반이 필요하고, 마우스 자체의 폭 {MW:g}cm를 더합니다. 예를 들어 한 바퀴가 70cm면 35cm + {MW:g}cm로 <b>{35 + MW:g}cm</b>가 최소입니다.</p>
<p>이 값은 <b>패드 끝에서 끝까지 다 쓸 때의 최소 폭</b>입니다. 보통은 가운데에 마우스를 두고 쓰므로 한쪽으로 반 바퀴를 다 돌리려면 더 필요합니다. 대신 마우스를 한 번 들었다 놓으면 되니, 계산보다 조금 좁다고 못 쓰는 것은 아닙니다.</p>
<h2>이런 분은 새로 안 사도 됩니다</h2><ul><li>지금 패드가 계산한 폭보다 넓고, 미끄러짐이 고르다면 바꿀 이유가 크지 않습니다.</li><li>패드가 뻑뻑해졌다면 먼저 미지근한 물로 닦아 말려 보세요. 땀과 기름 때문일 때가 많습니다.</li><li>폭이 조금 모자라면 감도를 살짝 올리는 것이 가장 쌉니다. 감도가 낮을수록 조금만 더 낮춰도 필요한 폭이 크게 늘어납니다.</li></ul>
<h2>사기 전에 확인할 것</h2><ul><li>쿠팡 상품명에는 크기가 빠진 경우가 많습니다. 옵션에서 <b>L·XL과 cm</b>를 꼭 확인하세요.</li><li>아티산은 같은 모델도 단단함(엑스소프트·소프트·미드)이 따로 있습니다. 처음이라면 소프트가 무난합니다.</li><li>유리 패드는 빠르고 오래가지만 소리가 나고, 마우스 피트가 더 빨리 닳을 수 있습니다.</li></ul></section>
<section class="sec"><div class="chips"><a href="{R}report/pro-gamer-mousepad-guide/">프로 마우스패드 TOP 10</a><a href="{R}report/valorant-mousepad-by-sensitivity/">발로란트 감도별 패드</a><a href="{R}report/mousepad-by-budget/">3만·5만·10만 원대 비교</a><a href="{R}report/artisan-mousepad-guide/">아티산 종류 비교</a><a href="{R}edpi/">내 감도는 프로 중 몇 %?</a><a href="{R}sens/">감도 변환기</a><a href="{R}best/pad/">마우스패드 순위</a></div></section></main>
<script>(function(){{var D={json.dumps(D, ensure_ascii=False, separators=(',', ':'))},P={json.dumps(P, ensure_ascii=False, separators=(',', ':'))},S={json.dumps({g: dsens.get(g, 1) for g in GS})},F={json.dumps(FEEL, ensure_ascii=False)};
var $=function(i){{return document.getElementById(i)}},touched=false;
function run(){{var g=$('pg').value,q=D[g],d=parseFloat($('pd').value),s=parseFloat($('ps').value),w=parseFloat($('pw').value)||999,f=$('pf').value;
if(!(d>0&&s>0)){{$('po').textContent='DPI와 감도를 넣어 주세요.';return}}
var cm=360*2.54/(d*s*q.y),need=cm/2+{MW};var more=q.w.filter(function(c){{return c>cm}}).length;
var L=P.map(function(p,i){{return {{p:p,u:q.u[i]}}}}).filter(function(x){{return x.p.w>=need&&(x.p.w>=80?x.p.w<=w:x.p.w+38<=w)&&(!f||String(x.p.f)===f)}});
L.sort(function(a,b){{return b.u-a.u||a.p.w-b.p.w}});var M={{}},K=[];L.forEach(function(x){{if(M[x.p.b])M[x.p.b].o.push(x.p.n.split(' ').pop()+' '+x.p.w+'×'+x.p.d+'cm');else{{x.o=[];M[x.p.b]=x;K.push(x)}}}});L=K;
var h='<p style="margin:0">뒤를 한 번에 돌아보는 데 필요한 최소 폭</p><p style="font-size:34px;font-weight:800;margin:2px 0">'+need.toFixed(0)+'cm</p><p>한 바퀴 '+cm.toFixed(0)+'cm · 최근 '+q.n+' 프로 '+q.w.length+'명 중 '+Math.round(more/q.w.length*100)+'%는 나보다 느린 감도라 더 넓은 폭이 필요합니다.</p>';
if(cm<8||cm>200)h+='<p><b>감도 값을 다시 확인해 주세요.</b> 보통 쓰는 범위를 벗어난 값입니다.</p>';
if(!L.length)h+='<p><b>조건에 맞는 패드가 목록에 없습니다.</b> '+(need>50?'이 감도라면 가로 90cm 장패드를 쓰거나 감도를 조금 올려 보세요.':'느낌을 상관없음으로 바꾸거나 책상 가로를 확인해 보세요.')+'</p>';
else h+='<p style="font-weight:700;margin-bottom:6px">맞는 패드 '+L.length+'종 중 이 게임 프로가 많이 쓰는 순서</p><ul style="padding-left:18px;line-height:1.7">'+L.slice(0,4).map(function(x){{var p=x.p;return '<li>'+(p.s?'<a href="'+p.s+'" style="text-decoration:underline"><b>'+p.n+'</b></a>':'<b>'+p.n+'</b>')+' '+p.w+'×'+p.d+'cm · '+F[p.f]+' · 최근 프로 '+x.u+'명'+(x.o.length?'<br>넓은 크기: '+x.o.join(', '):'')+'<br><span class="mut">'+p.m+'</span></li>'}}).join('')+'</ul>';
$('po').innerHTML=h}}
$('pg').addEventListener('change',function(){{if(!touched)$('ps').value=S[$('pg').value];run()}});$('ps').addEventListener('input',function(){{touched=true}});
['pd','ps','pw','pf'].forEach(function(i){{$(i).addEventListener('input',run)}});run()}})()</script>"""
    B.write(path, B.shell(f"마우스패드 추천 계산기 — 내 감도에 맞는 크기 찾기 ({B.SITE})", "게임·DPI·감도를 넣으면 필요한 마우스패드 가로 폭을 계산하고, 크기가 확인된 패드 14종 가운데 맞는 것을 프로 사용 순서로 보여 줍니다. 발로란트·CS2·오버워치·에이펙스·레인보우 식스 지원.", path, body,
        ld=[B.crumbs_ld([(B.SITE, R), ('마우스패드 찾기', path)])], keywords="마우스패드 추천, 마우스패드 크기, 감도 마우스패드, 발로란트 마우스패드, 게이밍 마우스패드 추천, 장패드 크기, 저감도 마우스패드"))
    return path

ARTS = ('pro-gamer-mousepad-guide', 'valorant-mousepad-by-sensitivity', 'mousepad-by-budget', 'qck-heavy-vs-gigantus-v2-vs-g640', 'artisan-mousepad-guide', 'artisan-zero-vs-zowie-g-sr-se-vs-qck-heavy', 'lgg-saturn-pro-vs-artisan-zero', 'mousepad-guide')
def link_in(B, path, html):
    """패드 순위·패드 제품·패드 글 아래에 계산기로 가는 한 칸을 넣는다."""
    seg = path.strip('/').split('/')
    hit = path.endswith('best/pad/') or seg[-1] in ARTS or (len(seg) > 1 and seg[-2] == 'gear' and any(v['slug'] == seg[-1] and v['slot'] == 'pad' for v in B.PRODUCTS.values()))
    i = html.find('</main>') if hit else -1
    if i < 0 or 'pad-finder/' in html[:i].split('<main', 1)[-1]: return html
    return html[:i] + f'<section class="sec"><div class="panel"><b>크기가 고민이라면</b><p style="margin:6px 0">게임과 감도를 넣으면 필요한 가로 폭을 계산해 줍니다. <a href="{B.ROOT}pad-finder/" style="text-decoration:underline"><b>내 감도에 맞는 마우스패드 찾기</b></a></p></div></section>' + html[i:]
