import json,sys,statistics
sys.path.insert(0,'/home/claude/eurolygos-fantasy/tools')
from lineup import opt
D='/home/claude/eurolygos-fantasy/'
A=json.load(open('/tmp/fin19a.json')); B=json.load(open('/tmp/fin19b.json'))
d=json.load(open(D+'data.json'))
R=19; LU=A['LU']; score=A['score']; BN=B['BN']; BOX=B['BOX']; WC=A['WC']
assert d['rounds_played']==18
def secs(m):
    if not m or m in ('DNP',): return 0
    a,b=m.split(':'); return int(a)*60+int(b)
owner={}; slotof={}; cntof={}
for t,rows in LU.items():
    for r in rows: slotof[r['_id']]=(t,r['slot'],r['counted'])
for t in d['rosters']:
    for p in d['rosters'][t]: owner[p['id']]=t
allp=[p for t in d['rosters'] for p in d['rosters'][t]]+d['free_agents']
for p in allp:
    for k in ('pts','own','slot','cnt','min'):
        assert len(p[k])==18,(p['id'],k,len(p[k]))
    b=BN.get(p['id']); pts=b['fantasy_pts'] if b else None
    bx=BOX.get(p['id']); sec=secs(bx[2][2]) if bx else 0
    if pts is None and bx and sec>0: print('box but no BN pts',p['id'])
    p['pts'].append(pts)
    p['min'].append(round(sec/60,1) if (bx and sec>0) else (0 if pts is not None else None))
    t=owner.get(p['id']); p['own'].append(t)
    so=slotof.get(p['id'])
    if t and not so: print('owned but no lineup',p['id'],t)
    p['slot'].append(so[1] if so else None); p['cnt'].append(so[2] if so else None)
    vals=[x for x in p['pts'] if x is not None]
    p['gp']=len(vals); p['total']=round(sum(vals),2)
    if b and b['a'] is not None: p['avg']=round(b['a'],2)
    elif vals: p['avg']=round(sum(vals)/len(vals),2)
    if bx and sec>0:
        r=bx[2]; add=[1,sec,r[3],r[4],r[5],r[6],r[7],r[8],r[9],r[10],r[11],r[12],r[13],r[14],r[15],r[16],r[17]]
        p['bs']=[a+b2 for a,b2 in zip(p.get('bs') or [0]*17,add)]
    # ph
    if p.get('proj') and p['proj'].get('x') is not None:
        ph=p.setdefault('ph',[]); 
        if not ph or ph[-1][0]!=R: ph.append([R,p['proj']['x']])
# lineups
for t,rows in LU.items():
    d['lineups'][t][str(R)]=[{k:v for k,v in r.items() if k!='_id'} for r in rows]
# rounds
order=sorted(score,key=lambda t:-score[t])
places={t:i+1 for i,t in enumerate(order)}
d['rounds'].append({'round':R,'winner':order[0],'winner_score':score[order[0]],'last':order[-1],'last_score':score[order[-1]],'prize':d['prize_per_round'],'places':places,'scores':score})
prev=d['totals'][str(R-1)]
tot={t:round(prev[t]+score[t],2) for t in score}; d['totals'][str(R)]=tot
sorder=sorted(tot,key=lambda t:-tot[t]); d['history'].append({'round':R,'order':sorder})
oldpos={s['id']:s['pos'] for s in d['standings']}
wins={t:sum(1 for r in d['rounds'] if r['winner']==t) for t in tot}
d['standings']=[{'id':t,'pos':i+1,'move':oldpos[t]-(i+1),'total':tot[t],'gap':round(tot[sorder[0]]-tot[t],2),'round':score[t],'round_place':places[t],'wins':wins[t],'prize':wins[t]*d['prize_per_round']} for i,t in enumerate(sorder)]
d['full_rounds'].append(R); d['rounds_played']=R
L=d['leaders']
if L[-1]['id']==sorder[0]: L[-1]['to']=R
else: L.append({'from':R,'to':R,'id':sorder[0]})
sr=d['score_records']
if score[order[0]]>sr['high']['pts']: sr['high']={'pts':score[order[0]],'round':R,'id':order[0]}
if score[order[-1]]<sr['low']['pts']: sr['low']={'pts':score[order[-1]],'round':R,'id':order[-1]}
# managers
for m in d['managers']:
    t=m['id']; pl=[r['places'][t] for r in d['rounds']]; sc=[r['scores'][t] for r in d['rounds']]
    m['avg_place']=round(statistics.mean(pl),2); m['top3']=sum(1 for x in pl if x<=3); m['seconds']=sum(1 for x in pl if x==2)
    m['lasts']=sum(1 for x in pl if x==10); m['wins']=wins[t]; m['avg_score']=round(statistics.mean(sc),2)
    bi=max(range(len(sc)),key=lambda i:sc[i]); m['best_round']=d['rounds'][bi]['round']; m['best_score']=sc[bi]
    m['roster_avg']=round(statistics.mean([p['avg'] or 0 for p in d['rosters'][t]]),2)
