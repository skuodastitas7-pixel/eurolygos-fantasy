import json,subprocess,collections,statistics as S
fin=json.load(open('data.json'));al={p['id']:p for v in list(fin['rosters'].values())+[fin['free_agents']] for p in v}
L=subprocess.check_output(['git','log','--format=%h','--','data.json'],text=True).split()[::-1];sn={}
for h in L:
    try:d=json.loads(subprocess.check_output(['git','show',f'{h}:data.json'],stderr=subprocess.DEVNULL))
    except Exception:continue
    R=d['rounds_played']+1
    if d.get('live'):continue      # tik prieš turą
    sn[R]=(h,d)      # paskutinis prieš turą
print({r:x[0] for r,x in sn.items()})
C=collections.defaultdict(list);Q=[]
for R,(h,d) in sorted(sn.items()):
    if R>19:continue
    pr={p['id']:p for v in list(d['rosters'].values())+[d['free_agents']] for p in v}
    for e in d['injuries']['entries']:
        p=al.get(e.get('id'))
        if not p:continue
        y=p['pts'][R-1] is not None;pp=(pr.get(e['id'],{}).get('proj') or {}).get('p');pl=R>=2 and p['pts'][R-2] is not None
        C[(e['status'],'žaidė praėjusį' if pl else 'nežaidė')].append((y,pp,R));Q.append((e['status'],pp,y,R,p['name']))
for k,v in sorted(C.items()):print(k,len(v),'žaidė',round(S.mean(z[0] for z in v),2),'mūsų p',round(S.mean(z[1] or 0 for z in v),2),collections.Counter(z[2] for z in v))
b=collections.defaultdict(list)
for s,p,y,R,n in Q:b[round((p or 0)*5)/5].append(y)
print({k:(len(v),round(S.mean(v),2)) for k,v in sorted(b.items())})
# be įrašo sąraše, žaidę praėjusį turą
z=[]
for R,(h,d) in sorted(sn.items()):
    if R>19:continue
    I={e.get('id') for e in d['injuries']['entries']}
    z+=[(p['pts'][R-1] is not None) for i,p in al.items() if i not in I and p['pts'][R-2] is not None]
print('ne sąraše, žaidę praėjusį:',len(z),round(S.mean(z),3))
