/* 프로장비노트 방문자 집계 + 운영자 전용 패널 (대장간노트 서버와 분리, 2026-12-16).
   숫자만 센다(이름·IP 저장 없음). 운영자는 ?k=코드 를 한 번 열면 이 브라우저에서만 패널이 보이고, 본인 방문은 세지 않는다. */
(function(){
  if(!/(^|\.)progearnote\.com$/.test(location.hostname))return;
  var H='f4c7e457288081b49b546c3494dd03f9d876743bb83ac57dd3ad7e9b90a143c0',LS='pg_owner',API='https://hitscounter.dev/api/hit?url=',BASE='https://progearnote.com/__stat/';
  var GA='https://analytics.google.com/analytics/web/#/a417108860p570055800/reports/intelligenthome';
  function kst(o){return new Date(Date.now()+9*3600e3-(o||0)*864e5).toISOString().slice(0,10)}
  function g(k){try{return localStorage.getItem(k)}catch(e){return null}}function s(k,v){try{localStorage.setItem(k,v)}catch(e){}}
  async function sha(x){var b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(x));return Array.from(new Uint8Array(b)).map(function(v){return v.toString(16).padStart(2,'0')}).join('')}
  function hit(key){return fetch(API+encodeURIComponent(BASE+key),{cache:'no-store',keepalive:true}).then(function(r){return r.text()}).then(function(x){var m=Array.from(x.matchAll(/(\d[\d,]*)\s*\/\s*(\d[\d,]*)/g));if(!m.length)throw 0;return +m[0][2].replace(/,/g,'')})}
  async function unlock(){var u=new URL(location.href),k=u.searchParams.get('k');if(!k)return;u.searchParams.delete('k');history.replaceState(null,'',u.pathname+(u.search||'')+u.hash);
    if(k==='off'){try{localStorage.removeItem(LS)}catch(e){}return}try{if(await sha('tn:'+k)===H)s(LS,'1')}catch(e){}}
  function owner(){return g(LS)==='1'}
  function refKey(){var r='';try{r=new URL(document.referrer).hostname}catch(e){}if(r&&r===location.hostname)return '';
    return !r?'direct':/(^|\.)google\./.test(r)?'google':/naver\.com$/.test(r)?'naver':/(daum\.net|kakao\.com)$/.test(r)?'daum':/bing\.com$/.test(r)?'bing':/(youtube\.com|youtu\.be)$/.test(r)?'youtube':'other'}
  function count(){var d=kst(),pd=g('pg_vd');if(pd===d)return;s('pg_vd',d);
    hit('day-'+d).catch(function(){});hit('total').catch(function(){});hit((pd?'ret-':'new-')+d).catch(function(){});
    var rk=refKey();if(rk)hit('r'+rk+'-'+d).catch(function(){})}
  /* 예전 패널(pg_or)이 읽은 횟수도 함께 뺀다. 운영자가 읽을 때마다 숫자가 1씩 오르므로, 이 브라우저가 읽은 횟수를 따로 세어 빼 준다 */
  async function read(key){var rd=JSON.parse(g('pg_or2')||'{}');var v=await hit(key).catch(function(){return null});if(v==null)return null;rd[key]=(rd[key]||0)+1;s('pg_or2',JSON.stringify(rd));var od={};try{od=JSON.parse(g('pg_or')||'{}')}catch(e){}var ex=key==='total'?(od.all||0):key.indexOf('day-')===0?(od[key.slice(4)]||0):0;return Math.max(0,v-rd[key]-ex)}
  var RN=[['google','구글'],['naver','네이버'],['daum','다음'],['bing','빙'],['youtube','유튜브'],['direct','직접'],['other','기타']];
  async function draw(){
    var el=document.getElementById('ownerStat');
    if(!el){el=document.createElement('div');el.id='ownerStat';el.style.cssText='position:fixed;left:12px;bottom:12px;z-index:9999;background:rgba(14,16,21,.96);border:1px solid #ff4d5a;border-radius:12px;padding:10px 14px;font:600 13px/1.55 system-ui,sans-serif;color:#eceef2;box-shadow:0 6px 20px rgba(0,0,0,.5);max-width:280px';document.body.appendChild(el)}
    el.innerHTML='<div style="font-size:11px;color:#ff7a84">운영자만 보임 · 불러오는 중…</div>';
    var d=kst(),y=kst(1);
    try{
      var t=await read('day-'+d),yd=await read('day-'+y),a=await read('total'),nw=await read('new-'+d),rt=await read('ret-'+d),bu=await read('buy-'+d);
      var rs=[];for(var i=0;i<RN.length;i++){var v=await read('r'+RN[i][0]+'-'+d);if(v)rs.push(RN[i][1]+' <b>'+v+'</b>')}
      el.innerHTML='<div style="font-size:11px;color:#ff7a84;letter-spacing:.06em">운영자만 보임 · '+d.slice(5).replace('-','/')+' · 누르면 새로고침</div>'
        +'오늘 방문 <b style="font-size:20px">'+(t==null?'?':t)+'</b>명'+(yd!=null?' <span style="color:#8d93a0">(어제 '+yd+')</span>':'')
        +(a!=null?'<br>누적 <b style="font-size:16px">'+a.toLocaleString()+'</b>명':'')
        +((nw||rt)?'<br><span style="font-size:12px">다시 온 사람 <b style="color:#7de0a8">'+(rt||0)+'</b> · 처음 '+(nw||0)+'</span>':'')
        +'<div style="margin-top:6px;font-size:12px;color:#c9ccd3">오늘 유입 '+(rs.length?rs.join(' · '):'집계 시작')+'</div>'
        +'<div style="margin-top:4px;font-size:12px;color:#c9ccd3">쿠팡 버튼 클릭 <b style="color:#ff7a84">'+(bu||0)+'</b></div>'
        +'<a href="'+GA+'" target="_blank" rel="noopener" style="display:block;margin-top:6px;font-size:12px;color:#7db4ff">자세히: 구글 애널리틱스 ↗</a>';
    }catch(e){el.innerHTML='<div style="font-size:11px;color:#ff7a84">운영자만 보임</div>집계 서버 응답 없음 · 눌러서 다시'}
    el.onclick=function(ev){if(ev.target.tagName!=='A')draw()};
  }
  unlock().then(function(){if(owner()){draw();setInterval(draw,300000);return}
    count();
    document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[rel~=sponsored]');if(a){hit('buy-'+kst()).catch(function(){});try{if(window.gtag){var cd=a.closest('[class*=cp],.buy,.card,section'),pos=a.closest('.cpc,.cpp')?'card':(a.closest('table')?'table':'inline');gtag('event','coupang_click',{link_text:(a.innerText||'').trim().slice(0,80),page_path:location.pathname,link_pos:pos,transport_type:'beacon'})}}catch(_){}}},true)});
})();