ra=sorted(d['managers'],key=lambda m:-m['roster_avg'])
for i,m in enumerate(ra): m['roster_avg_rank']=i+1
# specials
for s in d['specials']:
    if s.get('live') and s['round']==R:
        s.pop('live'); cap=[r for r in LU[s['team']] if r['slot']=='T'][0]
        s['gain']=cap['pts']; s['note']='Ant Tubelio: %s FPTS, tik %s papildomų taškų.'%(str(cap['counted']).replace('.',','),str(cap['pts']).replace('.',','))
        d['advice'][s['team']]['tc_free']=False
# hindsight
for t,rows in LU.items():
    ros=[{'pos':r['pos'],'name':r['name'],'pts':r['pts'] or 0} for r in rows]
    card='Triple Captain' if 'triple_points_captain' in WC[t] else ('Bench Boost' if 'boost_bench' in WC[t] else None)
    o=opt(ros,lambda p:p['pts'],bb=card=='Bench Boost',tc=card=='Triple Captain')
    cap=[r for r in rows if r['slot'] in ('C','T')][0]; starters=[r for r in rows if r['slot'] in ('C','T','S')]
    bench=[r for r in rows if r['slot'] in ('B6','B')]; six=[r for r in rows if r['slot']=='B6']
    best=max(rows,key=lambda r:r['pts'] or -99); capb=max(starters,key=lambda r:r['pts'] or -99); sb=max(bench,key=lambda r:r['pts'] or -99)
    act=score[t]; optv=round(o[0],2)
    d['hindsight'][t].append({'r':R,'act':act,'opt':optv,'lost':round(optv-act,2),'best':best['name'],'best_pts':best['pts'],'hit':cap['name']==capb['name'],
      'inact':sum((r['pts'] or 0) for r in rows if r['slot']=='I'),'six':six[0]['name'] if six else None,'six_pts':six[0]['pts'] if six else None,
      'six_best':sb['name'],'six_best_pts':sb['pts'],'six_ok':bool(six) and (six[0]['pts'] or -99)>=(sb['pts'] or -99),'card':card,
      'cap':cap['name'],'cap_pts':cap['pts'],'cap_best':capb['pts'],'cap_lost':round((capb['pts'] or 0)-(cap['pts'] or 0),2),
      'opt_cap':o[1]['name'],'opt_cap_pts':o[1]['pts'],'opt_five':[x['name'] for x in sorted(o[2],key=lambda x:-x['pts'])]})
d['live']=None; d['livetips']=None
d['updated']='2026-12-24'
json.dump(d,open('/tmp/d19f.json','w'),ensure_ascii=False)
print(order, [ (s['id'],s['total'],s['move']) for s in d['standings']])
print({t:d['hindsight'][t][-1]['lost'] for t in LU})
