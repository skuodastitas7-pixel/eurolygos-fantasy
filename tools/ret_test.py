import json,math,statistics as S,collections
d=json.load(open('data.json'));al=[p for v in list(d['rosters'].values())+[d['free_agents']] for p in v];N=19
G=[g for g in d['euroleague']['games'] if g[1]<=N]
D=[] # (cut r, streak k, h, play, id, gp share, mins)
for p in al:
    v=[x is not None for x in p['pts'][:N]]+[False]*(N-len(p['pts'][:N]))
    if not any(v): continue
    f=v.index(True)
    for r in range(f+1,N):   # po r turų (indeksai 0..r-1 žinomi)
        k=0
        while k<r and not v[r-1-k]:k+=1
        gp=sum(v[f:r]); mn=S.mean([m for m in (p.get('min') or [])[:r] if m] or [0])
        for h in range(N-r): D.append((r,k,h,v[r+h],p['id'],gp,mn))
b=lambda k:0 if k==0 else 1 if k==1 else 2 if k<=3 else 3 if k<=5 else 4
print('serija x h: dalis žaidė (n)')
for g in range(5):
    print(g,[f"{S.mean(x[3] for x in D if b(x[1])==g and x[2]==h):.2f}({sum(1 for x in D if b(x[1])==g and x[2]==h)})" for h in range(0,11)])
print('reguliarūs (min>=15, gp>=3)')
for g in range(5):
    q=[x for x in D if b(x[1])==g and x[6]>=15 and x[5]>=3];print(g,[f"{S.mean([x[3] for x in q if x[2]==h] or [0]):.2f}({sum(1 for x in q if x[2]==h)})" for h in range(0,11)])
# testas į priekį: h>=1, k>=1; senas .93, naujas kreivė iš ankstesnių turų
ll=lambda p,y:-math.log(min(.99,max(.01,p if y else 1-p)))
for reg in(0,1):
    A=[];B=[];C=[]
    for r in range(8,N):
        te=[x for x in D if x[0]==r and x[1]>=1 and 1<=x[2]<=6 and (not reg or (x[6]>=15 and x[5]>=3))]
        if not te: continue
        def pr(x):
            q=[z[3] for z in D if z[0]+z[2]<r and b(z[1])==b(x[1]) and abs(z[2]-x[2])<=1 and (not reg or (z[6]>=15 and z[5]>=3))];return (sum(q)+5*.45)/(len(q)+5)
        P=[(pr(x),x[3]) for x in te];A.append(S.mean(ll(.93,y) for _,y in P));B.append(S.mean(ll(p,y) for p,y in P));C.append((S.mean(p for p,_ in P),S.mean(y for _,y in P)))
    q=[y-x for x,y in zip(A,B)];print('reg' if reg else 'visi','ll senas',round(S.mean(A),3),'naujas',round(S.mean(B),3),'skirt',round(S.mean(q),3),'SE',round(S.stdev(q)/len(q)**.5,3),'prognozė/faktas',round(S.mean(c[0] for c in C),2),round(S.mean(c[1] for c in C),2))
import re
print(collections.Counter((e['status'],e['kind']) for e in d['injuries']['entries']))
