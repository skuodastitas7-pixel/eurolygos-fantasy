# Kalibravimo testas be šiandienos traumų: žaidėjų nuokrypis, komandų SD, kelių turų kaita. Paleisti iš repo šaknies.
import json,sys,statistics as S,math,collections,copy;sys.path.insert(0,'tools');import model3 as M
from lineup import opt
d=json.load(open('data.json'))
c=copy.deepcopy(d); c['injuries']['entries']=[]
allp=[p for t in c['rosters'] for p in c['rosters'][t]]+c['free_agents']
for p in allp: p['inj']=None
G=collections.defaultdict(set)
for g in d['euroleague']['games']: G[g[1]]|={g[3],g[4]}
gain={(s['round'],s['team']):s['gain'] for s in d['specials']}
SC=1.0561
f=lambda v:f"n {len(v)} bias {S.mean(v):+.2f} mae {S.mean(map(abs,v)):.2f}" if v else '-'
R={}
for cut in range(7,19): R[cut]=M.project(c,cut=cut)[0]
# player bias by owner at the time
for nm,sel in (('laisvi/kiti',lambda p,r:p['own'][r-1] is None),('komandose tuo metu',lambda p,r:p['own'][r-1] is not None)):
    X=[];Y=[];grp=collections.defaultdict(list);ms=collections.defaultdict(list);av=[]
    for r in range(10,20):
        for p in allp:
            q=R[r-1].get(p['id'])
            if not q or not q['rr'] or p['club'] not in G[r] or q['n']<3 or not sel(p,r): continue
            a=p['pts'][r-1]; X.append(q['rr'][0]-(a or 0))
            pv=[v for v in p['pts'][:r-1] if v is not None]
            av.append(S.mean(pv)*(1 if p['pts'][r-2] is not None else .8)-(a or 0))
            if a is not None:
                e=q['rr'][0]/q['p']-a; Y.append(e); k=min(4,int(q['e']//4)-1 if q['e']>=8 else 0); grp[k].append(e); ms[p['pts'][r-2] is None].append(e)
    print(nm,'| su nezaidusiais 0:',f(X),'| vidurkis',f(av),'| jei zaide:',f(Y)); print('   e grupes <8,8-12,12-16,16-20,20+:',[f(grp[k]) for k in sorted(grp)]); print('   po praleisto',f(ms[True]))
    if 'tuo' in nm: bt=(X,av)
json.dump(bt,open('/tmp/bt3.json','w'))
# team next-round: clean, three variants of availability
def team(cut,r,mode,k=0):
    out={}
    for t in d['rosters']:
        ros=[p for p in allp if p['own'][cut if mode!='x' else r-1]==t] if cut<19 else []
        def val(p):
            q=R[cut].get(p['id']); 
            if not q or len(q['rr'])<=r-cut-1: return 0
            v=q['rr'][r-cut-1]
            if mode=='oracle': 
                return 0 if p['pts'][r-1] is None else (v/q['p'] if q['p'] else 0)
            return v
        out[t]=opt(ros,val)[0]
    return out
act={r['round']:{t:v-gain.get((r['round'],t),0) for t,v in r['scores'].items()} for r in d['rounds']}
rows={}
for mode in ('plain','oracle'):
    X=[]
    for r in range(8,20):
        pr=team(r-1,r,mode)
        X+=[(r,t,pr[t],act[r][t]) for t in pr]
    sc=S.mean(x[3] for x in X)/S.mean(x[2] for x in X); rows[mode]=X
    e=[(x[0],x[1],x[3]-x[2]*sc) for x in X]; mr={r:S.mean(z[2] for z in e if z[0]==r) for r in range(8,20)}
    w=[(a,b,z-mr[a]) for a,b,z in e]; wsd=math.sqrt(sum(z[2]**2 for z in w)/(len(w)*.9))
    # slope of within-round centered actual on pred
    pm={r:S.mean(x[2]*sc for x in X if x[0]==r) for r in range(8,20)}; am={r:S.mean(x[3] for x in X if x[0]==r) for r in range(8,20)}
    pp=[(x[2]*sc-pm[x[0]],x[3]-am[x[0]]) for x in X]; sl=sum(a*b for a,b in pp)/sum(a*a for a,b in pp); se=wsd/math.sqrt(sum(a*a for a,b in pp))
    bt=collections.defaultdict(dict); [bt[b].__setitem__(a,z) for a,b,z in w]
    lag=[bt[t][a]*bt[t][b] for t in bt for a in bt[t] for b in bt[t] if a<b]
    print(mode,'sc',round(sc,4),'within sd',round(wsd,1),'mae',round(S.mean(abs(z[2]) for z in e),2),'mae@1.0561',round(S.mean(abs(x[3]-x[2]*SC) for x in X),2),'slope',round(sl,2),'+-',round(se,2),'avg cov',round(S.mean(lag)), 'corr',round(S.mean(lag)/wsd**2,3),{t:round(S.mean(v.values()),1) for t,v in bt.items()})
json.dump(rows,open('/tmp/teamrows2.json','w'))
# frozen horizon
print('horizon')
for cut in (7,9,11,13,15):
    tot={}
    for h in range(cut+1,20):
        pr=team(cut,h,'plain')
        for t in pr: tot.setdefault(t,[]).append((act[h][t]-pr[t]*SC))
    H=19-cut; m={t:sum(v) for t,v in tot.items()}; mm=S.mean(m.values()); v=sum((x-mm)**2 for x in m.values())/9
    print(cut,'h',H,'sd suma',round(math.sqrt(v)),'nepriklausomu',round(37*math.sqrt(H)),'-> pastovus sd/tura',round(math.sqrt(max(0,(v-37**2*H)))/H,1),{t:round((x-mm)/H) for t,x in m.items()})
