# 색인 페이지의 문장 반복률: 숫자·이름을 지운 문장 틀이 같은 폴더 20쪽 이상에서 반복되면 '공통 문장'
import os,re,sys,collections,html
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
            k=re.sub(r'[A-Za-z0-9.,·%()\-/ ]+','#',s);S[rel].append((k,len(s)));ex.setdefault(k,s)
        for k in {k for k,_ in S[rel]}:cnt[k]+=1
G=collections.defaultdict(list)
for r,L in S.items():
    a=sum(n for _,n in L)
    if a:G[r.split('/')[0]].append((sum(n for k,n in L if cnt[k]>=20)/a,r))
for g,v in sorted(G.items(),key=lambda x:-len(x[1]))[:12]:
    v.sort();print(g,len(v),'공통문장 비율 중앙',round(v[len(v)//2][0]*100),'최대',round(v[-1][0]*100),v[-1][1])
print('--top');[print(c,ex[k][:150]) for k,c in cnt.most_common(30)]
