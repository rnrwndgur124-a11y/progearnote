# 색인 페이지의 문장 반복률: 숫자·이름을 지운 문장 틀이 같은 폴더 20쪽 이상에서 반복되면 '공통 문장'
import os,re,sys,collections,html
FIX='--old' not in sys.argv;sys.argv=[a for a in sys.argv if a!='--old']
R=sys.argv[1];S=collections.defaultdict(list);cnt=collections.Counter();ex={}
for d,_,fs in os.walk(R):
    for f in fs:
        if not f.endswith('.html'):continue
        h=open(os.path.join(d,f),encoding='utf-8').read()
        if re.search(r'name="robots"[^>]*noindex',h):continue
        b=re.sub(r'<(script|style|header|footer|nav)\b.*?</\1>','',h,flags=re.S)
        t=html.unescape(re.sub(r'<[^>]+>','\n',re.sub(r'</?(b|a|span|i|em|strong|small)\b[^>]*>','',b)))
        rel=os.path.join(d,f)[len(R)+1:]
        for s in re.split(r'\n|(?<=[다요]\.)\s',t):
            s=s.strip()
            if len(s)<15:continue
            s0=s
            for a,b in (('와(과)','와'),('은(는)','은'),('이(가)','이'),('을(를)','을'),('(으)로','로')):s0=s0.replace(a,b)   # 2026-12-25: 조사를 받침에 맞게 고른 뒤에도 틀 문장 판정이 같도록(조사만 달라진 문장을 다른 문장으로 세지 않음)
            k=re.sub(r'[A-Za-z0-9.,·%()\-/ ]+','#',s0)
            for a,b in (('과','와'),('는','은'),('가','이'),('를','을'),('으로','로')):k=re.sub('#'+a+'(?=#|$)','#'+b,k)
            if FIX and not re.search(r'[^#]',k):k='@'+s.lower()   # 2026-12-26 23시 보정: 영문·숫자로만 된 줄(제품 이름 등)은 전부 '#' 하나로 뭉쳐져, 선수마다 다른 장비 이름까지 '같은 문장'으로 세던 것 → 글자 그대로 같을 때만 같은 문장으로 센다
            S[rel].append((k,len(s)));ex.setdefault(k,s)
        for k in {k for k,_ in S[rel]}:cnt[k]+=1
G=collections.defaultdict(list)
for r,L in S.items():
    a=sum(n for _,n in L)
    if a:G[r.split('/')[0]].append((sum(n for k,n in L if cnt[k]>=20)/a,r))
for g,v in sorted(G.items(),key=lambda x:-len(x[1]))[:12]:
    v.sort();print(g,len(v),'공통문장 비율 중앙',round(v[len(v)//2][0]*100),'최대',round(v[-1][0]*100),v[-1][1])
print('--top');[print(c,ex[k][:150]) for k,c in cnt.most_common(30)]
