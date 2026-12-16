"""선수 페이지 '장비 전체 견적'. 가격은 data/price_ref.json 에 있는 확인된 값만 쓰고(쿠팡 가격은 넣지 않음),
확인한 지 90일이 지난 값은 합계에서 저절로 빠진다. 합계에 없는 장비는 방문자가 직접 적어 넣는다."""
import json, os, re, html, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
REF = json.load(open(os.path.join(HERE, 'data', 'price_ref.json'), encoding='utf-8'))
MAXAGE = 90
try:
    PLINKS = json.load(open(os.path.join(HERE, 'data', 'pros_links.json'), encoding='utf-8'))
except Exception:
    PLINKS = {}
KO = {'mouse': '마우스', 'keyboard': '키보드', 'pad': '마우스패드', 'headset': '헤드셋', 'monitor': '모니터'}
esc = lambda s: html.escape(str(s or ''), quote=True)
won = lambda n: f'{n:,}원'
eun = lambda w: w + ('은' if (ord(w[-1]) - 0xAC00) % 28 else '는')

CSS = r'''
.cst{border:1px solid var(--ln);border-radius:12px;overflow:hidden}.cst .cr{display:grid;grid-template-columns:minmax(0,1fr) 270px;gap:6px 16px;padding:14px 16px;border-bottom:1px solid var(--ln);align-items:center}
.cst .cr small{display:block;color:var(--mut);font-size:13px;line-height:1.5}.cst .cr b{font-size:15px}.cst .cr select,.cst .cr input{width:100%;padding:10px;border:1px solid var(--ln2);border-radius:8px;background:var(--s1);color:var(--tx);font-size:15px}
.cst .ct{padding:14px 16px;background:var(--bg2);font-size:15px;line-height:1.7}.cst .ct b{font-size:20px}
@media(max-width:600px){.cst .cr{grid-template-columns:1fr}}
'''
JS = r'''(function(){var r=document.getElementById('cst');if(!r)return;var o=document.getElementById('cstSum');
function f(n){return n.toLocaleString('ko-KR')+'원'}
function u(){var s=0,m=[];r.querySelectorAll('.cr').forEach(function(d){var e=d.querySelector('select'),i=d.querySelector('input'),v=e?e.value:'';
if(v==='x'){if(i)i.hidden=false;var n=i?parseInt(i.value,10):0;if(n>0)s+=n;else m.push(d.getAttribute('data-k'))}else{if(i)i.hidden=true;s+=parseInt(v,10)||0}});
o.innerHTML='지금 고른 조합 <b>'+f(s)+'</b>'+(m.length?'<br>아직 빠진 것: '+m.join(', ')+' (값을 적으면 더해집니다)':'')}
r.addEventListener('input',u);r.addEventListener('change',u);u()})();'''

def fresh(d, today):
    return (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(d)).days <= MAXAGE

def find(slot, key, today):
    for x in REF['items']:
        if x['slot'] == slot and re.fullmatch(x['match'], key) and fresh(x['d'], today):
            return x
    return None

