"""credits.run su praeities langais: kiekvienam mainų langui sudėtys iškart po jo, tada atbulai atšaukiami visi ėjimai. Turi nenulūžti, kiekvieni mainai
turi rasti visus žaidėjus, o atšaukus viską sudėtys turi sutapti su buvusiomis prieš langą. python3 tools/credits_test.py"""
import json,sys,os,copy;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import credits as C
d=json.load(open(os.path.join(C.ROOT,'data.json')));al=[p for v in list(d['rosters'].values())+[d['free_agents']] for p in v];fa=bad=n=0
C.credit_value=lambda *a,**k:0;C.per_round=lambda *a,**k:0   # tikrinama tik sudėčių eiga, ne vertė
for g in d['transfers']:
    r=g['round'];e=copy.deepcopy(d);e['rounds_played']=r-1;e['transfers']=[copy.deepcopy(g)];al=[p for v in list(e['rosters'].values())+[e['free_agents']] for p in v]
    def own(p,r):   # savininkas po visų lango r ėjimų
        m=[m for m in p.get('moves') or [] if m[0]<=r]
        if m:return m[-1][3]
        z=(p.get('moves') or [None])[0];return z[2] if z else p['own'][0] if p['own'] else None
    e['rosters']={t:[p for p in al if own(p,r)==t] for t in d['rosters']};e['free_agents']=[p for p in al if own(p,r) is None];want={t:{p['id'] for p in al if own(p,r-1)==t} for t in d['rosters']};bal0={t:x['bal'] for t,x in e['credits']['teams'].items()}
    C.market_k=lambda d:(1,1,1)
    ros=C.run(e,out=True);tr=[x for x in e['transfers'][0]['deals'] if x['kind']=='trade' and not x.get('undo')];n+=len(tr);got=set()
    fx=sum(x['kind']=='fa' for x in g['deals']);fa+=fx
    miss=[x for x in tr if not x.get('ev')];df={t:(sorted({p['id'] for p in ros[t]}^want[t])) for t in ros if {p['id'] for p in ros[t]}!=want[t]}
    if miss or df:bad+=1;print(r,'be vertės',len(miss),'sudėtys nesutampa',df)
print('langų',len(d['transfers']),'mainų',n,'laisvųjų agentų ėjimų',fa,'blogų langų',bad)
sys.exit(bad>0)
