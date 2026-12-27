"""Patariamos sudėties testas: kurią reikšmę rikiuoti, kad sudėtis surinktų daugiausia (žinant, kas žaidė). Palyginti su dalyvių sudėtimis. python3 tools/lu_test.py [w]"""
import json,sys,statistics as S,copy,collections,datetime;sys.path.insert(0,'tools');import model3 as M, spread as SP
from lineup import opt
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played']
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
day={}
for g in d['euroleague']['games']:
    dt=(datetime.datetime.fromtimestamp(g[2])-datetime.timedelta(hours=6)).date();day[(g[3],g[1])]=day[(g[4],g[1])]=dt
W={'C':1,'T':1,'S':1,'B6':1,'B':.5,'I':0};f=SP.mk(5,.32);ST=[-1.2,-.9,-.65,-.45,-.25,-.05,.15,.4,.7,1.05,1.6,2.3];R=[]
for r in range(6,N+1):
    P=M.project(c,cut=r-1)[0]
    for t in d['rosters']:
        ros=[p for p in al if len(p['own'])>=r and p['own'][r-1]==t];X={}
        for p in ros:
            z=P.get(p['id']);v=[x for x in p['pts'][:r-1] if x is not None];mn=[x for x in p['min'][:r-1] if x]
            m=z['rr'][0]/z['p'] if z and z.get('rr') and z['p']>0 else (S.mean(v) if v else 5);av=S.mean(v) if v else m
            X[p['id']]=dict(m=m,av=av,l5=S.mean(v[-5:]) if v else m,mn=S.mean(mn[-5:]) if mn else 10,md=S.median(v) if v else m,op=(z or {}).get('opp') and z['opp'][0] or 1,sd=f(m,S.stdev(v) if len(v)>2 else 0,len(v)),on=p['pts'][r-1] is not None)
        a=lambda p:p['pts'][r-1] or 0
        def run(k):
            o=opt(ros,lambda p:k(X[p['id']]) if X[p['id']]['on'] else 0);return sum(map(a,o[2]))+sum(map(a,o[3]))+.5*sum(map(a,o[4])),o
        if len(ros)<11 or not opt(ros,lambda p:X[p['id']]['m'] if X[p['id']]['on'] else 0):continue
        row={'r':r,'t':t}
        for nm,k in(('prognozė',lambda x:x['m']),('sezono vid.',lambda x:x['av']),('prog+vid',lambda x:x['m']+x['av']),('2vid+prog',lambda x:x['m']+2*x['av']),('forma 5',lambda x:x['l5']),('minutės',lambda x:x['mn']),('prog+min/2',lambda x:x['m']+.5*x['mn']),('mediana+prog',lambda x:x['m']+x['md']),('vid x varžovas',lambda x:x['av']*x['op'])):row[nm]=run(k)[0]
        o=run(lambda x:x['m'])[1];q=[p for p in ros if X[p['id']]['on'] and (p['club'],r) in day];V=0;pl=[]
        for D in sorted({day[(p['club'],r)] for p in q},reverse=True):
            p=max((p for p in q if day[(p['club'],r)]==D),key=lambda p:X[p['id']]['m']);x=X[p['id']];pl.append((p,V));V=S.mean(max(x['m']+x['sd']*s,V) for s in ST)
        row['kap. vienas']=a(o[1]);row['kap. planas']=next((a(p) for p,th in reversed(pl) if a(p)>=th or th==0),0)
        row['dalyviai']=sum(a(p)*W.get(p['slot'][r-1],0) for p in ros);row['kap. dalyviai']=sum(a(p) for p in ros if p['slot'][r-1] in('C','T'));row['geriausia']=max(0,opt(ros,a)[0]-max(map(a,ros)));R.append(row)
def se(k,b):
    g=collections.defaultdict(list);[g[x['r']].append(x[k]-x[b]) for x in R];m=[S.mean(v) for v in g.values()];return S.mean(x[k]-x[b] for x in R),S.stdev(m)/len(m)**.5
print(len(R),'be kapitono')
for k in R[0]:
    if k in('r','t') or k.startswith('kap'):continue
    e,s=se(k,'prognozė');print(f'{k:16} {S.mean(x[k] for x in R):7.2f} skirtumas nuo prognozės {e:+.2f} SE {s:.2f} | 6-12 {S.mean(x[k]-x["prognozė"] for x in R if x["r"]<13):+.2f} 13- {S.mean(x[k]-x["prognozė"] for x in R if x["r"]>=13):+.2f}')
for k in('kap. vienas','kap. planas','kap. dalyviai'):print(k,round(S.mean(x[k] for x in R),2))
for x in R:x['VISO']=x['prognozė']+x['kap. planas'];x['DAL']=x['dalyviai']+x['kap. dalyviai']
print('viso: patarimas su planu',round(S.mean(x['VISO'] for x in R),2),'dalyviai',round(S.mean(x['DAL'] for x in R),2),'skirtumas, SE',[round(v,2) for v in se('VISO','DAL')])
if 'w' in sys.argv:
    e=json.load(open('data.json'));e['proj_meta']['lu']=dict(n=len(R),adv=round(S.mean(x['VISO'] for x in R),1),own=round(S.mean(x['DAL'] for x in R),1),r=N);json.dump(e,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(e['proj_meta']['lu'])
