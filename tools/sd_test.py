"""30+ ir <10 tikimybių bei 80 % intervalo kalibracija: prognozė iš cut turų, faktas kitas turas (žaidęs). python3 tools/sd_test.py"""
import json,sys,statistics as S,math,copy;sys.path.insert(0,'tools');import model3 as M
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
Ph=lambda x:.5*(1+math.erf(x/math.sqrt(2)));D=[];LAST=d['rounds_played']
for cut in range(5,LAST):
    P=M.project(c,cut=cut)[0]
    for p in al:
        q=P.get(p['id']);a=p['pts'][cut] if len(p['pts'])>cut else None
        if not q or not q.get('rr') or a is None or q['p']<=0:continue
        v=[x for x in p['pts'][:cut] if x is not None]
        if len(v)<3:continue
        D.append((cut+1,q['rr'][0]/q['p'],S.stdev(v),len(v),a))
print('n',len(D))
def ev(nm,sd,rs,shift=lambda m,s:0):
    q=[(m,sd(m,s,n),a) for r,m,s,n,a in D if r in rs and m>=10];o=f'{nm:22}'
    z=[abs(a-m)<1.2816*s for m,s,a in q];o+=f' n{len(q)} 80%:{S.mean(z):.3f}'
    for nmx,f,y in(('30+',lambda m,s:1-Ph((29.75-m)/s),lambda a:a>=30),('<10',lambda m,s:Ph((9.75-m)/s),lambda a:a<10)):
        pr=[(min(.99,max(.005,f(m,s))),y(a)) for m,s,a in q];o+=f' | {nmx} spėta {S.mean(x for x,_ in pr):.3f} buvo {S.mean(t for _,t in pr):.3f} ll {-S.mean(math.log(x if t else 1-x) for x,t in pr):.4f}'
    print(o)
def fit(rs):
    q=[(m,abs(a-m)) for r,m,s,n,a in D if r in rs and m>=6];best=None
    for A in [x*.5 for x in range(0,21)]:
        for B in [x*.02 for x in range(0,41)]:
            l=sum(math.log(A+B*m)+.5*(e/(A+B*m))**2 for m,e in q) if A+B*6>1 else 1e9
            if best is None or l<best[0]:best=(l,A,B)
    return best[1:]
tr=range(6,13);te=range(13,LAST+1);A,B=fit(tr);print('mokyta 6-12:',A,B,'visi:',fit(range(6,LAST+1)))
ev('dabar (sezono sd)',lambda m,s,n:s,te);ev('m*0.45',lambda m,s,n:max(4,m*.45),te);ev('A+B*m',lambda m,s,n:A+B*m,te)
for k in(4,8,15,30):ev(f'mišinys k={k}',lambda m,s,n,k=k:math.sqrt((n*s*s+k*(A+B*m)**2)/(n+k)),te)
A,B=fit(range(6,LAST+1))
for lo,hi in((10,14),(14,18),(18,22),(22,40)):
    q=[(m,a) for r,m,s,n,a in D if lo<=m<hi];print(lo,hi,len(q),'30+ spėta',round(S.mean(1-Ph((29.75-m)/(A+B*m)) for m,a in q),3),'buvo',round(S.mean(a>=30 for m,a in q),3),'<10',round(S.mean(Ph((9.75-m)/(A+B*m)) for m,a in q),3),round(S.mean(a<10 for m,a in q),3),'bias',round(S.mean(a-m for m,a in q),2))
print('--- empirinis z')
import bisect
def sdm(A,B,k=15):return lambda m,s,n:math.sqrt((n*s*s+k*(A+B*m)**2)/(n+k))
L0=[];L1=[];Q=[]
for r in range(9,LAST+1):   # kiekvienam turui mokoma tik iš ankstesnių
    A,B=fit(range(6,r));f=sdm(A,B);z=sorted((a-m)/f(m,s,n) for q,m,s,n,a in D if q<r and m>=8)
    for q,m,s,n,a in D:
        if q!=r or m<10:continue
        g=f(m,s,n);cdf=lambda x:(bisect.bisect_left(z,(x-m)/g)+.5)/(len(z)+1);y3,y1=a>=30,a<10
        for out,p3,p1,lo,hi in((L0,1-Ph((30-m)/s),Ph((10-m)/s),m-1.28*s,m+1.28*s),(L1,1-cdf(29.75),cdf(9.75),m+g*z[int(.1*len(z))],m+g*z[int(.9*len(z))])):
            c=lambda p,y:-math.log(min(.995,max(.005,p if y else 1-p)));out.append((r,p3,y3,p1,y1,c(p3,y3),c(p1,y1),lo<=a<=hi,m))
for nm,X in(('senas',L0),('naujas',L1)):print(nm,len(X),'30+',round(S.mean(x[1] for x in X),3),'buvo',round(S.mean(x[2] for x in X),3),'ll',round(S.mean(x[5] for x in X),4),'| <10',round(S.mean(x[3] for x in X),3),'buvo',round(S.mean(x[4] for x in X),3),'ll',round(S.mean(x[6] for x in X),4),'| 80%:',round(S.mean(x[7] for x in X),3))
for i in(5,6):
    e=[S.mean(b[i]-a[i] for a,b in zip(L0,L1) if a[0]==r) for r in range(9,LAST+1)];print('skirt',round(S.mean(e),4),'SE',round(S.stdev(e)/len(e)**.5,4))
for lo,hi in((10,14),(14,18),(18,22),(22,40)):print(lo,hi,[(round(S.mean(x[1] for x in X if lo<=x[8]<hi),3),round(S.mean(x[2] for x in X if lo<=x[8]<hi),3)) for X in(L0,L1)])
