import json,sys,statistics,random,math
sys.path.insert(0,'/home/claude/eurolygos-fantasy/tools')
from lineup import opt
D='/home/claude/eurolygos-fantasy/'
d=json.load(open('/tmp/d19f.json'))
R=19; NR=20; NREM=38-R  # 19 rounds left
inj={e['id'] for e in d['injuries']['entries'] if e.get('id')}
allp=[p for t in d['rosters'] for p in d['rosters'][t]]+d['free_agents']
for p in allp:
    pr=p.get('proj')
    if not pr or not pr.get('rr'): continue
    played=p['pts'][18] is not None
    rr=pr['rr'][1:]
    if not rr: rr=[pr['rr'][-1]]
    if played and pr.get('p',1)<1:
        e=pr.get('e') or rr[0]
        rr=[max(v,e) if i<3 else v for i,v in enumerate(rr)]; pr['p']=1.0; pr['avail']=1.0
    elif (not played) and pr.get('p',1)>=0.99 and p['id'] not in inj and p['gp']>=3 and any(x is not None for x in p['pts'][-4:-1]):
        rr[0]=round(rr[0]*0.8,2); pr['p']=0.8; pr['avail']=0.8
    pr['rr']=[round(v,2) for v in rr]; pr['x']=pr['rr'][0]
    if pr.get('opp'): pr['opp']=pr['opp'][1:]+[1.0]
val=lambda k:(lambda p:(p['proj']['rr'][k] if p.get('proj') and p['proj'].get('rr') and len(p['proj']['rr'])>k else 0))
SC=1.0561
for t,ros in d['rosters'].items():
    A=d['advice'][t]; per=[]; rows=[]
    for k in range(NREM):
        o=opt(ros,val(k)); per.append(round(o[0]*SC,2))
        rows.append({'r':NR+k,'v':round(o[0],1),'tc':round(val(k)(o[1]),1),'cap':o[1]['id'],'bb':round(0.5*sum(val(k)(x) for x in o[4]),1),'bench':[x['id'] for x in o[4]]})
    o=opt(ros,val(0))
    slots={}
    for x in o[2]: slots[x['id']]='C' if x is o[1] else 'S'
    for x in o[3]: slots[x['id']]='B6'
    for x in o[4]: slots[x['id']]='B'
    for x in o[5]: slots[x['id']]='I'
    A.update(next=per[0],season=round(statistics.mean(per),2),slots=slots,per=per,bb=round(0.5*sum(val(0)(x) for x in o[4]),2),tc=round(val(0)(o[1]),2),
             cap=[x['id'] for x in sorted(ros,key=lambda p:-val(0)(p))[:3]],bb_free=True,tc_free=True)
    # FA moves
    base_s=statistics.mean(per); base_n=per[0]; mv=[]
    fas=sorted([f for f in d['free_agents'] if f.get('proj') and f['proj'].get('rr')],key=lambda f:-statistics.mean(f['proj']['rr'][:NREM]))[:25]
    for f in fas:
        same=[p for p in ros if p['pos']==f['pos']]
        drop=min(same,key=lambda p:statistics.mean(p['proj']['rr'][:NREM]) if p.get('proj') and p['proj'].get('rr') else 0)
        ros2=[f if p is drop else p for p in ros]
        pk=[opt(ros2,val(k))[0]*SC for k in range(0,NREM,3)]
        ps=statistics.mean(pk); pb=statistics.mean(per[0:NREM:3]); nx=opt(ros2,val(0))[0]*SC
        if ps-pb>0.3: mv.append({'add':f['id'],'drop':drop['id'],'season':round(ps-pb,2),'next':round(nx-base_n,2)})
    A['moves']=sorted(mv,key=lambda m:-m['season'])[:5]
    cp=d['cardplan'][t]
    best_tc=max(rows,key=lambda r:r['tc']); best_bb=max(rows,key=lambda r:r['bb'])
    cp.update(tc1=False,bb1=False,tc2=True,bb2=True,rows=rows)
    cp['h2']={'tc':best_tc['r'],'bb':best_bb['r']}
for key in ('next','season'):
    o=sorted(d['advice'],key=lambda t:-d['advice'][t][key])
    for i,t in enumerate(o): d['advice'][t]['rank_'+key]=i+1
json.dump(d,open('/tmp/d19g.json','w'),ensure_ascii=False)
print({t:(a['next'],a['season'],a['moves'][:1]) for t,a in d['advice'].items()})
