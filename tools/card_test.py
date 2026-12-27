"""Kortų vertės testas: prognozė iš r-1 turų (žinant, kas žaidė), faktas r ture. python3 tools/card_test.py"""
import json,sys,statistics as S,copy,datetime,collections,math;sys.path.insert(0,'tools');import model3 as M, spread as SP
from lineup import opt
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played']
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
day={}
for g in d['euroleague']['games']:
    dt=(datetime.datetime.fromtimestamp(g[2]/(1000 if g[2]>1e11 else 1))-datetime.timedelta(hours=6)).date();day[(g[3],g[1])]=day[(g[4],g[1])]=dt
f=SP.mk(5,.32);ST=[-1.2,-.9,-.65,-.45,-.25,-.05,.15,.4,.7,1.05,1.6,2.3];O=[]
for r in range(6,N+1):
    P=M.project(c,cut=r-1)[0]
    for t in d['rosters']:
        ros=[p for p in al if len(p['own'])>=r and p['own'][r-1]==t];e={};s={}
        if len(ros)<11:continue
        for p in ros:
            z=P.get(p['id']);v=[x for x in p['pts'][:r-1] if x is not None]
            m=z['rr'][0]/z['p'] if z and z.get('rr') and z['p']>0 else (S.mean(v) if v else 5)
            e[p['id']]=m if p['pts'][r-1] is not None else 0;s[p['id']]=f(m,S.stdev(v) if len(v)>2 else 0,len(v))
        o=opt(ros,lambda p:e[p['id']])
        if not o:continue
        a=lambda p:p['pts'][r-1] or 0
        q=[p for p in ros if e[p['id']]>0];V=0;act=None;ds=sorted({day[(p['club'],r)] for p in q if (p['club'],r) in day});pl=[]
        for D in reversed(ds):
            p=max((p for p in q if day.get((p['club'],r))==D),key=lambda p:e[p['id']]);pl.append((p,V));V=S.mean(max(e[p['id']]+s[p['id']]*x,V) for x in ST)
        for p,thr in reversed(pl):
            if a(p)>=thr or thr==0:act=a(p);break
        O.append((r,t,e[o[1]['id']],a(o[1]),.5*sum(e[x['id']] for x in o[4]),.5*sum(a(x) for x in o[4]),V,act))
def show(nm,i,j,q=O):
    x=[z[j]-z[i] for z in q];g=collections.defaultdict(list);[g[z[0]].append(y) for z,y in zip(q,x)];m=[S.mean(v) for v in g.values()];print(f'{nm:26} n{len(q)} žadėta {S.mean(z[i] for z in q):.2f} gauta {S.mean(z[j] for z in q):.2f} skirtumas {S.mean(x):+.2f} SE {S.stdev(m)/len(m)**.5:.2f}')
show('TC kapitonas (vienas)',2,3);show('kapitono planas',6,7);show('Bench Boost (pusė suolo)',4,5)
O2=[(z[0],z[1],2*z[2]-z[6],2*z[3]-z[7]) for z in O];show('TC tikra nauda (2S-P)',2,3,O2)
for a,b in((0,18),(18,20),(20,22),(22,24),(24,99)):
    q=[z for z in O if a<=z[4]<b]
    if len(q)>5:show(f'  BB {a}-{b}',4,5,q)
print('--- tikri panaudojimai')
for x in d['specials']:
    z=[o for o in O if o[0]==x['round'] and o[1]==x['team']]
    if z:z=z[0];print(x['round'],x['team'],x['card'],'gauta',x['gain'],'prognozė',round(z[4] if 'Bench' in x['card'] else z[2],1),'model. sudėtis davė',round(z[5] if 'Bench' in x['card'] else z[3],1))
print('--- kalibracija pusėmis')
for nm,q in(('6-12',[z for z in O if z[0]<13]),('13-19',[z for z in O if z[0]>=13]),('visi',O)):
    m=[S.mean(z[i] for z in q) for i in range(2,8)];print(nm,len(q),'BB daugiklis',round(m[3]/m[2],3),'TC vieno daugiklis',round(m[1]/m[0],3),'plano pranašumo dalis',round((m[5]-m[1])/(m[4]-m[0]),2))
SCT,SCB,LAM=1.0561,1.09,.5
O3=[(z[0],z[1],SCT*z[2]-LAM*(z[6]-z[2]),2*z[3]-z[7],SCB*z[4],z[5]) for z in O];show('TC nauja formulė',2,3,O3);show('BB nauja formulė',4,5,O3)
show('TC sena formulė',2,3,[(z[0],z[1],z[2],2*z[3]-z[7]) for z in O])
if len(sys.argv)>1 and sys.argv[1]=='w':
    e=json.load(open('data.json'));e['proj_meta']['cards']=dict(n=len(O),tc_say=round(S.mean(z[2] for z in O3),1),tc_got=round(S.mean(z[3] for z in O3),1),bb_say=round(S.mean(z[4] for z in O3),1),bb_got=round(S.mean(z[5] for z in O3),1),r=N);json.dump(e,open('data.json','w'),ensure_ascii=False,separators=(',',':'));print(e['proj_meta']['cards'])
for nm,q in(('sena',[z[2] for z in O]),('nauja',[z[2] for z in O3])):
    y=[2*z[3]-z[7] for z in O];mm=S.mean(q);print('TC tvarka',nm,'koreliacija su tikra nauda',round(S.correlation(q,y),3))
