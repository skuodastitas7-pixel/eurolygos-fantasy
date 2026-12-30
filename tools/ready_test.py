"""Kaip dažnai žaidė traumų sąraše „Ready“ ir „Expected“ pažymėti žaidėjai (12–19 t. iš git istorijos, 20 t. pirma diena įrašyta ranka). python3 tools/ready_test.py"""
import json,subprocess,statistics as S
fin=json.load(open('data.json'));al={p['id']:p for v in list(fin['rosters'].values())+[fin['free_agents']] for p in v}
L=subprocess.check_output(['git','log','--format=%h','--','data.json'],text=True).split()[::-1];sn={}
for h in L:
    try:d=json.loads(subprocess.check_output(['git','show',f'{h}:data.json'],stderr=subprocess.DEVNULL))
    except Exception:continue
    if d.get('live'):continue
    sn[d['rounds_played']+1]=d
rows=[]
on=lambda p,r:p['pts'][r-1] is not None and (p.get('min') or [None]*40)[r-1]!=0
for R,d in sorted(sn.items()):
    if R>19:continue
    for e in d['injuries']['entries']:
        p=al.get(e.get('id'))
        if p:rows.append((e['status'],on(p,R-1),on(p,R),R,e['id'],e.get('back')))
s20={'braxton-key':0,'jared-butler':1,'vasilije-micic':1,'bar-timor':1,'clement-frisch':1,'gur-lavi':1,'yam-madar':1,'roman-sorkin':1,'sylvain-francisco':1,'konstantinos-mitoglou':0,'mario-nakic':1,'chris-silva':0,'nikola-tanaskovic':1,'mouhamadou-gueye':1,'jasiel-rivero':1,'saben-lee':1}
for i,y in s20.items():rows.append(('Ready',on(al[i],19),bool(y),20,i,None))
for st in ('Ready','Expected'):
  for pl in (True,False):
    v=[r for r in rows if r[0]==st and r[1]==pl]; print(st,'praeitą žaidė' if pl else 'praeitą nežaidė',len(v),round(S.mean(r[2] for r in v),3),[(r[4],r[3]) for r in v if not r[2]])