def block(p, norm, today, linked=True):
    """(HTML, 자주 묻는 질문 답) — 확인된 가격이 3개(한국 선수는 2개) 미만이면 빈 값"""
    rows = [(k, p['gear'][k]['full'], find(k, norm(p['gear'][k]['full']), today)) for k in KO if p['gear'].get(k, {}).get('full')]
    ok = [r for r in rows if r[2]]
    if len(ok) < (2 if p['kr'] else 3):
        return '', ''
    tot = sum(r[2]['krw'] for r in ok)
    name = esc(p['id']); out = []; cuts = []
    for k, full, x in rows:
        sv = REF['save'][k] if fresh(REF['save'][k]['d'], today) else None
        if sv and x and (sv['krw'] >= x['krw'] or sv['name'] == x['name']): sv = None
        so = f"<option value='{sv['krw']}'>{sv['krw']:,} · {esc(sv['name'])}</option>" if sv else ''
        if x:
            if sv: cuts.append((x['krw'] - sv['krw'], k, sv))
            nx = x['rel'] == 'next'
            sub = (f"선수 기록: {esc(full)}. " if nx else '') + (esc(x['why']) + '. ' if x.get('why') else '')
            buy = PLINKS.get(x['name'])
            bl = f" · <a href='{esc(buy)}' target='_blank' rel='sponsored nofollow noopener'>쿠팡에서 가격 확인 ↗</a>" if isinstance(buy, str) and buy else ''
            out.append(f"<div class='cr' data-k='{KO[k]}'><div><small>{KO[k]}{' · 지금 파는 제품 기준' if nx else ''}</small><b>{esc(x['name'])}</b> {won(x['krw'])}<small>{sub}<a href='{esc(x['url'])}' target='_blank' rel='nofollow noopener'>{esc(x['shop'])}</a> {x['d']} 확인{bl}</small></div>"
                       f"<select aria-label='{KO[k]} 고르기'><option value='{x['krw']}'>{x['krw']:,} · {'후속·같은 계열' if nx else '선수와 같은 제품'}</option>{so}<option value='0'>이미 있음 · 안 삼</option></select></div>")
        else:
            m = next((m for m in REF.get('memo', []) if m['slot'] == k and re.fullmatch(m['match'], norm(full))), None)
            t = f"{esc(m['text'])} <a href='{m['a']}'>{esc(m['at'])} →</a>" if m else '지금 국내 판매가를 확인하지 못해 합계에서 뺐습니다. 파는 곳의 값을 적어 보세요.'
            out.append(f"<div class='cr' data-k='{KO[k]}'><div><small>{KO[k]}</small><b>{esc(full)}</b><small>{t}</small></div>"
                       f"<div><select aria-label='{KO[k]} 고르기'><option value='x'>가격 직접 넣기</option>{so}<option value='0'>이미 있음 · 안 삼</option></select><input type='number' min='0' step='1000' inputmode='numeric' placeholder='가격(원)' aria-label='{KO[k]} 가격' style='margin-top:6px'></div></div>")
    cuts.sort(key=lambda c: -c[0])
    top = max(ok, key=lambda r: r[2]['krw'])
    tip = f"가장 큰 몫은 {KO[top[0]]}로 {round(top[2]['krw'] / tot * 100)}%입니다. "
    if cuts:
        d_, k_, s_ = cuts[0]
        tip += f"돈을 아끼려면 {KO[k_]}부터 보세요. {esc(s_['name'])}({won(s_['krw'])}, <a href='{esc(s_['url'])}' target='_blank' rel='nofollow noopener'>{esc(s_['shop'])}</a>)로 바꾸면 <b style='font-size:inherit'>{won(d_)}</b> 줄고, 합계는 {won(tot - d_)}이 됩니다. 대신 {esc(s_['con'])}."
    miss = [KO[k] for k, _, x in rows if not x]
    nn = sum(1 for r in ok if r[2]['rel'] == 'next')
    all_next = nn == len(ok)
    ns = sum(r[2]['krw'] for r in ok if r[2]['rel'] == 'same')
    lead = f"값을 확인한 {len(ok)}개를 더하면 <b>{won(tot)}</b>입니다." + (' 모두 선수가 쓰던 모델 대신 지금 파는 후속·같은 계열 제품 값입니다.' if all_next else (f" 선수와 같은 제품 {len(ok) - nn}개가 {won(ns)}, 지금 파는 후속·같은 계열 제품 {nn}개가 {won(tot - ns)}입니다." if nn else ' 모두 선수가 쓰는 것과 같은 제품 값입니다.')) + (f" {'·'.join(miss)} 값은 들어 있지 않습니다." if miss else '')
    rest = tot - sum(r[2]['krw'] for r in ok if r[0] == 'monitor')
    if rest != tot: tip = f"모니터를 빼면 {won(rest)}입니다. " + tip
    head = f"{name} 장비, 다 사면 얼마?" if not miss else f"{name} 장비 값 계산하기"
    h = (f"<section class='sec' id='cost'><div class='sec-h'><div><h2>{head}</h2><p>이미 있는 것은 빼고 내 합계를 내 보세요</p></div></div><p style='margin:0 0 12px'>{lead} {tip}</p>"
         f"<div class='cst' id='cst'>{''.join(out)}<div class='ct' id='cstSum' aria-live='polite'>확인한 값 합계 <b>{won(tot)}</b></div></div>"
         f"<p class='note' style='margin-top:10px'>적힌 날짜의 판매점 표시가이고 카드·현금 할인과 배송비는 뺐습니다. 값은 자주 바뀌니 사기 전에 다시 확인하세요. 쿠팡 값은 여기 적힌 판매점과 다를 수 있습니다. 쿠팡 링크로 사면 프로장비노트가 수수료를 받지만, 합계에 쓴 값과 대안은 수수료와 관계없이 골랐습니다.</p></section><script src='/cost.js' defer></script>")
    src = '모두 후속·같은 계열 제품 값입니다.' if all_next else (f"이 가운데 {nn}개는 후속·같은 계열 제품 값입니다." if nn else '')
    faq = ((f"전부 더한 값은 아직 없습니다. 국내 판매가를 확인한 {len(ok)}개만 더하면 {won(tot)}이고, {'·'.join(miss[:-1] + [eun(miss[-1])])} 빠져 있습니다." if miss else f"국내 판매가를 확인해 더하면 {won(tot)}입니다.")
           + (' ' + src if src else '') + " <a href='#cost'>이미 있는 물건을 빼고 계산하기</a>")
    return h, faq
