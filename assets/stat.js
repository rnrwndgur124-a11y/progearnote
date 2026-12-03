/* 프로장비노트 방문자 집계 + 운영자 전용 패널. 개인 정보 없이 숫자만 센다.
   운영자는 대장간노트와 같은 코드로 ?k=코드 를 한 번 열면 이 브라우저에서만 패널이 보이고, 본인 방문은 세지 않는다. */
(function(){
  if(!/(^|\.)progearnote\.com$/.test(location.hostname))return;
  var H='f4c7e457288081b49b546c3494dd03f9d876743bb83ac57dd3ad7e9b90a143c0',LS='pg_owner',API='https://hitscounter.dev/api/hit?url=',BASE='https://progearnote.com/__stat/';
  var FS='https://firestore.googleapis.com/v1/projects/tempalnote/databases/(default)/documents',DOC='projects/tempalnote/databases/(default)/documents',KEY='AIzaSyCDIjNyGscJBDEGk2r6dCKgC8d2xFibeiA';
  function kst(){return new Date(Date.now()+9*3600e3).toISOString().slice(0,10)}
  function kday(o){return Math.floor((Date.now()+9*3600e3)/864e5)-(o||0)}
  function g(k){try{return localStorage.getItem(k)}catch(e){return null}}function s(k,v){try{localStorage.setItem(k,v)}catch(e){}}
  async function sha(x){var b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(x));return Array.from(new Uint8Array(b)).map(function(v){return v.toString(16).padStart(2,'0')}).join('')}
  async function hit(key){var r=await fetch(API+encodeURIComponent(BASE+key),{cache:'no-store'});var x=await r.text();var m=Array.from(x.matchAll(/(\d[\d,]*)\s*\/\s*(\d[\d,]*)/g));if(!m.length)throw 0;return +m[0][2].replace(/,/g,'')}
  async function unlock(){var u=new URL(location.href),k=u.searchParams.get('k');if(!k)return;u.searchParams.delete('k');history.replaceState(null,'',u.pathname+(u.search||'')+u.hash);
    if(k==='off'){try{localStorage.removeItem(LS)}catch(e){}return}try{if(await sha('tn:'+k)===H)s(LS,'1')}catch(e){}}
  function owner(){return g(LS)==='1'}
  var GS={val:1,cs:1,pubg:1,ow:1,apex:1,r6:1,sc2:1,sc:1,wc3:1,aoe:1,sg:1,dota:1,rl:1,fn:1,cod:1,mr:1,dl:1,wow:1,osu:1,fgc:1,smash:1,tm:1,hs:1,halo:1,lol:1,qk:1,tf:1,nk:1,cf:1,tf2:1,pal:1,smite:1,pubgm:1,mlbb:1,ff:1,wr:1,fc:1,sim:1,spg:1,hots:1,art:1,aov:1,bs:1,cr:1,chess:1},SL={mouse:1,keyboard:1,pad:1,headset:1,monitor:1};
  function pkey(){var p=location.pathname.replace(/^\/+|\/+$/g,'').split('/');var a=p[0]||'',b=p[1]||'';
    if(!a)return 'home';if(GS[a])return !b?'g'+a:SL[b]?'s'+a:'p'+a;
    return {gear:'gear',best:'best',kr:'kr',setup:'setup',brand:'brand',sens:'sens',match:'match',vs:'vs','new':'news'}[a]||'other'}
  function commit(w){return fetch(FS+':commit?key='+KEY,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({writes:w}),keepalive:true}).catch(function(){})}
  var PQ={},pqT=0;function pqAdd(k){PQ[k]=(PQ[k]||0)+1;if(!pqT)pqT=setTimeout(pqFlush,30000)}
  function pqFlush(){if(pqT){clearTimeout(pqT);pqT=0}var ks=Object.keys(PQ);if(!ks.length)return;var FT=ks.map(function(k){return {fieldPath:k,increment:{integerValue:String(PQ[k])}}});PQ={};commit([{transform:{document:DOC+'/pg_pv/'+kday(),fieldTransforms:FT}}])}
  var SID='';try{SID=sessionStorage.getItem('pg_sid')||''}catch(e){}if(!/^[a-z0-9]{8,24}$/.test(SID)){SID=(Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2)).replace(/[^a-z0-9]/g,'').slice(0,20);try{sessionStorage.setItem('pg_sid',SID)}catch(e){}}
  var beats=0;function beat(){if(document.hidden||beats>8)return;beats++;commit([{update:{name:DOC+'/pg_on/'+SID,fields:{}},updateTransforms:[{fieldPath:'t',setToServerValue:'REQUEST_TIME'}]}])}
  function ref(){try{if(sessionStorage.getItem('pg_rf'))return;sessionStorage.setItem('pg_rf','1')}catch(e){return}var r='';try{r=new URL(document.referrer).hostname}catch(e){}if(r&&r===location.hostname)return;
    var k=!r?'rdirect':/(^|\.)google\./.test(r)?'rgoogle':/naver\.com$/.test(r)?'rnaver':/(daum\.net|kakao\.com)$/.test(r)?'rdaum':/bing\.com$/.test(r)?'rbing':/(youtube\.com|youtu\.be)$/.test(r)?'ryoutube':/dcinside\.com$/.test(r)?'rdc':/arca\.live$/.test(r)?'rarca':/(inven\.co\.kr|fmkorea\.com|ruliweb\.com|quasarzone\.com)$/.test(r)?'rcomm':/tempalnote\.com|elancianote\.com/.test(r)?'rours':'rother';pqAdd(k)}
  function count(){var d=kst(),pd=g('pg_vd');if(pd===d)return;s('pg_vd',d);hit('day-'+d).catch(function(){});hit('total').catch(function(){});pqAdd(pd?'xret':'xnew')}
  var vis=0,vSince=document.hidden?0:Date.now(),sent=0,dwS=false;
  function dwHour(){return ('0'+new Date(Date.now()+9*36e5).getUTCHours()).slice(-2)}
  function dwFlush(){if(vSince){vis+=Date.now()-vSince;vSince=0}var sec=Math.min(1800,Math.round((vis-sent)/1000));if(sec<3)return;sent+=sec*1000;
    var FT=[{fieldPath:'t',increment:{integerValue:String(sec)}}];if(!dwS){dwS=true;FT.push({fieldPath:'s',increment:{integerValue:'1'}})}
    commit([{transform:{document:DOC+'/pg_dw/'+kday()+'/h/'+dwHour(),fieldTransforms:FT}}])}
  function nowCount(){return fetch(FS+':runAggregationQuery?key='+KEY,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({structuredAggregationQuery:{structuredQuery:{from:[{collectionId:'pg_on'}],where:{fieldFilter:{field:{fieldPath:'t'},op:'GREATER_THAN',value:{timestampValue:new Date(Date.now()-270e3).toISOString()}}}},aggregations:[{alias:'n',count:{}}]}})}).then(function(r){return r.json()}).then(function(j){return +((j[0]&&j[0].result&&j[0].result.aggregateFields&&j[0].result.aggregateFields.n&&j[0].result.aggregateFields.n.integerValue)||0)})}
  function pvGet(o){return fetch(FS+'/pg_pv/'+kday(o)+'?key='+KEY).then(function(r){return r.ok?r.json():{}}).then(function(j){var f=j.fields||{},m={};for(var k in f)m[k]=+(f[k].integerValue||0);return m}).catch(function(){return {}})}
  function dwGet(o){return fetch(FS+'/pg_dw/'+kday(o)+'/h?pageSize=30&key='+KEY).then(function(r){return r.ok?r.json():{}}).then(function(j){var T=0,S=0;(j.documents||[]).forEach(function(d){var f=d.fields||{};T+=+((f.t||{}).integerValue||0);S+=+((f.s||{}).integerValue||0)});return S?{avg:T/S,n:S}:null}).catch(function(){return null})}
  function mmss(x){x=Math.round(x);return Math.floor(x/60)+'분 '+(x%60)+'초'}
  window.__pg={pvGet:pvGet,dwGet:dwGet,nowCount:nowCount};
  var PN={home:'첫 화면',match:'내 장비 찾기',vs:'비교',news:'장비 소식',gear:'장비',best:'장비 순위',kr:'한국 선수',setup:'해상도',brand:'브랜드',sens:'감도 변환기',other:'기타'},GN={val:'발로',cs:'CS2',pubg:'배그',ow:'옵치',apex:'에펙',r6:'레식',sc2:'스타2',sc:'스타',wc3:'워3',aoe:'AoE',sg:'스톰게이트',dota:'도타2',rl:'로켓리그',fn:'포트나이트',cod:'콜옵',mr:'마블 라이벌즈',dl:'데드락',wow:'와우',osu:'osu!',fgc:'격투 게임',smash:'대난투',tm:'트랙매니아',hs:'하스스톤',halo:'헤일로',lol:'롤',qk:'퀘이크',tf:'더 파이널스',nk:'나라카',cf:'크파',tf2:'팀포2',pal:'팔라딘스',smite:'스마이트',pubgm:'배그M',mlbb:'모바일 레전드',ff:'프리파이어',wr:'와리',fc:'EA FC',sim:'심레이싱',spg:'스플릿게이트',hots:'히오스',art:'아티팩트',aov:'펜타스톰',bs:'브롤',cr:'클로',chess:'체스'};
  function pname(k){if(PN[k])return PN[k];var t=k[0],gk=k.slice(1);if(GN[gk])return GN[gk]+(t==='p'?' 선수':t==='s'?' 순위':' 메인');return k}
  async function draw(){
    var el=document.getElementById('ownerStat');
    if(!el){el=document.createElement('div');el.id='ownerStat';el.style.cssText='position:fixed;left:12px;bottom:12px;z-index:9999;background:rgba(14,16,21,.96);border:1px solid #ff4d5a;border-radius:12px;padding:10px 14px;font:600 13px/1.55 system-ui,sans-serif;color:#eceef2;box-shadow:0 6px 20px rgba(0,0,0,.5);cursor:pointer;max-width:270px';el.title='누르면 새로고침';el.onclick=draw;document.body.appendChild(el)}
    var d=kst(),rd=JSON.parse(g('pg_or')||'{}');
    try{var t=await hit('day-'+d).catch(function(){return null}),a=await hit('total').catch(function(){return null});rd[d]=(rd[d]||0)+1;rd.all=(rd.all||0)+1;s('pg_or',JSON.stringify(rd));
      var today=t==null?null:Math.max(0,t-rd[d]),all=a==null?null:Math.max(0,a-rd.all);
      var nw=await nowCount().catch(function(){return null}),P=await pvGet(0).catch(function(){return {}}),Y=await pvGet(1).catch(function(){return {}}),A=await dwGet(0).catch(function(){return null}),B=await dwGet(1).catch(function(){return null});
      var pages=Object.keys(P).filter(function(k){return !/^(r|x|buy)/.test(k)}).sort(function(x,y){return P[y]-P[x]}),tot=0;pages.forEach(function(k){tot+=P[k]});
      var RN={rgoogle:'구글',rnaver:'네이버',rdaum:'다음',rbing:'빙',ryoutube:'유튜브',rdc:'디시',rarca:'아카',rcomm:'커뮤니티',rours:'우리 사이트',rdirect:'직접',rother:'기타'},rs=Object.keys(RN).filter(function(k){return P[k]}).sort(function(x,y){return P[y]-P[x]});
      el.innerHTML='<div style="font-size:11px;color:#ff7a84;letter-spacing:.06em">운영자만 보임 · '+d.slice(5).replace('-','/')+'</div>'
        +(nw!=null?'지금 <b style="font-size:18px;color:#7de0a8">'+nw+'</b>명 보는 중<br>':'')
        +(today!=null?'오늘 <b style="font-size:18px">'+today.toLocaleString()+'</b>명 · 누적 <b style="font-size:18px">'+(all!=null?all.toLocaleString():'-')+'</b>명':'오늘 방문 <b style="font-size:18px">'+((P.xnew||0)+(P.xret||0))+'</b>명')
        +((P.xret||P.xnew)?'<br><span style="font-size:12px">다시 온 사람 <b style="color:#7de0a8">'+(P.xret||0)+'</b> · 처음 '+(P.xnew||0)+(Y.xret||Y.xnew?' <span style="color:#8d93a0">(어제 '+(Y.xret||0)+' · '+(Y.xnew||0)+')</span>':'')+'</span>':'')
        +'<div style="margin-top:6px;font-size:12px;color:#c9ccd3">오늘 유입 '+(rs.length?rs.map(function(k){return RN[k]+' <b>'+P[k]+'</b>'}).join(' · '):'아직 없음')+'</div>'
        +'<div style="margin-top:6px;font-size:12px;color:#c9ccd3">평균 체류 '+(A?'<b style="font-size:15px;color:#7de0a8">'+mmss(A.avg)+'</b> ('+A.n+'명)':'집계 시작')+(B?' · 어제 '+mmss(B.avg):'')+'</div>'
        +'<div style="margin-top:6px;font-size:12px;color:#c9ccd3">쿠팡 버튼 클릭 <b style="color:#ff7a84">'+(P.buy||0)+'</b>'+(Y.buy?' <span style="color:#8d93a0">(어제 '+Y.buy+')</span>':'')+'</div>'
        +(tot?'<div style="margin-top:6px;font-size:12px;color:#c9ccd3">오늘 페이지뷰 '+tot+'<br>'+pages.slice(0,8).map(function(k){return pname(k)+' '+P[k]}).join(' · ')+'</div>':'');
    }catch(e){el.innerHTML='<div style="font-size:11px;color:#ff7a84">운영자만 보임</div>집계 서버 응답 없음 · 눌러서 다시'}
  }
  unlock().then(function(){if(owner()){draw();setInterval(draw,60000);return}
    count();ref();pqAdd(pkey());beat();
    try{var hk='p_'+location.pathname.replace(/^\/+|\/+$/g,'').replace(/[^a-z0-9]/gi,'_');if(hk.length>2&&hk.length<120)commit([{transform:{document:DOC+'/pg_hot/'+kday(),fieldTransforms:[{fieldPath:hk,increment:{integerValue:'1'}}]}}])}catch(e){}setInterval(beat,120000);
    document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a.buy');if(a){pqAdd('buy');pqFlush()}},true);
    document.addEventListener('visibilitychange',function(){if(!document.hidden){beat();vSince=Date.now()}else{dwFlush();pqFlush()}});
    addEventListener('pagehide',function(){dwFlush();pqFlush()})});
})();
