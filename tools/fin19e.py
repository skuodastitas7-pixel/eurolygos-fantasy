import json,sys,statistics,random
D='/home/claude/eurolygos-fantasy/'
d=json.load(open('/tmp/d19g.json'))
R=19
P={p['id']:p for t in d['rosters'] for p in d['rosters'][t]}; P.update({p['id']:p for p in d['free_agents']})
# injuries: drop played
ent=d['injuries']['entries']; keep=[]; dropped=[]
for e in ent:
    p=P.get(e.get('id'))
    if p and p['pts'][18] is not None and e.get('kind') not in ('season',): dropped.append(e['name']); continue
    e['ref']=20; keep.append(e)
d['injuries']['entries']=keep
for p in P.values():
    if p.get('inj') and p['id'] not in {e.get('id') for e in keep}: p['inj']=None
print('injuries dropped',len(dropped),dropped[:15],'left',len(keep))
# expert act
for pk in d['expert']['picks']:
    p=P.get(pk['id']); pk['act']=p['pts'][18] if p else None
d['expert']['pending']=False
ac=[pk['act'] for pk in d['expert']['picks'] if pk['act'] is not None]
print('expert avg act',round(statistics.mean(ac),2),'proj',round(statistics.mean(pk['proj'] for pk in d['expert']['picks']),2))
# odds sim
H=d['odds']['history']
H[-1]['winner']=d['rounds'][-1]['winner']
tot=d['totals'][str(R)]; T=list(tot); A=d['advice']
N=20000; SD=30.0; M=0.06; rnd=random.Random(19)
def odd(p):
    if p<=0: return 1000
    o=1/(p*(1+M))
    if o<1.01: return 1.01
    if o<2: return round(o,2)
    if o<10: return round(round(o*20)/20,2)
    if o<30: return round(o*2)/2
    if o<100: return float(round(o))
    return min(1000,round(o/10)*10)
NREM=38-R
wins0={t:sum(1 for r in d['rounds'] if r['winner']==t) for t in T}
win=dict.fromkeys(T,0); top3=dict.fromkeys(T,0); nxt=dict.fromkeys(T,0); last=dict.fromkeys(T,0); bottom=dict.fromkeys(T,0); mostw=dict.fromkeys(T,0.0)
fin={t:[0,0,0] for t in T}; h2h={a:{b:0 for b in T if b!=a} for a in T}
leader=max(T,key=lambda t:tot[t]); keepc=0; rec=d['score_records']['high']['pts']; recc=0; avgs=[]
exp={t:A[t]['next'] for t in T}
for s in range(N):
    final=dict(tot); w=dict(wins0)
    for k in range(NREM):
        sc={t:rnd.gauss(A[t]['per'][k],SD) for t in T}
        if k==0:
            b=max(T,key=lambda t:sc[t]); nxt[b]+=1; bottom[min(T,key=lambda t:sc[t])]+=1
            if any(v>rec for v in sc.values()): recc+=1
            avgs.append(statistics.mean(sc.values()))
            n1={t:tot[t]+sc[t] for t in T}
            if max(T,key=lambda t:n1[t])==leader: keepc+=1
        if k==9 or k==NREM-1: pass
        for t in T: final[t]+=sc[t]
        w[max(T,key=lambda t:sc[t])]+=1
    for t in T:
        if A[t].get('tc_free'): final[t]+=25
        if A[t].get('bb_free'): final[t]+=18
    o=sorted(T,key=lambda t:-final[t])
    win[o[0]]+=1; last[o[-1]]+=1
    for i in range(3): fin[o[i]][i]+=1; top3[o[i]]+=1
    for i,a in enumerate(o):
        for b in o[i+1:]: h2h[a][b]+=1
    mw=max(w.values()); ws=[t for t in T if w[t]==mw]
    for t in ws: mostw[t]+=1/len(ws)
teams={}
prev=H[-1]['teams']
for t in T:
    pw,p3,pn=win[t]/N,top3[t]/N,nxt[t]/N
    teams[t]={'exp':exp[t],'opp':prev[t].get('opp',0),'opp5':prev[t].get('opp5',0),'win':[round(pw,4),odd(pw)],'top3':[round(p3,4),odd(p3)],'next':[round(pn,4),odd(pn)]}
H.append({'before':R+1,'teams':teams,'h2h':{a:{b:[round(h2h[a][b]/N,4),odd(h2h[a][b]/N)] for b in h2h[a]} for a in T}})
import math
def phi(x): return 0.5*(1+math.erf(x/math.sqrt(2)))
mk=d['x5']['markets']
mk['bottom']={t:[round(bottom[t]/N,4),odd(bottom[t]/N)] for t in T}
mk['last']={t:[round(last[t]/N,4),odd(last[t]/N)] for t in T}
mk['mostw']={t:[round(mostw[t]/N,4),odd(mostw[t]/N)] for t in T}
pk=keepc/N; mk['keep']=[leader,round(pk,3),odd(pk),odd(1-pk)]
pr=recc/N; mk['rec']=[rec,round(pr,4),odd(pr)]
la=math.floor(statistics.mean(exp.values()))+0.5; po=sum(1 for a in avgs if a>la)/len(avgs); mk['avg']=[la,odd(po),odd(1-po)]
mk['tlines']={}
for t in T:
    ln=math.floor(exp[t])+0.5; po=1-phi((ln-exp[t])/SD); mk['tlines'][t]=[ln,odd(po),odd(1-po)]
mk['n']=N; mk['final']={t:[round(x/N,3) for x in fin[t]] for t in T}
json.dump(d,open('/tmp/d19h.json','w'),ensure_ascii=False)
print({t:(teams[t]['win'],teams[t]['top3'],teams[t]['next']) for t in T})
print(mk['keep'],mk['rec'],mk['avg'])
