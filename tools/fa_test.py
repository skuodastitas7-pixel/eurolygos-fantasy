"""Laisvųjų agentų patarimų testas: patarimas po cut turų (tie patys kriterijai kaip redo.advice), faktas likusiuose turuose. python3 tools/fa_test.py"""
import json,sys,statistics as S,copy,collections;sys.path.insert(0,'tools');import model3 as M
from lineup import opt
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played'];W={'C':2,'S':1,'B6':1,'B':.5,'I':0}
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
def val(R,ros,k,act):
    rr=lambda p:(R.get(p['id']) or {}).get('rr') or []
    o=opt(ros,lambda p:rr(p)[k] if len(rr(p))>k else 0);g=lambda p:(p['pts'][act] or 0)
    return o[0],sum(g(x) for x in o[2])+g(o[1])+sum(g(x) for x in o[3])+.5*sum(g(x) for x in o[4])
X=[]
for cut in range(6,N-2):
    R=M.project(c,cut=cut)[0];H=N-cut;mr=lambda p:S.mean(((R.get(p['id']) or {}).get('rr') or [0])[:H])
    own=lambda p:p['own'][cut-1] if len(p['own'])>=cut else None
    fa=sorted([p for p in al if own(p) is None and (R.get(p['id']) or {}).get('rr')],key=lambda p:-mr(p))[:25]
    for t in d['rosters']:
        ros=[p for p in al if own(p)==t]
        if len(ros)<12:continue
        b=[val(R,ros,k,cut+k) for k in range(H)];mv=[]
        for f in fa:
            same=[p for p in ros if p['pos']==f['pos']]
            if not same:continue
            dr=min(same,key=mr);n=[val(R,[f if p is dr else p for p in ros],k,cut+k) for k in range(H)]
            mv.append((S.mean(x[0]-y[0] for x,y in zip(n[::3],b[::3])),S.mean(x[1]-y[1] for x,y in zip(n,b)),mr(f)-mr(dr),S.mean((f['pts'][cut+k] or 0)-(dr['pts'][cut+k] or 0) for k in range(H)),cut,t,f['name'],dr['name']))
        mv.sort(reverse=True);X+=[m+(i,) for i,m in enumerate(mv[:5])]
def rep(nm,q):
    if len(q)<5:print(nm,len(q));return
    g=collections.defaultdict(list);[g[x[4]].append(x[1]) for x in q];m=[S.mean(v) for v in g.values()]
    print(f'{nm:20} n{len(q):4} komandai: žadėta {S.mean(x[0] for x in q):+.2f} gauta {S.mean(x[1] for x in q):+.2f} (SE~{S.stdev(m)/len(m)**.5 if len(m)>1 else 0:.2f}) naudinga {100*S.mean(x[1]>0 for x in q):.0f} % | žaidėjai: žadėta {S.mean(x[2] for x in q):+.2f} gauta {S.mean(x[3] for x in q):+.2f}')
rep('visi',X);rep('1 patarimas',[x for x in X if x[-1]==0])
for a,b in((-9,.5),(.5,1),(1,2),(2,3),(3,5),(5,99)):rep(f'žadėta {a}–{b}',[x for x in X if a<=x[0]<b])
rep('rodomi (≥1)',[x for x in X if x[0]>=1])
for cut in range(6,N-2):rep(f'po {cut} t. ≥1',[x for x in X if x[0]>=1 and x[4]==cut])
xs=[x[0] for x in X];ys=[x[1] for x in X];sl=S.covariance(xs,ys)/S.variance(xs);print('nuolydis',round(sl,2),'vidurkiai',round(S.mean(xs),2),round(S.mean(ys),2))
if len(sys.argv)>1 and sys.argv[1]=='w':   # įrašyti rezultatą svetainei
    e=json.load(open('data.json'));e['proj_meta']['fa']=(lambda q:dict(n=len(q),say=round(S.mean(x[0] for x in q),1),got=round(S.mean(x[1] for x in q),1),ok=round(S.mean(x[1]>0 for x in q),2),r=N))([x for x in X if x[0]>=1]);json.dump(e,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(e['proj_meta']['fa'])
