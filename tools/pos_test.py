"""Pozicijos ir namų pataisos testas (žaidę, prognozė >= 8), mokoma tik iš ankstesnių turų. python3 tools/pos_test.py"""
import sys,json,statistics as S,collections,copy;sys.path.insert(0,'tools');import model3 as M
d=json.load(open('data.json'));c=copy.deepcopy(d);c['injuries']['entries']=[];c.pop('dom',None);N=d['rounds_played']
al=[p for v in list(c['rosters'].values())+[c['free_agents']] for p in v]
for p in al:p['inj']=None
H={}
for g in d['euroleague']['games']:H[(g[3],g[1])]=1;H[(g[4],g[1])]=0
try:M.POSK={}
except Exception:pass
X=[]
for cut in range(5,N):
    P=M.project(c,cut=cut)[0]
    for p in al:
        q=P.get(p['id']);a=p['pts'][cut]
        if q and q.get('rr') and a is not None and q['p']>0:
            m=q['rr'][0]/q['p']
            if m>=6:X.append((cut+1,a,m,p['pos'],H.get((p['club'],cut+1))))
def fit(tr,key,k0):
    o={}
    for k in {key(x) for x in tr}:
        q=[x for x in tr if key(x)==k];sm=sum(x[2] for x in q);o[k]=(sum(x[1] for x in q)+k0*12)/(sm+k0*12)
    return o
def test(nm,key,k0=100,norm=False):
    A=[];B=[];mb=[];ma=[]
    for r in range(10,N+1):
        tr=[x for x in X if x[0]<r];te=[x for x in X if x[0]==r];f=fit(tr,key,k0)
        A.append((S.mean(abs(x[1]-x[2]) for x in te),S.mean((x[1]-x[2])**2 for x in te)));B.append((S.mean(abs(x[1]-x[2]*f.get(key(x),1)) for x in te),S.mean((x[1]-x[2]*f.get(key(x),1))**2 for x in te)))
    for i,n in((0,'MAE'),(1,'MSE')):
        e=[b[i]-a[i] for a,b in zip(A,B)];print(f'{nm:18} {n} {S.mean(a[i] for a in A):.3f} -> {S.mean(b[i] for b in B):.3f} skirtumas {S.mean(e):+.3f} SE {S.stdev(e)/len(e)**.5:.3f}')
    print('   daugikliai visi:',{str(k):round(v,3) for k,v in sorted(fit(X,key,k0).items(),key=str)},'6-12:',{str(k):round(v,3) for k,v in sorted(fit([x for x in X if x[0]<13],key,k0).items(),key=str)},'13-:',{str(k):round(v,3) for k,v in sorted(fit([x for x in X if x[0]>=13],key,k0).items(),key=str)})
test('bendras',lambda x:0);test('pozicija',lambda x:x[3]);test('namai',lambda x:x[4]);test('pozicija+namai',lambda x:(x[3],x[4]));test('tik centrai',lambda x:x[3]=='C')
print('--- palyginti su bendru daugikliu (1,053), kurį komandoms jau atstoja SC')
def pair(nm,f,g=lambda x:x[2]*1.053):
    e={0:[],1:[]}
    for r in range(6,N+1):
        te=[x for x in X if x[0]==r];e[0].append(S.mean(abs(x[1]-f(x))-abs(x[1]-g(x)) for x in te));e[1].append(S.mean((x[1]-f(x))**2-(x[1]-g(x))**2 for x in te))
    print(f'{nm:26}',' '.join(f'{n} {S.mean(v):+.3f} SE {S.stdev(v)/len(v)**.5:.3f}' for n,v in(('MAE',e[0]),('MSE',e[1]))),'| MSE 6-12',round(S.mean(e[1][:7]),3),'13-19',round(S.mean(e[1][7:]),3))
hf,af=1.075,.925
for h in(.0,.02,.03,.04,.05,.06):pair(f'namai ±{h}',lambda x:x[2]*1.053/(hf if x[4] else af)*(1+h if x[4] else 1-h))
for k in(.03,.05):pair(f'centrai +{k}',lambda x:x[2]*1.053*(1+k if x[3]=='C' else 1-k*.3))
