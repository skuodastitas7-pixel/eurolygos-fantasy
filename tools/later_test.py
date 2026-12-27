"""Vėlesnių turų testas į priekį (prognozė po cut turų, faktas po 2-7 turų): (1) laisvojo agento tikimybė pagal sužaistų rungtynių dalį prieš 93 %;
(2) komandos taškai, kai nežaidžiantys simuliuojami ir pakeičiami, prieš paprastą prognozių sumą (redo.card_rows). python3 tools/later_test.py"""
import json,sys,statistics as S,copy,random,collections,math;sys.path.insert(0,'tools');import model3 as M
from lineup import opt
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played'];SC=1.0561
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
clr=collections.defaultdict(set)
for g in d['euroleague']['games']:clr[g[3]].add(g[1]);clr[g[4]].add(g[1])
act={r['round']:{t:v-sum(s['gain'] for s in d['specials'] if (s['round'],s['team'])==(r['round'],t)) for t,v in r['scores'].items()} for r in d['rounds']}
F=[];T=[]
for cut in range(5,N):
    q=M.project(c,cut=cut)[0];PK=dict(M.PK)
    for p in al:
        n=sum(x is not None for x in p['pts'][:cut])
        if not n or p['pts'][cut-1] is None or p['own'][cut-1]:continue
        for h in range(2,min(8,N-cut+1)):
            if cut+h in clr[p['club']]:F.append((cut+h,PK[p['id']][h-1],q[p['id']]['rr'][h-1],p['pts'][cut+h-1]))
    for t in d['rosters']:
        R=[p for p in al if p['own'][cut-1]==t]
        for h in range(2,min(8,N-cut+1)):
            x={p['id']:q[p['id']]['rr'][h-1] for p in R};k={p['id']:PK[p['id']][h-1] for p in R};rnd=random.Random(cut*100+h);s=0
            for _ in range(60):
                v={i:(x[i]/k[i] if k[i]>0 and rnd.random()<k[i] else 0) for i in x};s+=opt(R,lambda p:v[p['id']])[0]
            T.append((cut+h,t,opt(R,lambda p:x[p['id']])[0]*SC,s/60*SC,act[cut+h][t]))
def se(L):
    g=collections.defaultdict(list);[g[r].append(v) for r,v in L];m=[S.mean(v) for v in g.values()];return f'{S.mean(m):+.3f} (SE {S.stdev(m)/len(m)**.5:.3f}, turų {len(m)})'
ll=lambda p,y:-math.log(p if y else 1-p)
print('1. laisvieji agentai n',len(F),'faktas',round(S.mean(f[3] is not None for f in F),3),'spėta',round(S.mean(f[1] for f in F),3))
print('   log-loss prieš 0,93',se([(r,ll(p,y is not None)-ll(.93,y is not None)) for r,p,x,y in F]),'| FPTS kvadratinė paklaida',se([(r,(x-(y or 0))**2-(x/p*.93-(y or 0))**2) for r,p,x,y in F]))
print('2. komandos n',len(T),'nuokrypis: suma',se([(z[0],z[2]-z[4]) for z in T]),'| simuliuota',se([(z[0],z[3]-z[4]) for z in T]));print('   paklaidos pokytis',se([(z[0],abs(z[3]-z[4])-abs(z[2]-z[4])) for z in T]))
# be bendro nuokrypio: ar geriau atskiria komandas
W=[]
for r in {z[0] for z in T}:
    q=[z for z in T if z[0]==r];a,b,y=(S.mean(z[i] for z in q) for i in(2,3,4));W+=[(r,abs(z[3]-b-z[4]+y)-abs(z[2]-a-z[4]+y)) for z in q]
print('   be turo vidurkio (komandų skirtumai)',se(W))
