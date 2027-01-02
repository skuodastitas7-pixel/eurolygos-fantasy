# p.status (svetainės žyma) visada iš p.inj: vienas šaltinis, kviečia redo.py ir fin.py. Pasiruošęs = jau dvyliktuke, todėl be žymos (p.inj lieka matomas).
INJ_ST={'nežais':'out','neaišku':'uncertain','abejotina':'doubtful','abejotinas':'doubtful','game-time':'gametime','spręs prieš rungtynes':'gametime','tikėtina':'expected','turėtų žaisti':'expected','pasiruošęs':None}
def inj_status(p):
    i=p.get('inj')
    if not i: return None
    k=(i.get('status') or '').strip().lower(); assert k in INJ_ST,('nežinoma traumos būsena',p.get('id'),i.get('status')); return INJ_ST[k]

def ppd(d):
    """{(klubas, turas)}: rungtynės perkeltos už to turo paskutinės dienos. Būsimi turai iš x5.postponed, užbaigti iš x5.ppd_r (įrašo fin.py, lieka ir rungtynes sužaidus)."""
    import datetime
    day=lambda t:(datetime.datetime.fromtimestamp(t,datetime.UTC)-datetime.timedelta(hours=4)).date(); x=d.get('x5') or {}; Z=x.get('postponed') or []; mv={z[0] for z in Z}; o=set()
    for z in Z:
        if z[5] and day(z[5])>max(day(g[2]) for g in d['euroleague']['games'] if g[1]==z[1] and g[0] not in mv): o|={(z[3],z[1]),(z[4],z[1])}
    return o|{(c,int(r)) for r,v in (x.get('ppd_r') or {}).items() for c in v}
def round_ts(d):
    """{(klubas, turas): kada žaidžia, sekundėmis}. Nukeltų rungtynių klubai tame ture nežaidžia, jų vidurkis žinomas iš anksto: laikas = paskutinių tikrų to turo rungtynių."""
    G=[(g[1],int(g[2]/(1000 if g[2]>1e11 else 1)),g[3],g[4]) for g in d['euroleague']['games']]; o=ppd(d); last={}
    for r,t,a,b in G:
        if (a,r) not in o: last[r]=max(last.get(r,0),t)
    return {(c,r):last.get(r,t) if (c,r) in o else t for r,t,a,b in G for c in (a,b)}
def ppd_left(d,R):
    """Perkeltos iki R turo rungtynės, kurios dar nesužaistos (klubų poros)."""
    o=ppd(d); return [(g[3],g[4]) for g in d['euroleague']['games'] if g[1]<=R and g[5] is None and (g[3],g[1]) in o]

def el_update(d,res,R):
    """R turo rezultatai: įrašomi nauji, pataisomi pasikeitę, pašalinami atšaukti. Klubo sumos skaičiuojamos iš viso rezultatų sąrašo, todėl pakartojus nesikaupia. Grąžina pasikeitusių rungtynių skaičių."""
    e=d['euroleague'];C=e['clubs'];n=0
    for g in e['games']:
        if g[1]!=R or [g[5],g[6]]==list(res.get((g[3],g[4]),(None,None))): continue
        g[5],g[6]=res.get((g[3],g[4]),(None,None)); n+=1
        for c,o,home,pf,pa in ((g[3],g[4],1,g[5],g[6]),(g[4],g[3],0,g[6],g[5])):
            k=C[c]; q=k['results']; i=next((i for i,r in enumerate(q) if r[0]==R),None); new=[] if pf is None else [[R,o,home,pf,pa]]
            q[len(q) if i is None else i:len(q) if i is None else i+1]=new
            sp=lambda v:[len(v),sum(x[3]>x[4] for x in v),sum(x[3]<x[4] for x in v),sum(x[3] for x in v),sum(x[4] for x in v)]
            k['m'],k['w'],k['l'],k['pf'],k['pa']=sp(q); k['home']=sp([x for x in q if x[2]]); k['away']=sp([x for x in q if not x[2]]); s=0
            for x in reversed(q):   # serija nuo paskutinių rungtynių
                w=1 if x[3]>x[4] else -1
                if s*w<0: break
                s+=w
            k['streak']=s
            # kiti 5 turai be jau sužaisto, kaip el_stats.club_sched
            nx=sorted((z for z in e['games'] if z[1]>=R and z[5] is None and c in z[3:5]),key=lambda z:z[1])[:5]; at=lambda z:(z[4],1) if z[3]==c else (z[3],0)
            k['next']=[[z[1],at(z)[0],at(z)[1],round(C[at(z)[0]]['def']*e['home_factor' if at(z)[1] else 'away_factor'],4)] for z in nx]
            v=[x[3]-1 for x in k['next']];k['ease3']=round(sum(v[:3])/len(v[:3]),4) if v else 0;k['ease5']=round(sum(v)/len(v),4) if v else 0
    for i,c in enumerate(sorted(C,key=lambda c:(-C[c]['w'],-(C[c]['pf']-C[c]['pa'])))): C[c]['pos']=i+1
    return n
