import sys,json,copy,statistics as S
sys.path.insert(0,'tools');import model3 as M
import numpy as np
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[]
al=[p for t in c['rosters'] for p in c['rosters'][t]]+c['free_agents']
for p in al:p['inj']=None
nm={};
for p in al:nm[p['id']]=p
Q={};rows=[]
ids=lambda g:[x if isinstance(x,str) else x.get('id') for x in (g or [])]
DL={}
for p in al:
    for m in p.get('moves') or []:
        if m[2] and m[3]: DL.setdefault((m[0],m[1]),{}).setdefault(m[2],[]).append(p['id'])
undo={(g['round'],k) for g in d['transfers'] for k,x in enumerate(g['deals']) if x.get('undo')}
for (R,k),z in sorted(DL.items()):
    if R<4 or R>17 or len(z)!=2 or (R,k) in undo: continue
    if R not in Q:Q[R]=M.project(c,cut=R-1)[0]
    (a0,A),(b0,B)=z.items(); n=20-R
    f=lambda L:sum(sum(Q[R][i]['rr'][:n]) for i in L)/n; a=lambda L:sum(sum((nm[i]['pts'][q-1] or 0) if q-1<len(nm[i]['pts']) else 0 for q in range(R,20)) for i in L)/n
    v=lambda L:sum(S.mean([z for z in nm[i]['pts'][:R-1] if z is not None] or [0]) for i in L); rows.append((R,n,len(A),len(B),f(B)-f(A),a(B)-a(A),v(B)-v(A),a0,b0))
print(len(rows))
for e,l in((0,'visi'),(1,'vienodas sk.')):
    r=[z for z in rows if not e or z[2]==z[3]]; p=np.array([z[4] for z in r]);y=np.array([z[5] for z in r]);w=np.array([z[6] for z in r])
    b=(p@y)/(p@p);bw=(w@y)/(w@w);s=[(y-b*p)[i] for i in range(len(p))]
    print(l,len(r),'modelis: kor',round(np.corrcoef(p,y)[0,1],2),'nuolydis',round(b,2),'SE',round((np.var(y-b*p)/ (p@p))**.5,2),'teisinga pusė',round(np.mean((p>0)==(y>0)),2),'| aiškiais (|skirt|>=3)',sum(abs(p)>=3),round(np.mean(((p>0)==(y>0))[abs(p)>=3]),2),'| MAE',round(np.mean(abs(y-p)),2),'vidurkiai: kor',round(np.corrcoef(w,y)[0,1],2),'nuol.',round(bw,2),'MAE',round(np.mean(abs(y-w)),2),'0:',round(np.mean(abs(y)),2))
print('=== tik žaidę prieš mainus, taškai per žaistas rungtynes')
W=[]
for (R,k),z in sorted(DL.items()):
    if R<4 or R>17 or len(z)!=2 or (R,k) in undo: continue
    (a0,A),(b0,B)=z.items()
    if any((nm[i]['pts'][R-2] if len(nm[i]['pts'])>=R-1 else None) is None for i in A+B): continue
    g=lambda i:[x for x in nm[i]['pts'][R-1:19] if x is not None]
    if any(len(g(i))<2 for i in A+B): continue
    W.append((sum(Q[R][i]['e'] for i in B)-sum(Q[R][i]['e'] for i in A),sum(S.mean(g(i)) for i in B)-sum(S.mean(g(i)) for i in A)))
p=np.array([w[0] for w in W]);y=np.array([w[1] for w in W]);b=(p@y)/(p@p);print(len(W),'nuol.',round(b,2),'SE',round((np.var(y-b*p)/(p@p))**.5,2),'kor',round(np.corrcoef(p,y)[0,1],2),'puse',round(np.mean((p>0)==(y>0)),2),'MAE',round(np.mean(abs(y-p)),2),round(np.mean(abs(y)),2))
print('=== visos įmanomos poros: tos pačios pozicijos žaidėjai komandose (be atrankos)')
import random
rnd=random.Random(3);bk={}
P2=[];Y2=[];cl=[]
for R in range(6,17):
    if R not in Q:Q[R]=M.project(c,cut=R-1)[0]
    L=[p for p in al if len(p['own'])>=R and p['own'][R-1] and p['id'] in Q[R]]
    n=20-R
    for _ in range(3000):
        u,w=rnd.sample(L,2)
        if u['pos']!=w['pos']: continue
        f=lambda q:sum(Q[R][q['id']]['rr'][:n])/n; a=lambda q:sum((x or 0) for x in q['pts'][R-1:19])/n
        P2.append(f(u)-f(w));Y2.append(a(u)-a(w));cl.append(R)
P2=np.array(P2);Y2=np.array(Y2);cl=np.array(cl);sl=[(P2[cl==r]@Y2[cl==r])/(P2[cl==r]@P2[cl==r]) for r in sorted(set(cl))];print(len(P2),'nuolydis',round((P2@Y2)/(P2@P2),2),'pagal turą',[round(x,2) for x in sl],'kor',round(np.corrcoef(P2,Y2)[0,1],2))
for lo,hi in((0,1),(1,2),(2,4),(4,7),(7,30)):
    q=(abs(P2)>=lo)&(abs(P2)<hi);print(lo,hi,q.sum(),'geresnis iš tikrųjų surinko daugiau',round(np.mean((P2[q]>0)==(Y2[q]>0)),2),'prognozė',round(np.mean(abs(P2[q])),1),'faktas',round(np.mean(Y2[q]*np.sign(P2[q])),1))
