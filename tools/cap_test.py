"""Kapitono taisyklių testas: prognozė iš r-1 turų, faktas r ture. Kandidatai: tuo metu komandoje buvę ir žaidę žaidėjai. python3 tools/cap_test.py"""
import json,sys,statistics as S,math,copy,datetime,collections;sys.path.insert(0,'tools');import model3 as M, spread as SP
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played']
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
day={}
for g in d['euroleague']['games']:
    dt=(datetime.datetime.fromtimestamp(g[2]/(1000 if g[2]>1e11 else 1))-datetime.timedelta(hours=6)).date();day[(g[3],g[1])]=dt;day[(g[4],g[1])]=dt
f=SP.mk(5,.32);C=[]
for r in range(6,N+1):
    P=M.project(c,cut=r-1)[0]
    for t in d['rosters']:
        q=[]
        for p in al:
            if len(p['own'])<r or p['own'][r-1]!=t or p['pts'][r-1] is None:continue
            z=P.get(p['id']);v=[x for x in p['pts'][:r-1] if x is not None]
            if not z or not z.get('rr') or z['p']<=0 or len(v)<3:continue
            m=z['rr'][0]/z['p'];s=f(m,S.stdev(v),len(v))
            q.append(dict(id=p['id'],m=m,s=s,a=p['pts'][r-1],cap=p['slot'][r-1] in('C','T'),l3=S.mean(v[-3:]),av=S.mean(v),mx=S.mean(sorted(v)[-max(1,len(v)//4):]),opp=(z['opp'] or [1])[0],d=day.get((p['club'],r))))
        if len(q)>=7:C.append((r,t,q))
print('sudėčių',len(C))
R={}
def rule(nm,k):R[nm]=[max(q,key=k)['a'] for r,t,q in C]
rule('prognozė',lambda x:x['m']);rule('sezono vid.',lambda x:x['av']);rule('forma 3',lambda x:x['l3'])
rule('prognozė+0,2sd',lambda x:x['m']+.2*x['s']);rule('prognozė+0,5sd',lambda x:x['m']+.5*x['s']);rule('viršūnės',lambda x:x['mx'])
rule('prognozė be varžovo',lambda x:x['m']/x['opp']);rule('pusė prog. pusė vid.',lambda x:x['m']+x['av'])
def sw(nm,add,start=0.0):   # kandidatas anksčiausią dieną; jei surenka mažiau nei vėlesnio prognozė + add, keičiam
    o=[]
    for r,t,q in C:
        ds=sorted({x['d'] for x in q if x['d']});best=[max((x for x in q if x['d']==D),key=lambda x:x['m']) for D in ds]
        # vertė iš galo: laukimo vertė V, pradedam nuo to, kas verta
        V=0;plan=[]
        for x in reversed(best):
            thr=V;z=(thr-x['m'])/x['s'];ex=x['m']+x['s']*(math.exp(-z*z/2)/math.sqrt(2*math.pi)+z*.5*(1+math.erf(z/math.sqrt(2))))-0 if V else x['m']
            plan.append((x,thr));V=ex
        val=None
        for x,thr in reversed(plan):
            if x['a']>=thr+add or thr==0:val=x['a'];break
        o.append(val)
    R[nm]=o
sw('dienų planas',0);sw('dienų planas −2',-2);sw('dienų planas +2',2)
R['dalyvio kapitonas']=[next((x['a'] for x in q if x['cap']),None) for r,t,q in C];R['geriausias']=[max(x['a'] for x in q) for r,t,q in C]
ix=[i for i,x in enumerate(R['dalyvio kapitonas']) if x is not None];b=R['prognozė']
for k,v in R.items():
    e=[v[i]-b[i] for i in ix];g=collections.defaultdict(list);[g[C[i][0]].append(v[i]-b[i]) for i in ix];mm=[S.mean(x) for x in g.values()]
    print(f'{k:22} n{len(ix)} {S.mean(v[i] for i in ix):6.2f} skirtumas {S.mean(e):+.2f} SE {S.stdev(mm)/len(mm)**.5:.2f} | 6-12: {S.mean(v[i]-b[i] for i in ix if C[i][0]<13):+.2f} 13-: {S.mean(v[i]-b[i] for i in ix if C[i][0]>=13):+.2f}')
print('dienų turuose',collections.Counter(len({x['d'] for x in q}) for r,t,q in C))
if len(sys.argv)>1 and sys.argv[1]=='w':   # įrašyti rezultatą svetainei
    e=json.load(open('data.json'));e['proj_meta']['cap']=dict(n=len(ix),one=round(S.mean(b[i] for i in ix),1),plan=round(S.mean(R['dienų planas'][i] for i in ix),1),own=round(S.mean(R['dalyvio kapitonas'][i] for i in ix),1),r=N);json.dump(e,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(e['proj_meta']['cap'])
