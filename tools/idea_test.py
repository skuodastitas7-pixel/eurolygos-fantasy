"""Mainų pasiūlymų (tradeIdeas, tradeIdeas2) testas: tie patys kriterijai po cut turų, faktas likusiuose turuose. python3 tools/idea_test.py [w]"""
import json,sys,statistics as S,copy,collections;sys.path.insert(0,'tools');import model3 as M
from lineup import opt
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played'];K=1.0561
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
CN=[(1,1,3),(1,3,1),(3,1,1),(1,2,2),(2,1,2),(2,2,1)]
def fast(L):   # L: (v,pos) mažėjančiai
    b={'G':[],'F':[],'C':[]};best=-1e9
    for i,(v,p) in enumerate(L):b[p].append(i)
    for g,f,q in CN:
        if len(b['G'])<g or len(b['F'])<f or len(b['C'])<q:continue
        five=b['G'][:g]+b['F'][:f]+b['C'][:q];s=sum(L[i][0] for i in five)+L[min(five)][0];r=0
        for i in range(len(L)):
            if i not in five:
                s+=L[i][0]*(.5 if r else 1);r+=1
                if r==5:break
        best=max(best,s)
    return best
out={1:[],2:[]}
for cut in range(6,N-2):
    R=M.project(c,cut=cut)[0];H=N-cut;rr=lambda p:((R.get(p['id']) or {}).get('rr') or [])
    sv={p['id']:(S.mean(rr(p)) if rr(p) else 0) for p in al};own=lambda p:p['own'][cut-1] if len(p['own'])>=cut else None
    ro={t:sorted([p for p in al if own(p)==t],key=lambda p:-sv[p['id']]) for t in d['rosters']};ro={t:v for t,v in ro.items() if len(v)>=12}
    F=lambda ros:fast(sorted(((sv[p['id']],p['pos']) for p in ros),reverse=True));memo={}
    def full(ros):   # (prognozė per turą likusį sezoną, faktas per likusius sužaistus turus)
        k=frozenset(p['id'] for p in ros)
        if k in memo:return memo[k]
        L=38-cut;fc=S.mean(fast(sorted(((rr(p)[i] if len(rr(p))>i else 0,p['pos']) for p in ros),reverse=True)) for i in range(L))*K;ac=0
        for i in range(H):
            o=opt(ros,lambda p:rr(p)[i] if len(rr(p))>i else 0);g=lambda p:p['pts'][cut+i] or 0
            ac+=sum(map(g,o[2]))+g(o[1])+sum(map(g,o[3]))+.5*sum(map(g,o[4]))
        memo[k]=(fc,ac/H);return memo[k]
    base={t:F(v) for t,v in ro.items()}
    for me,A in ro.items():
        for n in (1,2) if cut%2==0 else (1,):
            cand=[];PA=[(x,) for x in A] if n==1 else [(A[i],A[j]) for i in range(10) for j in range(i+1,10)]
            for t,B in ro.items():
                if t==me:continue
                PB=[(x,) for x in B] if n==1 else [(B[i],B[j]) for i in range(10) for j in range(i+1,10)]
                for x in PA:
                    kx=sorted(p['pos'] for p in x)
                    for y in PB:
                        if sorted(p['pos'] for p in y)!=kx:continue
                        if n==2 and abs(sum(sv[p['id']] for p in y)-sum(sv[p['id']] for p in x))>4:continue
                        A1=[p for p in A if p not in x]+list(y);da=F(A1)-base[me]
                        if da<=(.3 if n==1 else .5):continue
                        B1=[p for p in B if p not in y]+list(x);db=F(B1)-base[t]
                        if db>-.3:cand.append((min(da,db+(1 if n==1 else 1.5)),t,A1,B1,x,y))
            cand.sort(key=lambda z:-z[0]);m=0
            for _,t,A1,B1,x,y in cand[:60 if n==1 else 40]:
                a0,a1,b0,b1=full(A),full(A1),full(ro[t]),full(B1);ra,rb=a1[0]-a0[0],b1[0]-b0[0]
                if ra>=(.2 if n==1 else .5) and rb>-.3:
                    out[n].append((cut,ra,a1[1]-a0[1],rb,b1[1]-b0[1]));m+=1
                    if m>=(8 if n==1 else 6):break
res={}
for n,X in out.items():
    if not X:continue
    g=collections.defaultdict(list);[g[x[0]].append(x[2]) for x in X];mm=[S.mean(v) for v in g.values()]
    print(f'{n} už {n}: n{len(X)} tau žadėta {S.mean(x[1] for x in X):+.2f} gauta {S.mean(x[2] for x in X):+.2f} (SE~{S.stdev(mm)/len(mm)**.5:.2f}) pasiteisino {100*S.mean(x[2]>0 for x in X):.0f} % | jiems žadėta {S.mean(x[3] for x in X):+.2f} gauta {S.mean(x[4] for x in X):+.2f} | abiem naudingi {100*S.mean(x[2]>0 and x[4]>0 for x in X):.0f} %')
    for lo,hi in((.2,.5),(.5,1),(1,2),(2,9)):
        q=[x for x in X if lo<=x[1]<hi]
        if len(q)>9:print(f'   žadėta {lo}–{hi}: n{len(q)} gauta {S.mean(x[2] for x in q):+.2f} pasiteisino {100*S.mean(x[2]>0 for x in q):.0f} %')
    res[n]=dict(n=len(X),say=round(S.mean(x[1] for x in X),1),got=round(S.mean(x[2] for x in X),1),ok=round(S.mean(x[2]>0 for x in X),2))
if 'w' in sys.argv:
    e=json.load(open('data.json'));e['proj_meta']['ideas']=dict({str(k):v for k,v in res.items()},r=N);json.dump(e,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(e['proj_meta']['ideas'])
